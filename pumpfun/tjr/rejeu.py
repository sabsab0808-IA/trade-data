"""Rejeu des cinq règles. Usage : rejeu.py DOSSIER"""
import sys,time,numpy as np,pandas as pd,pyarrow.parquet as pq,moteur as M
D=sys.argv[1];T=time.time();t=pq.read_table(D+'/t.parquet').to_pandas();K=['s','o','h','l','c','v']
G=[t[k].to_numpy().astype(np.int64 if k=='s' else float) for k in K];b=np.flatnonzero(np.diff(t.pid.to_numpy(),prepend=-1));b=np.append(b,len(t));del t
P=[tuple(g[b[i]:b[i+1]] for g in G) for i in range(len(b)-1)]
FIN=1791158400//15;DEB=1786406400//15       # 05/10 0 h UTC ; 11/08 0 h UTC
R=[];AU={'A':[],'B':[]}
for p,x in enumerate(P):
    if len(x[0])<20: continue
    m0,O,H,L,C,V=M.minutes(*x);s=x[0];c=x[4]
    if s[-1]-s[0]>=5760:
        sg,au=M.signaux_A(m0,O,H,L,C,V);k=np.flatnonzero(au);AU['A'].append((np.full(len(k),p),k+m0))
        libre=dict(A1=0,A2=0,A3=0)
        for k,st,a,bb in sg:
            z=(m0+k)*4+3;ny=(m0+k+1-240)%1440
            if z+970>=FIN: continue
            for r,ob in (('A1',a),('A2',a if 570<=ny<=630 else 0),('A3',bb)):
                if ob and z>=libre[r]:
                    q=M.trade(s,c,z,st,ob,960,False);libre[r]=q[2]+240;R.append((r,p,z,*q,st/q[4]-1,ob/q[4]-1))
    if s[0]>=DEB:
        sg,au=M.signaux_B(C,H,V);k=np.flatnonzero(au);AU['B'].append((np.full(len(k),p),k+m0));libre=dict(B1=0,B2=0)
        for k in sg:
            z=(m0+k)*4+3
            if z+490>=FIN: continue
            for r,ob in (('B1',1.),('B2',.2)):
                if z>=libre[r]: q=M.trade(s,c,z,-.2,ob,480,True);libre[r]=q[2]+240;R.append((r,p,z,*q,-.2,ob))
print(len(P),'pools',round(time.time()-T))
R=pd.DataFrame(R,columns='r p z net brut fin mot e st ob'.split());rg=np.random.default_rng(0);R['tem']=np.nan
for u in 'AB':
    p=np.concatenate([a for a,_ in AU[u]]);m=np.concatenate([a for _,a in AU[u]]);o=np.argsort(m,kind='stable');p=p[o];m=m[o];w=[]
    for i,x in R[R.r.str[0]==u].iterrows():
        a,e=np.searchsorted(m,[x.z//4,x.z//4+1])
        c=p[a:e];c=c[c!=x.p]
        w.append((i,M.trade(P[y:=rg.choice(c)][0],P[y][4],x.z,x.st,x.ob,960 if u=='A' else 480,True)[0] if len(c) else np.nan))
    R.loc[[i for i,_ in w],'tem']=[v for _,v in w];print(u,'jetons autorisés, médiane par minute',np.median(np.unique(m,return_counts=True)[1]))
R['j']=R.z*15//86400;R['sem']=(R.z*15-1786320000)//604800;R.to_parquet(D+'/trades.parquet')
for r,x in R.groupby('r'):
    n=len(x);mo=x.net.mean();se=np.sqrt(((x.net-mo).groupby(x.j).sum()**2).sum())/n;y=np.sort(x.net)
    print(r,dict(n=n,jetons=x.p.nunique(),jours=x.j.nunique(),net=round(100*mo,2),se=round(100*se,2),bas=round(100*(mo-2.58*se),2),brut=round(100*x.brut.mean(),2),mediane=round(100*x.net.median(),1),gagn=round(100*(x.net>0).mean()),sans3=round(100*y[:-3].mean(),2),temoin=round(100*x.tem.mean(),2),pire50=round(100*(x.net<-.5).mean(),1),stop_obj_temps=[int((x.mot==k).sum()) for k in range(3)],risque=round(100*x.st.median(),1),objectif=round(100*x.ob.median(),1),semaines=(100*x.groupby('sem').net.mean()).round(1).tolist()))
print(round(time.time()-T))
