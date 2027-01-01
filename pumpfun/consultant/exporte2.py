# Fige le modèle version 2 (essai 24), appris du 20/08 au 07/10/2026 avec bruit. python3 exporte2.py
exec(open('robuste.py').read().split("if __name__")[0]);import json,hashlib
t=pd.concat([d,x]).sort_values('q').reset_index(drop=True);m,s=appr(t)
def n(a):
    if 'leaf_value' in a: return float('%.9g'%a['leaf_value'])
    assert a['decision_type']=='<=' and a['missing_type']=='None',a; return [a['split_feature'],a['threshold'],n(a['left_child']),n(a['right_child'])]
j=json.dumps(dict(nom='consultant16',version=2,mesures=F,seuil=float(s),arbres=[n(z['tree_structure']) for z in m.booster_.dump_model()['tree_info']]),separators=(',',':'));open('direct/modele.json','w').write(j);print(len(j),hashlib.sha256(j.encode()).hexdigest(),'seuil',s)
T=t[t.q>=29855000].sample(300,random_state=3);json.dump([dict(x=[float(v) for v in r],p=float(p)) for r,p in zip(T[F].values,m.predict(T[F]))],open(W+'parite.json','w'))
for nom in('bougies.json','gt2.json'):
    o=json.load(open(W+nom));p=m.predict(pd.DataFrame([z['x'] for z in o],columns=F))
    for z,v in zip(o,p): z['p']=float(v)
    json.dump(o,open(W+nom,'w'))
