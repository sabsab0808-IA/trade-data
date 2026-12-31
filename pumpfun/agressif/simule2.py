"""Second passage. Usage : simule2.py DOSSIER decouverte | verification AGE LIQ MVT SORTIE"""
import sys,json,numpy as np,numba as nb,simule as Z
@nb.njit(cache=False)
def signaux(deb,fin,s,c,v,s_min,s0,am,aM,lm,mv):
    out=[]
    for p in range(len(deb)):
        a,b=deb[p],fin[p]
        if s[a]<s_min and am<86400: continue
        w=a;v5=0.;d1=-10**9;ref=a
        for i in range(a,b):
            v5+=v[i];t=(s[i]//4)*4+3
            if i+1<b and s[i+1]<=t: continue
            while s[w]<=t-20: v5-=v[w];w+=1
            age=(t-s[a])*15
            if age<am: continue
            if age>aM: break
            while ref+1<b and s[ref+1]<=t-20: ref+=1
            if t-d1<480 or v5<50 or s[ref]>t-20: continue
            x=c[i];h=x/c[ref]-1
            if np.sqrt(16.4*x*1e9)<lm: continue
            if (.05<=h<=.6) if mv==0 else (-.05<=h<.05): out.append((t,p));d1=t
    return out
AGE={'jeune':(900,86400),'semaine':(86400,7*86400),'ancien':(7*86400,10**9)}
if __name__=='__main__':
    d,mode=sys.argv[1:3];D=Z.donnees(d);lo,hi=Z.FEN[mode];out=[]
    G=[(a,l,m,r) for a in AGE for l in(120,200,400) for m in(0,1) for r in range(5)] if mode=='decouverte' else [(sys.argv[3],int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6])-1)]
    memo={}
    for a,l,m,r in G:
        if (a,l,m) not in memo:
            A=np.array(sorted(signaux(*D,Z.j(1786320000+43200),0,*AGE[a],l,m)),np.int64).reshape(-1,2);memo={(a,l,m):A}
        A=memo[a,l,m];w=A[(A[:,0]>=lo)&(A[:,0]<hi)];n,np_=len(w),len(set(w[:,1]))
        if n<50: continue
        R=Z.tentatives(*D[:4],A[:,0],A[:,1],lo,hi,r,1.,3000 if mode=='decouverte' else 6000,7);x=Z.resume(R);x.update(k=f'{a} liq>={l} {"hausse" if m==0 else "calme"} S{r+1}',signaux=n,jetons=np_);out.append(x)
        if mode!='decouverte':
            for q in range(lo,hi,7*Z.J):
                z=R[(R[:,1]>=q)&(R[:,1]<q+7*Z.J)]
                if len(z): print('semaine',(q-lo)//(7*Z.J)+1,len(z),Z.resume(z))
    out.sort(key=lambda x:-x['reussies'])
    for x in out[:100]: print({k:(float(v) if hasattr(v,'dtype') else v) for k,v in x.items()})
