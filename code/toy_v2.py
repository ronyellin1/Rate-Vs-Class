"""
Toy v2: the interacting-particle transformer of Geshkovski-Letrouit-Polyanskiy-
Rigollet (arXiv:2312.10794), Q=K=V=I, run under THREE normalization schemes
that map onto the paper's eq. (7) vs eq. (8) distinction:

  (U)  no normalization:       dx_i/dt = g * sum_j A_ij(x) x_j
  (C)  sphere on a COPY:       y = x/|x| ;  dx_i/dt = g * sum_j A_ij(y) y_j     (pre-norm)
  (I)  norm conserved by flow: dx_i/dt = g * P_{x_i} sum_j A_ij(x) x_j,  P_x = I - x x^T

with A_ij(z) = softmax_j( beta * <z_i, z_j> ).

Analytic predictions to check (symmetric reduction, scheme I):
  * consensus x_i = c: linearization dv_i/dt = g (vbar - v_i): beta-independent, NORMAL,
    eigenvalues -g (mult (n-1)(d-1)) and 0 (d-1 rotational zero modes).
  * antipodal 2-cluster (n/2 at a, n/2 at -a): exact fixed point; unstable eigenvalue
    lambda_u = 2 g sigma(-2 beta),  sigma = logistic.  Lifetime ~ e^{2 beta}.
Everything below is measured; nothing is asserted.
"""
import numpy as np, json
from numpy.linalg import eigvals, norm
from scipy.linalg import expm, null_space

rng = np.random.default_rng(0)

def softmax_rows(S):
    S = S - S.max(axis=1, keepdims=True)
    E = np.exp(S); return E / E.sum(axis=1, keepdims=True)

def attn(z, beta):
    return softmax_rows(beta * z @ z.T)

def field(x, beta, g, scheme):
    if scheme == "U":
        A = attn(x, beta); return g * A @ x
    if scheme == "C":
        y = x / norm(x, axis=1, keepdims=True)
        A = attn(y, beta); return g * A @ y
    if scheme == "I":
        A = attn(x, beta); D = A @ x
        return g * (D - (np.sum(D * x, axis=1, keepdims=True)) * x)   # P_x D
    raise ValueError

def integrate(x0, beta, g, scheme, T, dt, record_every=50):
    x = x0.copy(); ts, norms, ncl = [], [], []
    steps = int(T / dt)
    for k in range(steps):
        x = x + dt * field(x, beta, g, scheme)
        if scheme == "I":
            x = x / norm(x, axis=1, keepdims=True)   # retraction (numerical drift kill)
        if k % record_every == 0:
            ts.append(k * dt); norms.append(norm(x, axis=1).mean()); ncl.append(n_clusters(x))
        if not np.isfinite(x).all() or norm(x) > 1e12:
            break
    return x, np.array(ts), np.array(norms), np.array(ncl)

def n_clusters(x, tol=0.05):
    y = x / norm(x, axis=1, keepdims=True)
    n = len(y); seen = np.zeros(n, bool); c = 0
    for i in range(n):
        if seen[i]: continue
        c += 1; stack = [i]; seen[i] = True
        while stack:
            k = stack.pop()
            nb = np.where((norm(y - y[k], axis=1) < tol) & ~seen)[0]
            seen[nb] = True; stack.extend(nb.tolist())
    return c

# ---------- tangent-space Jacobian for scheme I ----------
def tangent_basis(x):
    n, d = x.shape; cols = []
    for i in range(n):
        Bi = null_space(x[i][None, :])          # d x (d-1), orthonormal, ⟂ x_i
        for j in range(d - 1):
            v = np.zeros((n, d)); v[i] = Bi[:, j]; cols.append(v.ravel())
    return np.array(cols).T                      # (nd) x (n(d-1))

def jacobian_full(x, beta, g, scheme, eps=1e-6):
    n, d = x.shape; f0 = field(x, beta, g, scheme).ravel()
    J = np.empty((n * d, n * d))
    for k in range(n * d):
        dx = np.zeros(n * d); dx[k] = eps
        J[:, k] = (field((x.ravel() + dx).reshape(n, d), beta, g, scheme).ravel() - f0) / eps
    return J

def tangent_jacobian(x, beta, g):
    B = tangent_basis(x); J = jacobian_full(x, beta, g, "I")
    return B.T @ J @ B

def transient_amp(J, tmax, npts=300):
    ts = np.linspace(0, tmax, npts)
    vals = [norm(expm(J * t), 2) for t in ts]
    k = int(np.argmax(vals)); return float(vals[k]), float(ts[k])

def nonnormality(J):
    return float(norm(J @ J.T - J.T @ J) / max(norm(J) ** 2, 1e-30))

sigma = lambda z: 1.0 / (1.0 + np.exp(-z))

report = {}
n, d, g = 32, 3, 1.0

