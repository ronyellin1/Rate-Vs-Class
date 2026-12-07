"""Experiment 4 (exp4): invariant vs landscape along depth, on trained models.

    python exp4_depth_perturbation.py run --model gpt2   # results/exp4_<model>.json
    python exp4_depth_perturbation.py plot               # figs/exp4_depth_perturbation.{pdf,png}

Spec: experiments/IDE-TASK-exp4-depth-perturbation.md. A Gaussian perturbation of relative
size 1e-3 is added once to x_0, the input to block 0, and the residual stream is compared
with the unperturbed one at every layer.

Fixed before the run (choices the spec leaves open):
- Context: the first 50 passages of texts/exp2_set.txt, each truncated to its first 64 tokens;
  BOS prepended for gpt2 and pythia (65 positions), none for openai-gpt (64 positions).
- x_0 is the input to block 0, read and replaced with a forward pre-hook on block 0. For gpt2
  and openai-gpt that is token + position embeddings. Pythia has no additive position
  embedding (rotary, applied inside attention), so its x_0 is the token embedding.
- Layer l = 0 is x_0; l = 1 .. N is the output of block l (block hooks, as in Exp 2).
- Positions: delta is drawn over all positions and dimensions, as specified. Every readout
  (a_l, angles, token identity) is over positions >= 1, and ||delta||_F in a_l is the norm of
  delta over those same positions. Position 0 is the BOS in gpt2/pythia, whose residual norm
  is anomalous (Exp 2); openai-gpt drops its position 0 too, for the same convention.
- ||delta||_F = 1e-3 * mean_i ||x_0^(i)|| with the mean over all positions of that context.
- Seeds: int(sha256(f"{model_id}|{context_index}|{draw}").hexdigest()[:8], 16), used for a
  torch.Generator; delta ~ N(0, I) drawn in float32.
- Angles: theta = 2 * atan2(||u - v||, ||u + v||) for unit vectors u, v (stable for small
  angles), in float64 from the float32 states. g_l = mean-angle_l / mean-angle_0 per draw.
- Model forward passes are float32, as in Exp 1-3.
- Token identity: unperturbed passes, positions >= 1; x_l^(i) is "identified" if its cosine
  is largest with the input-embedding row of its own token (wte / embed_in / tokens_embed).
- R2 ("across the four models") uses gpt2, pythia-160m, pythia-410m and openai-gpt; gpt2-xl,
  if run, is reported alongside and does not enter the rule.
"""

import argparse
import hashlib
import json
import time

import numpy as np
import torch

from common import FIGS, RESULTS, SHORT, TEXTS, _blocks, bos_id, encode, environment, load, write_json

N_CTX = 50
N_TOK = 64
DRAWS = 20
REL_SIZE = 1e-3
MODELS = {"gpt2": "pre-LN", "EleutherAI/pythia-160m": "pre-LN", "EleutherAI/pythia-410m": "pre-LN",
          "openai-gpt": "post-LN", "gpt2-xl": "pre-LN"}
RULE_MODELS = ["gpt2", "EleutherAI/pythia-160m", "EleutherAI/pythia-410m", "openai-gpt"]
REL_DEPTHS = [0.25, 0.5, 0.75, 1.0]

# Decision rules (spec §4, pre-registered; do not edit).
R1_FACTOR = 3.0
R2_MAX_RATIO = 3.0


def passages():
    return [l for l in (TEXTS / "exp2_set.txt").read_text().splitlines() if l.strip()][:N_CTX]


def input_embedding(model):
    for path in ("transformer.wte", "gpt_neox.embed_in", "transformer.tokens_embed"):
        obj = model
        try:
            for part in path.split("."):
                obj = getattr(obj, part)
            return obj.weight.detach()
        except AttributeError:
            continue
    raise ValueError("no input embedding found")


