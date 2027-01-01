import duckdb,numpy as np,time
from moteur import *
W='/root/w/';J=86400000;T0=time.time();c=duckdb.connect(W+'p.db',read_only=True);c.execute("set memory_limit='11GB'")
c.execute(f"create temp table g as select wid,(t1+20000)//{J} j,count(*) n,sum(least(n20,1)) s from '{W}ep.parquet' where a20*1e9>=1000 group by all")
c.execute("create temp table ne as select pid,min(mn) d from m1 group by pid");G=dict(c.execute("select mn,count(*) from m1 group by mn").fetchall());lo=min(G);tr=np.r_[0,np.cumsum([G.get(lo+i,0)<5 for i in range(max(G)-lo+400)])]
D0=1788220800000//J;X=[]
for j in range(D0,D0+37):
    a=j*1440
    c.execute("create or replace temp table no as select wid from g where j<? group by wid having sum(n)>=15 and sum(s)>0",[j])
    X+=c.execute("""with b as (select pid,wid,b,q,ts//60000 mn from t semi join no using(wid) where ts>=? and ts<?),
      e as (select pid,wid,b,q,unnest(range((mn//5+1)*5,(mn//5+1)*5+60,5)) q5 from b),
      f as (select pid,q5,count(distinct wid) filter(b) n,sum(q) filter(b) qa,coalesce(sum(q) filter(not b),0) qv from e where q5>=? and q5<? group by all having n>=10 and qa>=2*qv)
      select pid,q5,n from f join ne using(pid) where d<=q5-60 order by q5""",[j*J-3600000,(j+1)*J,a,a+1440]).fetchall()
print(len(X),'moments avec 10 bons acheteurs',round(time.time()-T0),flush=True)
B={}
for p in {x[0] for x in X}: B[p]=c.execute("select mn,o,h,l,c,v from m1 where pid=? order by mn",[p]).fetchnumpy()
lib={};R=[];fin=1791417600//60-250
for p,q,n in sorted(X,key=lambda x:x[1]):
    if q<lib.get(p,0) or q>fin: continue
    b=B[p];m=b['mn'];i=np.searchsorted(m,q);k=np.searchsorted(m,q-60);z=np.searchsorted(m,q-15)
    if i==0 or z==0: continue
    v=b['v'][k:i];px=b['c'][i-1]
    if v.sum()<50 or px*1e9<1000: continue
    u=np.bincount((m[k:i]-(q-60))//5,v,12)
    if u.std()/u.mean()<.35: continue
    if px<1.1*b['c'][z-1] or u[9:].sum()<2*u[:9].sum()/3 or tr[q-lo+246]-tr[q-lo-60]>5: continue
    e=np.searchsorted(m,q+250);C=dict(b=[(int(m[x]-q),b['o'][x],b['h'][x],b['l'][x],b['c'][x],b['v'][x]) for x in range(i-1,e)])
    r,mo,mi,br=trade(C,8,.17,.35,30);R.append((q,p,r/8-1,mo,br));lib[p]=q+mi+60
x=np.array([r[2] for r in R]);j=np.array([r[0]//1440 for r in R]);et=sum((x[j==d]-x.mean()).sum()**2 for d in set(j))**.5/len(x)
print(len(x),'trades,',len({r[1] for r in R}),f'jetons ; net {x.mean()*100:+.1f} % (erreur type par jour {et*100:.1f}) ; brut {np.mean([r[4] for r in R])*100:+.1f} % ; sans 3 meilleurs {np.sort(x)[:-3].mean()*100:+.1f} % ; gagnants {(x>0).mean()*100:.0f} % ; moitiés {x[j<np.median(j)].mean()*100:+.1f} / {x[j>=np.median(j)].mean()*100:+.1f} ;',round(time.time()-T0),'s')
