"""
Item 6 of the next pass: does anything in Sec. 6 depend on d (token dimension) or n (tokens)?

Sweeps, all seed-fixed (seed 11):
  A. growth classes under (U),(C),(I)        d in {3,8,32,128}, n=32 ; and n in {64,128} at d in {3,8}
  B. antipodal-saddle unstable rate vs eq.(13) same grid, beta in {0.5,1,2,3,4}
  C. non-normality of the tangent Jacobian (V=I, no mask | V=I, causal mask) at N random
     configurations, beta in {0.5,2,5}      d in {3,8,32,128}, n=32  (N=12; N=8 at d=128)
  D. cluster count under (I) at T=400, beta in {1,3,6,9}      d in {3,8,32,128}, n=32

Nothing is asserted; every number below is measured. Output: toy_v2_dsweep_output.json
"""
import sys, json, time
import numpy as np
from numpy.linalg import norm, eigvalsh, eigvals
from scipy.linalg import null_space

OUT = sys.argv[1] if len(sys.argv) > 1 else "toy_v2_dsweep_output.json"
rng = np.random.default_rng(11)
g = 1.0
sigma = lambda z: 1.0 / (1.0 + np.exp(-z))

def softmax_rows(S):
    S = S - S.max(axis=1, keepdims=True); E = np.exp(S); return E / E.sum(axis=1, keepdims=True)

def attn(z, beta, causal=False):
    S = beta * z @ z.T
    if causal:
        n = len(z); S = np.where(np.tril(np.ones((n, n))) > 0, S, -np.inf)
    return softmax_rows(S)

def field(x, beta, scheme, causal=False):
    if scheme == "U":
        return g * attn(x, beta, causal) @ x
    if scheme == "C":
        y = x / norm(x, axis=1, keepdims=True); return g * attn(y, beta, causal) @ y
    if scheme == "I":
        D = attn(x, beta, causal) @ x
        return g * (D - np.sum(D * x, axis=1, keepdims=True) * x)
    raise ValueError

def integrate(x0, beta, scheme, T, dt, record_every):
    x = x0.copy(); ts, norms, ncl = [], [], []
    for k in range(int(T / dt)):
        x = x + dt * field(x, beta, scheme)
        if scheme == "I": x = x / norm(x, axis=1, keepdims=True)
        if k % record_every == 0:
            ts.append(k * dt); norms.append(norm(x, axis=1).mean()); ncl.append(n_clusters(x))
        if not np.isfinite(x).all() or norm(x) > 1e12: break
    return x, np.array(ts), np.array(norms), np.array(ncl)

def n_clusters(x, tol=0.05):
    y = x / norm(x, axis=1, keepdims=True); n = len(y); seen = np.zeros(n, bool); c = 0
    for i in range(n):
        if seen[i]: continue
        c += 1; stack = [i]; seen[i] = True
        while stack:
            k = stack.pop(); nb = np.where((norm(y - y[k], axis=1) < tol) & ~seen)[0]
            seen[nb] = True; stack.extend(nb.tolist())
    return c

def tangent_basis(x):
    # orthonormal basis of {v : <v_i, x_i> = 0}, shape (nd) x (n(d-1)), built blockwise (fast)
    n, d = x.shape; B = np.zeros((n * d, n * (d - 1)))
    for i in range(n):
        Bi = null_space(x[i][None, :])
        B[i * d:(i + 1) * d, i * (d - 1):(i + 1) * (d - 1)] = Bi
    return B

def tangent_jacobian(x, beta, causal=False, eps=1e-6):
    n, d = x.shape; f0 = field(x, beta, "I", causal).ravel(); nd = n * d
    J = np.empty((nd, nd)); xf = x.ravel()
    for k in range(nd):
        xp = xf.copy(); xp[k] += eps
        J[:, k] = (field(xp.reshape(n, d), beta, "I", causal).ravel() - f0) / eps
    B = tangent_basis(x)
    return B.T @ J @ B

def nn_index(J):
    return float(norm(J @ J.T - J.T @ J) / max(norm(J) ** 2, 1e-30))

def unit_rows(n, d):
    x = rng.standard_normal((n, d)); return x / norm(x, axis=1, keepdims=True)

report = {"seed": 11, "g": g}
t0 = time.time()

