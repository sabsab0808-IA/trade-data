import duckdb,numpy as np,pandas as pd
c=duckdb.connect('p.db',read_only=True);c.execute("set memory_limit='9GB'")
t=pd.read_parquet('copie.parquet');pd.set_option('display.width',250)
# 1. prix de copie refait en SQL direct sur 150 trades S2 + 150 S1
s=pd.concat([t[t.S2].sample(150,random_state=1),t[t.S1].sample(150,random_state=1)]).reset_index(drop=True);s['id']=s.index;c.register('s',s[['id','pid','t0','t1','a20','v20']])
r=c.sql("""select id,arg_max(q/k,(ts,slot,ix)) filter(ts<=t0+20000) a,arg_max(q/k,(ts,slot,ix)) filter(ts<=t1+20000) v,any_value(a20) a20,any_value(v20) v20 from t join s using(pid) group by id""").df()
print('écart prix entrée/sortie, médian et p95 :',[(round(x.median(),4),round(x.quantile(.95),4)) for x in((r.a/r.a20-1).abs(),(r.v/r.v20-1).abs())],len(r))
# 2. prix payé par le trader / prix du pool juste après
print((t.sample(200000,random_state=1).pipe(lambda x:x.a20/x.a0-1)).describe(percentiles=[.05,.5,.95]).round(3).to_dict())
# 3. gagnants bruts tour 0
a=1787529600000-14*86400000
g=c.sql(f"with x as (select wid,pid,sum(case when b then -q else q end) g,sum(case when b then k else 0 end) kb,sum(case when b then 0 else k end) ks,sum(case when b then q else 0 end) ach from 'tw/*/*.parquet' where ts>={a} and ts<{a+14*86400000} group by 1,2) select wid,sum(g) g,sum(ach) ach,count(*) n,avg((ks>.5*kb)::int) v from x where ks<=1.01*kb group by 1 having count(*)>=15").df()
print('tour 0, portefeuilles >=15 jetons',len(g),'gagnants',(g.g>0).mean(),'gain total/achats',g.g.sum()/g.ach.sum(),'médiane',(g.g/g.ach).median())
# 4. S1 tour 5
x=t[t.S1&(t.tour==5)];print(x.groupby('wid').agg(n=('n20','size'),j=('pid','nunique'),moy=('n20','mean'),q=('q','median'),dur=('dur','median'),vendu=('vendu','mean')).round(2).to_string())
o=x.pid.value_counts();print('jetons',len(o),'par jeton max',o.head(5).to_dict())
# 5. S1 sans tour 5, tirage par jetons
for n in('S1','S2'):
    y=t[t[n]];y=y[y.tour<5] if n=='S1' else y;b=y.groupby('pid').n20.agg(['sum','size']).values;rg=np.random.default_rng(0);i=rg.integers(0,len(b),(5000,len(b)));q=b[i].sum(1);q=q[:,0]/q[:,1];print(n,len(y),y.n20.mean(),np.quantile(q,[.0125,.9875]))
