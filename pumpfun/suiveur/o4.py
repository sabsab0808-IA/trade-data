import pandas as pd,numpy as np,duckdb
A={'DuQabFqdC9eeBULVa7TTdZYxe8vK8ct5DZr4Xcf7docy':'Orangie','26kZ9rg8Y5pd4j1tdT4cbT8BQRu5uDbXkaVs3L5QasHy':'Orangie bis','86ptJzFfnddR1MxhHrfzs1aoUSn8uA6jL6LCMxRx7NgR':'O3','96sErVjEN7LNJ6Uvj63bdRWZxNuBngj56fnT9biHLKBf':'O4','2fg5QD1eD7rzNNCsvnhmXFm5hqNgwTTG8p7kQ6f3rx6f':'Cupsey 1','suqh5sHtr8HyJ7q8scBimULPkPpA557prMG47xCHQfK':'Cupsey 2','8deJ9xeUvXSJwicYptA9mHsU2rN2pDx37KWzkDkEXhU6':'Cooker'}
c=duckdb.connect('/tmp/w/p.db',read_only=True);c.execute("set memory_limit='5GB';set temp_directory='/tmp/w/d/tmp'")
c.execute("create temp table wm(w varchar,qui varchar)");c.executemany("insert into wm values(?,?)",list(A.items()))
c.execute("create temp table wi as select wid,qui,w from wal join wm using(w)")
c.execute("create temp table tp as select m,ts,slot,ix,b,q,k,qui,false cv from t join wi using(wid) join (select pid::int pid,m from pools) using(pid)")
c.execute("create temp table tc as select m,ts,slot,ix,b,q,k,qui,true cv from '/tmp/w/cb/*.parquet' x join wm using(w)")
c.execute("create temp table mm as select m,(row_number() over())::int i from (select m from tp union select m from tc)")
e=c.sql("select * from tp union all select * from tc order by qui,m,ts,slot,ix").df();print(e.groupby(['qui','cv','b']).size().unstack().to_string())
c.execute("create or replace temp table pr as select i,ts,b,q,k,false cv,slot,ix from t join (select pid::int pid,i from pools join mm using(m)) using(pid) union all select i,ts,b,q::float,k,true,slot,ix from '/tmp/w/cb/*.parquet' join mm using(m)")
P=c.sql("select i,ts,b,q,k,cv from pr order by i,ts,slot,ix").fetchnumpy();c.execute("drop table pr")
cat=dict(c.sql("select m,i from mm").fetchall());K=(P['i'].astype(np.int64)<<41)+P['ts'].astype(np.int64);print('prix',len(K))
class Q: pass
o=Q();o.b=np.asarray(P['b']);o.q=P['q'];o.k=P['k'];o.cv=np.asarray(P['cv']);P=o
mid=(P.q/P.k)*np.where(P.b,1/1.0065,1.0065);cc=lambda cv:np.where(cv,32.19,16.4)
x=np.minimum(P.q/np.sqrt(cc(P.cv)*mid*1e9),.9);mid=(mid*np.where(P.b,1+x,1-x)).astype(np.float64);CV=P.cv;del x,P,o
J=86400000;O=[]
for (qui,m),g in e.groupby(['qui','m'],sort=False):
    o=False;last=None
    for ts,b,q,k,cv in zip(g.ts,g.b,g.q,g.k,g.cv):
        if o and ts>t0+J: O.append((qui,m,t0,t0+J,q0,c0,0));o=False
        if o:
            if b: B+=k
            else:
                Z+=k
                if Z>=.5*B: O.append((qui,m,t0,ts,q0,c0,1));o=False
        elif b and q>=.05: o=True;t0=ts;B=k;Z=0;q0=q;c0=cv
    if o: O.append((qui,m,t0,t0+J,q0,c0,0))
d=pd.DataFrame(O,columns='qui m t0 t1 q courbe vendu'.split());d=d[d.t0>=1786233600000].copy()
F=[(98240,.3),(49120,.55),(19650,.85),(9820,.95),(4420,1),(2460,1.1),(1470,1.15),(420,1.2),(0,1.25)]
fee=lambda mc,cv:np.where(cv,.0125,np.select([mc>=s for s,_ in F],[x/100 for _,x in F],.0125))
def px(m,t): j=np.searchsorted(K,(m.map(cat).values.astype(np.int64)<<41)+t.values,side='right')-1;return mid[j],CV[j]
def cout(p0,v0,p1,v1,M=8*1.06/64):
    R=np.sqrt(cc(v0)*p0*1e9);x=(M-.0005)/(1+fee(p0*1e9,v0)+.005);k=(R/p0)*x/(R+x)/1.01
    R=np.sqrt(cc(v1)*p1*1e9);y=R*k/(R/p1+k)*.99;return np.maximum(0,y*(1-fee(p1*1e9,v1)-.005)-.0005)/M-1
for s in(0,5,20,60):
    a,va=px(d.m,d.t0+s*1000);v,vv=px(d.m,d.t1+s*1000);d[f'n{s}']=cout(a,va,v,vv)
    if s==20: d['brut']=v/a-1
    if s==0: d['a0']=a
    if s==20: d['hausse20']=a/d.a0-1
d['dur']=(d.t1-d.t0)/6e4
def res(x,col='n20'):
    if len(x)<5: return {'n':len(x)}
    m=x[col].mean();r=(x[col]-m).groupby(x.m).sum();se=np.sqrt((r**2).sum()*len(r)/(len(r)-1))/len(x)
    return dict(n=len(x),jetons=x.m.nunique(),courbe=100*x.courbe.mean(),moy=100*m,et=100*se,bas=100*(m-2.5*se),med=100*x[col].median(),gagn=100*(x[col]>0).mean(),sans3=100*x[col].sort_values()[:-3].mean(),moins50=100*(x[col]<-.5).mean(),brut=100*x.brut.mean(),n0=100*x.n0.mean(),n5=100*x.n5.mean(),n60=100*x.n60.mean(),dur=x.dur.median(),h20=100*x.hausse20.median())
pd.set_option('display.width',260)
print(pd.DataFrame({'TOUS':res(d),**{k:res(x) for k,x in d.groupby('qui')},'courbe':res(d[d.courbe]),'pool':res(d[~d.courbe])}).T.round(2).to_string())
g=c.sql("""with x as (select qui,m,sum(case when b then -q else q end) g,sum(case when b then k else 0 end) kb,sum(case when b then 0 else k end) ks,sum(case when b then q else 0 end) a from (select * from tp union all select * from tc) group by 1,2)
 select qui,ks>kb*1.01 hors,count(*) n,sum(g)::int gain,sum(a)::int achats,avg((g>0)::int) gagn from x group by 1,2 order by 1,2""").df();print(g.to_string())
