# Peut-on éviter des lectures de bougies sans changer les achats ? Quelles situations bien notées échapperaient à un tri fait avec DexScreener seul. python3 tri.py
exec(open('bruit.py').read().split("for nom,ap,te in")[0]);import json
M=json.load(open('direct/modele.json'));t=pd.concat([d,x]).sort_values('q').reset_index(drop=True)
def note(v):
    s=0
    for n in M['arbres']:
        while isinstance(n,list): n=n[2] if v[n[0]]<=n[1] else n[3]
        s+=n
    return s
# toutes les situations avec bruit, notes par le modèle figé, vectorisé
X=br(t).values;p=np.zeros(len(X))
def fe(n,i):
    if not isinstance(n,list): p[i]+=n;return
    k=X[i,n[0]]<=n[1]
    if k.any(): fe(n[2],i[k])
    if (~k).any(): fe(n[3],i[~k])
for n in M['arbres']: fe(n,np.arange(len(X)))
t['p']=p;t=t[t.v5>=5];h=t[t.p>=M['seuil']];print(len(t),len(h),h.pid.nunique());print(pd.DataFrame({c+s:z[c].quantile([0,.01,.05,.25,.5,.75,.95,.99,1]) for c in('age','cap','v5','r5') for s,z in(('',t),(' haut',h))}).round(3).to_string())
import itertools
for v5,r5 in itertools.product((5,15,25,40,60),(0,.02,.05,.1)):
    k=lambda z:(z.v5>=v5)&(z.r5.abs()>=r5);print(v5,r5,'lus %.0f %%, bien notés gardés %.1f %%'%(k(t).mean()*100,k(h).mean()*100))
print()
for ag,v5,cm in itertools.product((60,90,120,150,360),(5,15,25),(1e12,5e4)):
    k=lambda z:(z.age<=ag)&(z.v5>=v5)&(z.cap<=cm);print(ag,v5,cm,'lus %.0f %%, bien notés gardés %.1f %%'%(k(t).mean()*100,k(h).mean()*100))
