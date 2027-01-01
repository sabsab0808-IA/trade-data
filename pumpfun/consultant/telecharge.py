import json,time,duckdb,os,sys,requests,concurrent.futures as cf
sys.path.insert(0,'/root/w');import part
S='So11111111111111111111111111111111111111112'
C='block_time slot tx_index dex trader pool input_mint output_mint input_amount output_amount'.split()
def un(f):
    n=f.split('_')[-1][:13];o=f'/root/w/k/{n}.parquet';x=f'/root/w/d/{n}.parquet'
    if os.path.exists(o): return
    for e in range(5):
        try:
            part.prend(f,C,x);c=duckdb.connect();c.execute("set memory_limit='3GB';set threads=1;set temp_directory='/root/w/d/tmp'")
            c.execute(f"""copy (with r as (select distinct on (slot,tx_index,trader,pool,input_amount,output_amount) block_time,slot,tx_index ix,pool p,input_mint='{S}' b,
              case when input_mint='{S}' then output_mint else input_mint end m,(case when input_mint='{S}' then input_amount else output_amount end)/1e9 q,(case when input_mint='{S}' then output_amount else input_amount end)/1e6 k
              from '{x}' where dex='pumpswap' and (input_mint='{S}' or output_mint='{S}')), t as (select *,q/k px,epoch_ms(block_time)//60000 mn,slot*100000+ix sq from r where m like '%pump' and q>=.01 and k>0)
              select m,p,mn,arg_min(px,sq) o,max(px) h,min(px) l,arg_max(px,sq) c,sum(q) v,sum(case when b then q else 0 end) vb,count(*) n,min(sq) s0,max(sq) s1 from t group by m,p,mn) to '{o}.t' (format parquet,compression zstd)""");c.close()
            os.rename(o+'.t',o);os.remove(x);print(n,os.path.getsize(o)//10**6,round(time.time()-T),flush=True);return
        except Exception as ex: print(n,repr(ex)[:200],flush=True);time.sleep(15)
T=time.time()
if __name__=='__main__':
    F=json.load(open('/root/w/F.json'))
    with cf.ProcessPoolExecutor(4) as p: list(p.map(un,F))
    print('FIN',len(F),len(os.listdir('/root/w/k')))
