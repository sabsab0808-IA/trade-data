# Trades (ouverture/fermeture) de chaque trader + prix de copie à 5, 20, 60 s
import os;os.chdir('/root/w')
import duckdb,numpy as np,numba as nb,time,pandas as pd
T=time.time();c=duckdb.connect('p.db',read_only=True);c.execute("set memory_limit='5GB'")
G=lambda s:c.sql(s).fetchnumpy()
N=c.sql("select count(*) from t").fetchall()[0][0];key=np.lib.format.open_memmap('key.npy','w+',np.int64,(N,));M=np.lib.format.open_memmap('mid.npy','w+',np.float32,(N,));o=0
P=c.sql("select max(pid) from t").fetchall()[0][0]+1
for l in range(0,P,P//16+1):
    a=G(f"select pid,ts,b,q,k from t where pid>={l} and pid<{l+P//16+1} order by pid,ts,slot,ix");n=len(a['pid'])
    key[o:o+n]=(a['pid'].astype(np.int64)<<41)+a['ts'].astype(np.int64)
    mid=(a['q']/a['k']).astype(np.float64);b=np.asarray(a['b']);mid*=np.where(b,1/1.0065,1.0065)
    r=np.sqrt(16.4*np.maximum(mid*1e9,1e-9));x=np.minimum(a['q']/r,.9);M[o:o+n]=mid*np.where(b,1+x,1-x);o+=n
assert o==N;print('prix',N,round(time.time()-T),flush=True)
c.execute("copy (with g as (select wid from t where b and q>=.05 group by wid having count(*)>=15) select wid,pid,ts,b,q,k,slot,ix,wid%8 h from t semi join g using(wid)) to 'tw' (format parquet,partition_by(h),overwrite)");print(round(time.time()-T))
