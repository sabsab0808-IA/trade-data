# Créateur et courbe de lancement, par jeton diplômé (tout est antérieur au pool)
import duckdb,time
T=time.time();D='/root/w/data/';c=duckdb.connect();c.execute(f"set memory_limit='10GB';set temp_directory='{D}d/tmp';set preserve_insertion_order=false;attach '{D}p.db' as p (read_only)")
c.execute(f"create table g as select m,min(ts) tg from '{D}graduate/*.parquet' group by 1")
c.execute(f"create table cr as select m,min(ts) tc,any_value(w) w,bool_or(mh) mh from '{D}create/*.parquet' group by 1")
c.execute(f"create table pp as select pid,m from p.pools")
c.execute(f"""create table x as select m,pid,tg,min(ts) t1,count(*) n,sum(q) filter(b) qa,sum(q) filter(not b) qv,approx_count_distinct(w) filter(b) nw,sum(q) filter(b and cr) qcr,sum(q) filter(not b and cr) vcr,
 min(slot) s0 from '{D}trade/*.parquet' join g using(m) join pp using(m) where ts<=tg group by all""");print('courbe',round(time.time()-T),flush=True)
c.execute(f"""create table y as select m,sum(q) q0 from '{D}trade/*.parquet' t join x using(m) where b and t.slot<=x.s0+2 group by 1""")
# passé du créateur, diplômes comptés seulement s'ils précèdent la création
c.execute("create table h as select a.m,count(b.m) c_jetons,count(g.m) filter(g.tg<a.tc) c_dipl from cr a semi join x on x.m=a.m left join cr b on b.w=a.w and b.tc<a.tc left join g on g.m=b.m group by 1")
c.execute(f"""copy (select pid,tg,(tg-tc)/60000 k_duree,n k_n,qa k_achats,qv/qa k_ventes,nw k_acheteurs,coalesce(qcr,0)/qa k_createur,coalesce(vcr,0)/qa k_createurv,coalesce(q0,0)/qa k_debut,mh::int k_mayhem,c_jetons,c_dipl
 from x left join cr using(m) left join y using(m) left join h using(m)) to '{D}curve.parquet'""")
print(c.sql(f"select count(*),count(k_duree),avg(c_jetons),median(k_duree),median(k_acheteurs) from '{D}curve.parquet'"),round(time.time()-T))
