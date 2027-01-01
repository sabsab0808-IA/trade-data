# Lot 5, étape 1 : jetons jeunes éligibles, puis leurs fiches. python3 eligibles5.py sel | exam
import duckdb,json,sys,random,datetime as dt
W='/root/w/';ex=sys.argv[1]=='exam';U=dt.timezone.utc
a,nb,R=(dt.datetime(2026,8,20,tzinfo=U),12,random.Random(55)) if ex else (dt.datetime(2026,9,1,tzinfo=U),37,random.Random(20270105))
T=[int((a+dt.timedelta(days=d,hours=h+R.randint(0,1))).timestamp()) for d in range(nb) for h in (0,14,19)]
c=duckdb.connect(W+'p.db',read_only=True);c.execute("set memory_limit='8GB'")
c.execute("create temp table ne as select pid,min(mn) d from m1 group by pid");G=dict(c.execute("select mn,count(*) from m1 group by mn").fetchall())
c.execute(f"create temp table cr as select mint,min(ts) ts,any_value(creator) w,any_value(token_name) nom,any_value(symbol) sy,any_value(uri) uri,regexp_replace(lower(any_value(token_name)),'[^\\p{{L}}\\p{{N}}]','','g') kn,regexp_replace(lower(any_value(symbol)),'[^\\p{{L}}\\p{{N}}]','','g') ks from '{W}cr/create_*.parquet' group by mint")
S=[]
for t in T:
    q=t//60
    if sum(G.get(q+k,0)<5 for k in range(-60,246))>5: print('écartée',t);continue
    L=c.execute("""with z as (select pid,(mn-?)//5 g,sum(v) v,arg_max(c,mn) c from m1 where mn>=? and mn<? group by all)
      select pid,m,?-d age,sum(v) filter(g>=9) v15,stddev_pop(v)/avg(v) cv,count(*) k,cr.ts,nom,sy,uri,kn,ks,w from z join ne using(pid) join pools using(pid) join cr on mint=m where d<=? and d>=? group by all having sum(v) filter(g>=9)>=50 and arg_max(c,g)*1e9>=1000""",[q-60,q-60,q,q,q-10,q-360]).fetchall()
    E=[]
    for pid,m,age,v,cv,k,ts,nom,sy,uri,kn,ks,w in L:
        if cv<.35 and k==12: continue
        n1,n24,rg=c.execute("select count(*) filter(ts>=?),count(*),count(*) filter(ts<?) from cr where ts>=? and ts<? and ((kn=? and kn<>'') or (ks=? and ks<>''))",[t*1000-3600000,ts,t*1000-86400000,t*1000,kn,ks]).fetchall()[0]
        cc=c.execute("select count(*) from cr where w=? and ts<?",[w,ts]).fetchall()[0][0];E.append(dict(pid=pid,m=m,age=age,v=v,ts=ts,nom=nom,sy=sy,uri=uri,n1=n1,n24=n24,rang=rg+1,crea=cc))
    S.append(dict(t=t,E=E))
json.dump(S,open(W+('e5x.json' if ex else 'e5.json'),'w'));print(len(S),[len(s['E']) for s in S],sum(len(s['E']) for s in S))
