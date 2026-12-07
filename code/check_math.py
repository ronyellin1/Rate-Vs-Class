"""Numerical checks of every analytic statement in Draft 6 (Props 1-3, the Remark, the two-cluster reduction,
the consensus linearization). Each check prints PASS/FAIL with the worst-case number. Seed 3."""
import numpy as np
from numpy.linalg import norm
rng = np.random.default_rng(3)
sig = lambda z: 1/(1+np.exp(-z))
def softmax_rows(S):
    S = S - S.max(1, keepdims=True); E = np.exp(S); return E/E.sum(1, keepdims=True)
def field(x, beta, scheme, g=1.0, normalized_projector=False):
    if scheme == "U": return g*softmax_rows(beta*x@x.T)@x
    if scheme == "C":
        y = x/norm(x, axis=1, keepdims=True); return g*softmax_rows(beta*y@y.T)@y
    D = softmax_rows(beta*x@x.T)@x
    if normalized_projector: return g*(D - (np.sum(D*x,1,keepdims=True)/np.sum(x*x,1,keepdims=True))*x)
    return g*(D - np.sum(D*x,1,keepdims=True)*x)
def tv(p,q): return 0.5*np.abs(p-q).sum()
def dob(Q): return max(tv(Q[i],Q[j]) for i in range(len(Q)) for j in range(len(Q)))
ok = lambda b: "PASS" if b else "FAIL"

print("== Prop 1: norm bounds (random configs, arbitrary initial norms, forward Euler dt=1e-3 to t=3) ==")
worst = {"U":0,"C":0,"I_unitnorm":0,"I_nonunit_rawP":0,"I_nonunit_normP":0}
for trial in range(5):
    n,d,g,beta = 16, rng.integers(2,8), float(rng.uniform(0.5,2)), float(rng.uniform(0.3,6))
    x0 = rng.standard_normal((n,d))*rng.uniform(0.5,2.0,(n,1))
    for scheme in ["U","C"]:
        x = x0.copy(); dt=1e-3
        for k in range(3000):
            x = x + dt*field(x,beta,scheme,g)
        t = 3.0
        if scheme=="U": worst["U"] = max(worst["U"], norm(x,axis=1).max()/(norm(x0,axis=1).max()*np.exp(g*t)))
        else: worst["C"] = max(worst["C"], (norm(x,axis=1)-norm(x0,axis=1)-g*t).max())
    # (I) with unit initial norms, raw projector: norm conserved
    xu = x0/norm(x0,axis=1,keepdims=True); x = xu.copy()
    for k in range(3000): x = x + 1e-3*field(x,beta,"I",g)
    worst["I_unitnorm"] = max(worst["I_unitnorm"], np.abs(norm(x,axis=1)-1).max())
    # (I) with NON-unit initial norms: raw P = I - xx^T does NOT conserve; normalized P does
    x = x0.copy()
    for k in range(3000): x = x + 1e-3*field(x,beta,"I",g,False)
    worst["I_nonunit_rawP"] = max(worst["I_nonunit_rawP"], np.abs(norm(x,axis=1)-norm(x0,axis=1)).max())
    x = x0.copy()
    for k in range(3000): x = x + 1e-3*field(x,beta,"I",g,True)
    worst["I_nonunit_normP"] = max(worst["I_nonunit_normP"], np.abs(norm(x,axis=1)-norm(x0,axis=1)).max())
print(f"(U) max_i|x_i(t)| / (M(0) e^(gt)) <= 1 :  {worst['U']:.4f}  {ok(worst['U']<=1+1e-3)}")
print(f"(C) max_i [|x_i(t)| - |x_i(0)| - g t] <= 0 :  {worst['C']:.2e}  {ok(worst['C']<=1e-6)}")
print(f"(I) unit initial norms, P=I-xx^T: max drift {worst['I_unitnorm']:.2e}  {ok(worst['I_unitnorm']<1e-3)} (Euler drift only)")
print(f"(I) NON-unit initial norms, P=I-xx^T: max norm change {worst['I_nonunit_rawP']:.3f}  -> NOT conserved (as predicted: d|x|^2/2dt = g<x,D>(1-|x|^2))")
print(f"(I) NON-unit initial norms, P=I-xx^T/|x|^2: max norm change {worst['I_nonunit_normP']:.2e}  {ok(worst['I_nonunit_normP']<1e-3)}")
# equality cases
n,d,g,beta = 8,3,1.3,2.0
c = rng.standard_normal(d); c/=norm(c)
xe = np.tile(1.7*c,(n,1)); F = field(xe,beta,"U",g)
print(f"(U) equality: all tokens equal -> xdot = g x ? max|F - g x| = {np.abs(F-g*xe).max():.2e}  {ok(np.abs(F-g*xe).max()<1e-12)}")
xp = np.outer(rng.uniform(0.5,3,n), c)   # parallel, different norms
F = field(xp,beta,"U",g); print(f"(U) parallel-but-unequal: xdot = g x ? max|F - g x| = {np.abs(F-g*xp).max():.3f} -> NOT attained (so 'equal', not 'parallel')")
F = field(xp,beta,"C",g); yc = xp/norm(xp,axis=1,keepdims=True)
print(f"(C) equality: equal unit copies -> |xdot_i| = g ? max||F_i|-g| = {np.abs(norm(F,axis=1)-g).max():.2e}  {ok(np.abs(norm(F,axis=1)-g).max()<1e-12)}")

