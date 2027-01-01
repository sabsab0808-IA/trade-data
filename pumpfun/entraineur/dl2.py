# créations, diplômes, et résumé de la courbe de lancement par jeton
import json,part,duckdb,os,time,concurrent.futures as cf
D='/root/w/data';R=[x['path'] for x in json.load(open(D+'/k.json')) if x['type']=='file' and x['path'].split('_')[-1][:13]<='20261005T1527']
L="block_time<timestamptz '2026-10-05 00:00:00+00'"
Q={'create':("block_time mint creator is_mayhem_mode".split(),f"select epoch_ms(block_time) ts,mint m,creator w,is_mayhem_mode mh from X where {L}"),
'graduate':("block_time mint pool".split(),f"select epoch_ms(block_time) ts,mint m,pool p from X where {L}"),
'trade':("block_time slot mint trade_user creator is_buy sol_amount".split(),f"select epoch_ms(block_time) ts,slot,mint m,trade_user=creator cr,hash(trade_user) w,coalesce(is_buy,false) b,(sol_amount/1e9)::float q from X where {L}")}
def un(a):
    k,f=a;o=f'{D}/{k}/{f.split("_")[-1][:13]}.parquet';x=f'{D}/d/{k}_{os.path.basename(o)}'
    if os.path.exists(o): return
    for e in range(4):
        try:
            part.prend(f,Q[k][0],x);c=duckdb.connect();c.execute("set memory_limit='2GB';set threads=1");c.execute(f"copy ({Q[k][1].replace('X',repr(x))}) to '{o}.t' (format parquet,compression zstd)");os.rename(o+'.t',o);os.remove(x);return
        except Exception as ex: print(o,repr(ex)[:200],flush=True);time.sleep(10)
T=[(k,f) for k in Q for f in R if f'/{k}/' in f]
for k in Q: os.makedirs(D+'/'+k,exist_ok=True)
with cf.ProcessPoolExecutor(3) as p: list(p.map(un,T))
print('FIN2',len(T))
