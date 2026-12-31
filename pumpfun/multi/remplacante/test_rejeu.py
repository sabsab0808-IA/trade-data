import rejeu as Z
def J(C,V=None,H=None,L=None,p='x'):
    b={i*300:[C[i-1] if i else C[0],(H or {}).get(i,0),(L or {}).get(i,9),C[i],(V or {}).get(i,10)] for i in range(len(C))}
    return Z.Jeton(p,b,-40*86400,'cohorte')
u=2e-5
s=J([u]*400,H={302:1.21*u});n,j,m=Z.trade(s,300);assert m=='objectif' and j==302 and .12<n<.17,(n,j,m)
s=J([u]*400,H={302:1.3*u},L={302:.5*u});assert Z.trade(s,300)[2]=='stop'
s=J([u]*302+[.1*u]*98);n,j,m=Z.trade(s,300);assert m=='stop' and n<-.88         # pool vidé : pas de stop miracle
s=J([u]*400);n,j,m=Z.trade(s,300);assert m=='temps' and j==324 and -.07<n<-.03,(n,j)
assert s.autorise(300) and not s.autorise(200)
assert not Z.Jeton('y',{0:[u,u,u,u,10],300*400:[u,u,u,u,10]},0,'c').autorise(300)     # trop jeune
C=[u]*330+[1.02*u];s=J(C,V={330:31});assert Z.C(s,330) and not Z.C(J(C,V={330:29}),330)
C=[u]*320+[.8*u]*6+[.82*u,.84*u];s=J(C);assert Z.B(s,327) and not Z.B(s,325)
C=[u]*40+[1.5*u]*240+[1.3*u]*40+[1.35*u];s=J(C,V={320:25},H={i:1.3*u for i in range(281,320)});s.H=[max(o,c) for o,c in zip(s.O,s.C)];assert Z.A(s,320)
M=[J([u]*(310-12)+[u*(1+k/100)]*12,p=str(k)) for k in range(1,8)];E=[(s,309) for s in M];assert [x[0].p for x in Z.signaux('D',E)]==['7'] and not Z.signaux('D',E[:4])
T=[J([u]*330+[1.02*u]*80,V={330:31}),J([u]*410,p='z')];o=Z.rejoue(T,300*300,360*300,'C');assert len(o)==1 and o[0]['tem']<0
# aucune lecture du futur : changer les bougies après i ne change pas les signaux
import random
random.seed(1);C=[u]
for _ in range(900): C.append(C[-1]*(1+random.gauss(0,.02)))
V={i:random.expovariate(.1) for i in range(901)};a=J(C,V);b=J(C[:601]+[9*u]*300,V)
for f in (Z.A,Z.B,Z.C): assert [f(a,i) for i in range(300,601)]==[f(b,i) for i in range(300,601)]
print('tout est juste')
