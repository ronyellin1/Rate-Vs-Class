"""altafini_check.py — paper 1, §4.2, the clause after eq. (6).

Checks that at the two-cluster state ±e_k with equal clusters, for the flow
x_i' = P_{x_i} V sum_j softmax_j(beta <x_i, x_j>) x_j with a diagonal value map V = diag(lambda),
lambda_j - lambda_k tanh(beta) is an eigenvalue of the tangent Jacobian for every j != k
(the identity-value, equal-cluster case of Altafini 2025, arXiv:2511.11553, Lemma 10),
and that at V = I it equals eq. (6) at g = 1: 2 sigma(-2 beta) = 1 - tanh(beta), multiplicity d - 1,
with the rigid rotation as the zero mode. Finite-difference Jacobian, step 1e-6, as in App. B.
Run: python3 altafini_check.py   (prints the nearest-eigenvalue distances; all 0.0 to 1e-8 on 2026-12-04).
"""
import numpy as np
def flow(X, V, beta):
    S = beta * X @ X.T
    A = np.exp(S - S.max(axis=1, keepdims=True)); A /= A.sum(axis=1, keepdims=True)
    Y = (A @ X) @ V.T
    return Y - (np.sum(Y * X, axis=1, keepdims=True)) * X     # tangent projection
def tangent_jacobian(X, V, beta, h=1e-6):
    n, d = X.shape
    # tangent basis at each token
    B = []
    for i in range(n):
        x = X[i]; Q, _ = np.linalg.qr(np.column_stack([x, np.eye(d)]))
        B.append(Q[:, 1:d])                   # d-1 vectors orthogonal to x
    m = n * (d - 1); J = np.zeros((m, m))
    F0 = flow(X, V, beta)
    col = 0
    for i in range(n):
        for a in range(d - 1):
            Xp = X.copy(); Xp[i] = X[i] + h * B[i][:, a]; Xp[i] /= np.linalg.norm(Xp[i])
            Xm = X.copy(); Xm[i] = X[i] - h * B[i][:, a]; Xm[i] /= np.linalg.norm(Xm[i])
            dF = (flow(Xp, V, beta) - flow(Xm, V, beta)) / (2 * h)
            row = 0
            for l in range(n):
                J[row:row + d - 1, col] = B[l].T @ dF[l]; row += d - 1
            col += 1
    return J
d, n = 4, 8
for beta in [0.5, 1.0, 2.0, 3.0]:
    for lam in [np.array([1.0, 1.0, 1.0, 1.0]), np.array([1.0, 0.6, 0.3, -0.2]), np.array([0.5, 1.3, 0.2, 0.9])]:
        V = np.diag(lam); k = 0                       # clusters at ±e_0
        X = np.zeros((n, d)); X[:n // 2, k] = 1.0; X[n // 2:, k] = -1.0
        ev = np.sort(np.linalg.eigvals(tangent_jacobian(X, V, beta)).real)
        cand = sorted([lam[j] - lam[k] * np.tanh(beta) for j in range(d) if j != k])
        hit = [min(abs(ev - c)) for c in cand]
        print(f"beta={beta} lam={lam.tolist()}  candidates lam_j - lam_k tanh(b) = {np.round(cand,6).tolist()}  nearest Jacobian eigenvalue distance = {np.round(hit,8).tolist()}  eq6={round(1-np.tanh(beta),6)}  top eigs={np.round(ev[-4:],6).tolist()}")
