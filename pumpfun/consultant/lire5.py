import json,sys,collections;from fiches import *
E=[e for s in json.load(open(sys.argv[1])) for e in s['E']];U={e['m']:e['uri'] for e in E};T=time.time()
with cf.ThreadPoolExecutor(16) as p: F=dict(zip(U,p.map(fiche,U.items())))
print(round(time.time()-T),collections.Counter(f['etat'][:12] for f in F.values()),flush=True)
I={num(f.get('twitter')) or num(f.get('website')) for f in F.values()}-{None}
with cf.ThreadPoolExecutor(6) as p: R=list(p.map(tweet,I))
print('FIN',round(time.time()-T),len(I),collections.Counter(r['etat'] for r in R))
