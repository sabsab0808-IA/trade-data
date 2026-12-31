import numpy as np,moteur as M
s=np.arange(0,4000);u=5e-6;c=np.full(4000,u)
n,b,f,m,e=M.trade(s,c,100,-.2,.2,480,True);assert m==2 and b==0 and -.07<n<-.03,n
d=c.copy();d[200:]=.05*u;n,b,f,m,e=M.trade(s,d,100,-.2,.2,480,True);assert m==0 and n<-.94 and f==201
d=c.copy();d[200:]=1.3*u;assert M.trade(s,d,100,-.2,.2,480,True)[3]==1
d=c.copy();d[101]=2*u;assert M.trade(s,d,100,-.2,.2,480,True)[4]==2*u      # achat 15 s après la décision
# aucune lecture du futur
rg=np.random.default_rng(1);N=4*60*24*8
def monde(g): x=u*np.exp(np.cumsum(g));o=np.r_[u,x[:-1]];return np.arange(N)+4*10**6,o,np.maximum(o,x)*1.001,np.minimum(o,x)*.999,x,np.full(N,1.)
g=rg.normal(0,.004,N);g2=g.copy();q=4*60*24*6;g2[q:]=rg.normal(0,.01,N-q)
def sig(g):
    m0,O,H,L,C,V=M.minutes(*monde(g));return M.signaux_A(m0,O,H,L,C,V)[0]
a,b=sig(g),sig(g2);k=q//4;assert len([x for x in a if x[0]<k])>5 and [x for x in a if x[0]<k]==[x for x in b if x[0]<k] and a!=b
m0,O,H,L,C,V=M.minutes(*monde(g))
for k,st,ob,o3 in a: assert st<C[k] and ob-C[k]>=2*(C[k]-st)*.999999 and (o3==0 or o3>=1.15*C[k])
# scénario à la main : balayage d'un creux, cassure, repli, reprise
print(len(a),'signaux synthétiques ; tout est juste')
