"""
Clustering under scheme (I) with N independent initial conditions per (d, beta) — the d=3 text in Sec. 6.4
("two or three clusters persist") rests on one run; the d-sweep showed the metastable structure changes with d.
Here: N=6 random starts per cell, d in {3,8,32,128}, n=32, beta in {1,3,6,9}, T=400, dt=0.01, seed 23.
Reports per cell: cluster count at t=0, 10, 50, 100, 200, 400 (median / min / max over runs), time to consensus
(None if not reached), and the self-attention weight A_ii at t=0 (why high d freezes).
Output: toy_v2_cluster_N_output.json
"""
import sys, json, time
import numpy as np
from numpy.linalg import norm

OUT = sys.argv[1] if len(sys.argv) > 1 else "toy_v2_cluster_N_output.json"
rng = np.random.default_rng(23)
g = 1.0

def softmax_rows(S):
    S = S - S.max(axis=1, keepdims=True); E = np.exp(S); return E / E.sum(axis=1, keepdims=True)

def field_I(x, beta):
    A = softmax_rows(beta * x @ x.T); D = A @ x
    return g * (D - np.sum(D * x, axis=1, keepdims=True) * x)

def n_clusters(x, tol=0.05):
    y = x / norm(x, axis=1, keepdims=True); n = len(y); seen = np.zeros(n, bool); c = 0
    for i in range(n):
        if seen[i]: continue
        c += 1; stack = [i]; seen[i] = True
        while stack:
            k = stack.pop(); nb = np.where((norm(y - y[k], axis=1) < tol) & ~seen)[0]
            seen[nb] = True; stack.extend(nb.tolist())
    return c

def run(x0, beta, T=400.0, dt=0.01, checkpoints=(0, 10, 50, 100, 200, 400)):
    x = x0.copy(); counts = {}; t_single = None
    steps = int(T / dt)
    for k in range(steps + 1):
        t = k * dt
        if k % 100 == 0:
            c = n_clusters(x)
            if t_single is None and c == 1: t_single = t
            if round(t) in checkpoints and round(t) not in counts: counts[round(t)] = c
        if k == steps: break
        x = x + dt * field_I(x, beta); x /= norm(x, axis=1, keepdims=True)
    return counts, t_single

report = {"seed": 23, "N": 6, "n": 32}
t0 = time.time()
n = 32
for d in [3, 8, 32, 128]:
    for beta in [1.0, 3.0, 6.0, 9.0]:
        cells = []; selfw = []
        for r in range(report["N"]):
            x0 = rng.standard_normal((n, d)); x0 /= norm(x0, axis=1, keepdims=True)
            A0 = softmax_rows(beta * x0 @ x0.T); selfw.append(float(np.mean(np.diag(A0))))
            counts, ts = run(x0, beta); cells.append((counts, ts))
        cps = sorted(cells[0][0].keys())
        summary = {f"clusters_t{cp}": {"median": float(np.median([c[0][cp] for c in cells])),
                                        "min": int(min(c[0][cp] for c in cells)),
                                        "max": int(max(c[0][cp] for c in cells))} for cp in cps}
        reached = [c[1] for c in cells if c[1] is not None]
        summary["n_runs_reaching_consensus"] = len(reached)
        summary["t_consensus_median"] = float(np.median(reached)) if reached else None
        summary["t_consensus_range"] = [float(min(reached)), float(max(reached))] if reached else None
        summary["mean_self_attention_A_ii_t0"] = round(float(np.mean(selfw)), 4)
        report[f"d{d}_beta{beta}"] = summary
        print(f"d={d} beta={beta} done {round(time.time()-t0)} s  consensus {len(reached)}/{report['N']}  "
              f"t400 median {summary['clusters_t400']['median']}", flush=True)
report["runtime_s"] = round(time.time() - t0, 1)
json.dump(report, open(OUT, "w"), indent=1)
print("wrote", OUT)