# ============ 1. growth under the three schemes ============
x0 = rng.standard_normal((n, d)); x0 /= norm(x0, axis=1, keepdims=True)
growth = {}
for scheme in ["U", "C", "I"]:
    for beta in [1.0, 5.0]:
        xf, ts, nr, _ = integrate(x0, beta, g, scheme, T=12.0, dt=0.005, record_every=200)
        # fit growth: exponential rate (log-slope) and linear slope over last half
        h = len(ts) // 2
        exp_rate = float(np.polyfit(ts[h:], np.log(nr[h:]), 1)[0])
        lin_rate = float(np.polyfit(ts[h:], nr[h:], 1)[0])
        growth[f"{scheme}_beta{beta}"] = {"final_mean_norm": float(nr[-1]),
                                          "log_slope": round(exp_rate, 4),
                                          "lin_slope": round(lin_rate, 4)}
report["growth"] = growth

# ============ 2. clustering / metastability under (I) ============
clus = {}
for beta in [1.0, 3.0, 6.0, 9.0]:
    xf, ts, nr, ncl = integrate(x0, beta, g, "I", T=400.0, dt=0.01, record_every=100)
    # time to reach single cluster, and longest plateau at >1 clusters
    t_single = float(ts[np.argmax(ncl == 1)]) if (ncl == 1).any() else None
    clus[f"beta{beta}"] = {"n_clusters_t0": int(ncl[0]), "n_clusters_final": int(ncl[-1]),
                           "t_single_cluster": t_single,
                           "cluster_count_trace_sampled": [int(c) for c in ncl[::10]]}
report["clustering_I"] = clus

# ============ 3. consensus linearization (I) ============
c = rng.standard_normal(d); c /= norm(c)
xc = np.tile(c, (n, 1))
cons = {}
for beta in [0.5, 2.0, 8.0]:
    JT = tangent_jacobian(xc, beta, g)
    ev = np.sort(eigvals(JT).real)[::-1]
    amp, tat = transient_amp(JT, 10.0)
    cons[f"beta{beta}"] = {"residual_|F|": float(norm(field(xc, beta, g, "I"))),
                           "top3_Re_eig": [round(float(e), 4) for e in ev[:3]],
                           "n_zero_modes(|Re|<1e-4)": int(np.sum(np.abs(ev) < 1e-4)),
                           "typical_contracting_eig": round(float(np.median(ev)), 4),
                           "nonnormality": round(nonnormality(JT), 6),
                           "max_transient_amp": round(amp, 4)}
report["consensus_I"] = cons

# ============ 4. antipodal 2-cluster saddle (I): analytic vs numeric ============
a = c; xa = np.vstack([np.tile(a, (n // 2, 1)), np.tile(-a, (n // 2, 1))])
sad = {}
for beta in [0.5, 1.0, 2.0, 3.0, 4.0]:
    JT = tangent_jacobian(xa, beta, g)
    ev = eigvals(JT)
    lam_u_num = float(ev.real.max())
    lam_u_pred = float(2 * g * sigma(-2 * beta))
    amp, tat = transient_amp(JT, 6.0 / max(lam_u_num, 1e-3))
    sad[f"beta{beta}"] = {"residual_|F|": float(norm(field(xa, beta, g, "I"))),
                          "lambda_u_numeric": round(lam_u_num, 6),
                          "lambda_u_analytic_2g_sigma(-2beta)": round(lam_u_pred, 6),
                          "ratio": round(lam_u_num / lam_u_pred, 4),
                          "n_unstable(Re>1e-6)": int(np.sum(ev.real > 1e-6)),
                          "nonnormality": round(nonnormality(JT), 6),
                          "max_transient_amp": round(amp, 4), "t_of_max": round(tat, 3)}
report["antipodal_saddle_I"] = sad

# ============ 5. metastable lifetime vs beta: integrate from near-antipodal ============
life = {}
for beta in [1.0, 2.0, 3.0, 4.0]:
    phi0 = 1e-2
    # tilt cluster b by angle phi0 toward a, in a direction orthogonal to a
    e = null_space(a[None, :])[:, 0]
    b = -np.cos(phi0) * a + np.sin(phi0) * e
    x_init = np.vstack([np.tile(a, (n // 2, 1)), np.tile(b, (n // 2, 1))])
    # time until clusters merge (angle between cluster means < 0.5 rad)
    x = x_init.copy(); dt = 0.01; t = 0.0; tmax = 5000.0; merged = None
    while t < tmax:
        x = x + dt * field(x, beta, g, "I"); x /= norm(x, axis=1, keepdims=True); t += dt
        ma = x[: n // 2].mean(0); mb = x[n // 2 :].mean(0)
        ang = np.arccos(np.clip(ma @ mb / (norm(ma) * norm(mb)), -1, 1))
        if ang < 0.5: merged = t; break
    lam = 2 * g * sigma(-2 * beta)
    life[f"beta{beta}"] = {"t_merge_numeric": merged,
                           "t_pred_(1/lambda_u)ln(1/phi0)": round(float(np.log(1 / phi0) / lam), 3)}
report["metastable_lifetime_I"] = life

import os, pathlib
OUT = pathlib.Path(__file__).resolve().parent.parent / "outputs"
OUT.mkdir(exist_ok=True)
report["seed"] = 0
(OUT / "toy_v2_output.json").write_text(json.dumps(report, indent=2))
np.savez(OUT / "toy_v2_state.npz", x0=x0, c=c)
print(json.dumps(report, indent=2))
