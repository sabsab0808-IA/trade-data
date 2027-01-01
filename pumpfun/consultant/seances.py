# Tire les heures de séance et prépare les situations. python3 seances.py a | b
import random,json,sys,datetime as dt,os
J0=dt.datetime(2026,9,1,tzinfo=dt.timezone.utc);R=random.Random(20270101)
T=[int((J0+dt.timedelta(days=d,hours=R.randint(7,22))).timestamp()) for d in range(121)]   # 01/09 au 30/12
FA=int(dt.datetime(2026,10,8,tzinfo=dt.timezone.utc).timestamp());W='/root/w/'
def choix(L,t):            # L : [(mint,pool,vol1h)], passé seulement
    r=random.Random(t);L=sorted(L,key=lambda x:(-x[2],x[0]));a=L[:3];b=sorted(L[3:]);a+=r.sample(b,min(3,len(b)));r.shuffle(a);return a
if __name__=='__main__' and sys.argv[1]=='a':
    import duckdb;from pda import pool_officiel
    c=duckdb.connect();c.execute("set memory_limit='10GB';set threads=4")
    c.execute(f"create table m as select m,p,mn,coalesce(arg_min(o,s0),(max(h)+min(l))/2) o,max(h) h,min(l) l,coalesce(arg_max(c,s1),(max(h)+min(l))/2) c,sum(v) v from '{W}k/*.parquet' group by all")
    c.execute("create table ne as select p,min(mn) n from m group by p")
    S=[];G=dict(c.execute('select mn,count(*) from m group by mn').fetchall())   # séance écartée si le marché entier manque plus de 5 minutes
    for t in [x for x in T if x<FA]:
        q=t//60
        if sum(G.get(q+k,0)<5 for k in range(-60,246))>5: print('écartée',dt.datetime.utcfromtimestamp(t));continue
        L=c.execute("select m,p,sum(v) v,arg_max(c,mn) c,max(mn) z from m join ne using(p) where mn>=? and mn<? and n<=? group by all having sum(v)>=50 and arg_max(c,mn)*1e9>=1000 order by v desc",[q-60,q,q-60]).fetchall()
        L=[x for x in L if pool_officiel(x[0])==x[1]];C=[]
        for m,p,v in choix([x[:3] for x in L],t):
            b=c.execute("select mn-?,o,h,l,c,v from m where p=? and mn>=? and mn<=? order by mn",[q,p,q-1500,q+250]).fetchall()
            C.append(dict(m=m,p=p,age_min=q-c.execute("select n from ne where p=?",[p]).fetchone()[0],b=b))
        S.append(dict(t=t,n=len(L),C=C))
    json.dump(S,open(W+'sa.json','w'));print(len(S),[s['n'] for s in S])
    u=FA//60
    U=c.execute("select m,p,sum(v) v,min(n) n from m join ne using(p) where mn>=? and mn<? group by m,p having sum(v)>=300 and arg_max(c,mn)*1e9>=1000 order by v desc",[u-1440,u]).fetchall()
    U=[x for x in U if pool_officiel(x[0])==x[1]];json.dump(U,open(W+'ub.json','w'));print('univers B',len(U))
