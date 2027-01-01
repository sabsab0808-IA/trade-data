# Essais 20 à 23 : ce que le consultant 15 perd sans notes de portefeuilles. python3 ablation.py (après direct.py)
import sys;sys.argv=['auto','rien','0','0']
exec(open('auto.py').read().split("if sys.argv[1]=='sel'")[0]);TOUT=F
A='age cap v15 v5 v60 rot cv5 cv1 haut bas r1 r3 r5 r10 r15 r30 r60 vol hausse pire heure'.split();N='n1 n24 rang crea vie'.split();C='na nv nb ga gv ach rev ar tm'.split()
x=pd.read_parquet(W+'sx.parquet').sort_values('q').reset_index(drop=True);a=d[d.q<e(9,21)];b=d[d.q>=e(9,21)+180].copy()
for n,G in dict(A=A,B=A+N,C=A+C,D=A+N+C,complet=TOUT).items():
    F=G;y=2;f=.005;print(n,len(G));m,S=seuils(a,y);b['p']=m.predict(b[F]);ligne('   21/09-07/10',joue(b,b.p>=S[f],y));m,S=seuils(d,y);x['p']=m.predict(x[F]);ligne('   20/08-31/08',joue(x,x.p>=S[f],y))
