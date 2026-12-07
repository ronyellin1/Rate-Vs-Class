"""Cluster-robust standard error for the pooled one-hop commitment recovery (Exp 1', k = 1, five models).
Trajectories within a template share wording, so the i.i.d. standard error overstates precision; this clusters by template.
Usage: python3 code/cluster_se.py  (from the pack root) -> outputs/trained-models/cluster_se.json"""
import json, collections, pathlib
import numpy as np
O = pathlib.Path(__file__).resolve().parent.parent / "outputs" / "trained-models"
models = ["gpt2", "pythia-160m", "pythia-410m", "pythia-1b", "pythia-1.4b"]
out = {}
for k in ["1", "2", "5", "10"]:
    rows = []
    for m in models:
        d = json.load(open(O / f"exp1b_{m}.json"))
        for t in d["trajectories"]:
            if t["class"] == "commitment":
                rows.append((m, t["template"], t["pair"], int(t["per_k"][k]["correct"])))
    y = np.array([r[3] for r in rows]); n = len(y); p = float(y.mean()); se_iid = float(np.sqrt(0.25 / n))
    res = {"n": n, "accuracy": round(p, 4), "se_iid_at_chance": round(se_iid, 4), "z_iid": round((p - 0.5) / se_iid, 2)}
    for name, key in [("template", lambda r: r[1]), ("template_x_model", lambda r: (r[0], r[1])), ("template_x_pair", lambda r: (r[1], r[2]))]:
        g = collections.defaultdict(list)
        for r, yy in zip(rows, y): g[key(r)].append(yy)
        means = np.array([np.mean(v) for v in g.values()]); G = len(means)
        se = float(means.std(ddof=1) / np.sqrt(G))
        res[f"cluster_{name}"] = {"G": G, "se": round(se, 4), "z": round((p - 0.5) / se, 2), "clusters_above_chance": int((means > 0.5).sum())}
    out[f"k={k}"] = res
json.dump(out, open(O / "cluster_se.json", "w"), indent=1)
print(json.dumps(out["k=1"], indent=1))
