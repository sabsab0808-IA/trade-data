# Le consultant 16 tient-il si les bougies diffèrent un peu ? Bruit de la taille des écarts vus entre GeckoTerminal et nos échanges. python3 bruit.py
import sys;sys.argv=['auto','rien','0','0']
exec(open('auto.py').read().split("if sys.argv[1]=='sel'")[0])
F='age cap v15 v5 v60 rot cv5 cv1 haut bas r1 r3 r5 r10 r15 r30 r60 vol hausse pire heure'.split()
x=pd.read_parquet(W+'sx.parquet').sort_values('q').reset_index(drop=True);a=d[d.q<e(9,21)];b=d[d.q>=e(9,21)+180].copy();g=np.random.default_rng(1);y=2;f=.005
def br(z):
    z=z[F].copy();n=len(z)
    for c in F:
        if c in('r1','r3','r5','r10','r15','r30','r60'): z[c]=(1+z[c])*(1+g.normal(0,.01,n))-1
        elif c in('haut','pire'): z[c]=np.minimum(z[c]+g.normal(0,.01,n),0 if c=='haut' else 9)
        elif c=='cv1': z[c]*=1+g.normal(0,.15,n)
        elif c=='hausse': z[c]=np.clip(z[c]+g.normal(0,.05,n),0,1)
        elif c in('v5','v15','v60','rot','cv5','vol'): z[c]*=1+g.normal(0,.03,n)
    return z
for nom,ap,te in(('21/09-07/10',a,b),('20/08-31/08',d,x)):
    m,S=seuils(ap,y);te=te.copy();te['p']=m.predict(te[F]);R=joue(te,te.p>=S[f],y);ligne(nom+' sans bruit',R);K={r[:1]+(r[3],) for r in R};T=[]
    for i in range(8):
        te['p']=m.predict(br(te));Q=joue(te,te.p>=S[f],y);s=stat(Q);T.append((s[0],s[1],s[3],compte(Q),len({r[:1]+(r[3],) for r in Q}&K)/len(K)))
    for t in T: print('   bruit : %d trades, net %+.1f %%, sans 3 %+.1f %%, compte %.0f, trades en commun %.0f %%'%(t[0],t[1]*100,t[2]*100,t[3],t[4]*100))
