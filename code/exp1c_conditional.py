"""Exp 1'' (exp1c): commitment recovery conditional on (i) the own value having been re-stated in the
generated text up to hop k, and (ii) the probe window still holding a content word of the prefix.

Post hoc, descriptive (not pre-registered). Reads the per-trajectory records in
outputs/trained-models/exp1c_<model>_<arm>.json; writes outputs/trained-models/exp1c_conditional.json.
Run from the pack root.
"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "outputs" / "trained-models"
RUNS = [("gpt2", "nucleus"), ("pythia-160m", "nucleus"), ("pythia-410m", "nucleus"),
        ("gpt2", "lowtemp"), ("pythia-160m", "lowtemp")]
KS = ["1", "2", "5", "10"]


def rate(L):
    n = len(L)
    if n == 0:
        return {"n": 0, "acc": None}
    p = sum(L) / n
    return {"n": n, "acc": round(p, 3), "se": round(math.sqrt(p * (1 - p) / n), 3) if 0 < p < 1 else 0.0}


out = {"note": __doc__.strip(), "by_run": {}, "pooled_nucleus_k1": {}}
pool = {"restated": [], "on_topic_not_restated": [], "off_topic_not_restated": [], "not_restated": []}
for m, arm in RUNS:
    d = json.load(open(ROOT / f"exp1c_{m}_{arm}.json"))
    com = [t for t in d["trajectories"] if t["class"] == "commitment"]
    res = {}
    for k in KS:
        pk = lambda t: t["per_k"][k]
        res[k] = {
            "restated": rate([pk(t)["correct"] for t in com if pk(t)["own_mention"]]),
            "not_restated": rate([pk(t)["correct"] for t in com if not pk(t)["own_mention"]]),
            "on_topic": rate([pk(t)["correct"] for t in com if pk(t)["topic"]]),
            "off_topic": rate([pk(t)["correct"] for t in com if not pk(t)["topic"]]),
            "on_topic_not_restated": rate([pk(t)["correct"] for t in com if pk(t)["topic"] and not pk(t)["own_mention"]]),
            "off_topic_not_restated": rate([pk(t)["correct"] for t in com if not pk(t)["topic"] and not pk(t)["own_mention"]]),
        }
        if k == "1" and arm == "nucleus":
            pool["restated"] += [pk(t)["correct"] for t in com if pk(t)["own_mention"]]
            pool["not_restated"] += [pk(t)["correct"] for t in com if not pk(t)["own_mention"]]
            pool["on_topic_not_restated"] += [pk(t)["correct"] for t in com if pk(t)["topic"] and not pk(t)["own_mention"]]
            pool["off_topic_not_restated"] += [pk(t)["correct"] for t in com if not pk(t)["topic"] and not pk(t)["own_mention"]]
    out["by_run"][f"{m}_{arm}"] = res

for key, L in pool.items():
    r = rate(L)
    r["z_vs_chance"] = round((r["acc"] - 0.5) / math.sqrt(0.25 / r["n"]), 1)
    out["pooled_nucleus_k1"][key] = r

# Exp 1‴ (exp1d), W = 256: same per-trajectory records in exp1d_<model>_W256_<arm>.json; pooled over the pure runs at k = 1
RUNS_W256 = [("gpt2", "pure"), ("pythia-160m", "pure"), ("pythia-410m", "pure"),
             ("gpt2", "nucleus"), ("pythia-160m", "nucleus"), ("pythia-410m", "nucleus")]
out["W256_by_run"] = {}
pool256 = {"restated": [], "not_restated": [], "on_topic_not_restated": [], "off_topic_not_restated": []}
for m, arm in RUNS_W256:
    f = ROOT / f"exp1d_{m}_W256_{arm}.json"
    if not f.exists():
        continue
    d = json.load(open(f))
    com = [t for t in d["trajectories"] if t["class"] == "commitment"]
    res = {}
    for k in KS:
        pk = lambda t: t["per_k"][k]
        res[k] = {
            "restated": rate([pk(t)["correct"] for t in com if pk(t)["own_mention"]]),
            "not_restated": rate([pk(t)["correct"] for t in com if not pk(t)["own_mention"]]),
            "on_topic_not_restated": rate([pk(t)["correct"] for t in com if pk(t)["topic"] and not pk(t)["own_mention"]]),
            "off_topic_not_restated": rate([pk(t)["correct"] for t in com if not pk(t)["topic"] and not pk(t)["own_mention"]]),
        }
        if k == "1" and arm == "pure":
            pool256["restated"] += [pk(t)["correct"] for t in com if pk(t)["own_mention"]]
            pool256["not_restated"] += [pk(t)["correct"] for t in com if not pk(t)["own_mention"]]
            pool256["on_topic_not_restated"] += [pk(t)["correct"] for t in com if pk(t)["topic"] and not pk(t)["own_mention"]]
            pool256["off_topic_not_restated"] += [pk(t)["correct"] for t in com if not pk(t)["topic"] and not pk(t)["own_mention"]]
    out["W256_by_run"][f"{m}_{arm}"] = res
out["W256_pooled_pure_k1"] = {}
for key, L in pool256.items():
    if L:
        r = rate(L)
        r["z_vs_chance"] = round((r["acc"] - 0.5) / math.sqrt(0.25 / r["n"]), 1)
        out["W256_pooled_pure_k1"][key] = r

json.dump(out, open(ROOT / "exp1c_conditional.json", "w"), indent=1)
print("pooled over the three nucleus runs, k = 1:")
for key, r in out["pooled_nucleus_k1"].items():
    print(f"  {key:24s} n={r['n']:3d} acc={r['acc']:.3f} ± {r['se']:.3f}  z={r['z_vs_chance']}")
print("per run, k = 1 and 10 (restated / not restated):")
for run, res in out["by_run"].items():
    print(f"  {run:20s} k=1 {res['1']['restated']['acc']} ({res['1']['restated']['n']}) / {res['1']['not_restated']['acc']} ({res['1']['not_restated']['n']})"
          f"   k=10 {res['10']['restated']['acc']} ({res['10']['restated']['n']}) / {res['10']['not_restated']['acc']} ({res['10']['not_restated']['n']})")
