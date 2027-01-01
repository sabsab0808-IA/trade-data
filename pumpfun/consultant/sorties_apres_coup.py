import json,sys,numpy as np,itertools;sys.path.insert(0,'.')
from moteur import *
W='/root/w/';A=json.load(open(W+'sa2.json'))+[s for s in json.load(open(W+'sb_0_54.json')) if s['C']];B=json.load(open(W+'s2.json'))
def picks(ks,S):
    r=[]
    for k in ks:
        for t in json.load(open(f'resultats/c{k}.json'))['T']: r.append((t['s'],'ABCDEF'.index(t['a']['jeton'])))
    return r
for nom,S,ks in (('lot1',A,'123'),('lot2',B,'456')):
    P=picks(ks,S);U=sorted(set(P));M={u:minutes(S[u[0]]['C'][u[1]]) for u in U}
    allu=[(i,j) for i,s in enumerate(S) for j in range(len(s['C']))];MA={u:minutes(S[u[0]]['C'][u[1]]) for u in allu}
    print(nom,len(P),'choix',len(U),'distincts')
    for m in (15,60,240): 
        f=lambda D,K:np.mean([min(D[u][m][2]/D[u][0][2]-1,3) for u in K])*100
        print(f'  brut {m} min : choisis {f(M,U):+.1f} %  tous {f(MA,allu):+.1f} %')
    R=[]
    for st,ob,du,su in itertools.product((.1,.2,.3,.5,.9),(.2,.4,.8,1.5,3,None),(15,60,240),(None,.2,.4)):
        x=np.array([trade(S[u[0]]['C'][u[1]],8,st,ob,du,su,M[u])[0]/8-1 for u in U]);R.append((x.mean()*100,x.std()/len(x)**.5*100,st,ob,du,su))
    R.sort(key=lambda r:-r[0]);print('  meilleures sorties après coup sur 270 :',[tuple(np.round([v if v else 0 for v in r],2).tolist()) for r in R[:3]],'positives',sum(r[0]>0 for r in R))
