# python3 auto.py sel | exam CHOIX(sortie,part)
import numpy as np,pandas as pd,lightgbm as lgb,sys,datetime as dt
W='/root/w/';e=lambda m,d:int(dt.datetime(2026,m,d,tzinfo=dt.timezone.utc).timestamp())//60
P=dict(objective='regression',learning_rate=.03,num_leaves=31,min_child_samples=100,subsample=.7,subsample_freq=1,colsample_bytree=.6,n_estimators=400,random_state=1,verbose=-1,n_jobs=4)
d=pd.read_parquet(W+'sd.parquet').sort_values('q').reset_index(drop=True);F=[c for c in d.columns if c not in('pid','q','y0','y1','y2','t0','t1','t2')]
def joue(x,s,y):
    R=[];lib={}
    for r in x[s].sort_values('q').itertuples():
        if r.q<lib.get(r.pid,0): continue
        g=getattr(r,f'y{y}');t=getattr(r,f't{y}');R.append((r.q,g,t,r.pid,r.p));lib[r.pid]=r.q+t+60
    return R
def stat(R):
    x=np.array([r[1] for r in R]);j=np.array([r[0]//1440 for r in R]);n=len(x)
    if n<5: return n,0,9,0,0,0
    et=sum((x[j==k]-x.mean()).sum()**2 for k in set(j))**.5/n;return n,x.mean(),et,np.sort(x)[:-3].mean(),(x>0).mean(),(x<-.5).mean()
def compte(R,part=.2,pl=3):
    s=40.;o=[]
    for q,g,t,_,_ in R:
        for z in [z for z in o if z[0]<=q]: s+=z[1];o.remove(z)
        tot=s+sum(z[2] for z in o)
        if len(o)<pl and s>=max(3,part*tot): m=max(3,part*tot);s-=m;o.append((q+t,m*(1+g),m))
    return s+sum(z[1] for z in o)
def seuils(a,y):   # calés sur les 3 derniers jours, hors apprentissage
    l=a.q.max()-3*1440;m=lgb.LGBMRegressor(**P).fit(a[F][a.q<l-180],a[f'y{y}'][a.q<l-180].clip(upper=1));p=m.predict(a[F][a.q>=l]);return m,{f:np.quantile(p,1-f) for f in(.02,.01,.005)}
def ligne(t,R): n,m,et,s3,g,p=stat(R);print(f'{t}: {n} trades, net {m*100:+.1f} % (et {et*100:.1f}), sans 3 meilleurs {s3*100:+.1f} %, gagnants {g*100:.0f} %, perd > 50 % {p*100:.0f} %, compte {compte(R):.0f} €',flush=True);return n,m,et,s3
if sys.argv[1]=='sel':
    a=d[d.q<e(9,21)];b=d[d.q>=e(9,21)+180].copy();print(len(a),len(b));best=[]
    for y in range(3):
        m,S=seuils(a,y);b['p']=m.predict(b[F]);print('sortie',y,'tout acheter : net %+.1f %%, rang %.3f'%(b[f'y{y}'].mean()*100,b['p'].corr(b[f'y{y}'],method='spearman')))
        for f,s in S.items():
            n,mo,et,s3=ligne(f'  {f*100:.1f} %',joue(b,b.p>=s,y))
            if n>=40: best.append((mo-et,y,f,mo,s3))
        if y==0: print('  poids :',sorted(zip(m.booster_.feature_importance('gain').round(),F),reverse=True)[:10])
    print('CHOIX',max(best))
else:
    y,f=int(sys.argv[2]),float(sys.argv[3]);x=pd.read_parquet(W+'sx.parquet');m,S=seuils(d,y);x['p']=m.predict(x[F]);print('tout acheter %+.1f %%'%(x[f'y{y}'].mean()*100));ligne('EXAMEN',joue(x,x.p>=S[f],y))
