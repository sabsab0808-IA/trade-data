# Juge anti-rug lisible en direct : arbres en JSON + cas de parité
import sys;sys.argv=['x','rien'];sys.path.insert(0,'/root/w/src')
import m1,json,numpy as np
X='r5 v5 r60 v60 r1440 v1440 mc age n5 achn5 heure'.split();d=m1.d.assign(n5=np.nan,achn5=np.nan);F=m1.D0+42*m1.J
a=d[d.t<F-3*m1.J-3*m1.H];v=d[(d.t>=F-3*m1.J)&(d.t<F-3*m1.H)]
m=m1.appr(a,a.n60.clip(upper=1),X);p=m.predict(v[X].astype('float32'));s10,s25=np.quantile(p,[.1,.25])
for n,w in(('refus 25%',p<s25),('refus 10%',p<s10),('accepté',p>=s25)): print(n,int(w.sum()),'perd >50% en 1h',round(100*(v.b60[w]<-.5).mean(),1),'net',round(100*v.n60[w].mean(),1))
def t(n):
    if 'leaf_value' in n: return round(n['leaf_value'],6)
    assert n['decision_type']=='<='
    return [n['split_feature'],float(f"{n['threshold']:.9g}"),int(n['missing_type']=='NaN' and n['default_left']) if n['missing_type']=='NaN' else 2,t(n['left_child']),t(n['right_child'])]
json.dump(dict(version=2,mesures=X,refus10=s10,refus25=s25,arbres=[t(x['tree_structure']) for x in m.dump_model()['tree_info']]),open('juge.json','w'),separators=(',',':'))
i=v.sample(500,random_state=1);json.dump([[[None if np.isnan(y) else float(y) for y in r],float(q)] for r,q in zip(i[X].astype('float32').values,m.predict(i[X].astype('float32')))],open('parite.json','w'))
