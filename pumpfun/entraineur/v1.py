# Contrôles : prix relus en SQL, retards, autres graines, fuite du futur, concentration
import sys;sys.argv=['x','rien'];sys.path.insert(0,'/root/w/src')
import duckdb,pandas as pd,numpy as np
from f1 import net
D='/root/w/data/';J=86400000
E=pd.read_parquet(D+'examen.parquet')
s=E[E.rang<=.003].sort_values('t');f={};o=[]
for i,p,t in zip(s.index,s.pid,s.t):
    if t>=f.get(p,0): o.append(i);f[p]=t+940000
s=s.loc[o].reset_index(drop=True);s['i']=s.index;s.to_parquet(D+'trades.parquet')
c=duckdb.connect(D+'p.db',read_only=True);c.execute("set memory_limit='5GB'");c.register('s',s[['i','pid','t']])
x=c.sql("select i,t.ts-s.t dt,b,q,k,slot,ix,t.ts,wid from t join s using(pid) where t.ts between s.t-600000 and s.t+1300000 order by i,t.ts,slot,ix").df();x['px']=x.q/x.k
def a(h,col='px',b=None,mode='avant'):
    y=x if b is None else x[x.b==b]
    return (y[y.dt<=h].groupby('i')[col].last() if mode=='avant' else y[y.dt>h].groupby('i')[col].first()).reindex(s.i)
print('écart prix refait',((a(20000)/s.p0-1).abs()).describe()[['50%','max']].round(4).to_dict(),((a(940000)/s.p15-1).abs()).describe()[['50%','max']].round(4).to_dict())
def r(v):
    v=pd.Series(v).fillna(-1);e=(v-v.mean()).groupby(s.t//J).sum();return f'{100*v.mean():.1f} % (et {100*np.sqrt((e**2).sum()*len(e)/(len(e)-1))/len(v):.1f}, méd {100*v.median():.1f})'
print('tel quel',r(s.n15))
for d in(2,5,10,20,30,45,60): print('retard',d,r(net(a(d*1000).values,a(900000+2*d*1000).fillna(0).values)))
print('pire exécution : achat au prix du PROCHAIN achat réel, vente au prochain vendeur réel',r(net(a(20000,b=True,mode='après').values,a(940000,b=False,mode='après').fillna(a(940000)).values)))
g=x[(x.dt>900000)].groupby('i').size();print('sans échange après 15 min',int((~s.i.isin(g.index)).sum()))
print('taille',s.mc.describe().round(0).to_dict(),'âge min',s.age.median(),'k_duree',s.k_duree.median(),'acheteurs courbe',s.k_acheteurs.median(),'r60',s.r60.median(),'acheteurs 60min',s.ach60.median(),'v5',s.v5.median())
j=s.groupby(s.t//J).n15.agg(['size','sum','mean']);print(j.round(2).T.to_string());print('sans les 3 meilleurs jours',s[~(s.t//J).isin(j['sum'].nlargest(3).index)].n15.mean())
print('gains',s.n15.quantile([.05,.25,.5,.75,.95,1]).round(3).to_dict())
