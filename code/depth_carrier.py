"""Depth: the perturbation relative to the stream's own growth, and the per-block increments.

Exp 4 reports a_l = ||x'_l - x_l|| / ||delta|| with ||delta|| = 1e-3 x mean token norm at the block-0
input. The stream itself grows (Exp 2), so the deviation *relative to the stream* at the last block is

    r_N = a_N * ||x_0|| / ||x_N||     (= 1 if the perturbation grew exactly as fast as the carrier).

Carrier growth ||x_N|| / ||x_0|| is taken from Exp 2's passages (100 x 128 tokens); Exp 4 used 50 other
contexts, so r_N is indicative to within context dependence. Also lists Exp 2's per-block increments
||x_{l+1}|| - ||x_l|| (does the write grow with depth?).

Reads outputs/trained-models/exp2_<m>.json and exp4_<m>.json; writes outputs/trained-models/depth_carrier.json.
Run from the pack root.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "outputs" / "trained-models"
MODELS = ["gpt2", "pythia-160m", "pythia-410m", "gpt2-xl", "openai-gpt"]

out = {"note": __doc__.strip(), "by_model": {}}
for m in MODELS:
    e2 = json.load(open(ROOT / f"exp2_{m}.json"))
    e4 = json.load(open(ROOT / f"exp4_{m}.json"))
    n = e2["norm_by_layer"]                       # index 0 = block-0 input (embeddings), l = output of block l
    aN = e4["a"]["median"][-1]
    a1 = e4["a"]["median"][1]                     # amplification after the first block
    carrier = n[-1] / n[0]
    carrier_from_block1 = n[-1] / n[1]
    incs = [n[i + 1] - n[i] for i in range(len(n) - 1)]   # incs[l] = ||x_{l+1}|| - ||x_l||, block l+1's write
    out["by_model"][m] = {
        "a_N_median": round(aN, 3),
        "carrier_growth_xN_over_x0": round(carrier, 1),
        "carrier_growth_xN_over_x1": round(carrier_from_block1, 1),
        "relative_amplification_r_N": round(aN / carrier, 3),
        "a_1_median": round(a1, 3),
        "relative_deviation_ratio_from_block1": round((aN / a1) / carrier_from_block1, 3),   # (a_N/a_1)/(||x_N||/||x_1||): the paper's from-block-1 ratio
        "aN_times_x1_over_xN": round(aN / carrier_from_block1, 2),   # a_N ||x_1||/||x_N||, NOT a relative deviation ratio (kept for the record)
        "norm_by_layer": [round(x, 2) for x in n],
        "increment_by_block": [round(x, 2) for x in incs],
        "relative_increment_by_block": [round(incs[i] / n[i], 3) for i in range(len(incs))],   # increment over the norm entering the block
        "n_blocks": len(n) - 1,
    }

json.dump(out, open(ROOT / "depth_carrier.json", "w"), indent=1)
print(f"{'model':<12} {'a_N':>7} {'xN/x0':>7} {'r_N':>6} {'xN/x1':>7} {'r_N(b1)':>8}   increments (block 2, mid, last)")
for m, r in out["by_model"].items():
    inc = r["increment_by_block"]
    print(f"{m:<12} {r['a_N_median']:>7.1f} {r['carrier_growth_xN_over_x0']:>7.1f} {r['relative_amplification_r_N']:>6.2f} "
          f"{r['carrier_growth_xN_over_x1']:>7.1f} {r['relative_deviation_ratio_from_block1']:>8.2f}   "
          f"{inc[1]:.1f}, {inc[len(inc)//2]:.1f}, {inc[-1]:.1f}")
