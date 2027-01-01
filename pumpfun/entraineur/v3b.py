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
    if not v: bad+=1;print('absente',p,t);continue
    if np.allclose(v[0][:47],ref[col].values.astype(float),rtol=2e-3,atol=1e-4,equal_nan=True): ok+=1
    else: bad+=1;w=v[0][:47];q=ref[col].values.astype(float);print({c:(a,b) for c,a,b in zip(col,w,q) if not np.isclose(a,b,rtol=2e-3,atol=1e-4,equal_nan=True)})
print(ok,bad)