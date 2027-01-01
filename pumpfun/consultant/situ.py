# Situations du consultant automatique. python3 situ.py sel | exam  (exam : fabriqué seulement si la sélection réussit)
import duckdb,numpy as np,pandas as pd,time,bisect,collections,sys
from moteur import *
ex=sys.argv[1]=='exam';W='/root/w/';T0=time.time();J=86400000;c=duckdb.connect(W+'p.db',read_only=True);c.execute(f"set memory_limit='10GB';set temp_directory='{W}d/tmps'")
import datetime as dt;e=lambda m,d:int(dt.datetime(2026,m,d,tzinfo=dt.timezone.utc).timestamp())//60
A,Z=(e(8,20),e(9,1)) if ex else (e(9,1),e(10,8)-250)
c.execute("create temp table ne as select pid,min(mn) d from m1 group by pid");G=dict(c.execute("select mn,count(*) from m1 group by mn").fetchall());lo=min(G);tr=np.r_[0,np.cumsum([G.get(lo+i,0)<5 for i in range(max(G)-lo+400)])]
K=c.execute(f"select mint,min(ts) ts,regexp_replace(lower(any_value(token_name)),'[^\\p{{L}}\\p{{N}}]','','g') kn,regexp_replace(lower(any_value(symbol)),'[^\\p{{L}}\\p{{N}}]','','g') ks,any_value(creator) w from '{W}cr/create_*.parquet' group by mint order by ts").fetchall()
H=collections.defaultdict(list);inf={};cw=collections.Counter()
for m,ts,a,b,w in K:
    inf[m]=(a,b,ts,cw[w]);cw[w]+=1
    for k in {('n',a),('s',b)}:
        if k[1]: H[k].append((ts,m))
def cop(m,t):
    a,b,ts,_=inf[m];s={}
    for k in (('n',a),('s',b)):
        if k[1]: L=H[k];s.update((x[1],x[0]) for x in L[bisect.bisect(L,(t-J,'')):bisect.bisect(L,(t,''))])
    v=list(s.values());return sum(x>=t-3600000 for x in v),len(v),sum(x<ts for x in v)
D=c.execute("select pid,m,d,mn,h,l,c,v from m1 join ne using(pid) join pools using(pid) where d between ? and ? and mn<=d+620 order by pid,mn",[A-360,Z]).fetchnumpy();p=D['pid'];cut=np.r_[0,np.flatnonzero(p[1:]!=p[:-1])+1,len(p)];X=[];S=((.3,.45,45),(.3,.45,15),(.3,1.,45))
for a,b in zip(cut[:-1],cut[1:]):
    d=int(D['d'][a]);m=D['m'][a]
    if m not in inf: continue
    mn=D['mn'][a:b];h=D['h'][a:b];l=D['l'][a:b];cl=D['c'][a:b];v=D['v'][a:b]
    if v.sum()<50: continue
    for q in range(max(A,(d+10+9)//10*10),min(Z,d+361),10):
        i=np.searchsorted(mn,q);at=lambda z:np.searchsorted(mn,q-z);v15=v[at(15):i].sum();px=cl[i-1]
        if v15<50 or px*1e9<1000 or tr[q-lo+246]-tr[q-lo-60]>5: continue
        y=at(60);u=np.bincount(np.maximum(mn[y:i]-(q-60),0)//5,v[y:i],12);n5=min(12,(q-d+4)//5);u5=u[12-n5:];w=np.bincount(mn[at(10):i]-(q-10),v[at(10):i],10)
        R=[px/cl[max(0,at(z)-1)]-1 for z in (1,3,5,10,15,30,60)];lc=np.diff(np.log(np.maximum(cl[at(30):i],1e-15)))
        E=min(b-a,np.searchsorted(mn,q+250));C=dict(b=[(int(mn[z]-q),0,h[z],l[z],cl[z],v[z]) for z in range(i-1,E)]);M=minutes(C)
        n1,n24,rg=cop(m,q*60000);X.append([int(p[a]),q,q-d,px*1e9,v15,v[at(5):i].sum(),v[y:i].sum(),v15/(px*1e9),u5.std()/max(u5.mean(),1e-9),w.std()/max(w.mean(),1e-9),px/h[:i].max()-1,px/l[:i].min(),*R,lc.std() if len(lc) else 0,(lc>0).mean() if len(lc) else 0,lc.min() if len(lc) else 0,n1,n24,rg,inf[m][3],(q*60000-inf[m][2])/60000,(q//60)%24]+[trade(C,8,st,ob,du,None,M)[0]/8-1 for st,ob,du in S]+[trade(C,8,st,ob,du,None,M)[2] for st,ob,du in S])
N='pid q age cap v15 v5 v60 rot cv5 cv1 haut bas r1 r3 r5 r10 r15 r30 r60 vol hausse pire n1 n24 rang crea vie heure'.split();d=pd.DataFrame(X,columns=N+['y0','y1','y2','t0','t1','t2']);print(len(d),d.pid.nunique(),round(time.time()-T0),flush=True)
c.register('xx',d[['pid','q']]);c.execute("create temp table pp as select pid,min(q) a,max(q) z from xx group by pid")
c.execute(f"create temp table g as select wid,j,sum(n) over(partition by wid order by j) n,sum(s) over(partition by wid order by j) s from (select wid,(t1+20000)//{J}+1 j,count(*) n,sum(least(n20,1)) s from '{W}ep.parquet' where a20*1e9>=1000 and t1<{Z}*60000::bigint group by all)")
c.execute(f"create temp table tn as select u.pid,ts//60000 mn,u.wid,b,q,k,case when n>=15 then s/(n+20) end s,n from (select t.*,ts//{J} jj from t join pp using(pid) where ts>=(a-60)*60000 and ts<z*60000) u asof left join g on u.wid=g.wid and u.jj>=g.j");print('notes',round(time.time()-T0),flush=True)
L=[]
for h in range(8):
    L.append(c.execute(f"""with e as (select x.pid,x.q qq,t.wid,sum(t.q) filter(b) a,sum(t.q) filter(not b) v,sum(k) filter(b) ka,sum(k) filter(not b) kv,any_value(s) s,any_value(n) n,count(*) c from xx x join tn t on t.pid=x.pid and t.mn>=x.q-60 and t.mn<x.q where x.pid%8={h} group by all)
     select pid,qq q,count(a) na,count(v) nv,sum(c) nb,max(a)/sum(a) ga,max(v)/sum(v) gv,sum(a)/(sum(a)+coalesce(sum(v),0)) ach,sum(a) filter(s>0)/sum(a) ab,sum(a) filter(s<-.1)/sum(a) am,sum(a) filter(s is null)/sum(a) ai,sum(v) filter(s>0)/sum(v) vb,sum(v) filter(s<-.1)/sum(v) vm,sum(a*s)/sum(a) filter(s is not null) moy,count(a) filter(s>0) nbon,sum(a) filter(n>500)/sum(a) rob,sum(least(ka,kv))/sum(ka) rev,sum(a) filter(v is not null)/sum(a) ar,avg(a) tm from e group by all""").df())
d=d.merge(pd.concat(L),on=['pid','q'],how='left');d.to_parquet(W+('sx.parquet' if ex else 'sd.parquet'));print(len(d),round(time.time()-T0))
