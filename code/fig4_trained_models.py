"""Figs. 4 and 5 of the paper: measurements on trained models.
Fig. 5 — the hypothesis test:
 (a) Exp 1': label recovery vs window hops k for commitments (solid) and surface (dashed), five models, chance 0.5.
 (b) Exp 1', 1'', 1''': the same for gpt2 and pythia-160m under pure / nucleus sampling and W = 64 / 256 overlaid.
 (c) Exp 1'' / 1''' per-trajectory split: recovery given the own value restated by hop k vs not restated
     (gpt2, pythia-160m, pythia-410m; nucleus W = 64 and pure W = 256).
Fig. 4 — depth:
 (a) Exp 4: absolute amplification a_l of an input perturbation vs relative depth, pre-LN solid, post-LN dashed.
 (b) Exp 4: angular amplification gamma_l vs relative depth.
Data: outputs/trained-models/exp1b_<m>.json, exp1c_<m>_nucleus.json, exp1d_<m>_W256_<arm>.json, exp4_<m>.json.
Usage: python3 fig4_trained_models.py <results_dir> <out_prefix>   (writes <out_prefix>.pdf/.png and <out_prefix>_depth.pdf/.png)"""
import sys, json, pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = pathlib.Path(sys.argv[1]); out = sys.argv[2] if len(sys.argv) > 2 else "fig4_trained_models"
col = {"gpt2": "C0", "pythia-160m": "C1", "pythia-410m": "C2", "pythia-1b": "C4", "pythia-1.4b": "C5",
       "openai-gpt": "C3", "gpt2-xl": "C6"}
KS = ["1", "2", "5", "10"]


def xpos(k):
    return [0.5 if kk == 0 else kk for kk in k]   # k = 0 plotted at 0.5 on the log axis


def split(d, key):
    """recovery given own value restated / not restated by hop k, commitments, from per-trajectory records"""
    com = [t for t in d["trajectories"] if t["class"] == "commitment"]
    yes, no = [], []
    for k in KS:
        a = [t["per_k"][k]["correct"] for t in com if t["per_k"][k]["own_mention"]]
        b = [t["per_k"][k]["correct"] for t in com if not t["per_k"][k]["own_mention"]]
        yes.append(sum(a) / len(a) if a else np.nan); no.append(sum(b) / len(b) if b else np.nan)
    return yes, no


# ---------- Fig. 5: the hypothesis test ----------
fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))

# (a) size
for m in ["gpt2", "pythia-160m", "pythia-410m", "pythia-1b", "pythia-1.4b"]:
    d = json.load(open(R / f"exp1b_{m}.json"))
    k = d["classes"]["commitment"]["k"]; x = xpos(k)
    ax[0].plot(x, d["classes"]["commitment"]["accuracy"], "-o", color=col[m], lw=1.6, ms=4, label=m)
    ax[0].plot(x, d["classes"]["surface"]["accuracy"], "--s", color=col[m], lw=1.0, ms=3.5, alpha=0.8)
ax[0].axhline(0.5, color="k", ls=":", lw=0.8)
ax[0].set_xscale("log"); ax[0].set_xticks([0.5, 1, 2, 5, 10]); ax[0].set_xticklabels(["0\n(in window)", "1", "2", "5", "10"])
ax[0].set_xlabel("window hops k after the commitment left the window (pure sampling, W = 64)")
ax[0].set_ylabel("P(own) > P(other)"); ax[0].set_ylim(0.3, 1.02)
ax[0].set_title("(a) Size: commitments (solid), surface (dashed)")
ax[0].legend(fontsize=8, loc="upper right")

# (b) decoder and window length, two models
styles = [("exp1b_{m}.json", "pure, W = 64", "-", "o"),
          ("exp1c_{m}_nucleus.json", "nucleus, W = 64", "--", "s"),
          ("exp1d_{m}_W256_pure.json", "pure, W = 256", "-.", "^"),
          ("exp1d_{m}_W256_nucleus.json", "nucleus, W = 256", ":", "v")]
