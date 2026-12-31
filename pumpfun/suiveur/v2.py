import duckdb
c=duckdb.connect('p.db',read_only=True);c.execute("set memory_limit='9GB'")
f=1787529600000+5*7*86400000
print(c.sql(f"with x as (select wid,pid,sum(case when b then -q else q end) g,sum(case when b then k else 0 end) kb,sum(case when b then 0 else k end) ks,sum(case when b then q else 0 end) a from 'tw/*/*.parquet' where wid in (309828,1633966,781944,4560377) and ts>={f-14*86400000} and ts<{f} group by 1,2) select wid,ks>kb*1.01 exclu,count(*),sum(g),sum(a),median(g),avg((g>0)::int) from x group by 1,2 order by 1,2").df().to_string())
p=c.sql(f"select pid from 'tw/*/*.parquet' where wid=1633966 and b and q>50 and ts>={f} limit 1").fetchall()[0][0]
print(c.sql(f"select m from pools where pid={p}").fetchall())
print(c.sql(f"select make_timestamp(ts*1000) t,wid,b,q,k,q/k*1e9 mc from t where pid={p} and q>5 order by ts,slot,ix limit 45").df().to_string())
print(c.sql(f"select count(*),count(distinct wid),sum(q),min(ts),(max(ts)-min(ts))/6e4 from t where pid={p}").df())
