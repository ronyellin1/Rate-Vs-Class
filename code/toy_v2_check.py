import numpy as np, json
from numpy.linalg import eigvals, norm
exec(open("toy_v2.py").read().split("report = {}")[0])   # reuse defs only
rng = np.random.default_rng(1)
n, d, g = 32, 3, 1.0
out = {}
# (a) random configuration on sphere, several beta: is tangent Jacobian symmetric?
x = rng.standard_normal((n, d)); x /= norm(x, axis=1, keepdims=True)
for beta in [0.5, 2.0, 5.0]:
    JT = tangent_jacobian(x, beta, g)
    asym = norm(JT - JT.T) / norm(JT)
    out[f"random_beta{beta}"] = {"rel_asymmetry_||J-JT||/||J||": round(float(asym), 5),
                                 "nonnormality": round(nonnormality(JT), 6),
                                 "max_transient_amp": round(transient_amp(JT, 10.0)[0], 4),
                                 "alpha": round(float(eigvals(JT).real.max()), 4)}
# (b) non-symmetric metastable plateau at beta=9: integrate, snapshot at T=100
x0 = np.load("toy_v2_state.npz")["x0"]
xp, ts, nr, ncl = integrate(x0, 9.0, g, "I", T=100.0, dt=0.01, record_every=100)
JT = tangent_jacobian(xp, 9.0, g)
out["plateau_beta9"] = {"n_clusters": int(n_clusters(xp)), "residual_|F|": float(norm(field(xp, 9.0, g, "I"))),
                        "rel_asymmetry": round(float(norm(JT - JT.T) / norm(JT)), 5),
                        "nonnormality": round(nonnormality(JT), 6),
                        "alpha": round(float(eigvals(JT).real.max()), 5),
                        "max_transient_amp": round(transient_amp(JT, 200.0)[0], 3)}
# (c) now break the symmetry the way a real transformer does: V != I (random value matrix) and causal mask
def field_V(x, beta, g, V, causal):
    A = attn(x, beta)
    if causal:
        M = np.tril(np.ones((n, n))); S = beta * x @ x.T; S = np.where(M > 0, S, -np.inf)
        A = softmax_rows(S)
    D = A @ x @ V.T
    return g * (D - np.sum(D * x, axis=1, keepdims=True) * x)
def tangent_jacobian_V(x, beta, g, V, causal, eps=1e-6):
    B = tangent_basis(x); f0 = field_V(x, beta, g, V, causal).ravel(); nd = n * d
    J = np.empty((nd, nd))
    for k in range(nd):
        dx = np.zeros(nd); dx[k] = eps
        J[:, k] = (field_V((x.ravel() + dx).reshape(n, d), beta, g, V, causal).ravel() - f0) / eps
    return B.T @ J @ B
V = np.eye(d) + 0.5 * rng.standard_normal((d, d))
for causal in [False, True]:
    JT = tangent_jacobian_V(x, 2.0, g, V, causal)
    out[f"V_random_causal{causal}_beta2"] = {"rel_asymmetry": round(float(norm(JT - JT.T) / norm(JT)), 4),
                                             "nonnormality": round(nonnormality(JT), 5),
                                             "alpha": round(float(eigvals(JT).real.max()), 4),
                                             "max_transient_amp": round(transient_amp(JT, 10.0)[0], 3)}
JT = tangent_jacobian_V(x, 2.0, g, np.eye(d), True)
out["V_identity_causalTrue_beta2"] = {"rel_asymmetry": round(float(norm(JT - JT.T) / norm(JT)), 4),
                                      "nonnormality": round(nonnormality(JT), 5),
                                      "max_transient_amp": round(transient_amp(JT, 10.0)[0], 3)}
print(json.dumps(out, indent=1))
