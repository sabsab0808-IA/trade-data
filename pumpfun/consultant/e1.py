# Trades (ouverture/fermeture) de chaque trader + prix de copie à 5, 20, 60 s
import os;os.chdir('/root/w')
import duckdb,numpy as np,numba as nb,time,pandas as pd
T=time.time();c=duckdb.connect('p.db',read_only=True);c.execute("set memory_limit='5GB'")
G=lambda s:c.sql(s).fetchnumpy()
key=np.load('key.npy',mmap_mode='r');mid=np.load('mid.npy',mmap_mode='r');import sys
@nb.njit
def epi(w,p,ts,b,q,k):
    O=[];opn=False;J=86400000;i0=0;t0=0;B=0.;Z=0.
    for i in range(len(w)):
        if i and (w[i]!=w[i-1] or p[i]!=p[i-1]):
            if opn: O.append((i0,i0,t0+J,0));opn=False
        if opn and ts[i]>t0+J: O.append((i0,i0,t0+J,0));opn=False
        if opn:
            if b[i]: B+=k[i]
            else:
                Z+=k[i]
                if Z>=.5*B: O.append((i0,i,ts[i],1));opn=False
        elif b[i] and q[i]>=.05: opn=True;i0=i;t0=ts[i];B=k[i];Z=0.
    if opn: O.append((i0,i0,t0+J,0))
    return O
def prix(pid,t):
    j=np.searchsorted(key,(pid.astype(np.int64)<<41)+t,side='right')-1
    return mid[j]
F=[(98240,.3),(49120,.55),(19650,.85),(9820,.95),(4420,1),(2460,1.1),(1470,1.15),(420,1.2),(0,1.25)]
def fee(mc):
    return np.select([mc>=s for s,_ in F],[x/100 for _,x in F],.0125)
def cout(p0,p1,M=8*1.06/64):
    R=np.sqrt(16.4*p0*1e9);x=(M-.0005)/(1+fee(p0*1e9)+.005);k=(R/p0)*x/(R+x)/1.01
    R=np.sqrt(16.4*p1*1e9);y=R*k/(R/p1+k)*.99;return np.maximum(0,y*(1-fee(p1*1e9)-.005)-.0005)/M-1
D=[]
for h in range(8):
    e=G(f"select wid,pid,ts,b,q,k from 'tw/h={h}/*.parquet' order by wid,pid,ts,slot,ix")
    ts=e['ts'].astype(np.int64);O=np.array(epi(e['wid'],e['pid'],ts,np.asarray(e['b']),e['q'],e['k']),dtype=np.int64)
    i=O[:,0];d=pd.DataFrame(dict(wid=e['wid'][i],pid=e['pid'][i],t0=ts[i],t1=O[:,2],vendu=O[:,3],q=e['q'][i]))
    for s in(0,5,20,60): d[f'a{s}']=prix(d.pid.values,d.t0.values+s*1000);d[f'v{s}']=prix(d.pid.values,d.t1.values+s*1000)
    for s in(5,20,60): d[f'n{s}']=cout(d[f'a{s}'].values,d[f'v{s}'].values)
    d['brut']=d.v20/d.a20-1
    D.append(d);print(h,len(d),round(time.time()-T),flush=True)
d=pd.concat(D);d.to_parquet('ep.parquet');print(len(d),d.wid.nunique())
# contrôles, sans regarder de sélection : coût aller-retour à prix égal
for mc in(1e3,1e4,5e4): print(mc,cout(np.array([mc/1e9]),np.array([mc/1e9])))
