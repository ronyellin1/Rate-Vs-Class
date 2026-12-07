"""Experiment 2 (spec §4): residual-norm growth class vs depth.

    python exp2_norm_growth.py run --model gpt2      # results/exp2_<model>.json
    python exp2_norm_growth.py plot                  # figs/exp2_norm_growth.{pdf,png}

Each of the 100 passages in texts/exp2_set.txt is truncated to its first N_TOKENS tokens.
residual_norms gives the mean L2 norm per layer over positions >= 1; that is averaged over
passages. Layer 0 is the embedding output and layer l the output of block l. Fits run over
layers 2 .. N-1.
"""

import argparse
import json
import time

import numpy as np
import torch
from scipy.optimize import curve_fit

from common import FIGS, RESULTS, SHORT, TEXTS, encode, environment, load, residual_norms, write_json

N_TOKENS = 128
MODELS = {  # model id -> norm placement
    "gpt2": "pre-LN",
    "EleutherAI/pythia-160m": "pre-LN",
    "EleutherAI/pythia-410m": "pre-LN",
    "openai-gpt": "post-LN",
    "gpt2-xl": "pre-LN",
}

# Decision rule (spec §4, pre-registered; do not edit).
PRE_LN_MIN_RATIO = 1.02
POST_LN_RATIO_BAND = (0.99, 1.01)


def passages():
    return [l for l in (TEXTS / "exp2_set.txt").read_text().splitlines() if l.strip()]


def r2(y, yhat):
    return float(1 - np.sum((y - yhat) ** 2) / np.sum((y - np.mean(y)) ** 2))


def aic(y, yhat, k=2):
    n = len(y)
    return float(n * np.log(np.sum((y - yhat) ** 2) / n) + 2 * k)


def fits(norms):
    N = len(norms) - 1
    l = np.arange(2, N)  # layers 2 .. N-1
    y = norms[l]
    b, a = np.polyfit(l, np.log(y), 1)
    exp_log_yhat = np.exp(a + b * l)
    (A, B), _ = curve_fit(lambda x, A, B: A * np.exp(B * x), l, y, p0=(np.exp(a), b), maxfev=20000)
    exp_yhat = A * np.exp(B * l)
    m, c = np.polyfit(l, y, 1)
    lin_yhat = m * l + c
    exp_aic, lin_aic = aic(y, exp_yhat), aic(y, lin_yhat)
    return {
        "layers": l,
        "exponential": {
            "per_layer_ratio": float(np.exp(b)),
            "r2_log": r2(np.log(y), np.log(exp_log_yhat)),
            "r2_raw": r2(y, exp_log_yhat),
            "nonlinear_raw_fit": {"per_layer_ratio": float(np.exp(B)), "r2_raw": r2(y, exp_yhat), "aic": exp_aic},
        },
        "linear": {"slope": float(m), "intercept": float(c), "r2_raw": r2(y, lin_yhat), "aic": lin_aic},
        "better_by_aic": "exponential" if exp_aic < lin_aic else "linear",
        "aic_note": "both fits have k=2 and are scored on the raw norm; the exponential AIC uses the nonlinear raw-scale fit",
    }


def cmd_run(args):
    t0 = time.time()
    model, tok = load(args.model)
    per_passage = []
    for i, text in enumerate(passages()):
        ids = encode(tok, text)[:N_TOKENS]
        assert len(ids) == N_TOKENS, f"passage {i} has only {len(ids)} tokens"
        per_passage.append(residual_norms(model, ids))
    per_passage = np.array(per_passage)
    norms = per_passage.mean(0)
    raw_ratios = norms[1:] / norms[:-1]  # ratio[l-1] = norm[l] / norm[l-1]
    f = fits(norms)
    N = len(norms) - 1
    mid = raw_ratios[2:N - 1]  # norm[l]/norm[l-1] for l = 3 .. N-1, i.e. steps inside the fit range
    ratio = f["exponential"]["per_layer_ratio"]
    placement = MODELS[args.model]
    met = ratio >= PRE_LN_MIN_RATIO if placement == "pre-LN" else POST_LN_RATIO_BAND[0] <= ratio <= POST_LN_RATIO_BAND[1]
    res = {
        "model": args.model, "norm_placement": placement, "n_layers": N, "n_passages": len(per_passage),
        "n_tokens_per_passage": N_TOKENS, "positions_averaged": "1 .. N_TOKENS-1 (position 0 excluded)",
        "layer_index": "0 = embedding output, l = output of block l (read with block hooks, before any final LN)",
        "norm_by_layer": norms,
        "norm_by_layer_std_over_passages": per_passage.std(0),
        "raw_per_layer_ratios": raw_ratios,
        "middle_layer_raw_ratio": {"median": float(np.median(mid)), "mean": float(np.mean(mid)),
                                   "min": float(np.min(mid)), "max": float(np.max(mid)), "steps": "l = 3 .. N-1"},
        "fit_layers": [2, N - 1],
        "fits": f,
        "decision": {
            "statistic": "exp(slope) of log norm vs layer, least squares over layers 2 .. N-1",
            "per_layer_ratio": ratio,
            "rule": f">= {PRE_LN_MIN_RATIO}" if placement == "pre-LN" else f"within {list(POST_LN_RATIO_BAND)}",
            "met": bool(met),
        },
        "environment": environment(args.model, model, time.time() - t0),
    }
    write_json(RESULTS / f"exp2_{SHORT[args.model]}.json", res)
    print(json.dumps({"model": args.model, **res["decision"], "better_by_aic": f["better_by_aic"]}, indent=1))


def cmd_plot(_args):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    for m, placement in MODELS.items():
        p = RESULTS / f"exp2_{SHORT[m]}.json"
        if not p.exists():
            continue
        r = json.loads(p.read_text())
        ratio = r["decision"]["per_layer_ratio"]
        ax.plot(range(len(r["norm_by_layer"])), r["norm_by_layer"], "o-" if placement == "pre-LN" else "s--",
                ms=3, label=f"{SHORT[m]} ({placement}, ratio {ratio:.3f})")
    ax.set_yscale("log")
    ax.set_xlabel("layer (0 = embeddings)")
    ax.set_ylabel(r"mean $\|x_l\|_2$ over positions $\geq 1$")
    ax.legend(fontsize=7)
    fig.tight_layout()
    FIGS.mkdir(exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(FIGS / f"exp2_norm_growth.{ext}", dpi=150)
    print("wrote figs/exp2_norm_growth.pdf/.png")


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
