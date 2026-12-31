"""Signaux TJR (PROTOCOLE.md) et exécution. Prix en SOL ; tranche = 15 s ; heure de New York = UTC-4."""
import numpy as np,numba as nb
MISE=.1325
@nb.njit(cache=True)
def frais(mc):
    for s,f in ((98240,.003),(49120,.0055),(19650,.0085),(9820,.0095),(4420,.01),(2460,.011),(1470,.0115),(420,.012)):
        if mc>=s: return f
    return .0125
@nb.njit(cache=True)
def net(e,x):
    """(net de frais, brut) d'un aller-retour acheté au prix e, vendu au prix x"""
    mc=max(e*1e9,1e-6);n=(MISE-.0005)/(1+frais(mc)+.005);k=n/(e*(1+n/np.sqrt(16.4*mc))*1.01)
    mc=max(x*1e9,1e-6);b=k*x;b=b/(1+b/np.sqrt(16.4*mc))*.99
    return max(0.,b*(1-frais(mc)-.005)-.0005)/MISE-1,x/e-1
@nb.njit(cache=True)
def minutes(s,o,h,l,c,v):
    """bougies 1 min continues ; m0 = première minute"""
    m0=s[0]//4;n=s[-1]//4-m0+1;O=np.empty(n);H=np.empty(n);L=np.empty(n);C=np.empty(n);V=np.zeros(n);i=0;p=o[0]
    for k in range(n):
        O[k]=H[k]=L[k]=C[k]=p;prem=True
        while i<len(s) and s[i]//4==m0+k:
            if prem: O[k]=H[k]=L[k]=o[i];prem=False
            H[k]=max(H[k],h[i]);L[k]=min(L[k],l[i]);C[k]=c[i];V[k]+=v[i];i+=1
        p=C[k]
    return m0,O,H,L,C,V
