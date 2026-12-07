"""
Two measurements that turn suggestions into results (or into 'no'):

  A. NON-NORMALITY SOURCE, with sample sizes.
     At N random configurations and at N metastable plateau states, for beta in {0.5,2,5}:
     non-normality index of the tangent Jacobian under
       (i)  V = I, no mask         (the idealised bounded flow)
       (ii) V = I + 0.5 xi, no mask (random value matrix, N draws)
       (iii) V = I, causal mask
       (iv) V random, causal mask
     Report mean, std, min, max. If the jump does not hold across samples, say so.

  B. ROBUSTNESS, measured, in a way that can come out 'no'.
     Perturb the initial tokens by a small delta; integrate perturbed and unperturbed
     under each scheme (U),(C),(I); report amplification over depth of
       - absolute deviation  ||x'(t) - x(t)|| / ||delta||
       - angular deviation   mean_i angle(x'_i(t), x_i(t))   (what a normalized readout sees)
     If (U) is directionally as robust as (I), the robustness claim fails for this model
     and the text must say so.
"""
import numpy as np, json
from numpy.linalg import eigvals, norm
from scipy.linalg import null_space
exec(open("toy_v2.py").read().split("report = {}")[0])

rng = np.random.default_rng(7)
n, d, g = 32, 3, 1.0

def attn_masked(z, beta, causal):
    S = beta * z @ z.T
    if causal:
        S = np.where(np.tril(np.ones((n, n))) > 0, S, -np.inf)
    return softmax_rows(S)

def field_I_V(x, beta, V, causal):
    A = attn_masked(x, beta, causal); D = g * (A @ x) @ V.T
    return D - np.sum(D * x, axis=1, keepdims=True) * x

def tangent_jac_V(x, beta, V, causal, eps=1e-6):
    B = tangent_basis(x); f0 = field_I_V(x, beta, V, causal).ravel(); nd = n * d
    J = np.empty((nd, nd))
    for k in range(nd):
        dx = np.zeros(nd); dx[k] = eps
        J[:, k] = (field_I_V((x.ravel() + dx).reshape(n, d), beta, V, causal).ravel() - f0) / eps
    return B.T @ J @ B

def nn_index(J):
    return float(norm(J @ J.T - J.T @ J) / max(norm(J) ** 2, 1e-30))

report = {}

# ---------------- A. non-normality with samples ----------------
N = 12
configs = {"random": [], "plateau": []}
for k in range(N):
    x = rng.standard_normal((n, d)); x /= norm(x, axis=1, keepdims=True)
    configs["random"].append(x)
    # plateau: integrate scheme I at beta=9 to T=60 from a fresh random start
    xp, _, _, _ = integrate(x, 9.0, g, "I", T=60.0, dt=0.01, record_every=10**9)
    configs["plateau"].append(xp)

A = {}
for where, xs in configs.items():
    for beta in [0.5, 2.0, 5.0]:
        rows = {"V=I,nomask": [], "Vrand,nomask": [], "V=I,mask": [], "Vrand,mask": []}
        for x in xs:
            V = np.eye(d) + 0.5 * rng.standard_normal((d, d))
            rows["V=I,nomask"].append(nn_index(tangent_jac_V(x, beta, np.eye(d), False)))
            rows["Vrand,nomask"].append(nn_index(tangent_jac_V(x, beta, V, False)))
            rows["V=I,mask"].append(nn_index(tangent_jac_V(x, beta, np.eye(d), True)))
            rows["Vrand,mask"].append(nn_index(tangent_jac_V(x, beta, V, True)))
        A[f"{where}_beta{beta}"] = {k: {"mean": round(float(np.mean(v)), 4), "std": round(float(np.std(v)), 4),
                                       "min": round(float(np.min(v)), 4), "max": round(float(np.max(v)), 4)}
                                   for k, v in rows.items()}
report["A_nonnormality_N%d" % N] = A

# ---------------- B. robustness, measured ----------------
def run(x0, beta, scheme, T, dt):
    x = x0.copy(); out = [x.copy()]
    for k in range(int(T / dt)):
        x = x + dt * field(x, beta, g, scheme)
        if scheme == "I": x = x / norm(x, axis=1, keepdims=True)
        if (k + 1) % int(1.0 / dt) == 0: out.append(x.copy())
    return out  # snapshots every unit of t

def angle(a, b):
    c = np.sum(a * b, axis=1) / (norm(a, axis=1) * norm(b, axis=1))
    return np.arccos(np.clip(c, -1, 1))

B = {}
Nr = 10; T = 12.0; dt = 0.005; eps = 1e-3
for beta in [1.0, 5.0]:
    for scheme in ["U", "C", "I"]:
        abs_amp, ang_amp, ang_abs = [], [], []
        for k in range(Nr):
            x0 = rng.standard_normal((n, d)); x0 /= norm(x0, axis=1, keepdims=True)
            delta = rng.standard_normal((n, d)); delta *= eps / norm(delta)
            x0p = x0 + delta
            if scheme == "I": x0p /= norm(x0p, axis=1, keepdims=True)
            a = run(x0, beta, scheme, T, dt); b = run(x0p, beta, scheme, T, dt)
            dev = np.array([norm(b[t] - a[t]) for t in range(len(a))])
            ang = np.array([angle(b[t], a[t]).mean() for t in range(len(a))])
            abs_amp.append(dev[-1] / dev[0]); ang_amp.append(ang[-1] / max(ang[0], 1e-12)); ang_abs.append(ang[-1])
        B[f"{scheme}_beta{beta}"] = {
            "abs_amplification_T12_mean": round(float(np.mean(abs_amp)), 3),
            "abs_amplification_T12_max": round(float(np.max(abs_amp)), 3),
            "angular_amplification_T12_mean": round(float(np.mean(ang_amp)), 4),
            "angular_amplification_T12_max": round(float(np.max(ang_amp)), 4),
            "final_mean_angle_rad_mean": float(np.mean(ang_abs)),
        }
report["B_robustness_Nr%d_eps%g" % (Nr, eps)] = B

print(json.dumps(report, indent=1))
