"""Estimation du protocole Agressif. Usage : simule.py DOSSIER decouverte | verification RÈGLE MISE   (DOSSIER contient t.parquet et pools.parquet, faits par pumpfun/tjr/dl.py et prep.py)"""
import sys,json,numpy as np,numba as nb
EUR=60.;DEP=40.;BUT=250.;FIN=5.;RET=2      # RET : tranches de 15 s entre décision et exécution
SORT=np.array([[2.,.7,480,0],[3.,.6,1440,0],[6.5,.4,5760,0],[0,.7,1440,1],[6.5,0,5760,0]])      # objectif, stop, durée (tranches), suiveur
@nb.njit(cache=True)
def frais(mc):
    for s,f in ((98240,.003),(49120,.0055),(19650,.0085),(9820,.0095),(4420,.01),(2460,.011),(1470,.0115),(420,.012)):
        if mc>=s: return f
    return .0125
@nb.njit(cache=True)
def achat(e,sol):
    mc=max(e*1e9,1e-6);n=(sol-.0005)/(1+frais(mc)+.005);return n/(e*(1+n/np.sqrt(16.4*mc))*1.01)
@nb.njit(cache=True)
def vente(x,k):
    mc=max(x*1e9,1e-6);b=k*x;b=b/(1+b/np.sqrt(16.4*mc))*.99;return max(0.,b*(1-frais(mc)-.005)-.0005)
@nb.njit(cache=True)
def signaux(deb,fin,s,c,v,s_min):
    """fin de minute ; rend (tranche de décision, pool, v5). Un signal par pool et par 2 h et par entrée (E1 ; E2 = v5 >= 150)."""
    out=[]
    for p in range(len(deb)):
        a,b=deb[p],fin[p]
        if s[a]<s_min: continue                       # pool déjà là au début des données : âge inconnu
        w=a;v5=0.;j=a;d1=-10**9;d2=-10**9;ref=a
        for i in range(a,b):
            v5+=v[i]
            t=(s[i]//4)*4+3                           # dernière tranche de la minute
            if i+1<b and s[i+1]<=t: continue
            while s[w]<=t-20: v5-=v[w];w+=1
            age=(t-s[a])*15
            if age<900: continue
            if age>86400: break
            while ref+1<b and s[ref+1]<=t-20: ref+=1
            x=c[i];h=x/c[ref]-1;mc=x*1e9;liq=np.sqrt(16.4*mc)
            if s[ref]>t-20 or not(.05<=h<=.6) or liq<120 or mc/liq>30 or v5<50: continue
            if t-d1>=480: out.append((t,p,1));d1=t
            if v5>=150 and t-d2>=480: out.append((t,p,2));d2=t
    return out
@nb.njit(cache=True)
def trade(deb,fin,s,c,p,t,solde,mise,r):
    """rend (nouveau solde en euros, tranche de fin, net du trade)"""
    a,b=deb[p],fin[p];S=s[a:b];C=c[a:b];i=np.searchsorted(S,t+RET,side='right')-1;e=C[i]
    m=max(solde*mise,min(solde,4.));k=achat(e,m/EUR);reste=solde-m;ob,st,du,su=SORT[r];haut=e;lib=False;T=t+RET+int(du)
    q=T
    for j in range(i+1,len(S)):
        if S[j]>=T: break
        x=C[j];haut=max(haut,x)
        if su and x>=1.5*e: lib=True
        if reste+vente(x,k)*EUR>=BUT or (ob and x>=ob*e) or (not lib and x<=st*e) or (lib and x<=.65*haut): q=S[j];break
    x=C[np.searchsorted(S,q+RET,side='right')-1];g=vente(x,k)*EUR
    return reste+g,q+RET,g/m-1
@nb.njit(cache=True)
def tentatives(deb,fin,s,c,T,P,lo,hi,r,mise,N,graine):
    """rend par tentative : (issue 1 réussie 0 ratée 2 non finie, début, fin, trades, somme des nets, solde)"""
    np.random.seed(graine);R=np.zeros((N,6));
    for n in range(N):
        t0=t=lo+np.random.randint(0,hi-lo-5760);sol=DEP;nt=0;sn=0.;iss=2
        i=np.searchsorted(T,t)
        while i<len(T) and T[i]<hi and T[i]-t0<14*5760:
            if T[i]<t or np.random.random()>.3: i+=1;continue
            sol,t,x=trade(deb,fin,s,c,P[i],T[i],sol,mise,r);nt+=1;sn+=x
            if sol>=BUT: iss=1;break
            if sol<FIN: iss=0;break
            i+=1
        z=R[n];z[0]=iss;z[1]=t0;z[2]=t;z[3]=nt;z[4]=sn;z[5]=sol
    return R
def donnees(d):
    import duckdb
    x=duckdb.connect().sql(f"select pid,s,c,v from '{d}/t.parquet' order by pid,s").fetchnumpy();pid=x['pid'];ch=np.flatnonzero(np.diff(pid))+1
    return np.r_[0,ch].astype(np.int64),np.r_[ch,len(pid)].astype(np.int64),np.asarray(x['s'],np.int64),np.asarray(x['c'],float),np.asarray(x['v'],float)
J=5760;j=lambda ts:ts//15
FEN={'decouverte':(j(1786406400),j(1789344000)),'verification':(j(1789344000),j(1791158400))}      # 11/08-13/09 ; 14/09-04/10 inclus
def resume(R):
    f=lambda k:round(100*float(np.mean(R[:,0]==k)),1);n=R[:,3].sum()
    return dict(reussies=f(1),ratees=f(0),non_finies=f(2),trades_par_tentative=round(float(R[:,3].mean()),1),net_par_trade=round(100*R[:,4].sum()/n,1),heures=round(float(np.median((R[:,2]-R[:,1])/240)),1),solde_moyen=round(float(R[:,5].mean()),1))
if __name__=='__main__':
    d,mode=sys.argv[1:3];deb,fin,s,c,v=donnees(d);L=signaux(deb,fin,s,c,v,j(1786320000+43200));A=np.array(sorted(L),np.int64)
    lo,hi=FEN[mode];print(len(deb),'pools',{k:int(((A[:,2]==k)&(A[:,0]>=lo)&(A[:,0]<hi)).sum()) for k in(1,2)},'signaux')
    G=[(e,r,m) for e in(1,2) for r in range(4) for m in(1.,.5,.25)] if mode=='decouverte' else [(int(sys.argv[3][1]),int(sys.argv[3][4])-1,float(sys.argv[4]))]
    out={}
    for e,r,m in G:
        B=A[A[:,2]==e];R=tentatives(deb,fin,s,c,B[:,0],B[:,1],lo,hi,r,m,4000,7);k=f'E{e}+S{r+1} mise {m}';out[k]=resume(R);print(k,out[k],flush=True)
        if mode!='decouverte':
            for w in range(lo,hi,7*J):
                z=R[(R[:,1]>=w)&(R[:,1]<w+7*J)]
                if len(z): print('  semaine',(w-lo)//(7*J)+1,len(z),resume(z))
    json.dump(out,open(f'{d}/agressif_{mode}.json','w'))
