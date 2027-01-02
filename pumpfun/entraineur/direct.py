"""Compare en direct les achats « passe » et « refusé / rug probable ». Usage : direct.py DOSSIER (garde un cumul dans cumul.json)
Méthode écrite le 02/01/2027 à 1h20 (Paris), après avoir vu 2 trades « passe » et 1 « refusé », avant toute comparaison :
- exclus : t < 1798770307 (version 1), avis absent, trades à cheval sur une coupure ;
- une seule valeur par jeton et par heure d'achat : moyenne des nets de tous les robots qui l'ont pris ;
- verdict seulement à 30 jetons « passe » et 30 « refusés ou rug probable » : le juge est utile si les refusés perdent plus, écart > 2 erreurs types."""
import json,sys,os,urllib.request,collections,statistics as st
D=sys.argv[1];os.makedirs(D,exist_ok=True);F=D+'/cumul.json';C=json.load(open(F)) if os.path.exists(F) else {}
for f in('etat','testeurs','agressif','etapes'):
    try: d=json.load(urllib.request.urlopen(urllib.request.Request(f'https://robot-pumpfun-eclaireur.hautecasse.workers.dev/{f}.json',headers={'User-Agent':'curl/8'}),timeout=40))
    except Exception as e: print(f,'illisible',e);continue
    K=[(c['debut'],c['fin']) if 'fin' in c else None for c in d.get('coupures',[]) if isinstance(c,dict) and 'debut' in c]
    if None in K: print('coupures sans fin',f)
    K=[k for k in K if k]
    for t in d.get('trades',[]):
        if 'avis' not in t or t['t']<1798770307 or any(t['t']<=a and t['tx']>=b for a,b in K): continue
        C['|'.join(map(str,(f,t.get('testeur',t.get('regle')),t.get('sortie'),t['mint'],t['t'])))]=dict(mint=t['mint'],t=t['t'],net=t['net'],avis=t['avis'],note=t.get('note'))
json.dump(C,open(F,'w'));G=collections.defaultdict(list)
for x in C.values(): G[(x['mint'],int(x['t']//3600))].append(x)
R=collections.defaultdict(list)
for g in G.values():
    a=[x['avis'] for x in g];k='hors domaine ou absent' if all(y in('hors domaine','absent') for y in a) else 'passe' if 'refusé' not in a and 'rug probable' not in a else 'refusé'
    g=[x for x in g if x['avis'] not in('hors domaine','absent')] or g;R[k].append(st.mean(x['net'] for x in g))
for k,v in R.items(): print(k,'jetons',len(v),'net moyen %.1f %%'%(100*st.mean(v)),'perdent > 50 %% : %.0f %%'%(100*sum(x<-.5 for x in v)/len(v)))
p,q=R['passe'],R['refusé']
if min(len(p),len(q))>=30: e=(st.variance(p)/len(p)+st.variance(q)/len(q))**.5;print('écart %.1f points, erreur type %.1f'%(100*(st.mean(p)-st.mean(q)),100*e))
else: print('pas assez de jetons pour un verdict')
