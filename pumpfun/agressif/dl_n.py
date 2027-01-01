"""Compte TOUS les échanges PumpSwap par tranche de 15 s, comme DexScreener (FILTRE.md). Usage : dl_n.py DOSSIER DOSSIER_TJR"""
import json,time,duckdb,os,sys,concurrent.futures as cf
D=sys.argv[1];sys.path.insert(0,sys.argv[2]);import part
S='So11111111111111111111111111111111111111112';T=time.time()
F=sorted(x['path'] for x in json.load(open(D+'/k.json')) if x['type']=='file' and '/swap/' in x['path']);F=[f for f in F if f.split('_')[-1][:13]<='20261005T1527']
C='block_time slot tx_index dex pool input_mint output_mint input_amount output_amount'.split()
def un(f):
    n=f.split('_')[-1][:13];o=f'{D}/n/{n}.parquet';x=f'{D}/d/n{n}.parquet'
    if os.path.exists(o): return
    for e in range(4):
        try:
            part.prend(f,C,x);c=duckdb.connect();c.execute(f"set memory_limit='4GB';set threads=2;set temp_directory='{D}/d/tmpn'")
            c.execute(f"""copy (with t as (select distinct epoch_ms(block_time) ts,slot,tx_index,pool p,input_mint='{S}' b,input_amount,output_amount from '{x}' where dex='pumpswap' and (input_mint='{S}' or output_mint='{S}') and block_time<timestamptz '2026-10-05 00:00:00+00')
              select pid::int pid,(ts//15000)::int s,count(*)::int n,count(*) filter(b)::int nb from t join '{D}/pools.parquet' using(p) group by all) to '{o}.t' (format parquet,compression zstd)""");c.close()
            os.rename(o+'.t',o);os.remove(x);print(n,round(time.time()-T),flush=True);return
        except Exception as ex: print(n,repr(ex)[:200],flush=True);time.sleep(15)
if __name__=='__main__':
    os.makedirs(D+'/n',exist_ok=True)
    with cf.ProcessPoolExecutor(3) as p: list(p.map(un,F))
    print('FIN',len(F),len(os.listdir(D+'/n')))
