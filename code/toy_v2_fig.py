import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from numpy.linalg import norm
exec(open("toy_v2.py").read().split("report = {}")[0])

rng = np.random.default_rng(0)
n, d, g = 32, 3, 1.0
x0 = np.load("toy_v2_state.npz")["x0"]

fig, ax = plt.subplots(1, 3, figsize=(15, 4.6), constrained_layout=True)

# (a) growth ladder at beta = 1
for scheme, lab, ls in [("U", "(U) no normalization", "-"), ("C", "(C) sphere on a copy (pre-norm)", "--"), ("I", "(I) norm conserved by flow", ":")]:
    _, ts, nr, _ = integrate(x0, 1.0, g, scheme, T=12.0, dt=0.005, record_every=100)
    ax[0].semilogy(ts, nr, ls, lw=2, label=lab)
ax[0].set_xlabel("t (depth)"); ax[0].set_ylabel("mean ‖x_i‖  (log)")
ax[0].set_title("(a) Growth under the three bounds", fontsize=11)
ax[0].legend(fontsize=8, loc="upper left")

# (b) cluster count vs t for several beta under (I): metastability
for beta, c in [(1.0, "#1f77b4"), (3.0, "#2ca02c"), (6.0, "#ff7f0e"), (9.0, "#d62728")]:
    _, ts, _, ncl = integrate(x0, beta, g, "I", T=400.0, dt=0.01, record_every=100)
    ax[1].step(ts, ncl, where="post", lw=1.8, color=c, label=f"β = {beta:g}")
ax[1].set_yscale("log"); ax[1].set_xlabel("t (depth)"); ax[1].set_ylabel("number of clusters")
ax[1].set_title("(b) Cluster count under scheme (I)", fontsize=11)
ax[1].legend(fontsize=8)

# (c) saddle unstable eigenvalue: numeric vs analytic, and measured lifetime
betas = np.linspace(0.25, 4.0, 16)
c_ = np.load("toy_v2_state.npz")["c"]
xa = np.vstack([np.tile(c_, (n // 2, 1)), np.tile(-c_, (n // 2, 1))])
lam_num = [float(np.linalg.eigvals(tangent_jacobian(xa, b, g)).real.max()) for b in betas]
lam_an = 2 * g * sigma(-2 * betas)
ax[2].semilogy(betas, lam_an, "-", color="#1f77b4", lw=2, label="analytic  2g·σ(−2β)")
ax[2].semilogy(betas, lam_num, "o", color="#1f77b4", ms=5, mfc="white", label="numeric λ_u (tangent Jacobian)")
# measured merge times -> effective rate ln(1/phi0)/t_merge
meas_b = np.array([1.0, 2.0, 3.0]); meas_t = np.array([22.07, 126.19, 854.66]); phi0 = 1e-2
ax[2].semilogy(meas_b, np.log(1 / phi0) / meas_t, "s", color="#d62728", ms=7, label="from measured merge time")
ax[2].set_xlabel("β (inverse temperature)"); ax[2].set_ylabel("λ_u  (log)")
ax[2].set_title("(c) Unstable rate of the two-cluster saddle", fontsize=11)
ax[2].legend(fontsize=8)

plt.savefig("toy_v2_fig.png", dpi=160, bbox_inches="tight"); plt.savefig("toy_v2_fig.pdf", bbox_inches="tight"); print("saved")
