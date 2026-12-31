import pandas as pd,numpy as np,duckdb,json
J=86400000;S7=7*J;D0=1787529600000 # 24/08/2026 0h UTC
assert str(pd.Timestamp(D0,unit='ms'))=='2026-08-24 00:00:00'
c=duckdb.connect();c.execute("set memory_limit='8GB'")
d=pd.read_parquet('ep.parquet');d=d[(d.a20*1e9>=1000)].copy();d['jour']=d.t0//J;d['dur']=(d.t1-d.t0)/6e4;d['c']=d.n20.clip(upper=1)
R=[];W=[]
for i in range(6):
    f=D0+i*S7;a=f-2*S7
    s=d[(d.t0>=a)&(d.t0<f-J-600000)]
    g=s.groupby('wid').agg(n=('c','size'),j=('jour','nunique'),dur=('dur','median'),m=('c','mean'),sd=('c','std'))
    g=g[(g.n>=15)&(g.j>=5)&(g.n/g.j<=50)&(g.dur>=5)];ids=pd.DataFrame({'wid':g.index});c.register('ids',ids)
    o=c.sql(f"""with x as (select wid,pid,sum(case when b then -q else q end) g,sum(case when b then k else 0 end) kb,sum(case when b then 0 else k end) ks from 'tw/*/*.parquet' semi join ids using(wid) where ts>={a} and ts<{f} group by 1,2)
     select wid,sum(g) gain,sum(g)-coalesce(sum(g) filter(rk<=3 and g>0),0) gain3 from (select *,row_number() over(partition by wid order by g desc) rk from x where ks<=kb*1.01) group by 1""").df().set_index('wid')
    g=g.join(o).fillna({'gain':0,'gain3':0});g['z']=g.m/(g.sd/np.sqrt(g.n))
    s1=g[g.gain3>0].nlargest(20,'gain').index;s2=g.nlargest(20,'z').index
    t=d[(d.t0>=f)&(d.t0<f+S7)&d.wid.isin(g.index)].copy();t['tour']=i;t['S1']=t.wid.isin(s1);t['S2']=t.wid.isin(s2);R.append(t)
    # gains propres après
    p=c.sql(f"select wid,sum(case when b then -q else q end) g from (select *,sum(case when b then k else -k end) over(partition by wid,pid) reste from 'tw/*/*.parquet' semi join ids using(wid) where ts>={f} and ts<{f+S7}) where reste>=0 group by 1").df().set_index('wid').g
    for n,x in(('S1',s1),('S2',s2)): W.append((i,n,len(x),g.loc[x].gain.median(),g.loc[x].m.mean(),p.reindex(x).median(),(p.reindex(x)>0).sum(),p.reindex(x).notna().sum()))
    print(i,'éligibles',len(g),'dont gagnants',int((g.gain3>0).sum()))
t=pd.concat(R);t.to_parquet('copie.parquet')
def res(x,col='n20'):
    if len(x)<2: return {}
    m=x[col].mean();e=(x[col]-m).groupby(x.pid).sum();se=np.sqrt((e**2).sum()*len(e)/(len(e)-1))/len(x)
    return dict(n=len(x),jetons=x.pid.nunique(),moy=100*m,et=100*se,bas=100*(m-2.24*se),med=100*x[col].median(),gagn=100*(x[col]>0).mean(),sans3=100*x[col].sort_values()[:-3].mean(),moins50=100*(x[col]<-.5).mean())
E={'S1':t[t.S1],'S2':t[t.S2],'Témoin':t}
pd.set_option('display.width',250)
print(pd.DataFrame({k:res(x) for k,x in E.items()}).T.round(2).to_string())
print(pd.DataFrame({f'{k} {s}':res(x,s) for k,x in E.items() for s in('n5','n60','brut')}).T.round(2).to_string())
print(pd.DataFrame({k:100*x.groupby('tour').n20.mean() for k,x in E.items()}).round(1).T.to_string());print(pd.DataFrame({k:x.groupby('tour').size() for k,x in E.items()}).T.to_string())
print(pd.DataFrame(W,columns='tour règle n gain_avant_méd copie_avant_moy gain_après_méd nb_gagnants_après actifs'.split()).round(2).to_string())
