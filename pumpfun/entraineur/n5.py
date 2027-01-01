# Part des échanges < 0,001 SOL (non comptés à l'entraînement) et juge sans nombre d'échanges
import sys;sys.argv=['x','rien'];sys.path.insert(0,'/root/w/src')
import part,json,duckdb,pandas as pd,numpy as np,m1
S='So11111111111111111111111111111111111111112';f=[x['path'] for x in json.load(open('k.json')) if '/swap/swap_20260922T0319' in x['path'] or ('/swap/' in x['path'] and '20260922T0319' in x['path'])][0]
part.prend(f,'block_time slot tx_index dex trader pool input_mint output_mint input_amount output_amount'.split(),'d/n.parquet')
c=duckdb.connect();c.execute("set memory_limit='6GB'");c.execute("attach 'p.db' as p (read_only)")
d=m1.d;c.register('s',d[['pid','t','n5','achn5','mc']])
r=c.sql(f"""with t as (select pid,epoch_ms(block_time) ts,input_mint='{S}' b,(case when input_mint='{S}' then input_amount else output_amount end)/1e9 q from 'd/n.parquet' x join p.pools on pools.p=x.pool where dex='pumpswap' and (input_mint='{S}' or output_mint='{S}')),
 l as (select min(ts) a,max(ts) z from t) select s.pid,s.t,any_value(n5) n5,any_value(achn5) ach,count(*) n,avg(b::int) achv,avg((q<.001)::int) petit from s join t on t.pid=s.pid and t.ts<=s.t and t.ts>s.t-300000,l where s.t>a+300000 and s.t<z group by 1,2""").df()
print(len(r),'rapport tous/gardés',(r.n/r.n5).quantile([.1,.25,.5,.75,.9,.99]).round(2).to_dict(),'part achats écart',(r.achv-r.ach).quantile([.05,.5,.95]).round(3).to_dict())
L='r5 v5 r60 v60 r1440 v1440 mc age n5 achn5 heure'.split();L2=[x for x in L if x not in('n5','achn5')]
d3=d.merge(r[['pid','t','n','achv']],on=['pid','t'])
# juge actuel (appris avant) sur les comptes complets, même situations
F=m1.D0+28*m1.J;a=d[d.t<F-3*m1.J-3*m1.H];v=d[(d.t>=F-3*m1.J)&(d.t<F-3*m1.H)];m=m1.appr(a,a.n60.clip(upper=1),L);s=np.quantile(m.predict(v[L].astype('float32')),[.1,.25])
p=m.predict(d3[L].astype('float32'));q=m.predict(d3.assign(n5=d3.n,achn5=d3.achv)[L].astype('float32'))
for i,w in((0,'rug probable'),(1,'refusé')): print(w,'entraînement',(p<s[i]).mean().round(3),'direct',(q<s[i]).mean().round(3),'avis différent',((p<s[i])!=(q<s[i])).mean().round(3))
for nom,X in(('avec nombre',L),('sans nombre',L2)):
    Q=pd.concat([m1.semaine(m1.D0+i*7*m1.J,'60',X)[0] for i in(3,4,5)]);R=Q.rang
    print(nom,{k:(len(y),round(100*(y.b60<-.5).mean(),1),round(100*y.n60.mean(),1)) for k,y in(('10% pires',Q[R>.9]),('25% pires',Q[R>.75]),('gardés',Q[R<=.75]))})