class Stream:
    """Forward pass returning [x_0, x_1, ..., x_N] (each [n, d]); optional delta added to x_0."""

    def __init__(self, model):
        self.model, self.blocks = model, _blocks(model)
        self.delta, self.captured = None, []

    def _pre(self, _m, args, kwargs):
        x = args[0] if args else kwargs["hidden_states"]
        if self.delta is not None:
            x = x + self.delta.unsqueeze(0)
        self.captured.append(x.detach()[0])
        if args:
            return (x,) + tuple(args[1:]), kwargs
        return args, {**kwargs, "hidden_states": x}

    def _post(self, _m, _inputs, output):
        self.captured.append((output[0] if isinstance(output, (tuple, list)) else output).detach()[0])

    @torch.no_grad()
    def __call__(self, ids, delta=None):
        self.delta, self.captured = delta, []
        h0 = self.blocks[0].register_forward_pre_hook(self._pre, with_kwargs=True)
        hs = [b.register_forward_hook(self._post) for b in self.blocks]
        try:
            self.model(input_ids=torch.as_tensor([ids]))
        finally:
            h0.remove()
            for h in hs:
                h.remove()
        return self.captured


def angles(x, y):
    """Per-token angle between rows of x and y (float64)."""
    u = x / x.norm(dim=-1, keepdim=True)
    v = y / y.norm(dim=-1, keepdim=True)
    return 2 * torch.atan2((u - v).norm(dim=-1), (u + v).norm(dim=-1))


def q(a):
    a = np.asarray(a)
    return {"median": np.median(a, 0), "q25": np.quantile(a, 0.25, 0), "q75": np.quantile(a, 0.75, 0)}


def cmd_run(args):
    t0 = time.time()
    model, tok = load(args.model)
    stream = Stream(model)
    E = input_embedding(model).double()
    En = E / E.norm(dim=-1, keepdim=True)
    use_bos = args.model != "openai-gpt"
    a_all, th_all, g_all, mx_all, ident, seeds = [], [], [], [], [], []
    for ci, text in enumerate(passages()):
        body = encode(tok, text)[:N_TOK]
        assert len(body) == N_TOK, f"passage {ci} has {len(body)} tokens"
        ids = ([bos_id(tok)] if use_bos else []) + body
        clean = [x.double() for x in stream(ids)]
        tgt = torch.as_tensor(ids[1:])
        ident.append([float(((x[1:] / x[1:].norm(dim=-1, keepdim=True)) @ En.T).argmax(-1).eq(tgt).double().mean())
                      for x in clean])
        mean_norm = float(clean[0].norm(dim=-1).mean())
        for d in range(DRAWS):
            seed = int(hashlib.sha256(f"{args.model}|{ci}|{d}".encode()).hexdigest()[:8], 16)
            seeds.append({"context": ci, "draw": d, "seed": seed})
            gen = torch.Generator().manual_seed(seed)
            delta = torch.randn(clean[0].shape, generator=gen, dtype=torch.float32)
            delta = delta * (REL_SIZE * mean_norm / float(delta.double().norm()))
            pert = [x.double() for x in stream(ids, delta)]
            dnorm = float(delta[1:].double().norm())
            a_all.append([float((p[1:] - c[1:]).norm()) / dnorm for p, c in zip(pert, clean)])
            th = [angles(p[1:], c[1:]) for p, c in zip(pert, clean)]
            th_mean = [float(t.mean()) for t in th]
            th_all.append(th_mean)
            mx_all.append([float(t.max()) for t in th])
            g_all.append([t / th_mean[0] for t in th_mean])
        if (ci + 1) % 10 == 0:
            print(f"{ci + 1}/{N_CTX}  {time.time() - t0:.0f}s", flush=True)
    N = len(a_all[0]) - 1
    res = {
        "model": args.model, "norm_placement": MODELS[args.model], "n_layers": N,
        "n_contexts": N_CTX, "n_tokens": N_TOK, "bos_prepended": use_bos, "draws_per_context": DRAWS,
        "rel_size": REL_SIZE, "positions_measured": "1 .. end (position 0 excluded)",
        "layer_index": "0 = input to block 0 (x_0), l = output of block l",
        "x0_content": "token embeddings only (rotary model)" if "pythia" in args.model else "token + position embeddings",
        "rel_depth": [l / N for l in range(N + 1)],
        "a": q(a_all), "theta_mean": q(th_all), "g": q(g_all), "theta_max_median": np.median(mx_all, 0),
        "token_identity": np.mean(ident, 0),
        "seeds": seeds,
        "environment": environment(args.model, model, time.time() - t0),
    }
    write_json(RESULTS / f"exp4_{SHORT[args.model]}.json", res)
    print(json.dumps({"model": args.model, "a_N": res["a"]["median"][-1], "g_N": res["g"]["median"][-1],
                      "identity_0_N": [res["token_identity"][0], res["token_identity"][-1]]}, indent=1, default=float))


