# Contrôles du consultant 15 sur la sélection : exécution plus dure, trades un par un. python3 audit15.py sel|exam
import sys;mode=sys.argv[1];sys.argv=['auto','rien','2','0.005'];import contextlib,io,os
src=open('auto.py').read().split("if sys.argv[1]=='sel'")[0];exec(src)
import duckdb;from moteur import *;c=duckdb.connect(W+'p.db',read_only=True);c.execute("set threads=4")
if mode=='sel': a=d[d.q<e(9,21)];b=d[d.q>=e(9,21)+180].copy()
else: a=d;b=pd.read_parquet(W+'sx.parquet')
m,S=seuils(a,2);b['p']=m.predict(b[F]);R=joue(b,b.p>=S[.005],2);print(len(R),'trades',len({r[3] for r in R}),'jetons, jours',len({r[0]//1440 for r in R}))
out={}
def rec(nom,g,q): out.setdefault(nom,[]).append((g,q//1440))
det=[]
for q,g,t,pid,p in R:
    B=c.execute("select mn-?,o,h,l,c,v from m1 where pid=? and mn>=? and mn<=? order by mn",[q,pid,q-1500,q+250]).fetchall();C=dict(b=B);M=minutes(C);rec('base',g,q)
    Mc=[(z[2],z[2],z[2]) for z in M];rec('clôtures seules',trade(C,8,.3,1.,45,None,Mc)[0]/8-1,q)
    for dl in (1,2,4): rec(f'retard +{dl} min',trade(C,8,.3,1.,45,None,M[dl:]+[M[-1]]*dl)[0]/8-1,q)
    # sortie à la clôture de la minute qui suit le déclenchement
    p0=Mc[0][0];k=next((i for i in range(1,46) if Mc[i][0]<=.7*p0 or Mc[i][0]>=2*p0),45);x=Mc[min(k+1,245)];rec('sortie 1 min après',trade(C,8,.9999,None,k+1,None,[Mc[0]]+[(x[0],)*3 if i==k+1 else (1e9*0+p0,)*3 for i in range(1,246)])[0]/8-1,q)
    # exécution sur les vrais échanges, achat 20 s après la décision
    T=c.execute("select ts,q/k,q,b from t where pid=? and ts>=? and ts<? order by ts,slot,ix",[pid,(q-5)*60000,(q+50)*60000]).fetchall();av=[z for z in T if z[0]<=q*60000+20000];ap=[z for z in T if z[0]>q*60000+20000];pe=av[-1][1] if av else p0;fin=q*60000+20000+45*60000;s=None
    for i,z in enumerate(ap):
        if z[0]>fin: break
        if z[1]<=.7*pe or z[1]>=2*pe: s=z[0];break
    lim=(s or fin)+20000;u=[z for z in T if z[0]<=lim];pv=u[-1][1] if u else pe;rec('vrais échanges, 20 s de retard',trade(C,8,.99999,None,1,None,[(pe,)*3]+[(pv,)*3]*245)[0]/8-1,q)
    det.append((round(g,2),out['vrais échanges, 20 s de retard'][-1][0].__round__(2),pid,q))
for k,v in out.items():
    x=np.array([z[0] for z in v]);j=np.array([z[1] for z in v]);et=sum((x[j==n]-x.mean()).sum()**2 for n in set(j))**.5/len(x);print(f'{k:32s} net {x.mean()*100:+.1f} % (et {et*100:.1f}) sans 3 meilleurs {np.sort(x)[:-3].mean()*100:+.1f} %')
print(sorted(det)[:6],sorted(det)[-8:]);I={r[3]:1 for r in R};Q=b[[((z.pid,z.q) in {(r[3],r[0]) for r in R}) for z in b.itertuples()]];print(Q[['age','cap','v15','nb','na','ga','ai','n24','cv5','r5']].describe().loc[['25%','50%','75%']].round(2).to_string())
