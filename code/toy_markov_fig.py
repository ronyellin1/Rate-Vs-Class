import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
exec(open("toy_markov2.py").read().split("out={}")[0])
rng = np.random.default_rng(5); T=400; t=np.arange(1,T+1)
def perturb(P,eps):
    Q=P.copy()
    for i in range(len(P)):
        v=rng.standard_normal(len(P)); v-=v.mean(); v/=0.5*np.abs(v).sum(); s=eps
        while (P[i]+s*v).min()<0: s*=0.5
        Q[i]=P[i]+s*v
    return Q
fig,ax=plt.subplots(1,2,figsize=(11,4.2),constrained_layout=True)
m=8; Pa=np.roll(np.eye(m),1,axis=1); mu0=np.eye(m)[0]
for eps,ls in [(0.01,"-"),(0.005,"--")]:
    Qa=(1-eps)*Pa+eps*np.roll(np.eye(m),3,axis=1)
    ax[0].loglog(t,run(Pa,Qa,mu0,T),ls,color="#d62728",lw=2,label=f"non-mixing, δ=1, ε={eps}")
Pb=rng.dirichlet(np.ones(m),size=m); mu=rng.dirichlet(np.ones(m))
for eps,ls in [(0.01,"-"),(0.005,"--")]:
    Qb=perturb(Pb,eps); ax[0].loglog(t,run(Pb,Qb,mu,T),ls,color="#1f77b4",lw=2,label=f"mixing, δ≈0.63, ε={eps}")
ax[0].loglog(t,0.01*t,":",color="gray",lw=1,label="Tε (ε=0.01)")
ax[0].set_xlabel("T (position)"); ax[0].set_ylabel("accumulated error  e(T)")
ax[0].set_title("(a) Class is set by δ; ε sets the rate",fontsize=11); ax[0].legend(fontsize=7.5)
mb=4; Pc=np.zeros((2*mb,2*mb))
for L in range(2): Pc[L*mb:(L+1)*mb,L*mb:(L+1)*mb]=rng.dirichlet(np.ones(mb),size=mb)
Qc=Pc.copy()
for L in range(2): Qc[L*mb:(L+1)*mb,L*mb:(L+1)*mb]=perturb(Pc[L*mb:(L+1)*mb,L*mb:(L+1)*mb],0.01)
muc=rng.dirichlet(np.ones(2*mb))
Qd=Pc.copy(); leak=0.01
for i in range(2*mb):
    other=(mb if i<mb else 0)+(i%mb); Qd[i]*=(1-leak); Qd[i,other]+=leak
ax[1].semilogx(t,run(Pc,Qc,muc,T),"-",color="#2ca02c",lw=2,label="label conserved, ε=0.01 within sectors")
ax[1].semilogx(t,run(Pc,Qd,muc,T),"-",color="#d62728",lw=2,label="label leaks 0.01 across sectors")
ax[1].set_xlabel("T (position)"); ax[1].set_ylabel("accumulated error  e(T)")
ax[1].set_title("(b) A 1% error in the invariant vs 1% in everything else",fontsize=11); ax[1].legend(fontsize=8)
plt.savefig("toy_markov_fig.png",dpi=160,bbox_inches="tight"); plt.savefig("toy_markov_fig.pdf",bbox_inches="tight"); print("saved")
