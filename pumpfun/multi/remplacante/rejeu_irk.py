"""Les règles déjà figées I, R et K sur la fenêtre de découverte (19/11-10/12). Aucun réglage, pas de nouvel essai.
Écarts avec le robot : une décision par 5 min au lieu d'une par minute, achats/ventes inconnus (I plus large), filtre porteurs absent."""
import sys,rejeu as Z
V60=lambda s,i:s.S[i+1]-s.S[i-11]
def I(s,i): return .03<=s.C[i]/s.C[i-1]-1<=.15 and s.V[i]>=max(5,V60(s,i)/4)
def Rb(s,i): return -.30<=s.C[i]/s.C[i-1]-1<=-.08 and s.V[i]>=max(5,V60(s,i)/6)
def K(s,i):
    if (s.t0+(i+1)*300)%3600 or i<300: return False
    return s.C[i]>max(s.H[i-299:i-11]) and V60(s,i)>=2*(s.S[i-11]-s.S[i-299])/24>0
SORT={'I':(1.2,.9,12),'R':(1.2,.9,12),'K':(9e9,.85,48)}
def trade(r):
    h,b,n=SORT[r]
    def f(s,i):
        k=next((j for j in range(i+1,min(i+4,len(s.O))) if s.reel[j]),None)
        if k is None: return None
        q=lambda px:dict(px=px,mc=px*1e9,liq=Z.math.sqrt(16.4*px*1e9));e=s.O[k];a=Z.R.achat(q(e),Z.MISE)
        for j in range(k,len(s.C)):
            px=None
            if s.L[j]<=b*e: px,m=min(b*e,s.C[j]),'stop'
            elif s.H[j]>=h*e: px,m=h*e,'objectif'
            elif j-k>=n-1: px,m=s.C[j],'temps'
            if px: return Z.R.vente(q(max(px,1e-15)),a)/Z.MISE-1,j,m
    return f
T=list(Z.charge(sys.argv[1]).values())
for r,f in (('I',I),('R',Rb),('K',K)):
    Z.signaux=lambda _,E:[x for x in E if f(*x)];Z.trade=trade(r)
    print(r,Z.resume(Z.rejoue(T,*Z.FEN['decouverte'],[r])))