@nb.njit(cache=True)
def signaux_A(m0,O,H,L,C,V):
    """rend (minute, stop, objectif 2R, objectif 2R et +15 %) ; 0 = pas d'objectif. Aussi le masque des minutes autorisées."""
    n=len(C);out=[];aut=np.zeros(n,nb.boolean);v24=0.
    bas=np.zeros(6);haut=np.zeros(6)                    # 0 Asie 1 Londres 2 New York 3 veille 4 1h 5 4h ; 0 = vide
    sl=np.full(2,np.inf);sh=np.zeros(2);sdeb=np.zeros(2,nb.boolean)   # séance et jour en cours
    # bougies en cours et précédente : 1h, 4h
    co=np.zeros(2);ch=np.zeros(2);cl=np.full(2,np.inf);cok=np.zeros(2,nb.boolean);po=np.zeros(2);ph=np.zeros(2);pl=np.zeros(2);pc=np.zeros(2);pok=np.zeros(2,nb.boolean)
    # 5 min : deux dernières bougies closes
    f=np.zeros((3,4));nf=0;fo=0.;fh=0.;fl=np.inf;fok=False
    som5=0.;gapb=0.;gaph=0.;som1=0.
    etat=0;tE=0;bl=0.;hm=0.;rl=0.
    for k in range(n):
        v24+=V[k]
        if k>=1440: v24-=V[k-1440]
        m=m0+k;ny=(m-240)%1440;fin=ny+1                 # minute de la journée à New York
        aut[k]=k>=1440 and C[k]*1e9>=1000 and v24>=500
        # sommets franchis : dès la minute
        for j in range(6):
            if haut[j]>0 and H[k]>haut[j]: haut[j]=0
        # agrégats
        for j in range(2):
            sl[j]=min(sl[j],L[k]);sh[j]=max(sh[j],H[k])
        for j in range(2):
            if co[j]==0: co[j]=O[k]
            ch[j]=max(ch[j],H[k]);cl[j]=min(cl[j],L[k])
        if fo==0: fo=O[k];fok=(m%5==0)
        fh=max(fh,H[k]);fl=min(fl,L[k])
        # dernier sommet 1 min (bougie verte puis rouge), connu à la clôture de k ; l'entrée compare au sommet connu avant k
        avant1=som1
        if k>0 and C[k-1]>O[k-1] and C[k]<O[k]: som1=max(H[k-1],H[k])
        # ---- étapes à la minute
        if etat==2:
            if L[k]<bl or k-tE>60: etat=0
            else:
                hm=max(hm,H[k])
                if L[k]<=(hm+bl)/2 or (gaph>0 and L[k]<=gaph): etat=3;tE=k;rl=L[k]
        elif etat==3:
            rl=min(rl,L[k])
            if rl<bl or k-tE>60: etat=0
            elif avant1>0 and C[k]>avant1 and C[k]>rl:
                etat=0
                if aut[k]:
                    r=C[k]-rl;a=0.;b=0.
                    for j in range(6):
                        x=haut[j]
                        if x>=C[k]+2*r:
                            if a==0 or x<a: a=x
                            if x>=1.15*C[k] and (b==0 or x<b): b=x
                    if a>0: out.append((k,rl,a,b))
        # ---- clôture 5 min
        if m%5==4:
            c=C[k]
            if fok:
                if etat==1:
                    bl=min(bl,fl);hm=c if fl==bl else max(hm,fh)
                    if k-tE>60: etat=0
                    elif (som5>0 and c>som5) or (gapb>0 and c>gapb): etat=2;tE=k;hm=max(hm,fh);gaph=0.
                b=False
                for j in range(6):
                    if bas[j]>0 and fl<bas[j]: bas[j]=0;b=True
                if b and etat!=3 and not (etat==2 and tE==k):
                    bl=fl if etat!=1 else min(bl,fl);etat=1;tE=k;hm=c;gaph=0.
                # sommet 5 min
                if nf>=1 and f[2,3]>f[2,0] and c<fo: som5=max(f[2,1],fh)
                # écarts : bougie 1 = f[1], bougie 3 = celle-ci
                if nf>=2:
                    if f[1,2]>fh: gapb=f[1,2]
                    if f[1,1]<fl and etat>=1: gaph=fl
                f[0]=f[1];f[1]=f[2];f[2,0]=fo;f[2,1]=fh;f[2,2]=fl;f[2,3]=c;nf+=1
            fo=0.;fh=0.;fl=np.inf
        # ---- clôture 1 h, 4 h (4 h calées sur 18 h New York)
        for j in range(2):
            if (m+1)%60==0 if j==0 else (m+1-120)%240==0:
                if cok[j]:
                    if pok[j]:
                        if pc[j]<po[j] and C[k]>co[j]: bas[4+j]=min(pl[j],cl[j])
                        if pc[j]>po[j] and C[k]<co[j]: haut[4+j]=max(ph[j],ch[j])
                    po[j]=co[j];ph[j]=ch[j];pl[j]=cl[j];pc[j]=C[k];pok[j]=True
                cok[j]=True;co[j]=0;ch[j]=0;cl[j]=np.inf
        # ---- fin de séance : Londres commence 3h, New York 8h30, Asie 18h
        q=0 if fin==180 else 1 if fin==510 else 2 if fin==1080 else -1
        if q>=0:
            if sdeb[0]: bas[q]=sl[0];haut[q]=sh[0]
            sdeb[0]=True;sl[0]=np.inf;sh[0]=0
            if q==2:
                if sdeb[1]: bas[3]=sl[1];haut[3]=sh[1]
                sdeb[1]=True;sl[1]=np.inf;sh[1]=0
    return out,aut
@nb.njit(cache=True)
def signaux_B(C,H,V):
    n=min(len(C),1441);out=[];aut=np.zeros(n,nb.boolean);S=np.zeros(n+1)
    for k in range(n): S[k+1]=S[k]+V[k]
    for k in range(15,n):
        a=S[k+1]-S[k-14];b=S[k-14]-S[max(0,k-29)];mc=C[k]*1e9
        aut[k]=560<=mc<=6250 and a>=150
        if aut[k] and a>=3*b and C[k]>H[max(0,k-60):k].max(): out.append(k)
    return out,aut
@nb.njit(cache=True)
def trade(s,c,sig,stop,obj,duree,pct):
    """sig = tranche où la décision est prise (close). stop/obj en prix, ou en fraction du prix d'achat si pct. rend (net, brut, tranche de sortie, motif, prix d'achat)"""
    i=np.searchsorted(s,sig+1,side='right')-1;e=c[i]
    if pct: stop=e*(1+stop);obj=e*(1+obj)
    fin=sig+1+duree;mot=2;t=fin
    for j in range(i+1,len(s)):
        if s[j]>=fin: break
        if c[j]<=stop: mot=0;t=s[j];break
        if c[j]>=obj: mot=1;t=s[j];break
    x=c[np.searchsorted(s,t+1,side='right')-1];a,b=net(e,x)
    return a,b,t+1,mot,e
