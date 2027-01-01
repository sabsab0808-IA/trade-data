# Essai 24 : modèle appris avec le bruit des bougies. python3 robuste.py
exec(open('bruit.py').read().split("for nom,ap,te in")[0])
P2=dict(P,min_child_samples=600)
def copies(z,k): return pd.concat([br(z) for _ in range(k)])
def appr(a):
    l=a.q.max()-3*1440;s=a.q<l-180;m=lgb.LGBMRegressor(**P2).fit(copies(a[s],6),np.tile(a[f'y{y}'][s].clip(upper=1),6));return m,np.quantile(m.predict(copies(a[~s&(a.q>=l)],6)),1-f)
if __name__=='__main__':
    for nom,ap,te in(('21/09-07/10',a,b),('20/08-31/08',d,x)):
        m,s=appr(ap);te=te.copy();T=[]
        for i in range(8):
            te['p']=m.predict(br(te));Q=joue(te,te.p>=s,y);z=stat(Q);T.append((z[0],z[1]*100,z[2]*100,z[3]*100,z[5]*100,compte(Q)))
        T=np.array(T);print(nom,'moyenne de 8 tirages : trades %.0f, net %+.1f %%, et %.1f, sans 3 %+.1f %%, perd > 50 %% %.0f %%, compte %.0f'%tuple(T.mean(0)),'| net de',T[:,1].min().round(1),'à',T[:,1].max().round(1),flush=True)
