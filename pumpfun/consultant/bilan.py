# python3 bilan.py état.json... : résultat, par période, et 2000 tirages au hasard (même séance, mise, sorties)
import json,sys,random,numpy as np
from moteur import *
W='/root/w/';LOT2=any('c'+k in f for f in sys.argv[1:] for k in ('4','5','6','7','8','9','10','11','12','13','14'))
S=json.load(open(W+('s5.json' if any('c1'+k in f for f in sys.argv[1:] for k in '234') else 's4.json' if any('c9' in f or 'c1'+k in f for f in sys.argv[1:] for k in '01') else 's3.json' if any('c7' in f or 'c8' in f for f in sys.argv[1:]) else 's2.json' if LOT2 else 'sa2.json')));NA=len(S);S+=[] if LOT2 else [s for s in json.load(open(W+'sb_0_54.json')) if s['C']]
MM={(i,j):minutes(C) for i,s in enumerate(S) for j,C in enumerate(s['C'])}
def res(i,j,a,mise=None): return trade(S[i]['C'][j],mise or a['mise'],a['stop'],a.get('objectif'),a['duree'],a.get('suiveur'),MM[i,j])[0]
if __name__=='__main__':
  for f in sys.argv[1:]:
    e=json.load(open(f));T=e['T'];x=np.array([t['rendu']/t['a']['mise']-1 for t in T]);g=np.array([t['rendu']-t['a']['mise'] for t in T]);s=np.array([t['s'] for t in T])
    j=np.array([x[s==k].sum() for k in set(s)]);n=len(x);et=(sum((x[s==k]-x.mean()).sum()**2 for k in set(s)))**.5/n
    print(f"\n{f.split('/')[-1]} solde {e['solde']:.2f} i={e['i']} trades {n} net moyen {x.mean()*100:+.1f} % (et {et*100:.1f}) sans 3 meilleurs {np.sort(x)[:-3].mean()*100:+.1f} % gagnants {(x>0).mean()*100:.0f} % pire {x.min()*100:.0f}")
    for nom,m in (('sept-7 oct',s<NA),('8 oct-nov',s>=NA)):
        if m.any(): print('  ',nom,m.sum(),f'net {x[m].mean()*100:+.1f} % {g[m].sum():+.2f} EUR')
    R=random.Random(1);Z=[];G=[]
    V=[[res(t['s'],k,t['a'])-t['a']['mise'] for k in range(len(S[t['s']]['C']))] for t in T]
    for _ in range(2000): q=[R.choice(v) for v in V];G.append(40+sum(q));Z.append(np.mean([a/t['a']['mise'] for a,t in zip(q,T)]))
    print('   hasard : net moyen %+.1f %%, solde médian %.1f, 95e %.1f, part au-dessus de 80 : %.4f ; le consultant bat %.1f %% des tirages (net moyen)'%(np.mean(Z)*100,np.median(G),np.percentile(G,95),np.mean(np.array(G)>=80),(np.array(Z)<x.mean()).mean()*100))
