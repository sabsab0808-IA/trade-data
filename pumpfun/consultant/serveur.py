# Sert les séances une par une, sans date ni nom. python3 serveur.py PORT données.json etats/
import json,sys,os
from http.server import BaseHTTPRequestHandler,HTTPServer
from moteur import *
S=[];E=sys.argv[3];TOT=int(sys.argv[4]);DEB=29799116;N='ABCDEF'   # DEB : première minute des données, plus vieux = âge inconnu
os.makedirs(E,exist_ok=True)
def lit(): S[:]=[s for f in sys.argv[2].split(',') if os.path.exists(f) for s in json.load(open(f)) if s['C']]
def s2(x): return f'{x:.0f}' if 20<=x<1000 else f'{float(f"{x:.2g}"):g}' if x<1000 else f'{float(f"{x:.3g}"):.0f}'
def pf(w):
    pc=lambda x:f'{x*100:.0f} %';return f"  portefeuilles 1 h : {w['na']} acheteurs, {w['nv']} vendeurs | plus gros acheteur {pc(w['ga'])}, plus gros vendeur {pc(w['gv'])} | achats : bons {pc(w['ab'])} ({w['nbon']}), mauvais {pc(w['am'])}, sans note {pc(w['ai'])}, robots {pc(w['rob'])} | ventes : bons {pc(w['vb'])}, mauvais {pc(w['vm'])} | note moy. {'-' if w['moy'] is None else format(w['moy'],'+.3f')} | 10 plus gros acheteurs : {pc(w['rev'])} revendu"
def jeune(n,C):
    b=[x for x in C['b'] if x[0]<0];p=b[-1][4];a=C['age_min'];d=C.get('tw');q=[];c=None;du=lambda m:f'{m} min' if m<180 else f'{m/60:.0f} h' if m<2880 else f'{m/1440:.0f} jours'
    for k in range(-60,0,5):
        z=[x for x in b if k<=x[0]<k+5]
        if z: c=z[-1][4]
        q.append((s2(c/p*100) if c else '-')+'('+s2(sum(x[5] for x in z))+')')
    m=' '.join(s2(x[4]/p*100) for x in b if x[0]>=-10)
    r=[f"{n}: « {C['nom'][:40]} » ({C['sy'][:15]}) | pool ouvert depuis {du(a)} | capi {s2(p*1e9)} SOL | vol 15 min {s2(C['v'])} SOL | {C['nb']} échanges 1h, {C['ach']*100:.0f} % d'achats | haut/bas depuis l'ouverture {s2(max(x[2] for x in b)/p*100)}/{s2(min(x[3] for x in b)/p*100)}",
     f"  X : tweet de @{d['auteur']}, publié il y a {du(d['age'])} ({du(max(0,d['avant']))} avant la création du jeton) : « {d['texte'][:280]} »" if d else '  X : '+(C.get('lien','?') if C['fi'] else 'fiche illisible'),
     f"  hype : {C['n1']} jetons du même nom en 1 h, {C['n24']} en 24 h, celui-ci est le n° {C['rang']} | créateur : {C['crea']} jetons avant"+(f" | description : {C['desc'][:160]}" if C['desc'] else '')+(f" | site : {C['site'][:60]}" if C['site'] and not d else ''),
     f"  par 5 min, 100=maintenant, prix(volume SOL) : {' '.join(q)} | 10 dernières minutes : {m}",pf(C['w'])]
    return '\n'.join(r)
