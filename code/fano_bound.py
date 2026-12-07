"""Fano lower bound on the label information carried by the state (Exp 1', Fig. 5a).

For a binary label l (own vs other value, chance 0.5, H(l) = 1 bit) and a probe
with error P_e = 1 - acc, Fano's inequality gives H(l | probe) <= h(P_e), hence

    I(l; state_k) >= I(l; probe_k) >= 1 - h(P_e)   [bits],

h the binary entropy. The probe is a function of the window state, so this is a
lower bound on the information the state carries about the commitment, per k.

Reads outputs/trained-models/exp1b_<model>.json (classes.commitment.accuracy)
and writes outputs/trained-models/fano_bound.json. Run from the pack root.
"""
import json
from math import log2
from pathlib import Path

MODELS = ["gpt2", "pythia-160m", "pythia-410m", "pythia-1b", "pythia-1.4b"]
ROOT = Path(__file__).resolve().parents[1] / "outputs" / "trained-models"


def h(p):
    if p <= 0.0 or p >= 1.0:
        return 0.0
    return -p * log2(p) - (1 - p) * log2(1 - p)


def fano_bits(acc):
    return 1.0 - h(1.0 - acc)


out = {"note": __doc__.strip(), "by_model": {}}
for m in MODELS:
    d = json.load(open(ROOT / f"exp1b_{m}.json"))
    c = d["classes"]["commitment"]
    ks, accs = c["k"], c["accuracy"]
    out["by_model"][m] = {
        "k": ks,
        "accuracy": accs,
        "fano_bits_lower_bound": [round(fano_bits(a), 4) for a in accs],
    }

# range over the five models at each k
ks = out["by_model"][MODELS[0]]["k"]
out["range_over_models"] = {}
for i, k in enumerate(ks):
    vals = [out["by_model"][m]["fano_bits_lower_bound"][i] for m in MODELS]
    out["range_over_models"][str(k)] = {"min": min(vals), "max": max(vals)}

# pooled over the five models (all trajectories together), with binomial z-scores against chance
pooled = {}
for i, k in enumerate(ks):
    n_tot = sum(json.load(open(ROOT / f"exp1b_{m}.json"))["classes"]["commitment"]["n"] for m in MODELS)
    hits = sum(out["by_model"][m]["accuracy"][i] * json.load(open(ROOT / f"exp1b_{m}.json"))["classes"]["commitment"]["n"]
               for m in MODELS)
    p = hits / n_tot
    se = (0.25 / n_tot) ** 0.5
    pooled[str(k)] = {"accuracy": round(p, 4), "n": n_tot, "z_vs_chance": round((p - 0.5) / se, 2),
                      "fano_bits_lower_bound": round(fano_bits(p), 4)}
out["pooled_over_models"] = pooled
out["per_model_se_at_chance"] = {m: round((0.25 / json.load(open(ROOT / f"exp1b_{m}.json"))["classes"]["commitment"]["n"]) ** 0.5, 4)
                                 for m in MODELS}

json.dump(out, open(ROOT / "fano_bound.json", "w"), indent=1)

print(f"{'model':<14}" + "".join(f"  k={k:<3} bits" for k in ks))
for m in MODELS:
    r = out["by_model"][m]
    print(f"{m:<14}" + "".join(f"  {b:>9.3f}" for b in r["fano_bits_lower_bound"]))
print("range:", {k: (v["min"], v["max"]) for k, v in out["range_over_models"].items()})