print("\n== Prop 2: e(T) <= eps * sum_k delta^k on random finite chains ==")
worst_ratio = 0
for trial in range(200):
    m = int(rng.integers(2,9)); T = int(rng.integers(1,60))
    P = rng.dirichlet(np.ones(m)*rng.uniform(0.2,3), size=m)
    E = rng.standard_normal((m,m)); E -= E.mean(1,keepdims=True); E /= (0.5*np.abs(E).sum(1,keepdims=True))
    s = rng.uniform(0.001,0.2)
    Q = P + s*E
    while Q.min() < 0: s*=0.5; Q = P + s*E
    eps = max(tv(P[i],Q[i]) for i in range(m)); delta = dob(Q)
    mu = rng.dirichlet(np.ones(m))
    p,q = mu.copy(),mu.copy()
    for t in range(T): p=p@P; q=q@Q
    e = tv(p,q); bound = eps*sum(delta**k for k in range(T))
    worst_ratio = max(worst_ratio, e/bound if bound>0 else 0)
print(f"max over 200 chains of e(T) / [eps * sum delta^k] = {worst_ratio:.4f}  {ok(worst_ratio<=1+1e-9)}")
# contraction property check: |nu Q|_TV <= delta(Q) |nu|_TV for zero-mass nu
worst_c = 0
for trial in range(300):
    m = int(rng.integers(2,9)); Q = rng.dirichlet(np.ones(m)*rng.uniform(0.2,3), size=m)
    nu = rng.standard_normal(m); nu -= nu.mean()
    worst_c = max(worst_c, 0.5*np.abs(nu@Q).sum()/(dob(Q)*0.5*np.abs(nu).sum()))
print(f"contraction: max |nu Q| / (delta |nu|) over zero-mass nu = {worst_c:.4f}  {ok(worst_c<=1+1e-9)}")
worst_s = 0
for trial in range(300):
    m = int(rng.integers(2,9)); Q = rng.dirichlet(np.ones(m)*rng.uniform(0.2,3), size=m); k = int(rng.integers(1,6))
    worst_s = max(worst_s, dob(np.linalg.matrix_power(Q,k))/dob(Q)**k if dob(Q)>0 else 0)
print(f"submultiplicativity: max delta(Q^k)/delta(Q)^k = {worst_s:.4f}  {ok(worst_s<=1+1e-9)}")

print("\n== Prop 3: conserved label -> delta(Q)=1, e(T) <= eps/(1-max delta_l), label law exact ==")
worst3 = 0; worst_lab = 0; dq_min = 1
for trial in range(100):
    L = int(rng.integers(2,4)); sizes = rng.integers(2,5,L); m = sizes.sum()
    P = np.zeros((m,m)); Q = np.zeros((m,m)); o=0; dls=[]
    for s_ in sizes:
        B = rng.dirichlet(np.ones(s_), size=s_); E = rng.standard_normal((s_,s_)); E -= E.mean(1,keepdims=True); E /= (0.5*np.abs(E).sum(1,keepdims=True))
        a = 0.05
        while (B+a*E).min()<0: a*=0.5
        P[o:o+s_,o:o+s_] = B; Q[o:o+s_,o:o+s_] = B+a*E; dls.append(dob(B+a*E)); o+=s_
    eps = max(tv(P[i],Q[i]) for i in range(m)); dmax = max(dls)
    if dmax >= 0.999: continue
    mu = rng.dirichlet(np.ones(m)); p,q = mu.copy(),mu.copy(); T=300
    for t in range(T): p=p@P; q=q@Q
    worst3 = max(worst3, tv(p,q)/(eps/(1-dmax)))
    o=0
    for s_ in sizes: worst_lab = max(worst_lab, abs(p[o:o+s_].sum()-q[o:o+s_].sum())); o+=s_
    dq_min = min(dq_min, dob(Q))
print(f"max e(300) / [eps/(1-max delta_l)] = {worst3:.4f}  {ok(worst3<=1+1e-9)}")
print(f"max |label mass true - model| = {worst_lab:.2e}  {ok(worst_lab<1e-12)}")
print(f"min over trials of delta(Q) = {dq_min:.4f}  {ok(dq_min>1-1e-12)}")

