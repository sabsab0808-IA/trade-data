# S8 (PROTOCOLE_PETITS.md). À lancer dans le dossier de données (p.db, ep.parquet, key.npy, mid.npy, e1.py).
import duckdb,numpy as np,pandas as pd,sys
L=pd.read_csv(sys.argv[1]).wallet.tolist();ms=lambda s:int(pd.Timestamp(s).timestamp()*1000);C0=ms('2026-10-05')
W=duckdb.connect('p.db',read_only=True);W.execute("set memory_limit='6GB'");W.register('l',pd.DataFrame({'w':L}))
ids=W.sql("select w,wid from wal semi join l using(w)").df();print('wallets dans les données',len(ids))
c=duckdb.connect();c.execute("set memory_limit='6GB'");c.register('ids',ids)
d=c.sql(f"select w,wid,pid,t0,t1,vendu,q from 'ep.parquet' join ids using(wid) where t0>={ms('2026-08-09')} and t0<{C0-86400000-600000}").df()
key=np.load('key.npy',mmap_mode='r');mid=np.load('mid.npy',mmap_mode='r')
s=open('e1.py').read();exec(s[s.index("def prix"):s.index("D=[]")])
d=d.sort_values(['pid','t0']).reset_index(drop=True);M=4*1.06/64
for x in(1,2,5):
    a=prix(d.pid.values,d.t0.values+x*1000).astype(float);v=prix(d.pid.values,d.t1.values+x*1000).astype(float);d[f'n{x}']=cout(a,v,M);d[f'mc{x}']=a*1e9;d[f'b{x}']=v/a-1
d['j']=d.t0//86400000
def et(x,k):
    r=(x.n2-x.n2.mean()).groupby(x[k]).sum();return np.sqrt((r**2).sum()*len(r)/max(1,len(r)-1))/len(x)
def res(x):
    if len(x)<5:return dict(n=len(x))
    return dict(n=len(x),wallets=x.w.nunique(),jetons=x.pid.nunique(),jours=x.j.nunique(),net=round(100*x.n2.mean(),2),et=round(100*max(et(x,'pid'),et(x,'j')),2),gagn=round(100*(x.n2>0).mean()),sans3=round(100*x.n2.sort_values()[:-3].mean(),2),mediane=round(100*x.n2.median(),2),brut=round(100*x.b2.mean(),2),net1s=round(100*x.n1.mean(),2),net5s=round(100*x.n5.mean(),2),par_wallet=round(100*x.groupby('w').n2.mean().mean(),2),duree_min=round(((x.t1-x.t0)/6e4).median(),1))
print('copies',len(d),'wallets avec copies',d.w.nunique(),'non finis',int((~np.isfinite(d.n2)).sum()))
P=d[d.mc2<1000];G=d[d.mc2>=1000]
for n,x in(('S8 sous 1000',P),('repère 1000+',G)):
    print(n,res(x));t=x.w.value_counts()
    if len(t):print('   sans le plus copié',t.index[0][:6],int(t.iloc[0]),res(x[x.w!=t.index[0]]))
print('capitalisation S8',P.mc2.describe().round().to_dict())
