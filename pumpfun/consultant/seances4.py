# Lot 4 : séances avec portefeuilles notés sur leur passé. python3 seances4.py sel | exam
import duckdb,json,sys,random,datetime as dt,numpy as np,pandas as pd
W='/root/w/';ex=sys.argv[1]=='exam';U=dt.timezone.utc;J=86400000
a,nb,hs,R=(dt.datetime(2026,8,20,tzinfo=U),12,(0,5,10,15,20),random.Random(44)) if ex else (dt.datetime(2026,9,1,tzinfo=U),37,(2,10,18),random.Random(20270104))
T=[int((a+dt.timedelta(days=d,hours=h+(0 if ex else R.randint(0,1)))).timestamp()) for d in range(nb) for h in hs]
c=duckdb.connect(W+'p.db',read_only=True);c.execute("set memory_limit='11GB'")
c.execute("create temp table ne as select pid,min(mn) d from m1 group by pid");G=dict(c.execute("select mn,count(*) from m1 group by mn").fetchall());DEB=min(G)
c.execute(f"create temp table g as select wid,(t1+20000)//{J} j,count(*) n,sum(least(n20,1)) s from '{W}ep.parquet' where a20*1e9>=1000 group by all")
S=[];jn=None
for t in T:
    q=t//60
    if sum(G.get(q+k,0)<5 for k in range(-60,246))>5: print('écartée',t);continue
    if t//86400!=jn:
        jn=t//86400;c.execute("create or replace temp table no as select wid,sum(n) n,sum(s)/(sum(n)+20) s from g where j<? group by wid having sum(n)>=15",[jn])
    L=c.execute("""with z as (select pid,(mn-?)//5 g,sum(v) v,arg_max(c,mn) c from m1 where mn>=? and mn<? group by all)
      select pid,sum(v) v,stddev_pop(v)/avg(v) cv,count(*) k from z join ne using(pid) where d<=? group by all having sum(v)>=50 and arg_max(c,g)*1e9>=1000""",[q-60,q-60,q,q-60]).fetchall()
    K={x[0]:x[1] for x in L if not(x[2]<.35 and x[3]==12)}
    d=c.execute("select pid,wid,ts,b,q,k,n,s from t left join no using(wid) where pid in (select unnest(?)) and ts>=? and ts<?",[list(K),t*1000-J,t*1000]).df()
    h=d[d.ts>=t*1000-3600000];I={}
    for p,x in h.groupby('pid'):
        A=x[x.b];V=x[~x.b];qa=A.q.sum();qv=V.q.sum();f=lambda y,z,cond:float(y.q[cond(y)].sum()/z) if z>0 else 0.
        na=A[A.s.notna()];g24=d[d.pid==p];ga=g24[g24.b].groupby('wid').k.sum().nlargest(10);gv=g24[(~g24.b)&g24.wid.isin(ga.index)].k.sum()
        I[p]=dict(na=int(A.wid.nunique()),nv=int(V.wid.nunique()),ga=float(A.groupby('wid').q.sum().max()/qa) if qa else 0,gv=float(V.groupby('wid').q.sum().max()/qv) if qv else 0,
          ab=f(A,qa,lambda y:y.s>0),am=f(A,qa,lambda y:y.s<-.1),ai=f(A,qa,lambda y:y.s.isna()),vb=f(V,qv,lambda y:y.s>0),vm=f(V,qv,lambda y:y.s<-.1),nbon=int(A.wid[A.s>0].nunique()),nnot=int(na.wid.nunique()),
          moy=float((na.q*na.s).sum()/na.q.sum()) if len(na) else None,rob=f(A,qa,lambda y:y.n>500),rev=float(gv/ga.sum()) if len(ga) else 0,nb=len(x),ach=float(qa/(qa+qv)))
    r=random.Random(t);P=sorted(K,key=lambda p:(-K[p],p));C=P[:2];C+=sorted((p for p in P[2:] if I[p]['nnot']>=3),key=lambda p:(-I[p]['moy'],p))[:2];b=sorted(set(P)-set(C));C+=r.sample(b,min(6-len(C),len(b)));r.shuffle(C);o=[]
    for p in C:
        B=c.execute("select mn-?,o,h,l,c,v from m1 where pid=? and mn>=? and mn<=? order by mn",[q,p,q-1500,q+250]).fetchall();e=c.execute("select d from ne where pid=?",[p]).fetchall()[0][0]
        o.append(dict(pid=int(p),age_min=q-e,vieux=e<=DEB+120,ach=I[p]['ach'],nb=I[p]['nb'],w=I[p],b=B))
    S.append(dict(t=t,n=len(K),C=o))
json.dump(S,open(W+('ex4.json' if ex else 's4.json'),'w'));print(len(S),{len(s['C']) for s in S},[s['n'] for s in S][:30])
