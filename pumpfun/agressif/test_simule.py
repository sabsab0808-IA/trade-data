import numpy as np,simule as Z
def pool(C,t0=0): return np.arange(t0,t0+len(C)),np.array(C,float)
u=2e-6                                   # 2 000 SOL de capitalisation, pool de 181 SOL
def T(C,sol=40.,m=1.,r=0):
    s,c=pool(C);return Z.trade(np.array([0]),np.array([len(s)]),s,c,0,10,sol,m,r)
a,t,x=T([u]*2000);assert -.075<x<-.04 and t==10+2+480+2,(x,t)
a,t,x=T([u]*20+[2.1*u]*2000);assert .85<x<1.1 and t==22,(x,t)                    # objectif x2, rempli 30 s après
a,t,x=T([u]*20+[.65*u]+[.01*u]*2000);assert x<-.98                                 # pool vidé pendant l'attente
a,t,x=T([u]*20+[1.6*u]*10+[1.0*u]*2000,r=3);assert -.1<x<0 and t==32               # suiveur
a,t,x=T([u]*20+[1.4*u]*3000,sol=200.,r=2);assert a>=250 and t==22                  # objectif du compte
a,t,x=T([u]*20+[.65*u]*2000,sol=40.,m=.25);assert 35<a<37
a,t,x=T([u]*20+[.1*u]*6000+[u]*100,r=4);assert t==12+5760+2 and x<-.85,(x,t)      # S5 : pas de stop, 24 h
# signaux : entrée après 15 min, volume et hausse, un par 2 h, jamais avant l'heure
C=[u]*100+[u*1.1]*100;s,c=pool(C,1000);v=np.full(200,3.);L=Z.signaux(np.array([0]),np.array([200]),s,c,v,0);assert [x[2] for x in L]==[1] and 1100<=L[0][0]<=1104,L
assert not Z.signaux(np.array([0]),np.array([200]),s,c,v,2000)
L2=Z.signaux(np.array([0]),np.array([200]),s,c,np.full(200,8.),0);assert sorted(x[2] for x in L2)==[1,2]
c2=c.copy();c2[110:]*=5;assert Z.signaux(np.array([0]),np.array([200]),s,c2,v,0)[0]==L[0]     # pas de lecture du futur
# jeu équitable sans frais : la réussite doit approcher 40/250
print('tout est juste')
