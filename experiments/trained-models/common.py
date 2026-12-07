"""Shared helpers for the trained-model experiments.

Model loading, next-token distributions, TV/KL, residual-stream norms, seeding,
and the environment block every results JSON carries.
"""

import json
import os
import platform
import subprocess
import time
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
PAIRS = HERE / "pairs"
TEXTS = HERE / "texts"
RESULTS = HERE / "results"
FIGS = HERE / "figs"

SEED = 0
EPS = 1e-12

# Short names used in file names (results/exp1_<short>.json).
SHORT = {
    "gpt2": "gpt2",
    "EleutherAI/pythia-160m": "pythia-160m",
    "EleutherAI/pythia-410m": "pythia-410m",
    "EleutherAI/pythia-1b": "pythia-1b",
    "EleutherAI/pythia-1.4b": "pythia-1.4b",
    "openai-gpt": "openai-gpt",
    "gpt2-xl": "gpt2-xl",
}


def seed_everything(seed=SEED):
    torch.manual_seed(seed)
    np.random.seed(seed)
    torch.use_deterministic_algorithms(True)


def load(model_id):
    """fp32, eval mode, seeded, deterministic. Returns (model, tokenizer)."""
    from transformers import AutoModelForCausalLM, AutoTokenizer

    seed_everything()
    tok = AutoTokenizer.from_pretrained(model_id)
    model = AutoModelForCausalLM.from_pretrained(model_id, dtype=torch.float32)
    model.eval()
    return model, tok


def bos_id(tok):
    """The <|endoftext|> id these models were trained with as a document separator."""
    for t in (tok.bos_token_id, tok.eos_token_id):
        if t is not None:
            return t
    raise ValueError("tokenizer has neither bos nor eos")


def encode(tok, text):
    return tok(text, add_special_tokens=False)["input_ids"]


@torch.no_grad()
def next_token_dists(model, ids):
    """[positions, vocab] softmaxed next-token distributions from ONE forward pass."""
    ids = torch.as_tensor(ids, dtype=torch.long).unsqueeze(0)
    logits = model(input_ids=ids).logits[0]
    return torch.softmax(logits.double(), dim=-1)


def tv(p, q):
    return 0.5 * (p - q).abs().sum(-1)


def kl(p, q, eps=EPS):
    """KL(p || q) along the last axis."""
    return (p * (torch.log(p + eps) - torch.log(q + eps))).sum(-1)


def _blocks(model):
    """The transformer blocks, whose outputs are the residual stream after each layer."""
    if hasattr(model, "transformer") and hasattr(model.transformer, "h"):
        return model.transformer.h  # gpt2, openai-gpt
    if hasattr(model, "gpt_neox"):
        return model.gpt_neox.layers  # pythia
    raise ValueError(f"unknown architecture {type(model).__name__}")


@torch.no_grad()
def residual_norms(model, ids):
    """Per-layer mean L2 norm of the residual stream over positions >= 1.

    Index 0 is the embedding output, index l the output of block l. Read with block
    hooks rather than output_hidden_states, because HF applies the final LayerNorm
    to the last hidden state and that would not be the residual stream.
    """
    captured = []

    def hook(_module, _inputs, output):
        captured.append((output[0] if isinstance(output, (tuple, list)) else output).detach())

    handles = [b.register_forward_hook(hook) for b in _blocks(model)]
    try:
        ids_t = torch.as_tensor(ids, dtype=torch.long).unsqueeze(0)
        out = model(input_ids=ids_t, output_hidden_states=True)
    finally:
        for h in handles:
            h.remove()
    states = [out.hidden_states[0]] + captured
    return np.array([s[0, 1:].double().norm(dim=-1).mean().item() for s in states])


def wilson(p, n, z=1.96):
    """95 % Wilson score interval for a proportion p observed over n trials."""
    if n == 0:
        return (None, None)
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (float(centre - half), float(centre + half))


def environment(model_id=None, model=None, wall_time_s=None):
    import matplotlib
    import scipy
    import transformers

    try:
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=HERE, capture_output=True, text=True
        ).stdout.strip()
    except OSError:
        commit = None
    try:
        ram = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
    except (ValueError, OSError):
        ram = None
    env = {
        "python": platform.python_version(),
        "torch": torch.__version__,
        "transformers": transformers.__version__,
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "matplotlib": matplotlib.__version__,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "ram_bytes": ram,
        "torch_threads": torch.get_num_threads(),
        "device": "cpu",
        "dtype": "float32 (distributions computed in float64)",
        "seed": SEED,
        "git_commit": commit,
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    if model_id is not None:
        env["model_id"] = model_id
    if model is not None:
        env["model_revision"] = getattr(model.config, "_commit_hash", None) or model_revision(model_id)
        env["n_params"] = sum(p.numel() for p in model.parameters())
    if wall_time_s is not None:
        env["wall_time_s"] = round(wall_time_s, 2)
    return env


def model_revision(model_id):
    """The Hugging Face snapshot hash the local cache resolves model_id to."""
    from huggingface_hub import try_to_load_from_cache

    path = try_to_load_from_cache(model_id, "config.json")
    return Path(path).parent.name if isinstance(path, str) else None


def write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, default=_np_default) + "\n")


def _np_default(o):
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, np.generic):
        return o.item()
    raise TypeError(type(o))
