# Lot 2 : trois séances par jour, marché complet, pièges lisses écartés, part d'achats affichée. python3 seances2.py sel | exam
import duckdb,json,sys,random,datetime as dt
from pda import pool_officiel
from seances import choix
W='/root/w/';ex=sys.argv[1]=='exam';U=dt.timezone.utc
a,b=(dt.datetime(2026,8,11,tzinfo=U),21) if ex else (dt.datetime(2026,9,1,tzinfo=U),37);L3=sys.argv[1]=='lot3';R=random.Random(7 if ex else 20270103 if L3 else 20270102)
T=[int((a+dt.timedelta(days=d,hours=h+R.randint(0,2))).timestamp()) for d in range(b) for h in ((4,12,20) if L3 else (0,8,16))]
c=duckdb.connect();c.execute("set memory_limit='10GB'");src=[W+'k/*.parquet']+([W+'k0/*.parquet'] if ex else [])
c.execute("create table m as select m,p,mn,coalesce(arg_min(o,s0),(max(h)+min(l))/2) o,max(h) h,min(l) l,coalesce(arg_max(c,s1),(max(h)+min(l))/2) c,sum(v) v,sum(vb) vb,sum(n) n from read_parquet(?) group by all",[src])
c.execute("create table ne as select p,min(mn) d from m group by p");G=dict(c.execute("select mn,count(*) from m group by mn").fetchall());DEB=min(G);S=[];lis=0;tot=0
for t in T:
    q=t//60
    if sum(G.get(q+k,0)<5 for k in range(-60,246))>5: print('écartée',t);continue
    L=c.execute("""with z as (select m,p,(mn-?)//5 g,sum(v) v,arg_max(c,mn) c from m where mn>=? and mn<? group by all)
      select m,p,sum(v) v,arg_max(c,g) c,stddev_pop(v)/avg(v) cv,count(*) k from z join ne using(p) where d<=? group by all having sum(v)>=50 and arg_max(c,g)*1e9>=1000""",[q-60,q-60,q,q-60]).fetchall()
    L=[x for x in L if pool_officiel(x[0])==x[1]];K=[x for x in L if not(x[4]<.35 and x[5]==12)];tot+=len(L);lis+=len(L)-len(K);C=[]
    for m,p,v in choix([x[:3] for x in K],t):
        B=c.execute("select mn-?,o,h,l,c,v from m where p=? and mn>=? and mn<=? order by mn",[q,p,q-1500,q+250]).fetchall()
        vb,n,vt=c.execute("select sum(vb),sum(n),sum(v) from m where p=? and mn>=? and mn<?",[p,q-60,q]).fetchall()[0];d=c.execute("select d from ne where p=?",[p]).fetchall()[0][0]
        C.append(dict(m=m,p=p,age_min=q-d,vieux=d<=DEB+120,ach=vb/vt,nb=int(n),b=B))
    S.append(dict(t=t,n=len(K),C=C))
json.dump(S,open(W+('ex.json' if ex else 's3.json' if L3 else 's2.json'),'w'));print(len(S),[s['n'] for s in S],'lisses',lis,'/',tot)
