# Autres graines (aucune ne sert à choisir)
import sys;sys.argv=['x','rien'];sys.path.insert(0,'/root/w/src')
import m1,pandas as pd,re,inspect
src=inspect.getsource(m1.appr)
for g in(1,2,3,4):
    exec(src.replace('seed=7',f'seed={g}').replace('num_threads=4','num_threads=3'),m1.__dict__);R=[]
    for nom,X in(('avec',m1.X),('sans',m1.SW)):
      for per,w in(('dev',(0,1,2)),('examen',(3,4,5))):
        q=pd.concat([m1.semaine(m1.D0+i*7*m1.J,'15',X)[0].assign(sem=i) for i in w]);b=m1.bilan(m1.sans_double(q[q.rang<=.003],'15'),'n15');R.append(f"{nom} {per} n={b['n']} {b['net']:.1f} (et {b['et']:.1f})")
    print(g,' | '.join(R),flush=True)
