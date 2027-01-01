import json,time,duckdb,os,sys,concurrent.futures as cf
W='/root/w/';sys.path.insert(0,W);import part
S='So11111111111111111111111111111111111111112';C='block_time slot tx_index dex trader pool input_mint output_mint input_amount output_amount'.split()
def un(f):
    n=f.split('_')[-1][:13];o=f'{W}c/{n}.parquet';x=f'{W}d/c_{n}.parquet'
    if os.path.exists(o): return
    for e in range(5):
        try:
            part.prend(f,C,x);c=duckdb.connect();c.execute(f"set memory_limit='3GB';set threads=1;set temp_directory='{W}d/tmp{n}'")
            c.execute(f"""copy (select epoch_ms(block_time) ts,slot,tx_index ix,hash(trader) w,m,p,b,q,k from (select distinct on (slot,tx_index,trader,pool,input_amount,output_amount) block_time,slot,tx_index,trader,pool p,input_mint='{S}' b,
              case when input_mint='{S}' then output_mint else input_mint end m,(case when input_mint='{S}' then input_amount else output_amount end)/1e9 q,(case when input_mint='{S}' then output_amount else input_amount end)/1e6 k
              from '{x}' where dex='pumpswap' and (input_mint='{S}' or output_mint='{S}')) where m like '%pump' and q>=.001 and k>0) to '{o}.t' (format parquet,compression zstd)""");c.close()
            os.rename(o+'.t',o);os.remove(x);print(n,os.path.getsize(o)//10**6,round(time.time()-T),flush=True);return
        except Exception as ex: print(n,repr(ex)[:200],flush=True);time.sleep(15)
T=time.time()
if __name__=='__main__':
    F=json.load(open(W+'F0.json'))+json.load(open(W+'F.json'))
    with cf.ProcessPoolExecutor(4) as p: list(p.map(un,F))
    print('FIN',len(F),len(os.listdir(W+'c')))
