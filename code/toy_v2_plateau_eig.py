"""
Closes the 3–4-cluster gap in §4.2: is EVERY metastable plateau of the conserving flow (I) a saddle
whose escape rate matches how long the plateau lasts, or only the antipodal two-cluster state of eq. (6)?

For scheme (I), n = 32, d = 3, g = 1, beta in {6, 9}, N = 6 fresh initial conditions (seed 31):
  - integrate to T = 400 (dt = 0.01), record cluster count every unit of t and keep the states;
  - a plateau is a maximal interval of constant cluster count k >= 2 lasting >= 5 time units;
  - at the plateau midpoint compute the tangent-space Jacobian of the idealised flow (V = I, no mask)
    and its largest real eigenvalue lambda_max (escape rate), plus the count of eigenvalues > 1e-4;
  - report lambda_max * duration for completed plateaus (should be O(ln(1/phi_0)) ~ 5-15 if the
    escape is the exponential growth of one unstable mode from numerical-noise amplitude) and
    lambda_max * (T - start) for plateaus censored by the end of the run (should be small: the
    plateau is predicted to outlive the window);
  - for two-cluster plateaus also print eq. (6), lambda_u = 2 g sigma(-2 beta), for comparison.
Output: ../outputs/toy_v2_plateau_eig_output.json. Runtime a few minutes on CPU.
"""
import numpy as np, json, time, sys, pathlib
from numpy.linalg import eigvals, norm
here = pathlib.Path(__file__).resolve().parent
exec(open(here / "toy_v2.py").read().split("report = {}")[0])

seed, N, n, d, g, T, dt = 31, 6, 32, 3, 1.0, 400.0, 0.01
rng = np.random.default_rng(seed)
sigma = lambda s: 1.0 / (1.0 + np.exp(-s))

def tangent_jac_I(x, beta, eps=1e-6):
    B = tangent_basis(x); f0 = field(x, beta, g, "I").ravel(); nd = n * d
    J = np.empty((nd, nd))
    for k in range(nd):
        dx = np.zeros(nd); dx[k] = eps
        J[:, k] = (field((x.ravel() + dx).reshape(n, d), beta, g, "I").ravel() - f0) / eps
    return B.T @ J @ B

def cluster_labels(x, tol=0.05):
    y = x / norm(x, axis=1, keepdims=True); lab = -np.ones(len(y), int); c = 0
    for i in range(len(y)):
        if lab[i] >= 0: continue
        stack = [i]; lab[i] = c
        while stack:
            k = stack.pop(); nb = np.where((norm(y - y[k], axis=1) < tol) & (lab < 0))[0]
            lab[nb] = c; stack.extend(nb.tolist())
        c += 1
    return lab

def integrate_keep(x0, beta):
    x = x0.copy(); states, ncl = [], []
    every = int(1.0 / dt)
    for k in range(int(T / dt)):
        x = x + dt * field(x, beta, g, "I"); x = x / norm(x, axis=1, keepdims=True)
        if (k + 1) % every == 0:
            states.append(x.copy()); ncl.append(n_clusters(x))
    return states, np.array(ncl)   # index i <-> t = i + 1

def plateaus(ncl, min_len=5):
    out, i = [], 0
    while i < len(ncl):
        j = i
        while j + 1 < len(ncl) and ncl[j + 1] == ncl[i]: j += 1
        if ncl[i] >= 2 and (j - i + 1) >= min_len:
            out.append((i + 1, j + 1, int(ncl[i]), j + 1 >= len(ncl)))  # t_start, t_end, k, censored
        i = j + 1
    return out

t0 = time.time(); report = {"seed": seed, "N": N, "n": n, "d": d, "g": g, "T": T, "dt": dt, "plateaus": []}
for beta in [6.0, 9.0]:
    for r in range(N):
        x0 = rng.standard_normal((n, d)); x0 /= norm(x0, axis=1, keepdims=True)
        states, ncl = integrate_keep(x0, beta)
        for (ts, te, k, cens) in plateaus(ncl):
            mid = states[(ts + te) // 2 - 1]
            ev = eigvals(tangent_jac_I(mid, beta)).real
            lam = float(ev.max()); n_pos = int((ev > 1e-4).sum())
            dur = te - ts + 1
            row = {"beta": beta, "run": r, "k_clusters": k, "t_start": ts, "t_end": te, "duration": dur,
                   "censored": bool(cens), "lambda_max": lam, "n_eig_gt_1e-4": n_pos,
                   "lambda_max_x_duration": lam * dur,
                   "lambda_max_x_remaining": lam * (T - ts) if cens else None,
                   "eq6_two_cluster": float(2 * g * sigma(-2 * beta)) if k == 2 else None}
            if k == 2:   # geometry of the observed two-cluster state vs the antipodal, equal-size saddle of eq. (6)
                lab = cluster_labels(mid); sizes = sorted([int((lab == c).sum()) for c in set(lab)])
                ca, cb = [mid[lab == c].mean(0) for c in sorted(set(lab))]
                cos_ab = float(ca @ cb / (norm(ca) * norm(cb)))
                row.update({"cluster_sizes": sizes, "centroid_angle_deg": float(np.degrees(np.arccos(np.clip(cos_ab, -1, 1)))),
                            "rate_at_angle_equal_sizes": float(2 * g * sigma(-beta * (1 - cos_ab)))})
            report["plateaus"].append(row)
            print(f"beta={beta} run={r} k={k} t=[{ts},{te}] dur={dur}{' (censored)' if cens else ''} "
                  f"lambda_max={lam:.3e} n_pos={n_pos} lam*dur={lam*dur:.2f}", flush=True)
report["runtime_s"] = round(time.time() - t0, 1)
out = here.parent / "outputs" / "toy_v2_plateau_eig_output.json"
out.write_text(json.dumps(report, indent=1)); print("wrote", out, "runtime", report["runtime_s"], "s")
