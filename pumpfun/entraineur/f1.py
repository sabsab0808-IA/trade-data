# Situations jugées : ce que le modèle voit à l'instant t, et le gain net après frais. Usage : f1.py
import duckdb,numpy as np,numba as nb,pandas as pd,time
T0=time.time();D='/root/w/data/';J=86400000
c=duckdb.connect(D+'p.db',read_only=True);c.execute("set memory_limit='5GB'")
G=lambda s:c.sql(s).fetchnumpy()
NW=c.sql("select max(wid) from t").fetchall()[0][0]+1
# notes des portefeuilles : cumul par jour de dénouement
ep=pd.read_parquet(D+'ep.parquet',columns=['wid','t1','a20','n20']);ep=ep[ep.a20*1e9>=1000]
ep['j']=(ep.t1+20000)//J;ep['c']=ep.n20.clip(upper=1)
g=ep.groupby(['wid','j']).c.agg(['size','sum']).reset_index().sort_values(['wid','j'])
ck=g.wid.values.astype(np.int64)*100000+g.j.values.astype(np.int64);assert (np.diff(ck)>0).all();cn=g.groupby('wid')['size'].cumsum().values.astype(np.float64);cs=g.groupby('wid')['sum'].cumsum().values.astype(np.float64);del ep,g
@nb.njit
def note(w,j,ck,cn,cs):
    i=np.searchsorted(ck,w*100000+j)-1   # jours strictement avant j
    if i<0 or ck[i]//100000!=w or cn[i]<15: return -1.,0.
    return cn[i],cs[i]/(cn[i]+20)
