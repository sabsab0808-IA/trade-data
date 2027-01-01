# Créations (nom, symbole, adresse de la fiche) et diplômes
import json,sys,os,urllib.request,concurrent.futures as cf;W='/root/w/';sys.path.insert(0,W);import part,duckdb
def un(a):
    k,f=a;o=f"{W}cr/{k}_{f.split('_')[-1][:13]}.parquet"
    if os.path.exists(o): return
    C=dict(create=['block_time','mint','creator','token_name','symbol','uri'],graduate=['block_time','mint','pool'])[k];x=o+'.x';u,n=part.signe(f);open(x,'wb').write(part.rng(u,0,n));duckdb.connect().execute(f"copy (select epoch_ms(block_time) ts,{','.join(C[1:])} from read_parquet('{x}')) to '{o}' (format parquet)");os.remove(x)
j=json.load(urllib.request.urlopen('https://huggingface.co/api/datasets/Slinky21/Pumpfun_v2_dataset'))
T=[(k,x['rfilename']) for x in j['siblings'] for k in('create','graduate') if f'/{k}/' in x['rfilename']]
if __name__=='__main__':
    with cf.ThreadPoolExecutor(6) as p: list(p.map(un,T))
    c=duckdb.connect();print(c.sql(f"select count(*),count(distinct mint),make_timestamp(min(ts)*1000),make_timestamp(max(ts)*1000) from '{W}cr/create_*.parquet'").fetchall(),c.sql(f"select count(*) from '{W}cr/graduate_*.parquet'").fetchall())
    print(c.sql(f"select regexp_extract(uri,'https?://([^/]+)',1) h,count(*) n from '{W}cr/create_*.parquet' semi join '{W}cr/graduate_*.parquet' using(mint) group by 1 order by n desc limit 14").df().to_string())
