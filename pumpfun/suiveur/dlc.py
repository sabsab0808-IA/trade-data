import json,time,part,duckdb,os,sys,concurrent.futures as cf
S='So11111111111111111111111111111111111111112'
F=[x['path'] for x in json.load(open('/tmp/h/k.json')) if x['type']=='file' and '/swap/' in x['path']]
F=[f for f in F if f.split('_')[-1][:13]<='20261005T1527']
W="'DuQabFqdC9eeBULVa7TTdZYxe8vK8ct5DZr4Xcf7docy','26kZ9rg8Y5pd4j1tdT4cbT8BQRu5uDbXkaVs3L5QasHy','86ptJzFfnddR1MxhHrfzs1aoUSn8uA6jL6LCMxRx7NgR','96sErVjEN7LNJ6Uvj63bdRWZxNuBngj56fnT9biHLKBf','2fg5QD1eD7rzNNCsvnhmXFm5hqNgwTTG8p7kQ6f3rx6f','suqh5sHtr8HyJ7q8scBimULPkPpA557prMG47xCHQfK','8deJ9xeUvXSJwicYptA9mHsU2rN2pDx37KWzkDkEXhU6'"
C='block_time slot tx_index dex trader pool input_mint output_mint input_amount output_amount'.split()
def un(f):
    n=f.split('_')[-1][:13];o=f'cb/{n}.parquet'
    if os.path.exists(o): return
    x=f'd/{n}.parquet'
    for e in range(4):
        try:
            part.prend(f,C,x);c=duckdb.connect();c.execute("set memory_limit='3GB';set threads=2;set temp_directory='d/tmp'")
            c.execute(f"""copy (select epoch_ms(block_time) ts,slot,tx_index ix,case when trader in ({W}) then trader end w,mint m,pool p,b,q,k from (
              select distinct on (slot,tx_index,trader,pool,input_amount,output_amount) block_time,slot,tx_index,trader,pool,input_mint='{S}' b,
              case when input_mint='{S}' then output_mint else input_mint end mint,(case when input_mint='{S}' then input_amount else output_amount end)/1e9 q,(case when input_mint='{S}' then output_amount else input_amount end)/1e6 k
              from '{x}' where dex='pumpfun' and (input_mint='{S}' or output_mint='{S}') and block_time<timestamptz '2026-10-05 00:00:00+00') where mint like '%pump' and q>=.001 and k>0
              order by m,ts) to '{o}.t' (format parquet,compression zstd)""");c.close()
            os.rename(o+'.t',o);os.remove(x);print(n,os.path.getsize(o)//10**6,round(time.time()-T),flush=True);return
        except Exception as ex: print(n,repr(ex)[:200],flush=True);time.sleep(20)
T=time.time()
with cf.ProcessPoolExecutor(4) as p: list(p.map(un,F))
print('FIN',len(F),len(os.listdir('cb')))
