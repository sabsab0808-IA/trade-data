# Essai 19 : consultant 15 avec les seules mesures gratuites du direct. python3 direct.py
import sys;sys.argv=['auto','rien','0','0']
import numpy as np,pandas as pd,lightgbm as lgb,duckdb,datetime as dt
W='/root/w/';src=open('auto.py').read().split("if sys.argv[1]=='sel'")[0];exec(src)
F=['age','cap','v5','v15','v60','rot','p5','r5','r10','r15','r60','cv3','heure']
def prep(n):
    x=pd.read_parquet(W+n+'.parquet');c=duckdb.connect(W+'p.db',read_only=True);c.register('xx',x[['pid','q']])
    z=c.execute("select x.pid,x.q,coalesce(sum(v) filter(mn>=x.q-5),0) a,coalesce(sum(v) filter(mn<x.q-5 and mn>=x.q-10),0) b,coalesce(sum(v) filter(mn<x.q-10),0) c from xx x join m1 on m1.pid=x.pid and mn>=x.q-15 and mn<x.q group by all").df()
    x=x.merge(z,on=['pid','q']);t=x[['a','b','c']].values;x['cv3']=t.std(1)/np.maximum(t.mean(1),1e-9);x['p5']=x.v5/x.v15;x.loc[x.age<60,'r60']=np.nan
    return x.sort_values('q').reset_index(drop=True)
if __name__=='__main__':
    d=prep('sd');x=prep('sx');d.to_parquet(W+'dd.parquet');x.to_parquet(W+'dx.parquet');y,f=2,.005
    a=d[d.q<e(9,21)];b=d[d.q>=e(9,21)+180].copy();m,S=seuils(a,y);b['p']=m.predict(b[F]);R1=joue(b,b.p>=S[f],y);ligne('21/09-07/10',R1)
    for g in S: ligne(f'   pour information {g}',joue(b,b.p>=S[g],y))
    m,S=seuils(d,y);x['p']=m.predict(x[F]);R2=joue(x,x.p>=S[f],y);ligne('20/08-31/08',R2)
    for g in S: ligne(f'   pour information {g}',joue(x,x.p>=S[g],y))
    ligne('LES DEUX',sorted(R1+R2));print(sorted(zip(m.booster_.feature_importance('gain').round(),F),reverse=True))
