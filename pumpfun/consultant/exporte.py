# Fige le modèle du consultant 16 (jeu A) : appris du 20/08 au 07/10/2026. python3 exporte.py
import sys;sys.argv=['auto','rien','0','0']
exec(open('auto.py').read().split("if sys.argv[1]=='sel'")[0]);import json,hashlib
F='age cap v15 v5 v60 rot cv5 cv1 haut bas r1 r3 r5 r10 r15 r30 r60 vol hausse pire heure'.split();y=2;f=.005
t=pd.concat([d,pd.read_parquet(W+'sx.parquet')]).sort_values('q').reset_index(drop=True);m,S=seuils(t,y);D=m.booster_.dump_model()
def n(a):
    if 'leaf_value' in a: return float('%.9g'%a['leaf_value'])
    assert a['decision_type']=='<=' and a['missing_type']=='None',a; return [a['split_feature'],a['threshold'],n(a['left_child']),n(a['right_child'])]
J=dict(nom='consultant16',mesures=F,seuil=float(S[f]),arbres=[n(x['tree_structure']) for x in D['tree_info']]);s=json.dumps(J,separators=(',',':'));open('direct/modele.json','w').write(s);print(len(s),hashlib.sha256(s.encode()).hexdigest(),'seuil',S[f],{k:float(v) for k,v in S.items()})
T=t[t.q>=29855000].sample(300,random_state=3);json.dump([dict(x=[float(v) for v in r],p=float(p)) for r,p in zip(T[F].values,m.predict(T[F]))],open('/root/w/parite.json','w'))
T.assign(p=m.predict(T[F]))[['pid','q','p']+F].to_parquet(W+'parite.parquet');p=m.predict(t[F][t.q>=t.q.max()-3*1440]);print('notes des 3 derniers jours, quantiles',np.quantile(p,[.5,.9,.98,.995]).round(4))