for m in ["gpt2", "pythia-160m"]:
    for fn, lab, ls, mk in styles:
        f = R / fn.format(m=m)
        if not f.exists():
            continue
        d = json.load(open(f)); c = d["classes"]["commitment"]
        ax[1].plot(xpos(c["k"]), c["accuracy"], ls, marker=mk, color=col[m], lw=1.4, ms=4,
                   label=f"{m}: {lab}")
ax[1].axhline(0.5, color="k", ls=":", lw=0.8)
ax[1].set_xscale("log"); ax[1].set_xticks([0.5, 1, 2, 5, 10]); ax[1].set_xticklabels(["0\n(in window)", "1", "2", "5", "10"])
ax[1].set_xlabel("window hops k"); ax[1].set_ylim(0.3, 1.02)
ax[1].set_title("(b) Decoder and window length: the same curve per hop")
ax[1].legend(fontsize=7, loc="upper right", ncol=2)

# (c) restated vs not restated
for m in ["gpt2", "pythia-160m", "pythia-410m"]:
    for fn, ls in [("exp1c_{m}_nucleus.json", "-"), ("exp1d_{m}_W256_pure.json", "--")]:
        f = R / fn.format(m=m)
        if not f.exists():
            continue
        yes, no = split(json.load(open(f)), m)
        x = [int(k) for k in KS]
        ax[2].plot(x, yes, ls, marker="o", color=col[m], lw=1.6, ms=4,
                   label=f"{m}, {'nucleus W=64' if 'exp1c' in fn else 'pure W=256'}: restated" if m == "gpt2" else None)
        ax[2].plot(x, no, ls, marker="x", color=col[m], lw=1.0, ms=5, alpha=0.8,
                   label=f"{m}, {'nucleus W=64' if 'exp1c' in fn else 'pure W=256'}: not restated" if m == "gpt2" else None)
ax[2].axhline(0.5, color="k", ls=":", lw=0.8)
ax[2].set_xscale("log"); ax[2].set_xticks([1, 2, 5, 10]); ax[2].set_xticklabels(["1", "2", "5", "10"])
ax[2].set_xlabel("window hops k"); ax[2].set_ylim(0.3, 1.02)
ax[2].set_title("(c) Recovery given the value restated (o) or not (x)")
ax[2].legend(fontsize=7, loc="upper right", title="colours as in (a); gpt2 labelled", title_fontsize=7)
plt.tight_layout(); fig.savefig(out + ".png", dpi=160); fig.savefig(out + ".pdf"); print("wrote", out)

# ---------- Fig. 4: depth ----------
fig2, bx = plt.subplots(1, 2, figsize=(10, 4.0))
for m in ["gpt2", "pythia-160m", "pythia-410m", "gpt2-xl", "openai-gpt"]:
    d = json.load(open(R / f"exp4_{m}.json"))
    x = d["rel_depth"]; ls = "--" if d["norm_placement"] == "post-LN" else "-"
    lab = f"{m} ({d['norm_placement']})"
    a = np.array(d["a"]["median"]); a25 = np.array(d["a"]["q25"]); a75 = np.array(d["a"]["q75"])
    g = np.array(d["g"]["median"]); g25 = np.array(d["g"]["q25"]); g75 = np.array(d["g"]["q75"])
    bx[0].plot(x, a, ls, color=col[m], lw=1.6, label=lab); bx[0].fill_between(x, a25, a75, color=col[m], alpha=0.15)
    bx[1].plot(x, g, ls, color=col[m], lw=1.6, label=lab); bx[1].fill_between(x, g25, g75, color=col[m], alpha=0.15)
bx[0].set_yscale("log"); bx[0].set_xlabel("relative depth l / N"); bx[0].set_ylabel(r"$a_l = \|x'_l - x_l\| / \|\eta\|$")
bx[0].set_title("(a) Absolute amplification of an input perturbation"); bx[0].legend(fontsize=8)
bx[1].set_yscale("log"); bx[1].set_xlabel("relative depth l / N"); bx[1].set_ylabel(r"$\gamma_l = \bar\theta_l / \bar\theta_0$")
bx[1].set_title("(b) Angular amplification (a normalized readout)")
plt.tight_layout(); fig2.savefig(out + "_depth.png", dpi=160); fig2.savefig(out + "_depth.pdf"); print("wrote", out + "_depth")
