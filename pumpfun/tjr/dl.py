"""Télécharge les échanges PumpSwap et les réduit en tranches de 15 s (o,h,l,c,volume SOL) par jeton. Usage : dl.py DOSSIER"""
import json,time,part,duckdb,os,sys,concurrent.futures as cf
S='So11111111111111111111111111111111111111112';D=sys.argv[1]
F=sorted(x['path'] for x in json.load(open(D+'/k.json')) if x['type']=='file' and '/swap/' in x['path'])
F=[f for f in F if f.split('_')[-1][:13]<='20261005T1527']
C='block_time slot tx_index dex pool input_mint output_mint input_amount output_amount'.split();T=time.time()
def un(f):
    n=f.split('_')[-1][:13];o=f'{D}/c/{n}.parquet';x=f'{D}/d/{n}.parquet'
    if os.path.exists(o): return
    for e in range(4):
        try:
            part.prend(f,C,x);c=duckdb.connect();c.execute(f"set memory_limit='4GB';set threads=2;set temp_directory='{D}/d/tmp'")
            c.execute(f"""copy (with t as (select distinct epoch_ms(block_time) ts,slot,tx_index ix,pool p,input_mint='{S}' b,
              case when input_mint='{S}' then output_mint else input_mint end m,(case when input_mint='{S}' then input_amount else output_amount end)/1e9 q,
              (case when input_mint='{S}' then output_amount else input_amount end)/1e6 k from '{x}'
              where dex='pumpswap' and (input_mint='{S}' or output_mint='{S}') and block_time<timestamptz '2026-10-05 00:00:00+00')
              select p,any_value(m) m,ts//15000 s,arg_min(px,(ts,slot,ix)) o,max(px) h,min(px) l,arg_max(px,(ts,slot,ix)) c,sum(q) v,count(*) n
              from (select *,q/k*(case when b then 1/1.0065 else 1.0065 end) px from t where m like '%pump' and q>=.01 and k>0)
              group by p,s order by p,s) to '{o}.t' (format parquet,compression zstd)""");c.close()
            os.rename(o+'.t',o);os.remove(x);print(n,os.path.getsize(o)//10**6,round(time.time()-T),flush=True);return
        except Exception as ex: print(n,repr(ex)[:200],flush=True);time.sleep(20)
if __name__=='__main__':
    os.makedirs(D+'/c',exist_ok=True);os.makedirs(D+'/d',exist_ok=True)
    with cf.ProcessPoolExecutor(3) as p: list(p.map(un,F))
    print('FIN',len(F),len(os.listdir(D+'/c')))
