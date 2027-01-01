"""Étapes 40 -> 80 puis 80 -> 250 (ETAPES.md). Usage : etapes.py DOSSIER decouverte ETAPE | verification ETAPE AGE LIQ MVT SORTIE"""
import sys,os,json,numpy as np,numba as nb,simule as Z,simule2 as Y
H=7*5760;MAXD=3*5760;FIN=5.;EUR=Z.EUR;RET=Z.RET
SP=np.array([[0,0,5760],[0,.6,5760],[0,.4,17280],[0,0,17280],[1.5,.7,1440]],float)      # objectif, stop, durée
@nb.njit
def trade(S,C,t,sol,but,ob,st,du):
    i=np.searchsorted(S,t+RET,side='right')-1;e=C[i];k=Z.achat(e,sol/EUR);T=t+RET+int(du);q=T
    for j in range(i+1,len(S)):
        if S[j]>=T: break
        x=C[j]
        if Z.vente(x,k)*EUR>=but or (ob and x>=ob*e) or x<=st*e: q=S[j];break
    return Z.vente(C[np.searchsorted(S,q+RET,side='right')-1],k)*EUR,q+RET
@nb.njit
def etape(deb,fin,s,c,T,P,lo,hi,dep,but,ob,st,du,N,graine):
    """par tentative : issue (1 réussie, 0 ratée, 2 non finie), début, fin, trades, somme des nets, solde, premier pool"""
    np.random.seed(graine);R=np.zeros((N,7))
    for n in range(N):
        t0=t=lo+np.random.randint(0,hi-lo-H-MAXD);sol=dep;nt=0;sn=0.;iss=2;pp=-1;i=np.searchsorted(T,t)
        while i<len(T) and T[i]-t0<H:
            if T[i]<t or np.random.random()>.3: i+=1;continue
            p=P[i];g,t=trade(s[deb[p]:fin[p]],c[deb[p]:fin[p]],T[i],sol,but,ob,st,du);sn+=g/sol-1;nt+=1;sol=g
            if pp<0: pp=p
            if sol>=but: iss=1;break
            if sol<FIN: iss=0;break
            i+=1
        z=R[n];z[0]=iss;z[1]=t0;z[2]=t;z[3]=nt;z[4]=sn;z[5]=sol;z[6]=pp
    return R
def tests():
    S=np.arange(0,4000,1,dtype=np.int64);C=np.full(4000,1e-6)
    g,q=trade(S,C,10,40.,80.,0.,0.,100.);assert q==10+2+100+2 and 34<g<39.5,(g,q)
    D=C.copy();D[50:]=3e-6;g,q=trade(S,D,10,40.,80.,0.,0.,1000.);assert q==52 and g>100,(g,q)
    D=C.copy();D[50:]=.59e-6;g,q=trade(S,D,10,40.,80.,0.,.6,1000.);assert q==52 and 19<g<24,(g,q)
    D=C.copy();D[50:]=.61e-6;assert trade(S,D,10,40.,80.,0.,.6,1000.)[1]==1014
    D=C.copy();D[50:]=1.51e-6;assert trade(S,D,10,40.,80.,1.5,.7,1000.)[1]==52
    print('tests justes')
def une(D,A,lo,hi,e,r,N): 
    dep,but=((40.,80.),(80.,250.))[e-1];return etape(*D[:4],A[:,0],A[:,1],lo,hi,dep,but,*SP[r],N,7)
if __name__=='__main__':
    tests();d,mode,e=sys.argv[1],sys.argv[2],int(sys.argv[3]);D=Z.donnees(d);lo,hi=Z.FEN[mode];sig=lambda a,l,m:np.array(sorted(x for x in Y.signaux(*D,Z.j(1786320000+43200),0,*Y.AGE[a],l,m) if lo<=x[0]<hi),np.int64).reshape(-1,2)
    nom=lambda a,l,m,r:f'{a} liq>={l} {"calme" if m else "hausse"} P{r+1}'
    if mode=='decouverte':
        out=[]
        for a in Y.AGE:
            for l in(120,200,400):
                for m in(0,1):
                    A=sig(a,l,m);nj=len(set(A[:,1]))
                    if len(A)<200 or nj<50: continue
                    for r in range(5): x=Z.resume(une(D,A,lo,hi,e,r,3000));out.append({'k':nom(a,l,m,r),'signaux':len(A),'jetons':nj,**{k:float(v) for k,v in x.items()}})
        out.sort(key=lambda x:-x['reussies']);json.dump(out,open(f'{d}/etape{e}.json','w'));print(len(out))
        for x in out[:12]: print(x)
    else:
        a,l,m,r=sys.argv[4],int(sys.argv[5]),int(sys.argv[6]),int(sys.argv[7])-1;A=sig(a,l,m);R=une(D,A,lo,hi,e,r,6000);print(nom(a,l,m,r),len(A),'signaux',len(set(A[:,1])),'jetons',Z.resume(R))
        for q in range(lo,hi,3*Z.J):
            z=R[(R[:,1]>=q)&(R[:,1]<q+3*Z.J)]
            if len(z): print('départs jours',(q-lo)//Z.J+1,'à',(q-lo)//Z.J+3,len(z),Z.resume(z))
