import duckdb,time,concurrent.futures as cf,pandas as pd
from pda import pool_officiel
c=duckdb.connect('p.db');c.execute("set memory_limit='12GB';set temp_directory='d/tmp';set preserve_insertion_order=false");T=time.time()
m=c.sql("select m,count(*) n,count(distinct p) np from 'c/*.parquet' group by m having count(*)>=20").df();print(len(m),int(m.n.sum()),time.time()-T,flush=True)
with cf.ProcessPoolExecutor(4) as x: m['p']=list(x.map(pool_officiel,m.m,chunksize=500))
m['pid']=range(len(m));c.register('mm',m);c.execute("create or replace table pools as select * from mm")
c.execute("create or replace table wal as select w,(row_number() over())::int wid from (select distinct w from 'c/*.parquet')")
c.execute("create or replace table t as select pid::int pid,wid,ts,slot,ix,b,q::float q,k from 'c/*.parquet' x join pools using(p,m) join wal using(w) order by pid,ts")
print(c.sql("select count(*),count(distinct pid),count(distinct wid),min(make_timestamp(ts*1000)),max(make_timestamp(ts*1000)) from t"),time.time()-T)
print(c.sql("select date_trunc('day',make_timestamp(ts*1000)) d,count(*),sum(q)::bigint sol,count(distinct pid) pools from t group by 1 order by 1").df().to_string())
print(c.sql("""with x as (select b,q/k p,ts,lead(b) over w b2,lead(q/k) over w p2,lead(ts) over w ts2,q,lead(q) over w q2 from t where pid%50=0 window w as (partition by pid order by ts))
 select b,b2,count(*),median(p2/p-1),avg(p2/p-1) filter(abs(p2/p-1)<.2) from x where ts2-ts<1000 and q<.2 and q2<.2 and q>.02 and q2>.02 group by all""").df())
