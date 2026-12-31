"""Contrôle indépendant : prix relus en SQL dans les fichiers d'origine, frais recalculés à la main. Usage : controle.py DOSSIER"""
import duckdb,sys,pandas as pd,numpy as np
D=sys.argv[1];c=duckdb.connect();t=pd.read_parquet(D+'/trades.parquet')
s=pd.concat([g.sample(60,random_state=3) for _,g in t.groupby('r')]).reset_index(drop=True);s['i']=s.index;c.register('s',s[['i','p','z','fin']].rename(columns={'p':'pid'}))
r=c.sql(f"""select i,arg_max(c,(x.s,f)) filter(x.s<=z+1) a,arg_max(c,(x.s,f)) filter(x.s<=fin) v from s join '{D}/pools.parquet' q using(pid) join (select *,filename f from read_parquet('{D}/c/*.parquet',filename=true)) x on x.p=q.p and x.s<=fin group by i order by i""").df()
print(len(r),'trades relus, écart max du brut',float((r.v/r.a-1-s.brut).abs().max()),'; achat',float((r.a/s.e-1).abs().max()))
F=[(98240,.003),(49120,.0055),(19650,.0085),(9820,.0095),(4420,.01),(2460,.011),(1470,.0115),(420,.012),(0,.0125)];fr=lambda m:next(f for a,f in F if m>=a)
N=[]
for a,v in zip(r.a,r.v):
    n=.132/(1+fr(a*1e9)+.005);k=n/(a*(1+n/(16.4*a*1e9)**.5)*1.01);b=k*v;b=b/(1+b/(16.4*v*1e9)**.5)*.99;N.append(max(0,b*(1-fr(v*1e9)-.005)-.0005)/.1325-1)
print('écart max du net',float(np.abs(np.array(N)-s.net).max()))
for u,g in t.groupby('r'):
    w=g[g.mot==1];l=g[g.mot==0];print(u,'gagnant moyen brut',round(100*w.brut.mean(),1),'perdant moyen brut',round(100*l.brut.mean(),1),'coût moyen',round(100*(g.brut-g.net).mean(),2),'écart au témoin',round(100*(g.net-g.tem).mean(),2),'+-',round(100*(g.net-g.tem).std()/len(g)**.5,2))
