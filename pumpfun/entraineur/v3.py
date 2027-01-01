# 1. Fuite du futur : mesures refaites avec les seuls échanges antérieurs. 2. Compte de 40 euros. 3. Veto avec les seules mesures lisibles en direct
import sys;sys.argv=['x','rien'];sys.path.insert(0,'/root/w/src')
import f1,m1,numpy as np,pandas as pd
d=m1.d;D=f1.D;s=pd.read_parquet(D+'trades.parquet');z=pd.concat([s,d.sample(100,random_state=5)])
P=f1.c.sql("select max(pid) from t").fetchall()[0][0]+1;t0=f1.c.sql("select pid,min(ts) t from t group by 1").df();tp=np.zeros(P,np.int64);tp[t0.pid.values]=t0.t.values
col=list(pd.read_parquet(D+'sit.parquet').columns)[2:49];bad=0;ok=0;f1.c.execute("set memory_limit='3GB'")
ids=','.join(map(str,z.pid.unique()));A=f1.c.sql(f"select pid,wid,ts,b,q,k,slot,ix from t where pid in ({ids}) order by pid,ts,slot,ix").df()
def mids(a):
    m=(a.q.astype(np.float32)/a.k).astype(float).values;b=a.b.values;m=m*np.where(b,1/1.0065,1.0065);r=np.sqrt(16.4*np.maximum(m*1e9,1e-9));x=np.minimum(a.q.values/r,.9);return (m*np.where(b,1+x,1-x)).astype(np.float32).astype(float)
for p,t,(_,ref) in zip(z.pid,z.t,z.iterrows()):
    a=A[(A.pid==p)&(A.ts<=t)]
    o,mt=f1.feats(a.pid.values.astype(np.int32),a.wid.values.astype(np.int32),a.ts.values.astype(np.int64),a.b.values,a.q.values.astype(float),a.k.values.astype(float),mids(a),tp,f1.ck,f1.cn,f1.cs,f1.NW,f1.m0,f1.trou,f1.M)
    v=[x[0] for x,y in zip(o,mt) if y[1]==t]
    if not v: bad+=1;continue
    if np.allclose(v[0][:47],ref[col].values.astype(float),rtol=2e-3,atol=1e-4,equal_nan=True): ok+=1
    else: bad+=1
print('mesures identiques sans le futur',ok,'différentes',bad,flush=True)
def compte(x):
    S=40.;L=[];pic=40.;dd=0;n=0
    for t,g in zip(x.t,x.n15):
        for y in [y for y in L if y[0]<=t]: S+=y[1];L.remove(y)
        if len(L)<3 and S>=8: S-=8;L.append((t+940000,8*(1+g)));n+=1
        v=S+8*len(L);pic=max(pic,v);dd=max(dd,1-v/pic)
    return round(S+sum(y[1] for y in L),1),n,round(100*dd)
dev=pd.concat([m1.semaine(m1.D0+i*7*m1.J,'15',m1.X)[0] for i in(0,1,2)]);sd=m1.sans_double(dev[dev.rang<=.003],'15')
print('40 euros, mises de 8 : mise au point',compte(sd),'examen',compte(s))
LIVE='r5 v5 r60 v60 r1440 v1440 mc age n5 achn5 heure'.split()
for nom,X in(('complet',m1.X),('lisible en direct',LIVE)):
  for k in('15','60'):
    q=pd.concat([m1.semaine(m1.D0+i*7*m1.J,k,X)[0] for i in(3,4,5)]);r=q.rang
    print(nom,k,{a:(len(y),round(100*y['n'+k].mean(),1),round(100*(y['b'+k]<-.5).mean(),1)) for a,y in(('tout',q),('10% pires',q[r>.9]),('25% pires',q[r>.75]),('sans les 25% pires',q[r<=.75]),('3% meilleurs',q[r<=.03]),('0,3% meilleurs',q[r<=.003]))},flush=True)
