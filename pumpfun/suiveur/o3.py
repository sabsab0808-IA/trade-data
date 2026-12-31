import pandas as pd,numpy as np,duckdb
W={10501139:'Orangie',11228135:'Orangie bis',756203:'Cupsey 1',8985658:'Cupsey 2',8985932:'Cooker'}
d=pd.read_parquet('/tmp/w/ep.parquet',filters=[('wid','in',list(W))]);d['qui']=d.wid.map(W);print('tous',d.groupby('qui').size().to_dict())
d=d[(d.a20*1e9>=1000)&(d.t0>=1786233600000)].copy();d['dur']=(d.t1-d.t0)/6e4
def res(x,col='n20'):
    if len(x)<5: return {'n':len(x)}
    m=x[col].mean();e=(x[col]-m).groupby(x.pid).sum();se=np.sqrt((e**2).sum()*len(e)/(len(e)-1))/len(x)
    return dict(n=len(x),jetons=x.pid.nunique(),moy=100*m,et=100*se,bas=100*(m-2.39*se),med=100*x[col].median(),gagn=100*(x[col]>0).mean(),sans3=100*x[col].sort_values()[:-3].mean(),moins50=100*(x[col]<-.5).mean(),brut=100*x.brut.mean(),n5=100*x.n5.mean(),n60=100*x.n60.mean(),dur=x.dur.median(),mise=x.q.median())
pd.set_option('display.width',250)
print(pd.DataFrame({'TOUS':res(d),**{k:res(x) for k,x in d.groupby('qui')}}).T.round(2).to_string())
d['sem']=pd.to_datetime(d.t0,unit='ms').dt.strftime('%G-S%V');print((100*d.groupby(['sem','qui']).n20.mean()).unstack().round(1).to_string())
c=duckdb.connect()
print(c.sql(f"""with x as (select wid,pid,sum(case when b then -q else q end) g,sum(case when b then k else 0 end) kb,sum(case when b then 0 else k end) ks,sum(case when b then q else 0 end) a from '/tmp/w/tw/*/*.parquet' where wid in {tuple(W)} group by 1,2) select wid,ks>kb*1.01 transferes,count(*) n,sum(g)::int gain,sum(a)::int achats,avg((g>0)::int) from x group by 1,2 order by 1,2""").df().to_string())
