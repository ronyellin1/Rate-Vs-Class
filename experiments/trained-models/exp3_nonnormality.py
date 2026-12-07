"""Experiment 3 (spec §5, optional): where non-normality enters, on real GPT-2 Jacobians.

    python exp3_nonnormality.py run      # results/exp3_gpt2.json

Fixed before the run (choices the spec leaves open):
- Context: the first 16 GPT-2 tokens of passage 0 of texts/exp2_set.txt, no BOS.
- Layers: HF block indices 1, 6, 11 (0-based; 11 is the last block).
- x is the residual stream entering the block (n x d, n=16, d=768), taken from the real
  forward pass. f maps x to the attention sublayer output, before the residual add, so
  J = df/dx is (n*d) x (n*d) = 12288^2.
- Full OV: the block's own attention on ln_1(x): c_attn, scaled QK^T, softmax, values,
  c_proj, all biases kept.
- Pattern-only (the paper's V = I): each head's pattern A_h(x), computed from ln_1(x) through
  the same Q, K, is applied to x directly, head h acting on x's h-th 64-dim slice. This is
  W_V = W_O = I with no value or output bias.
- Mask on = the causal mask; mask off = every position attends to all 16.
- Everything in float64 (block weights cast to double).
- Index: ||J J^T - J^T J||_F / ||J||_F^2, as in code/toy_v2.py.

Prediction (spec §5, pre-registered): pattern-only without mask is the lowest of the four;
the mask and the OV circuit each raise it. Reported per layer as three checks: P1
pattern-only/no-mask lowest; P2 mask raises the index for both V settings; P3 OV raises it
for both mask settings.
"""

import argparse
import json
import time

import torch
from torch.func import jacrev

from common import RESULTS, TEXTS, encode, environment, load, write_json

MODEL = "gpt2"
N_CTX = 16
LAYERS = [1, 6, 11]
CONDITIONS = [  # (name, full OV circuit, causal mask)
    ("pattern_only_no_mask", False, False),
    ("pattern_only_mask", False, True),
    ("full_ov_no_mask", True, False),
    ("full_ov_mask", True, True),
]


def context_ids(tok):
    first = next(l for l in (TEXTS / "exp2_set.txt").read_text().splitlines() if l.strip())
    return encode(tok, first)[:N_CTX]


def block_inputs(model, ids):
    """Residual stream entering each block, from one real forward pass."""
    captured = {}
    hooks = [b.register_forward_pre_hook(lambda _m, args, i=i: captured.__setitem__(i, args[0].detach()))
             for i, b in enumerate(model.transformer.h)]
    try:
        model(input_ids=torch.as_tensor([ids]))
    finally:
        for h in hooks:
            h.remove()
    return captured


def sublayer(block, ov, causal):
    """f(x) for one counterfactual; x is [n, d] float64."""
    attn, ln = block.attn, block.ln_1
    H, dh = attn.num_heads, attn.head_dim
    W, b = attn.c_attn.weight.double(), attn.c_attn.bias.double()
    Wo, bo = attn.c_proj.weight.double(), attn.c_proj.bias.double()
    lw, lb, eps = ln.weight.double(), ln.bias.double(), ln.eps

    def f(x):
        n, d = x.shape
        h = torch.nn.functional.layer_norm(x, (d,), lw, lb, eps)
        q, k, v = (h @ W + b).split(d, dim=-1)
        q, k, v = (t.view(n, H, dh).transpose(0, 1) for t in (q, k, v))
        s = (q @ k.transpose(-1, -2)) * attn.scaling
        if causal:
            s = s.masked_fill(~torch.tril(torch.ones(n, n, dtype=torch.bool)), float("-inf"))
        A = torch.softmax(s, dim=-1)
        if ov:
            return (A @ v).transpose(0, 1).reshape(n, d) @ Wo + bo
        xs = x.view(n, H, dh).transpose(0, 1)
        return (A @ xs).transpose(0, 1).reshape(n, d)

    return f


def nonnormality(J):
    JJt, JtJ = J @ J.T, J.T @ J
    fro2 = torch.linalg.matrix_norm(J) ** 2
    return float(torch.linalg.matrix_norm(JJt - JtJ) / fro2), float(fro2.sqrt())


def cmd_run(_args):
    t0 = time.time()
    model, tok = load(MODEL)
    ids = context_ids(tok)
    xs = block_inputs(model, ids)
    table, checks, sanity = {}, {}, {}
    for layer in LAYERS:
        block = model.transformer.h[layer]
        x = xs[layer][0].double()
        with torch.no_grad():
            ref = block.attn(block.ln_1(xs[layer]))[0][0]
        sanity[layer] = float((sublayer(block, True, True)(x) - ref.double()).abs().max())
        row = {}
        for name, ov, causal in CONDITIONS:
            ts = time.time()
            J = jacrev(sublayer(block, ov, causal), chunk_size=768)(x).reshape(x.numel(), x.numel())
            idx, fro = nonnormality(J)
            row[name] = {"index": idx, "jacobian_fro_norm": fro}
            print(f"layer {layer} {name}: index {idx:.6f}  ||J||_F {fro:.4g}  ({time.time() - ts:.0f}s)", flush=True)
            del J
        table[layer] = row
        v = {k: r["index"] for k, r in row.items()}
        checks[layer] = {
            "P1_pattern_only_no_mask_lowest": v["pattern_only_no_mask"] == min(v.values()),
            "P2_mask_raises": {"pattern_only": v["pattern_only_mask"] > v["pattern_only_no_mask"],
                               "full_ov": v["full_ov_mask"] > v["full_ov_no_mask"]},
            "P3_ov_raises": {"no_mask": v["full_ov_no_mask"] > v["pattern_only_no_mask"],
                             "mask": v["full_ov_mask"] > v["pattern_only_mask"]},
        }
    res = {
        "model": MODEL,
        "context_tokens": ids,
        "context_text": tok.decode(ids),
        "layers_hf_index": LAYERS,
        "jacobian_shape": [N_CTX * model.config.n_embd] * 2,
        "index": "||J J^T - J^T J||_F / ||J||_F^2",
        "conditions": {n: {"full_ov": ov, "causal_mask": c} for n, ov, c in CONDITIONS},
        "definitions": {
            "x": "residual stream entering the block, from the real forward pass on the context",
            "f": "attention sublayer output before the residual add",
            "full_ov": "block attention on ln_1(x): c_attn, scaled QK^T, softmax, values, c_proj, biases kept",
            "pattern_only": "head h pattern (from ln_1(x) via the same Q, K) applied to x's h-th 64-dim slice; W_V = W_O = I, no value/output bias",
            "precision": "float64",
        },
        "table": table,
        "prediction_checks": checks,
        "sanity_full_ov_mask_vs_hf_max_abs_diff": sanity,
        "environment": environment(MODEL, model, time.time() - t0),
    }
    write_json(RESULTS / "exp3_gpt2.json", res)
    print(json.dumps({"table": {l: {k: r["index"] for k, r in row.items()} for l, row in table.items()},
                      "checks": checks, "sanity": sanity}, indent=1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("run").set_defaults(fn=cmd_run)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