def decide():
    r = {m: json.loads(p.read_text()) for m in RULE_MODELS if (p := RESULTS / f"exp4_{SHORT[m]}.json").exists()}
    if len(r) < len(RULE_MODELS):
        return None
    aN = {SHORT[m]: x["a"]["median"][-1] for m, x in r.items()}
    gN = {SHORT[m]: x["g"]["median"][-1] for m, x in r.items()}
    post = aN["openai-gpt"]
    pre = {k: v for k, v in aN.items() if k != "openai-gpt"}
    ratios = {k: v / post for k, v in pre.items()}
    g_ratio = max(gN.values()) / min(gN.values())
    return {
        "R1": {"rule": f"median a_N of every pre-LN model >= {R1_FACTOR} x openai-gpt", "a_N": aN,
               "ratio_to_openai_gpt": ratios, "met": all(v >= R1_FACTOR for v in ratios.values())},
        "R2": {"rule": f"max/min of median g_N across the four models < {R2_MAX_RATIO}", "g_N": gN,
               "max_over_min": g_ratio, "most_angularly_robust": min(gN, key=gN.get), "met": g_ratio < R2_MAX_RATIO},
    }


def cmd_plot(_args):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axs = plt.subplots(1, 3, figsize=(15, 4))
    for m, placement in MODELS.items():
        p = RESULTS / f"exp4_{SHORT[m]}.json"
        if not p.exists():
            continue
        r = json.loads(p.read_text())
        x = r["rel_depth"]
        style = "-" if placement == "pre-LN" else "--"
        line, = axs[0].plot(x, r["a"]["median"], style, label=f"{SHORT[m]} ({placement})")
        axs[0].fill_between(x, r["a"]["q25"], r["a"]["q75"], color=line.get_color(), alpha=0.2)
        axs[1].plot(x, r["g"]["median"], style, color=line.get_color(), label=SHORT[m])
        axs[1].fill_between(x, r["g"]["q25"], r["g"]["q75"], color=line.get_color(), alpha=0.2)
        axs[2].plot(x, r["token_identity"], style, color=line.get_color(), label=SHORT[m])
    axs[0].set_yscale("log")
    axs[0].set_ylabel(r"$a_l = \|x'_l - x_l\|_F / \|\delta\|_F$")
    axs[0].set_title("(a) absolute amplification")
    axs[1].set_yscale("log")
    axs[1].set_ylabel(r"$g_l = \bar\theta_l / \bar\theta_0$")
    axs[1].set_title("(b) angular amplification")
    axs[2].set_ylim(0, 1.02)
    axs[2].set_ylabel("fraction closest to own input embedding")
    axs[2].set_title("(c) token identity")
    for ax in axs:
        ax.set_xlabel("relative depth l / N")
        ax.legend(fontsize=7)
    fig.tight_layout()
    FIGS.mkdir(exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(FIGS / f"exp4_depth_perturbation.{ext}", dpi=150)
    print("wrote figs/exp4_depth_perturbation.pdf/.png")
    d = decide()
    if d is not None:
        print(json.dumps(d, indent=1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--model", required=True, choices=list(MODELS))
    r.set_defaults(fn=cmd_run)
    sub.add_parser("plot").set_defaults(fn=cmd_plot)
    args = ap.parse_args()
    torch.set_grad_enabled(False)
    args.fn(args)


if __name__ == "__main__":
    main()
