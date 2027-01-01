# Échanges numérotés par pool et portefeuille, bougies par minute
import duckdb,time,sys
from pda import pool_officiel
import concurrent.futures as cf
if __name__=='__main__':
    W='/root/w/';T=time.time();c=duckdb.connect(W+'p.db');c.execute(f"set memory_limit='12GB';set temp_directory='{W}d/tmp';set preserve_insertion_order=false")
    m=c.sql(f"select m,p,count(*) n from '{W}c/*.parquet' group by all having count(*)>=20").df()
    with cf.ProcessPoolExecutor(4) as x: o=list(x.map(pool_officiel,m.m,chunksize=500))
    m=m[m.p==o].reset_index(drop=True);m['pid']=range(len(m));c.register('mm',m);c.execute("create or replace table pools as select * from mm");print(len(m),round(time.time()-T),flush=True)
    c.execute(f"create or replace table wal as select w,(row_number() over())::int wid from (select distinct w from '{W}c/*.parquet')")
    c.execute(f"create or replace table t as select pid::int pid,wid,ts,slot,ix,b,q::float q,k from '{W}c/*.parquet' x join pools using(p,m) join wal using(w) order by pid,ts");print('t',round(time.time()-T),flush=True)
    c.execute("create or replace table m1 as select pid,ts//60000 mn,arg_min(q/k,(slot,ix)) o,max(q/k) h,min(q/k) l,arg_max(q/k,(slot,ix)) c,sum(q) v from t where q>=.01 group by all order by pid,mn")
    print(c.sql("select count(*),count(distinct pid),make_timestamp(min(ts)*1000),make_timestamp(max(ts)*1000) from t").fetchall(),round(time.time()-T))
