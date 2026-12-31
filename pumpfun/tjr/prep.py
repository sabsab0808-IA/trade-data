"""Réunit les tranches de 15 s, garde les pools officiels et utiles. Usage : prep.py DOSSIER"""
import duckdb,sys,time,concurrent.futures as cf
from pda import pool_officiel
D=sys.argv[1];T=time.time();c=duckdb.connect();c.execute(f"set memory_limit='10GB';set temp_directory='{D}/d/tmp'")
m=c.sql(f"select p,any_value(m) m,sum(v) v,max(c)*1e9 mc from '{D}/c/*.parquet' group by p having sum(v)>=150 and max(c)*1e9>=560").df();print(len(m),round(time.time()-T),flush=True)
with cf.ProcessPoolExecutor(4) as x: m['ok']=m.p==list(x.map(pool_officiel,m.m,chunksize=300))
print('officiels',m.ok.mean());m=m[m.ok].reset_index(drop=True);m['pid']=m.index;m.to_parquet(D+'/pools.parquet')
c.register('mm',m[['p','pid']])
c.execute(f"""copy (select pid::int pid,s::int s,arg_min(o,f) o,max(h) h,min(l) l,arg_max(c,f) c,sum(v) v from (select *,filename f from read_parquet('{D}/c/*.parquet',filename=true)) join mm using(p) group by pid,s order by pid,s) to '{D}/t.parquet' (format parquet)""")
print(c.sql(f"select count(*),count(distinct pid),min(s)*15,max(s)*15 from '{D}/t.parquet'"),round(time.time()-T))
print(c.sql(f"select quantile_cont(c*1e9,[.05,.1,.25,.5,.75,.9]) from (select pid,arg_min(o,s) c,min(s) s0 from '{D}/t.parquet' group by pid) where s0>119280000"))
