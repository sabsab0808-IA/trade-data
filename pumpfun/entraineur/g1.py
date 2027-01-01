# Gain réel par portefeuille et par jeton, courbe de lancement + PumpSwap, 10/08 au 04/10
import duckdb,time
T=time.time();D='/root/w/data/';c=duckdb.connect(D+'g.db');c.execute(f"set memory_limit='11GB';set temp_directory='{D}d/tmp';set preserve_insertion_order=false;attach '{D}p.db' as p (read_only)")
# seuls comptent les jetons passés sur PumpSwap (pools officiels) pour la partie pool ; la courbe couvre ces mêmes jetons
c.execute("create or replace table wh as select wid,w,hash(w) h from p.wal")
c.execute("""create or replace table a as select wid,pid,sum(q) filter(b) ach,sum(q) filter(not b) ven,sum(k) filter(b) kb,sum(k) filter(not b) kv,min(ts) filter(b) ta,max(ts) filter(not b) tv,count(*) n,count(*) filter(b) na,max(q) filter(b) gros from p.t group by 1,2""");print('pool',round(time.time()-T),flush=True)
c.execute(f"""create or replace table b as select wh.wid,pid,sum(q) filter(b) ach,sum(q) filter(not b) ven,min(ts) ta,max(ts) tv,count(*) n,bool_or(cr) cr,min(slot) s1 from '{D}trade/*.parquet' t join p.pools using(m) join wh on wh.h=t.w group by 1,2""");print('courbe',round(time.time()-T),flush=True)
c.execute(f"create or replace table s0 as select pid,min(slot) s0,min(ts) tc from '{D}trade/*.parquet' join p.pools using(m) group by 1")
print(c.sql("select (select count(*) from a),(select count(*) from b),(select count(*) from s0)"),round(time.time()-T))