# ---------------- A. growth classes ----------------
A = {}
grid = [(32, 3), (32, 8), (32, 32), (32, 128), (64, 3), (128, 3), (64, 8), (128, 8)]
for n, d in grid:
    x0 = unit_rows(n, d)
    for beta in [1.0, 5.0]:
        row = {}
        for scheme in ["U", "C", "I"]:
            xf, ts, nr, _ = integrate(x0, beta, scheme, T=12.0, dt=0.005, record_every=200)
            h = len(ts) // 2
            row[scheme] = {"final_mean_norm": round(float(nr[-1]), 4),
                           "log_slope_2nd_half": round(float(np.polyfit(ts[h:], np.log(nr[h:]), 1)[0]), 4),
                           "lin_slope_2nd_half": round(float(np.polyfit(ts[h:], nr[h:], 1)[0]), 4)}
        A[f"n{n}_d{d}_beta{beta}"] = row
report["A_growth"] = A
print("A done", round(time.time() - t0), "s", flush=True)

# ---------------- B. antipodal saddle rate vs eq.(13) ----------------
Bsec = {}
for n, d in grid:
    a = rng.standard_normal(d); a /= norm(a)
    xa = np.vstack([np.tile(a, (n // 2, 1)), np.tile(-a, (n // 2, 1))])
    for beta in [0.5, 1.0, 2.0, 3.0, 4.0]:
        JT = tangent_jacobian(xa, beta)
        nn = nn_index(JT)
        sym = norm(JT - JT.T) / max(norm(JT), 1e-30)
        # the saddle Jacobian was exactly symmetric at d=3; if still symmetric use eigvalsh (fast), else eigvals
        ev = eigvalsh(0.5 * (JT + JT.T)) if sym < 1e-6 else eigvals(JT).real
        lam_num = float(np.max(ev)); lam_pred = float(2 * g * sigma(-2 * beta))
        Bsec[f"n{n}_d{d}_beta{beta}"] = {"residual_|F|": float(norm(field(xa, beta, "I"))),
                                         "lambda_u_numeric": round(lam_num, 6),
                                         "lambda_u_eq13": round(lam_pred, 6),
                                         "ratio": round(lam_num / lam_pred, 4),
                                         "n_unstable(>1e-6)": int(np.sum(ev > 1e-6)),
                                         "nonnormality": round(nn, 6),
                                         "asymmetry_|J-JT|/|J|": float(sym)}
    print("B", n, d, "done", round(time.time() - t0), "s", flush=True)
report["B_saddle"] = Bsec

# ---------------- C. non-normality of attention geometry vs d (random configs) ----------------
C = {}
for n, d in [(32, 3), (32, 8), (32, 32), (32, 128)]:
    N = 8 if d == 128 else 12
    xs = [unit_rows(n, d) for _ in range(N)]
    for beta in [0.5, 2.0, 5.0]:
        rows = {"V=I,nomask": [], "V=I,mask": []}
        for x in xs:
            rows["V=I,nomask"].append(nn_index(tangent_jacobian(x, beta, causal=False)))
            rows["V=I,mask"].append(nn_index(tangent_jacobian(x, beta, causal=True)))
        C[f"n{n}_d{d}_beta{beta}"] = {"N": N, **{k: {"mean": round(float(np.mean(v)), 4), "std": round(float(np.std(v)), 4),
                                                     "min": round(float(np.min(v)), 4), "max": round(float(np.max(v)), 4)}
                                                 for k, v in rows.items()}}
    print("C", n, d, "done", round(time.time() - t0), "s", flush=True)
report["C_nonnormality_random_configs"] = C

# ---------------- D. clustering under (I) vs d ----------------
D = {}
for n, d in [(32, 3), (32, 8), (32, 32), (32, 128)]:
    x0 = unit_rows(n, d)
    # mean pairwise cosine at t=0, to show how orthogonal random tokens are in each d
    G = x0 @ x0.T; offdiag = G[~np.eye(n, dtype=bool)]
    for beta in [1.0, 3.0, 6.0, 9.0]:
        xf, ts, nr, ncl = integrate(x0, beta, "I", T=400.0, dt=0.01, record_every=100)
        t_single = float(ts[np.argmax(ncl == 1)]) if (ncl == 1).any() else None
        D[f"n{n}_d{d}_beta{beta}"] = {"mean_|cos|_t0": round(float(np.abs(offdiag).mean()), 4),
                                      "n_clusters_t0": int(ncl[0]), "n_clusters_final": int(ncl[-1]),
                                      "t_single_cluster": t_single,
                                      "trace_every_10": [int(c) for c in ncl[::10]]}
    print("D", n, d, "done", round(time.time() - t0), "s", flush=True)
report["D_clustering_I"] = D
report["runtime_s"] = round(time.time() - t0, 1)

json.dump(report, open(OUT, "w"), indent=1)
print("wrote", OUT)
