import duckdb,json,numpy as np,sys
from pda import pool_officiel
from moteur import *
W='/root/w/';A=29803680*0+int(1788220800//60);Z=int(1791417600//60)-250  # 01/09 et 08/10/2026 UTC
c=duckdb.connect();c.execute("set memory_limit='10GB'")
c.execute(f"create table m as select m,p,mn,max(h) h,min(l) l,coalesce(arg_max(c,s1),(max(h)+min(l))/2) c,sum(v) v from '{W}k/*.parquet' group by all")
P=c.execute("select m,p from (select m,p,mn//60 g,sum(v) v from m group by all) group by all having max(v)>=700").fetchall();P=[x for x in P if pool_officiel(x[0])==x[1]]
c.execute("create table q as select * from m where p in (select unnest(?))",[[x[1] for x in P]])
mk=dict(c.execute("select mn,count(*) from m group by mn").fetchall());lo=min(mk);n=max(mk)-lo+300
trou=np.array([mk.get(lo+i,0)<5 for i in range(n)]);ct=np.r_[0,np.cumsum(trou)]
R=[];D=c.execute("select p,mn,h,l,c,v from q order by p,mn").fetchnumpy();ps=D['p'];cut=np.r_[0,np.flatnonzero(ps[1:]!=ps[:-1])+1,len(ps)]
roul=lambda x,w,f:f(np.lib.stride_tricks.sliding_window_view(x,w),axis=1)
for a,b in zip(cut[:-1],cut[1:]):
    a=int(a);b=int(b);i=(D['mn'][a:b]-lo).astype(int);d0=i[0];N=i[-1]-d0+260;k=i-d0
    C=np.full(N,np.nan);C[k]=D['c'][a:b];ix=np.maximum.accumulate(np.where(np.isnan(C),0,np.arange(N)));C=C[ix];H=C.copy();L=C.copy();H[k]=np.maximum(D['h'][a:b],C[k]);L[k]=np.minimum(D['l'][a:b],C[k]);V=np.zeros(N);V[k]=D['v'][a:b];cv=np.r_[0,np.cumsum(V)]
    libre=0;dep=max(360,A-lo-d0);dep+=(-(dep+d0+lo))%5
    for t in range(dep,min(N-250,Z-lo-d0),5):   # données connues : minutes < t
        if t<libre or cv[t]-cv[t-60]<1000: continue
        p=C[t-1]
        if p*1e9<1000 or p>.4*H[max(0,t-1440):t].max(): continue
        w=C[t-60:t]
        if w.max()>1.25*w.min(): continue
        g=np.diff(cv[t-60:t+1:5])
        if g.std()/g.mean()<.35 or ct[t+d0+246]-ct[t+d0-60]>5: continue
        M=[(H[x],L[x],C[x]) for x in range(t,t+246)];r,mo,mi,_=trade(None,8,.2,.55,240,None,M);R.append((lo+d0+t,ps[a],r/8-1,mo));libre=t+mi+60
x=np.array([r[2] for r in R]);j=np.array([r[0]//1440 for r in R]);et=sum((x[j==d]-x.mean()).sum()**2 for d in set(j))**.5/len(x)
print(len(P),'pools ;',len(x),'trades sur',len({r[1] for r in R}),f'jetons ; net {x.mean()*100:+.1f} % (erreur type par jour {et*100:.1f}) ; sans 3 meilleurs {np.sort(x)[:-3].mean()*100:+.1f} % ; gagnants {(x>0).mean()*100:.0f} % ; objectifs {sum(r[3]=="objectif" for r in R)} ; stops {sum(r[3]=="stop" for r in R)} ; moitiés {x[j<np.median(j)].mean()*100:+.1f} / {x[j>=np.median(j)].mean()*100:+.1f}')
