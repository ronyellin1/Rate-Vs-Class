"""Fig. 3: dimension dependence. (a) cluster count vs depth under (I) for d in {3,8,32,128}, beta = 9 (solid) and 6 (dashed),
single run per cell (seed 11; six-run statistics in Table B2). (b) non-normality index of the tangent Jacobian at random
configurations, V = I, no mask (circles) vs causal mask (squares), beta in {0.5, 2, 5}, vs d.
Usage: python3 toy_v2_dsweep_fig.py <toy_v2_dsweep_output.json> <out_prefix>"""
import sys, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

r = json.load(open(sys.argv[1]))
out = sys.argv[2] if len(sys.argv) > 2 else "toy_v2_dsweep_fig"
ds = [3, 8, 32, 128]
colors = {3: "C0", 8: "C1", 32: "C2", 128: "C3"}

fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))

# (a) cluster traces
for d in ds:
    for beta, ls in [(9.0, "-"), (6.0, "--")]:
        tr = r["D_clustering_I"][f"n32_d{d}_beta{beta}"]["trace_every_10"]
        t = np.arange(len(tr)) * 10.0
        ax[0].step(t, tr, where="post", ls=ls, color=colors[d], lw=1.6,
                   label=f"d = {d}" if beta == 9.0 else None)
ax[0].set_yscale("log"); ax[0].set_xlabel("t (depth)"); ax[0].set_ylabel("number of clusters")
ax[0].set_title("(a) Cluster count under (I): β = 9 solid, β = 6 dashed")
ax[0].legend(loc="upper right", fontsize=9)

# (b) non-normality vs d
C = r["C_nonnormality_random_configs"]
for beta, mk in [(0.5, "o"), (2.0, "s"), (5.0, "^")]:
    nm = [C[f"n32_d{d}_beta{beta}"]["V=I,nomask"]["mean"] for d in ds]
    mk_ = [C[f"n32_d{d}_beta{beta}"]["V=I,mask"]["mean"] for d in ds]
    ax[1].plot(ds, nm, marker=mk, color="C0", ls="-", lw=1.2, label=f"no mask, β = {beta:g}")
    ax[1].plot(ds, mk_, marker=mk, color="C3", ls="-", lw=1.2, label=f"causal mask, β = {beta:g}")
ax[1].set_xscale("log", base=2); ax[1].set_yscale("log")
ax[1].set_xticks(ds); ax[1].set_xticklabels([str(d) for d in ds])
ax[1].set_xlabel("d (token dimension)"); ax[1].set_ylabel("non-normality index")
ax[1].set_title("(b) Attention geometry (blue) vs causal mask (red), V = I")
ax[1].legend(fontsize=7.5, ncol=2, loc="lower left")

plt.tight_layout()
fig.savefig(out + ".png", dpi=160); fig.savefig(out + ".pdf")
print("wrote", out + ".png/.pdf")
