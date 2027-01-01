import duckdb,numpy as np,time,bisect,collections
from moteur import *
W='/root/w/';T0=time.time();c=duckdb.connect(W+'p.db',read_only=True);c.execute("set memory_limit='11GB'")
c.execute("create temp table ne as select pid,min(mn) d from m1 group by pid");G=dict(c.execute("select mn,count(*) from m1 group by mn").fetchall());lo=min(G);tr=np.r_[0,np.cumsum([G.get(lo+i,0)<5 for i in range(max(G)-lo+400)])]
K=c.execute(f"select mint,min(ts) ts,regexp_replace(lower(any_value(token_name)),'[^\\p{{L}}\\p{{N}}]','','g') kn,regexp_replace(lower(any_value(symbol)),'[^\\p{{L}}\\p{{N}}]','','g') ks from '{W}cr/create_*.parquet' group by mint order by ts").fetchall()
H=collections.defaultdict(list);inf={}
for m,ts,a,b in K:
    inf[m]=(a,b)
    for k in {('n',a),('s',b)}:
        if k[1]: H[k].append((ts,m))
def cop(m,t):
    a,b=inf[m];s=set()
    for k in (('n',a),('s',b)):
        if k[1]: L=H[k];s.update(x[1] for x in L[bisect.bisect(L,(t-86400000,'')):bisect.bisect(L,(t,''))])
    return len(s)
A=1788220800//60;Z=1791417600//60-250
D=c.execute("select pid,m,d,mn,h,l,c,v from m1 join ne using(pid) join pools using(pid) where d between ? and ? and mn<=d+620 order by pid,mn",[A-360,Z]).fetchnumpy();p=D['pid'];cut=np.r_[0,np.flatnonzero(p[1:]!=p[:-1])+1,len(p)];X=[]
for a,b in zip(cut[:-1],cut[1:]):
    d=int(D['d'][a]);m=D['m'][a]
    if m not in inf: continue
    mn=D['mn'][a:b];h=D['h'][a:b];cl=D['c'][a:b];v=D['v'][a:b]
    if v.sum()<50: continue
    for q in range(max(A,(d+10+4)//5*5),min(Z,d+361),5):
        i=np.searchsorted(mn,q);k=np.searchsorted(mn,q-15)
        if v[k:i].sum()<50 or cl[i-1]*1e9<1000 or cl[i-1]<.9*h[:i].max(): continue
        f=np.searchsorted(mn,q-5);g=np.searchsorted(mn,q-30);av=min(25,q-5-d)
        if v[f:i].sum()<1.5*v[g:f].sum()/max(av,1)*5: continue
        if q-d>=60:
            y=np.searchsorted(mn,q-60);u=np.bincount((mn[y:i]-(q-60))//5,v[y:i],12)
            if u.std()/u.mean()<.35: continue
        if tr[q-lo+246]-tr[q-lo-60]>5: continue
        X.append((int(p[a]),q,m,a,a+i,b))
print(len(X),'moments',round(time.time()-T0),flush=True)
c.register('xx',__import__('pandas').DataFrame([(x[0],x[1]) for x in X],columns=['pid','q']))
g=dict(((a,b),s) for a,b,s in c.execute("select pid,q,max(s)/sum(s) from (select x.pid,x.q,t.wid,sum(t.q) s from xx x join t on t.pid=x.pid and t.b and t.ts>=(x.q-60)*60000 and t.ts<x.q*60000 group by all) group by all").fetchall())
print('acheteurs',round(time.time()-T0),flush=True)
for nom,f in (('hype, 20 copies ou plus',lambda n:n>=20),('témoin, moins de 20',lambda n:n<20)):
    R=[];lib={}
    for pid,q,m,a,i,b in X:
        if q<lib.get(pid,0) or g.get((pid,q),1)>.2 or not f(cop(m,q*60000)): continue
        C=dict(b=[(int(D['mn'][z]-q),0,D['h'][z],D['l'][z],D['c'][z],D['v'][z]) for z in range(i-1,b) if D['mn'][z]<q+250]);r,mo,mi,br=trade(C,8,.3,.45,45);R.append((q,pid,r/8-1,br));lib[pid]=q+mi+60
    x=np.array([r[2] for r in R]);j=np.array([r[0]//1440 for r in R]);et=sum((x[j==d]-x.mean()).sum()**2 for d in set(j))**.5/len(x)
    print(nom,':',len(x),'trades,',len({r[1] for r in R}),f'jetons ; net {x.mean()*100:+.1f} % (et {et*100:.1f}) ; brut {np.mean([r[3] for r in R])*100:+.1f} % ; sans 3 meilleurs {np.sort(x)[:-3].mean()*100:+.1f} % ; gagnants {(x>0).mean()*100:.0f} % ; moitiés {x[j<np.median(j)].mean()*100:+.1f} / {x[j>=np.median(j)].mean()*100:+.1f}',round(time.time()-T0),flush=True)