# trous du marché
m=c.sql("select ts//60000 m,count(*) n,sum(q) q,sum(case when b then q else 0 end) a from t group by 1 order by 1").df()
m0=int(m.m.min());M=int(m.m.max())-m0+1;cnt=np.zeros(M);vol=np.zeros(M);ach=np.zeros(M);ix=m.m.values-m0;cnt[ix]=m.n;vol[ix]=m.q;ach[ix]=m.a
trou=np.r_[0,np.cumsum(cnt==0)];cv=np.r_[0,np.cumsum(vol)];ca=np.r_[0,np.cumsum(ach)];print('minutes vides',int((cnt==0).sum()),flush=True)
NF=64
@nb.njit
def feats(pid,w,ts,b,q,k,mid,t0p,ck,cn,cs,NW,m0,trou,M):
    out=[];meta=[];n=len(ts);J=86400000
    bw=np.zeros(NW,np.float32);sw=np.zeros(NW,np.float32)
    s=0
    while s<n:
        e=s
        while e<n and pid[e]==pid[s]: e+=1
        cq=np.zeros(e-s+1);hm=np.zeros(e-s)
        x=0.
        for i in range(s,e):
            cq[i-s+1]=cq[i-s]+q[i]; x=max(x,mid[i]); hm[i-s]=x
        T=ts[s:e];last=-1;a5=0;i=0
        t=(ts[s]//60000+10)*60000
        if t<ts[s]+600000: t+=60000
        fin=ts[e-1]+300000
        while t<=fin:
            while i<e-s and T[i]<=t: i+=1
            # saut si rien ne se passe
            while T[a5]<=t-300000 and a5<i-1: a5+=1
            v5=cq[i]-cq[a5] if T[a5]>t-300000 else 0.
            tr=t//600000
            if tr==last: t=(tr+1)*600000; continue
            if v5<20 or mid[s+i-1]*1e9<1000:
                if i<e-s and T[i]>t+300000: t=(T[i]//60000)*60000+60000
                else: t+=60000
                continue
            mi=t//60000-m0
            if mi-60<0 or mi+140>=M or trou[mi+140]-trou[mi-60]>0: t+=60000; continue
            last=tr;l=i-1;p=mid[s+l];F=np.full(64,np.nan);u=0
            # prix passés
            for d in (1,5,15,60,240,1440):
                z=np.searchsorted(T,t-d*60000,side='right')-1
                F[u]=p/mid[s+z]-1 if z>=0 else np.nan; F[u+1]=cq[i]-cq[z+1]; u+=2
            F[u]=p*1e9;F[u+1]=(t-T[0])/60000;F[u+2]=1. if t0p[pid[s]]<1786410000000 else 0.;F[u+3]=p/hm[l]-1;u+=4
            # parcours des 60 dernières minutes
            z=np.searchsorted(T,t-3600000,side='right');hi=p;lo=p;nb5=0;ns5=0;qb5=0.;qs5=0.;qb15=0.;qs15=0.;qb60=0.;qs60=0.;rv=0.;gs=0.;nt15=0
            gg=0.;gw=0.;ng=0;nbad=0;qg=0.;qbad=0.;qn=0.;nn=0;vg=0.;vbad=0.;rob=0.;mx=-1.;ub15=0;ub60=0;us60=0;tb=0.;tv=0.;gl=0.;ngl=0;tb60=0.
            j=t//J
            for r in range(s+i-1,s+z-1,-1):
                hi=max(hi,mid[r]);lo=min(lo,mid[r]);a=t-ts[r];ww=w[r]
                if r>s: rv+=np.log(mid[r]/mid[r-1])**2
                if a<300000:
                    if b[r]: nb5+=1;qb5+=q[r]
                    else: ns5+=1;qs5+=q[r]
                if b[r]:
                    qb60+=q[r]
                    if bw[ww]==0: ub60+=1
                    first=(bw[ww]==0)
                    bw[ww]+=q[r]
                    tb60=max(tb60,bw[ww])
                    if a<900000:
                        nt15+=1;qb15+=q[r]
                        if first: ub15+=1
                        tb=max(tb,bw[ww])
                        nn_,sc=note(ww,j,ck,cn,cs)
                        if nn_<0: qn+=q[r]; nn+=first
                        else:
                            gg+=q[r]*sc;gw+=q[r]
                            if nn_>500: rob+=q[r]
                            if first:
                                mx=max(mx,sc);gl+=sc;ngl+=1
                            if sc>0: qg+=q[r]; ng+=first
                            elif sc<-.1: qbad+=q[r]; nbad+=first
                else:
                    qs60+=q[r];gs=max(gs,q[r])
                    if sw[ww]==0: us60+=1
                    sw[ww]+=q[r]
                    tv=max(tv,sw[ww])
                    if a<900000:
                        qs15+=q[r];nn_,sc=note(ww,j,ck,cn,cs)
                        if nn_>=0:
                            if sc>0: vg+=q[r]
                            elif sc<-.1: vbad+=q[r]
            for r in range(s+z,s+i): bw[w[r]]=0;sw[w[r]]=0
            R=np.sqrt(16.4*p*1e9)
            for v in (p/hi-1,p/lo-1,nb5/(nb5+ns5+1e-9),(qb5-qs5)/R,(qb15-qs15)/R,(qb60-qs60)/R,np.sqrt(rv),gs/R,float(nb5+ns5),v5/(nb5+ns5+1e-9),float(ub15),float(ub60),float(us60),tb/(qb15+1e-9),tb60/(qb60+1e-9),tv/(qs60+1e-9),tb60/R,
                      ):
                F[u]=v;u+=1
            # copie, colonnes 33 à 48
            u=33
            for v in (gg/gw if gw>0 else np.nan,gl/ngl if ngl>0 else np.nan,mx if ngl>0 else np.nan,float(ng),float(nbad),float(nn),qg/(qb15+1e-9),qbad/(qb15+1e-9),qn/(qb15+1e-9),rob/(qb15+1e-9),vg/(qs15+1e-9),vbad/(qs15+1e-9),(qg-vg)/R,(qbad-vbad)/R):
                F[u]=v;u+=1
            # gains
            e0=np.searchsorted(T,t+20000,side='right')-1;p0=mid[s+e0]
            o=[p0]
            for d in (900000,3600000): o.append(mid[s+np.searchsorted(T,t+20000+d+20000,side='right')-1])
            x=e0+1;lim=t+20000+7200000;st=lim
            while x<e-s and T[x]<=lim:
                y=mid[s+x]/p0
                if y>=1.5 or y<=.75: st=T[x];break
                x+=1
            o.append(mid[s+np.searchsorted(T,st+20000,side='right')-1]);o.append(float(st))
            out.append((F,np.array(o)));meta.append((int(pid[s]),t))
            t+=60000
        s=e
    return out,meta
F_=[(98240,.3),(49120,.55),(19650,.85),(9820,.95),(4420,1),(2460,1.1),(1470,1.15),(420,1.2),(0,1.25)]
def fee(mc): return np.select([mc>=s for s,_ in F_],[x/100 for _,x in F_],.0125)
def net(p0,p1,M=8*1.06/64):
    R=np.sqrt(16.4*p0*1e9);x=(M-.0005)/(1+fee(p0*1e9)+.005);k=(R/p0)*x/(R+x)/1.01
    R=np.sqrt(16.4*p1*1e9);y=R*k/(R/p1+k)*.99;return np.maximum(0,y*(1-fee(p1*1e9)-.005)-.0005)/M-1
if __name__=='__main__':
    P=c.sql("select max(pid) from t").fetchall()[0][0]+1
    t0=c.sql("select pid,min(ts) t from t group by 1").df();t0p=np.zeros(P,np.int64);t0p[t0.pid.values]=t0.t.values
    mid=np.load(D+'mid.npy',mmap_mode='r');o=0;A=[];st=P//32+1
    for l in range(0,P,st):
        a=G(f"select pid,wid,ts,b,q,k from t where pid>={l} and pid<{l+st} order by pid,ts,slot,ix");n=len(a['pid'])
        if not n: continue
        out,meta=feats(a['pid'],a['wid'],a['ts'].astype(np.int64),np.asarray(a['b']),a['q'].astype(np.float64),a['k'].astype(np.float64),np.asarray(mid[o:o+n]).astype(np.float64),t0p,ck,cn,cs,NW,m0,trou,M);o+=n
        if out: A.append(pd.DataFrame(np.hstack([np.array(meta,np.float64),np.array([x[0][:47] for x in out]),np.array([x[1] for x in out])])))
        print(l,n,len(out),round(time.time()-T0),flush=True)
    N='r1 v1 r5 v5 r15 v15 r60 v60 r240 v240 r1440 v1440 mc age vieux haut haut60 bas60 achn5 flux5 flux15 flux60 agit grosv n5 taille ach15 ach60 ven60 top15 top60 topv60 top60pool'.split()
    W='w_moy w_moyt w_max w_bons w_mauvais w_inconnus w_qbons w_qmauvais w_qinconnus w_robots w_vbons w_vmauvais w_fluxbons w_fluxmauvais'.split()
    d=pd.concat(A,ignore_index=True);d.columns=['pid','t']+N+W+['p0','p15','p60','pB','tB'];assert len(N)==33
    d['pid']=d.pid.astype(int);d['t']=d.t.astype('int64');mi=d.t.values//60000-m0
    d['m_vol']=cv[mi]-cv[mi-60];d['m_ach']=(ca[mi]-ca[mi-60])/d.m_vol;d['heure']=d.t//3600000%24
    for k in('15','60','B'): d['n'+k]=net(d.p0.values,d['p'+k].values);d['b'+k]=d['p'+k]/d.p0-1
    d.to_parquet(D+'sit.parquet');print(len(d),d.pid.nunique(),round(time.time()-T0))
