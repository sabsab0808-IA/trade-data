# Lot 5, étape 2 : candidats, tweets et portefeuilles. python3 seances5.py sel | exam
import duckdb,json,sys,random,numpy as np;from fiches import *
ex=sys.argv[1]=='exam';J=86400000;c=duckdb.connect(W+'p.db',read_only=True);c.execute("set memory_limit='11GB'")
c.execute("create temp table ne as select pid,min(mn) d from m1 group by pid")
c.execute(f"create temp table g as select wid,(t1+20000)//{J} j,count(*) n,sum(least(n20,1)) s from '{W}ep.parquet' where a20*1e9>=1000 group by all")
O=[];jn=None
for s in json.load(open(W+('e5x.json' if ex else 'e5.json'))):
    t=s['t'];q=t//60;E=s['E']
    if len(E)<2: continue
    if t//86400!=jn: jn=t//86400;c.execute("create or replace temp table no as select wid,sum(n) n,sum(s)/(sum(n)+20) s from g where j<? group by wid having sum(n)>=15",[jn])
    for e in E:
        f=fiche((e['m'],e['uri']));i=num(f.get('twitter')) or num(f.get('website'));tw=f.get('twitter','')
        e['fi']=f['etat']=='ok';e['desc']=f.get('description','');e['site']=f.get('website','');e['tg']=bool(f.get('telegram'))
        if i and quand(i)<t*1000:
            x=tweet(i);e['tw']=dict(age=round((t*1000-quand(i))/60000),avant=round((e['ts']-quand(i))/60000),auteur=x.get('auteur') or (re.search(r'(?:x|twitter)\.com/([^/?]+)/status',tw+' '+e['site']) or [0,'?'])[1],texte=x.get('texte','texte indisponible') or '(image ou vidéo seule)')
        else: e['lien']='communauté X' if 'communities' in tw else 'recherche X' if 'search' in tw else 'compte X @'+re.split(r'[/?]',tw.split('.com/')[1])[0] if re.search(r'(x|twitter)\.com/',tw) else 'aucun lien X'
    r=random.Random(t);E.sort(key=lambda e:(-e['v'],e['m']));C=sorted([e for e in E if 'tw' in e],key=lambda e:(-e['n24'],-e['v']))[:3]
    C+=[e for e in E if e not in C][:5-len(C)];b=[e for e in E if e not in C];C+=r.sample(b,min(6-len(C),len(b)));r.shuffle(C);o=[]
    for e in C:
        p=e['pid'];d=c.execute("select wid,b,q,k,n,s from t left join no using(wid) where pid=? and ts>=? and ts<?",[p,t*1000-3600000,t*1000]).df();A=d[d.b];V=d[~d.b];qa=A.q.sum();qv=V.q.sum();z=lambda y,w,m:float(y.q[m].sum()/w) if w>0 else 0.
        ga=A.groupby('wid').k.sum().nlargest(10);na=A[A.s.notna()]
        w=dict(na=int(A.wid.nunique()),nv=int(V.wid.nunique()),ga=float(A.groupby('wid').q.sum().max()/qa) if qa else 0,gv=float(V.groupby('wid').q.sum().max()/qv) if qv else 0,ab=z(A,qa,A.s>0),am=z(A,qa,A.s<-.1),ai=z(A,qa,A.s.isna()),vb=z(V,qv,V.s>0),vm=z(V,qv,V.s<-.1),nbon=int(A.wid[A.s>0].nunique()),moy=float((na.q*na.s).sum()/na.q.sum()) if len(na) else None,rob=z(A,qa,A.n>500),rev=float(V[V.wid.isin(ga.index)].k.sum()/ga.sum()) if len(ga) else 0)
        B=c.execute("select mn-?,o,h,l,c,v from m1 where pid=? and mn>=? and mn<=? order by mn",[q,p,q-1500,q+250]).fetchall();e.pop('uri');e.update(w=w,b=B,age_min=e['age'],nb=len(d),ach=float(qa/(qa+qv)) if qa+qv else 0);o.append(e)
    O.append(dict(t=t,n=len(E),C=o))
json.dump(O,open(W+('ex5.json' if ex else 's5.json'),'w'));al=[e for s in O for e in s['C']];print(len(O),len(al),'tweet',sum('tw' in e for e in al),'texte',sum('tw' in e and e['tw']['texte']!='texte indisponible' for e in al),'fiche',sum(e['fi'] for e in al))
