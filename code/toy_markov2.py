import numpy as np, json
rng = np.random.default_rng(5)
def tv(p,q): return 0.5*np.abs(p-q).sum()
def dob(Q): return max(tv(Q[i],Q[j]) for i in range(len(Q)) for j in range(len(Q)))
def run(P,Q,mu,T):
    p,q,out=mu.copy(),mu.copy(),[]
    for t in range(T): p=p@P; q=q@Q; out.append(tv(p,q))
    return np.array(out)
out={}; T=400
# (a) NON-mixing (delta = 1): deterministic cyclic shift (never forgets); model = shift with eps leak to a wrong state
m=8; Pa=np.roll(np.eye(m),1,axis=1)
for eps in [0.01,0.005]:
    Qa=(1-eps)*Pa+eps*np.roll(np.eye(m),3,axis=1)        # with prob eps, jump to the wrong successor
    mu=np.eye(m)[0]; e=run(Pa,Qa,mu,T)
    out[f"a_nonmixing_eps{eps}"]={"eps":eps,"dobrushin_delta":round(dob(Qa),4),
        "e(T=10)":round(float(e[9]),4),"e(T=50)":round(float(e[49]),4),"e(T=100)":round(float(e[99]),4),
        "e(T=400)":round(float(e[399]),4),"T*eps_at_100":round(100*eps,3),
        "slope_loglog_[5,60]":round(float(np.polyfit(np.log(np.arange(5,60)),np.log(e[4:59]),1)[0]),3)}
# (b) mixing (delta<1): random rows; model = eps-perturbed rows
m=8; Pb=rng.dirichlet(np.ones(m),size=m); mu=rng.dirichlet(np.ones(m))
def perturb(P,eps):
    Q=P.copy()
    for i in range(len(P)):
        v=rng.standard_normal(len(P)); v-=v.mean(); v/=0.5*np.abs(v).sum(); s=eps
        while (P[i]+s*v).min()<0: s*=0.5
        Q[i]=P[i]+s*v
    return Q
for eps in [0.01,0.005]:
    Qb=perturb(Pb,eps); er=max(tv(Pb[i],Qb[i]) for i in range(m)); e=run(Pb,Qb,mu,T); d=dob(Qb)
    out[f"b_mixing_eps{eps}"]={"eps_realised":round(float(er),4),"dobrushin_delta":round(d,4),
        "e(T=400)":round(float(e[399]),5),"bound_eps/(1-delta)":round(float(er/(1-d)),4),
        "slope_loglog_[50,400]":round(float(np.polyfit(np.log(np.arange(50,400)),np.log(e[49:399]),1)[0]),3)}
# (c) conserved sector + mixing within: label L in {0,1} conserved; symbols mix within; model perturbed WITHIN sectors (legal)
mb=4; Pc=np.zeros((2*mb,2*mb)); 
for L in range(2): Pc[L*mb:(L+1)*mb,L*mb:(L+1)*mb]=rng.dirichlet(np.ones(mb),size=mb)
Qc=Pc.copy()
for L in range(2):
    blk=Pc[L*mb:(L+1)*mb,L*mb:(L+1)*mb]; Qc[L*mb:(L+1)*mb,L*mb:(L+1)*mb]=perturb(blk,0.01)
er=max(tv(Pc[i],Qc[i]) for i in range(2*mb)); muc=rng.dirichlet(np.ones(2*mb)); e=run(Pc,Qc,muc,T)
pT=muc@np.linalg.matrix_power(Pc,T); qT=muc@np.linalg.matrix_power(Qc,T)
out["c_conserved_sector_mixing_within"]={"eps_realised":round(float(er),4),
    "label_mass_initial":round(float(muc[:mb].sum()),6),"label_mass_true_T":round(float(pT[:mb].sum()),6),
    "label_mass_model_T":round(float(qT[:mb].sum()),6),
    "e(T=400)":round(float(e[399]),5),"e_max":round(float(e.max()),5),
    "dobrushin_within_sectors":round(max(dob(Qc[:mb,:mb]),dob(Qc[mb:,mb:])),4),
    "dobrushin_whole_chain":round(dob(Qc),4)}
# (c') same chain but the model violates the conservation law: eps leak between sectors
Qd=Pc.copy(); leak=0.01
for i in range(2*mb):
    other=(mb if i<mb else 0)+ (i%mb)
    Qd[i]*= (1-leak); Qd[i,other]+=leak
e=run(Pc,Qd,muc,T); qT=muc@np.linalg.matrix_power(Qd,T)
out["c_prime_model_breaks_conservation"]={"leak":leak,"label_mass_true_T":round(float(pT[:mb].sum()),6),
    "label_mass_model_T":round(float(qT[:mb].sum()),6),"e(T=50)":round(float(e[49]),4),"e(T=400)":round(float(e[399]),4)}
print(json.dumps(out,indent=1))