print("\n== Remark: delta(Q^k)=1 for all k  <=>  >=2 closed classes or periodic closed class ==")
# (a) irreducible aperiodic -> delta(Q^k) < 1 for large k
m=6; Q = rng.dirichlet(np.ones(m)*0.3, size=m)  # strictly positive rows -> irreducible aperiodic
print(f"(a) irreducible aperiodic: delta(Q^1)={dob(Q):.3f}, delta(Q^20)={dob(np.linalg.matrix_power(Q,20)):.2e}  {ok(dob(np.linalg.matrix_power(Q,20))<1)}")
# (b) single closed class + transient states, aperiodic
Q = np.zeros((5,5)); Q[2:,2:] = rng.dirichlet(np.ones(3)*0.5,size=3); Q[0]=[0.5,0.2,0.3,0,0]; Q[1]=[0.1,0.3,0,0.6,0]
d_k = [dob(np.linalg.matrix_power(Q,k)) for k in (1,5,50)]
print(f"(b) one closed class + transients: delta(Q^1,Q^5,Q^50) = {d_k[0]:.3f}, {d_k[1]:.3f}, {d_k[2]:.2e}  {ok(d_k[2]<1)}")
# (c) two closed classes -> delta(Q^k)=1 for all k
Q = np.zeros((6,6)); Q[:3,:3]=rng.dirichlet(np.ones(3),size=3); Q[3:,3:]=rng.dirichlet(np.ones(3),size=3)
print(f"(c) two closed classes: delta(Q^k), k=1,10,100 = {[round(dob(np.linalg.matrix_power(Q,k)),6) for k in (1,10,100)]}  {ok(all(abs(dob(np.linalg.matrix_power(Q,k))-1)<1e-12 for k in (1,10,100)))}")
# (d) irreducible, period 2 -> delta(Q^k)=1 for all k
Q = np.zeros((4,4)); Q[0,2:]=[0.3,0.7]; Q[1,2:]=[0.6,0.4]; Q[2,:2]=[0.5,0.5]; Q[3,:2]=[0.2,0.8]
print(f"(d) irreducible period 2: delta(Q^k), k=1,10,101 = {[round(dob(np.linalg.matrix_power(Q,k)),6) for k in (1,10,101)]}  {ok(all(abs(dob(np.linalg.matrix_power(Q,k))-1)<1e-12 for k in (1,10,101)))}")

print("\n== Two-cluster reduction: theta_dot = -2 g s sin(theta), s = sigma(-beta(1-cos theta)) ==")
worst_r = 0
for trial in range(50):
    n,d = 16, int(rng.integers(2,6)); g = float(rng.uniform(0.5,2)); beta=float(rng.uniform(0.3,6)); theta=float(rng.uniform(0.05,3.1))
    a = rng.standard_normal(d); a/=norm(a); e = rng.standard_normal(d); e -= (e@a)*a; e/=norm(e)
    b = np.cos(theta)*a + np.sin(theta)*e
    x = np.vstack([np.tile(a,(n//2,1)), np.tile(b,(n//2,1))]); F = field(x,beta,"I",g)
    adot, bdot = F[0], F[n//2]
    dcos = adot@b + a@bdot; theta_dot_num = -dcos/np.sin(theta)
    s = sig(-beta*(1-np.cos(theta))); theta_dot_pred = -2*g*s*np.sin(theta)
    worst_r = max(worst_r, abs(theta_dot_num-theta_dot_pred)/max(abs(theta_dot_pred),1e-12))
print(f"max relative error of the reduction over 50 random (d, g, beta, theta): {worst_r:.2e}  {ok(worst_r<1e-10)}")
# linearization at antipode: lambda_u = 2 g sigma(-2 beta) via finite difference in phi
worst_l = 0
for beta in [0.5,1,2,3,4]:
    g=1.0; a=np.array([1.0,0,0]); e=np.array([0,1.0,0]); n=16
    phi=1e-5; b=-np.cos(phi)*a+np.sin(phi)*e
    x=np.vstack([np.tile(a,(n//2,1)),np.tile(b,(n//2,1))]); F=field(x,beta,"I",g)
    theta=np.pi-phi; dcos=F[0]@b+a@F[n//2]; theta_dot=-dcos/np.sin(theta); phi_dot=-theta_dot
    worst_l=max(worst_l, abs(phi_dot/phi - 2*g*sig(-2*beta))/(2*g*sig(-2*beta)))
print(f"lambda_u = phi_dot/phi vs 2 g sigma(-2 beta), max relative error over beta: {worst_l:.2e}  {ok(worst_l<1e-6)}")

print("\n== Consensus linearization: v_dot_i = g (vbar - v_i), beta-independent at first order ==")
worst_c2 = 0
for beta in [0.5,2,8]:
    n,d,g = 12,4,1.0; c=rng.standard_normal(d); c/=norm(c); V=rng.standard_normal((n,d)); V -= np.outer(V@c,c); h=1e-6
    x = c + h*V; x/=norm(x,axis=1,keepdims=True)   # points on sphere near c
    F = field(x,beta,"I",g)/h; pred = g*(V.mean(0)-V)
    worst_c2 = max(worst_c2, np.abs(F-pred).max()/np.abs(pred).max())
print(f"max relative deviation from g(vbar - v_i) at h=1e-6, beta in {{0.5,2,8}}: {worst_c2:.2e}  {ok(worst_c2<1e-4)}")
