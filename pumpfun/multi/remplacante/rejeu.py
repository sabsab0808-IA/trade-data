"""Rejeu du protocole REMPLACANTE.md. Usage : rejeu.py DOSSIER_DONNEES decouverte|confirmation|compte [règle]"""
import json,glob,os,sys,math,bisect
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import robot_multi as R
PAS=300
MISE=8*1.06/64   # 8 euros en SOL, ordre de grandeur (n'agit que sur le réseau et l'impact)
def charge(d):
    U=json.load(open(d+'/univers.json'));T={}
    for f in glob.glob(d+'/s/*.json'):
        p=os.path.basename(f).rsplit('_',1)[0];j=json.load(open(f))
        for x in j.get('data',{}).get('attributes',{}).get('ohlcv_list',[]): T.setdefault(p,{})[int(x[0])]=x[1:]
    A=json.load(open(d+'/ages.json'))      # pool -> date de création (s)
    return {p:Jeton(p,b,A[p],U[p][2]) for p,b in T.items() if A.get(p)}
class Jeton:
    """bougies continues : une bougie sans échange garde la clôture, volume 0"""
    def __init__(s,p,b,ne,groupe):
        s.p,s.ne,s.groupe=p,ne,groupe;s.t0=min(b);n=(max(b)-s.t0)//PAS+1;s.O=[];s.H=[];s.L=[];s.C=[];s.V=[];s.reel=[]
        c=b[s.t0][0]
        for i in range(n):
            x=b.get(s.t0+i*PAS)
            o,h,l,c2,v=x if x else (c,c,c,c,0)
            s.O.append(o);s.H.append(max(o,h,c2));s.L.append(min(o,l,c2));s.C.append(c2);s.V.append(v);s.reel.append(bool(x));c=c2
        s.S=[0]
        for v in s.V: s.S.append(s.S[-1]+v)
    def i(s,t): return (t-s.t0)//PAS                       # bougie commencée à t
    def autorise(s,i): return 288<=i<len(s.C) and s.t0+(i+1)*PAS-s.ne>=30*86400 and s.C[i]*1e9>=9820 and s.S[i+1]-s.S[i-287]>=500
def vol(s,a,b): return (s.S[b]-s.S[a])/(b-a)
def A(s,i):
    c=s.C[i]
    return c>=1.2*s.C[i-288] and c>max(s.H[i-12:i]) and s.V[i]>=2*vol(s,i-12,i)>0 and min(s.C[i-71:i+1])<=.9*max(s.H[i-287:i+1])
def B(s,i):
    b=min(s.L[i-11:i+1]);return b<=.85*max(s.H[i-23:i+1]) and s.C[i]>=1.04*b and s.C[i]>s.O[i] and s.C[i-1]>s.O[i-1] and s.V[i]>=vol(s,i-12,i)>0
def C(s,i):
    h=max(s.H[i-72:i]);return h<=1.1*min(s.L[i-72:i]) and s.C[i]>h and s.V[i]>=3*vol(s,i-72,i)>0
def signaux(r,E):                                          # E : [(jeton, i)] autorisés à cet instant
    if r!='D': return [x for x in E if {'A':A,'B':B,'C':C}[r](*x)]
    if len(E)<5: return []
    h=sorted((s.C[i]/s.C[i-12]-1,k) for k,(s,i) in enumerate(E))
    n=len(h);med=(h[(n-1)//2][0]+h[n//2][0])/2
    return [E[h[-1][1]]] if h[-1][0]>=.05 and med>0 else []
def trade(s,i):
    """signal à la clôture de la bougie i ; rend (net, bougie de sortie, motif) ou None"""
    k=next((j for j in range(i+1,min(i+4,len(s.O))) if s.reel[j]),None)
    if k is None: return None
    def q(px): mc=px*1e9;return dict(px=px,mc=mc,liq=math.sqrt(16.4*mc))
    e=s.O[k];qte=R.achat(q(e),MISE)
    for j in range(k,len(s.C)):
        px=None
        if s.L[j]<=.9*e: px,m=min(.9*e,s.C[j]),'stop'
        elif s.H[j]>=1.2*e: px,m=1.2*e,'objectif'
        elif j-k>=23: px,m=s.C[j],'temps'
        if px: return R.vente(q(max(px,1e-15)),qte)/MISE-1,j,m
    return None
def rejoue(T,a,b,regles):
    out=[];libre={}
    for t in range(a,b,PAS):
        E=[(s,s.i(t)) for s in T if s.t0<=t];E=[x for x in E if x[0].autorise(x[1])]
        for r in regles:
            for s,i in signaux(r,E):
                if libre.get((r,s.p),0)>t: continue
                x=trade(s,i)
                if not x: continue
                W=[w[0] for z,k in E if z is not s and (w:=trade(z,k))]
                libre[r,s.p]=s.t0+(x[1]+1)*PAS+3600
                out.append(dict(r=r,p=s.p,g=s.groupe,t=t,net=x[0],m=x[2],tem=sum(W)/len(W) if W else None))
    return out
def resume(L):
    if not L: return dict(n=0)
    N=sorted(x['net'] for x in L);n=len(N);J={}
    for x in L: J.setdefault(x['t']//86400,[]).append(x['net'])
    m=sum(N)/n;se=math.sqrt(sum(sum(v-m for v in d)**2 for d in J.values()))/n;W=[x for x in L if x['tem'] is not None]
    return dict(n=n,jours=len(J),jetons=len({x['p'] for x in L}),net=round(100*m,2),se=round(100*se,2),gagn=round(100*sum(v>0 for v in N)/n),sans3=round(100*sum(N[:-3])/(n-3),2) if n>3 else None,
        temoin=round(100*sum(x['tem'] for x in W)/len(W),2) if W else None,sorties={k:sum(x['m']==k for x in L) for k in ('objectif','stop','temps')})
FEN={'decouverte':(1795046400,1796947200),'confirmation':(1796947200+4*3600,1798675200-2*3600)}   # 19/11-10/12 ; 11/12-30/12
if __name__=='__main__':
    d,mode=sys.argv[1:3];T=list(charge(d).values());print(len(T),'jetons, dont cohorte',sum(s.groupe=='cohorte' for s in T))
    if mode=='confirmation': assert len(sys.argv)==4,'une seule règle, choisie à la découverte'
    L=rejoue(T,*FEN[mode],sys.argv[3] if len(sys.argv)>3 else 'ABCD')
    for r in sorted({x['r'] for x in L}):
        Z=[x for x in L if x['r']==r];print(r,resume(Z));print('  cohorte seule',resume([x for x in Z if x['g']=='cohorte']))
    json.dump(L,open(f'{d}/res_{mode}.json','w'))