def vue(i,e):
    s=S[i];o=[f"SÉANCE {i+1}/{TOT} | solde {e['solde']:.2f} EUR | heure UTC {s['t']//3600%24}h | jetons éligibles {s['n']}"]
    for n,C in zip(N,s['C']):
        if 'n24' in C: o.append(jeune(n,C));continue
        b=[x for x in C['b'] if x[0]<0];H=C.get('h')
        if not H:
            d={}
            for x in b: k=x[0]//60*60;a=d.setdefault(k,[k,x[1],x[2],x[3],x[4],0]);a[2]=max(a[2],x[2]);a[3]=min(a[3],x[3]);a[4]=x[4];a[5]+=x[5]
            H=[d[k] for k in sorted(d)]
        p=(b or H)[-1][4];v=lambda m:sum(x[5] for x in H if x[0]>=-m);hh={x[0]//60:x for x in H};L=[];c=None
        for k in range(-24,0):
            if k in hh: c=hh[k][4]
            if k%2: L.append(s2(c/p*100) if c else '-')
        h24=max(x[2] for x in H if x[0]>=-1440);l24=min(x[3] for x in H if x[0]>=-1440);q=[];c=None;bb=[x for x in b if x[0]<-60]
        if bb: c=bb[-1][4]
        for k in range(-60,0,5):
            z=[x for x in b if k<=x[0]<k+5]
            if z: c=z[-1][4]
            q.append((s2(c/p*100) if c else '-')+'('+s2(sum(x[5] for x in z))+')')
        a=C['age_min'];extra=f" | {C['nb']} échanges 1h, {C['ach']*100:.0f} % d'achats" if 'nb' in C else '';o.append(f"{n}: âge {'>' if C.get('vieux',s['t']//60-a<=DEB+120) else ''}{a/60:.1f} h | capi {s2(p*1e9)} SOL | vol SOL 1h {s2(v(60))}, 6h {s2(v(360))}, 24h {s2(v(1440))}{extra} | haut/bas 24h {s2(h24/p*100)}/{s2(l24/p*100)}\n  24 h (clôture toutes les 2 h, 100=maintenant): {' '.join(L)}\n  dernière heure par 5 min, prix(volume): {' '.join(q)}")
        if 'w' in C:
            w=C['w'];pc=lambda x:f'{x*100:.0f} %';o.append(f"  portefeuilles 1 h : {w['na']} acheteurs, {w['nv']} vendeurs | plus gros acheteur {pc(w['ga'])} des achats, plus gros vendeur {pc(w['gv'])} des ventes | achats : bons {pc(w['ab'])} ({w['nbon']} portef.), mauvais {pc(w['am'])}, sans note {pc(w['ai'])}, robots {pc(w['rob'])} | ventes : bons {pc(w['vb'])}, mauvais {pc(w['vm'])} | note moyenne acheteurs {'-' if w['moy'] is None else format(w['moy'],'+.3f')} | 10 plus gros acheteurs 24 h : {pc(w['rev'])} déjà revendu")
    return '\n'.join(o)
def charge(c): 
    f=f'{E}/{c}.json';return json.load(open(f)) if os.path.exists(f) else dict(solde=40.0,i=0,T=[],notes={})
def fini(e): return e['i']>=TOT or e['solde']<4
def voir(c):
    lit();e=charge(c)
    if not fini(e) and e['i']>=len(S): return 'ATTENDRE : la séance suivante se prépare. Redemande-la (GET) dans 2 minutes.'
    return f"TERMINÉ. Solde final {e['solde']:.2f} EUR, {len(e['T'])} trades." if fini(e) else vue(e['i'],e)
def valide(c,d):
    lit();e=charge(c)
    if fini(e) or e['i']>=len(S): return voir(c)
    if d.get('seance')!=e['i']+1: return f"ERREUR : la séance en cours est la {e['i']+1}"
    A=d.get('achats',[]);s=S[e['i']];nb=len(s['C'])
    try:
        assert len(A)<=3,'3 achats au plus';assert len({a['jeton'] for a in A})==len(A),'jeton en double'
        for a in A:
            assert a['jeton'] in N[:nb],'jeton inconnu';assert a['mise']>=3,'mise minimale 3';assert .02<=a['stop']<=.9,'stop entre 0.02 et 0.9';assert 5<=a['duree']<=240,'durée 5 à 240'
            assert a.get('objectif') is None or .02<=a['objectif']<=20,'objectif 0.02 à 20 ou null';assert a.get('suiveur') is None or .02<=a['suiveur']<=.9,'suiveur'
        assert sum(a['mise'] for a in A)<=e['solde']+.001,'mises supérieures au solde'
    except (AssertionError,KeyError,TypeError) as x: return f'ERREUR : {x!r}. Rien enregistré.'
    o=[f"RÉSULTAT SÉANCE {e['i']+1}"];g=0
    for a in A:
        r,m,t,v=trade(s['C'][N.index(a['jeton'])],a['mise'],a['stop'],a.get('objectif'),a['duree'],a.get('suiveur'));g+=r-a['mise'];e['T'].append(dict(s=e['i'],a=a,rendu=r,motif=m,min=t,brut=v))
        o.append(f"  {a['jeton']}: mise {a['mise']:.2f}, {m} à {t} min, prix {v*100:+.1f} %, net {(r/a['mise']-1)*100:+.1f} % ({r-a['mise']:+.2f} EUR)")
    for n,C in zip(N,s['C']):
        M=minutes(C);p=M[0][2];o.append(f"  suite de {n} (%) : 15 min {100*(M[15][2]/p-1):+.0f}, 60 min {100*(M[60][2]/p-1):+.0f}, 240 min {100*(M[240][2]/p-1):+.0f}, plus haut {100*(max(x[0] for x in M[1:241])/p-1):+.0f}, plus bas {100*(min(x[1] for x in M[1:241])/p-1):+.0f}")
    if d.get('note'): e['notes'][e['i']]=str(d['note'])[:600]
    e['solde']+=g;e['i']+=1;json.dump(e,open(f'{E}/{c}.json.t','w'));os.replace(f'{E}/{c}.json.t',f'{E}/{c}.json');return '\n'.join(o)+'\n\n'+voir(c)
class K(BaseHTTPRequestHandler):
    def rep(s,t,k=200): t=(t+'\n').encode();s.send_response(k);s.send_header('Content-Length',str(len(t)));s.end_headers();s.wfile.write(t)
    def do_GET(s): s.rep(voir(s.path.strip('/')) if s.path.strip('/').isalnum() else '?')
    def do_POST(s):
        c=s.path.strip('/')
        try: d=json.loads(s.rfile.read(int(s.headers['Content-Length'])))
        except Exception as x: return s.rep(f'ERREUR JSON {x}')
        s.rep(valide(c,d) if c.isalnum() else '?')
    def log_message(s,*a): pass
if __name__=='__main__': HTTPServer(('127.0.0.1',int(sys.argv[1])),K).serve_forever()
