"""Robot FICTIF à trois règles (REGLES.md). Lit des prix publics ; ni portefeuille, ni clé, ni ordre.
python3 -I robot_multi.py --minutes 15 --etat etat.json"""
import json,time,urllib.request,urllib.error,argparse,os,random,math,datetime as dt
SOL='So11111111111111111111111111111111111111112'
CFG=dict(depart=40.0,mise=8.0,plancher=28.0,places={'courte':2,'K':1},service=.005,glissement=.01,reseau_sol=.0005,retard=3,attente=60,pas=10,scan=60,pause=3600,
 age_j=30,mc=9820,liq=300,v24=500,porteurs=1000,top10=(3,50),createur=5)
SORTIES={'I':(.12,-.06,1800),'R':(.08,-.08,1800),'K':(None,-.15,14400)}
NOMS={'I':'Impulsion','R':'Rebond','K':'Nouveau sommet'}
PALIERS=[(98240,.003),(49120,.0055),(19650,.0085),(9820,.0095),(4420,.01),(2460,.011),(1470,.0115),(420,.012),(0,.0125)]
FRAIS=CFG['retard']-.5      # l'âge donné par le site est arrondi à la seconde : prix publié au moins 2,5 s après la décision
def frais_pool(mc): return next(f for s,f in PALIERS if mc>=s)
def achat(q,sol):
    net=(sol-CFG['reseau_sol'])/(1+frais_pool(q['mc'])+CFG['service'])
    return net/(q['px']*(1+net/q['liq'])*(1+CFG['glissement']))
def vente(q,k):
    brut=k*q['px'];brut=brut/(1+brut/q['liq'])*(1-CFG['glissement'])
    return max(0,brut*(1-frais_pool(q['mc'])-CFG['service'])-CFG['reseau_sol'])
def courts(q):
    r=[];pace=q['v60']/12
    if q['v5']>=5:
        if .03<=q['c5']<=.15 and q['v5']>=3*pace and q['b5']>=1.3*max(q['s5'],1): r.append('I')
        if -.30<=q['c5']<=-.08 and q['v5']>=2*pace: r.append('R')
    return r
def sommet(bougies,h):
    """bougies [t,o,h,l,c,v] ; h : début de la dernière heure terminée"""
    b={int(x[0]):x for x in bougies}
    if h not in b or not any(t<=h-24*3600 for t in b): return False
    av=[b[t] for t in range(h-24*3600,h,3600) if t in b]
    return bool(av) and b[h][4]>max(x[2] for x in av) and b[h][5]>=2*sum(x[5] for x in av)/24
def socle(q): return q['mc']>=CFG['mc'] and q['liq']>=CFG['liq'] and q['v24']>=CFG['v24'] and q['age']>=CFG['age_j']*86400
def fiche_ok(a,pool):
    """a : attributs GeckoTerminal. Rend (ok, raison)."""
    h=a.get('holders') or {};l=a.get('launchpad_details') or {}
    try: n=int(h['count']);t=float(h['distribution_percentage']['top_10']);d=float(a.get('developer_holding_percentage') or 0)
    except (KeyError,TypeError,ValueError): return False,'porteurs inconnus'
    if l.get('migrated_destination_pool_address')!=pool: return False,'pool non officiel'
    if a.get('mint_authority')!='no' or a.get('freeze_authority')!='no': return False,'création ou gel possible'
    if n<CFG['porteurs']: return False,'peu de porteurs'
    if not CFG['top10'][0]<=t<=CFG['top10'][1]: return False,'répartition suspecte'
    if d>CFG['createur']: return False,'créateur trop chargé'
    return True,'ok'

class Direct:
    G='https://api.geckoterminal.com/api/v2/networks/solana/'
    def now(s): return time.time()
    def sleep(s,x): time.sleep(max(0,x))
    def get(s,u,ua='paper-trading-client'):
        with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':ua,'Accept':'application/json'}),timeout=12) as f:
            s.age=float(f.headers.get('Age') or 0);return json.load(f)      # âge de la réponse gardée en cache par le site
    def eur(s): return s.get('https://query1.finance.yahoo.com/v8/finance/chart/EURUSD=X?range=1d&interval=1d','Mozilla/5.0')['chart']['result'][0]['meta']['regularMarketPrice']
    def prix(s,mints):
        out={}
        for i in range(0,len(mints),30):
            L=s.get('https://api.dexscreener.com/tokens/v1/solana/'+','.join(mints[i:i+30]));ts=s.now()-s.age
            for p in L:
                if p.get('dexId')!='pumpswap' or p['quoteToken']['address']!=SOL or not p.get('liquidity') or not p.get('priceUsd'): continue
                a=p['baseToken']['address'];l=float(p['liquidity'].get('quote') or 0);n=float(p['priceNative'])
                if n<=0 or l<=0 or (a in out and out[a]['liq']>=l): continue
                su=float(p['priceUsd'])/n;v=p.get('volume') or {};c=p.get('priceChange') or {};x=(p.get('txns') or {}).get('m5') or {}
                out[a]=dict(nom=p['baseToken'].get('symbol','?')[:20],pool=p['pairAddress'],px=n,liq=l,solusd=su,mc=float(p.get('marketCap') or 0)/su,v5=v.get('m5',0)/su,v60=v.get('h1',0)/su,v24=v.get('h24',0)/su,
                 b5=x.get('buys',0),s5=x.get('sells',0),c5=c.get('m5',0)/100,ts=ts,age=s.now()-p['pairCreatedAt']/1000 if p.get('pairCreatedAt') else 0)
        return out
    PAGES=[f'dexes/pumpswap/pools?sort=h24_volume_usd_desc&page={i}' for i in range(1,8)]+[f'trending_pools?page={i}' for i in (1,2,3)]
    RECH=['search?q=pumpswap','search?q=pump%20SOL','search?q=pumpfun']
    def page(s,i): return [p['relationships']['base_token']['data']['id'].removeprefix('solana_') for p in s.get(s.G+s.PAGES[i%len(s.PAGES)])['data']]
    def recherche(s,i): return [p['baseToken']['address'] for p in s.get('https://api.dexscreener.com/latest/dex/'+s.RECH[i%3]).get('pairs') or [] if p.get('chainId')=='solana']
    def fiche(s,m): return s.get(s.G+f'tokens/{m}/info')['data']['attributes']
    def bougies(s,pool): return s.get(s.G+f'pools/{pool}/ohlcv/hour?limit=60&currency=token')['data']['attributes']['ohlcv_list']

def marge(tr,z):
    """moyenne, bas et haut de la marge, erreur calculée par journée"""
    n=len(tr);m=sum(t['net'] for t in tr)/n;J={}
    for t in tr: J.setdefault(int(t['t']//86400),[]).append(t['net']-m)
    g=len(J)
    if g<2: return m,None,None
    e=math.sqrt(sum(sum(x)**2 for x in J.values())*g/(g-1))/n
    return m,m-z*e,m+z*e
def bilan(tr,regle):
    T=sorted((t for t in tr if t['regle']==regle and not t['temoin']),key=lambda t:t['tx']);W=[t for t in tr if t['regle']==regle and t['temoin']]
    if not T: return dict(n=0,verdict='en test')
    m,b,h=marge(T,1.96);o=dict(n=len(T),net=m,bas=b,haut=h,gagnants=sum(t['net']>0 for t in T)/len(T),temoin=sum(t['net'] for t in W)/len(W) if W else None,verdict='en test')
    # rejet, contrôlé au fil de l'eau
    if len(T)>=50 and h is not None and h<0: o['verdict']='rejetée'
    return o
def examen(tr,regle):
    """examen unique du succès ; None tant que les conditions ne sont pas réunies"""
    T=sorted((t for t in tr if t['regle']==regle and not t['temoin']),key=lambda t:t['tx']);W=[t['net'] for t in tr if t['regle']==regle and t['temoin']]
    if len(T)<100 or T[-1]['tx']-T[0]['t']<14*86400: return None
    m,b,_=marge(T,2.39);r=sorted(t['net'] for t in T);d=len(T)//2;moy=lambda x:sum(x)/len(x)
    ok=b is not None and b>0 and moy(r[:-3])>0 and moy([t['net'] for t in T[:d]])>0 and moy([t['net'] for t in T[d:]])>0 and bool(W) and m>moy(W)
    return 'retenue' if ok else 'non retenue'

class Robot:
    def __init__(s,src,etat,alea,graines=()):
        s.src=src;s.f=etat;s.alea=alea;s.q={}
        if os.path.exists(etat): s.e=json.load(open(etat))
        else: s.e=dict(fictif=True,debut=src.now(),cash=CFG['depart'],pos=[],trades=[],courbe=[],pause={},verdict={},vus={},ok={},ordres=[],perdus=0,bougie={},tour=0,erreurs=0,signaux=0)
        for m in graines: s.e['vus'].setdefault(m,src.now())
        s.libre=0;s.prochain=0;s.decouv=0
    def sauve(s):
        e=s.e;t=s.src.now();e['maj']=t;e['valeur']=round(s.valeur(),3);e['bilan']={r:{**bilan(e['trades'],r),**({'verdict':e['verdict'][r]} if r in e['verdict'] else {})} for r in SORTIES}
        e['pause']={k:v for k,v in e['pause'].items() if v>t}
        x=s.f+'.tmp';json.dump(e,open(x,'w'),ensure_ascii=False);os.replace(x,s.f)
    def euro(s,q): return q['solusd']/s.e['eurusd']
    def valeur(s): return s.e['cash']+sum(p['val'] for p in s.e['pos'] if p['compte'])
    def rate(s,quoi,x): s.e['erreurs']+=1;print(quoi,x,flush=True)
    def maj(s,mints):
        try: r=s.src.prix(mints);s.q.update(r);return r
        except Exception as x: s.rate('prix',x);return None
    def autorises(s):
        t=s.src.now();return [m for m,o in s.e['ok'].items() if o['ok'] and t-o['t']<90000 and m in s.q and socle(s.q[m]) and s.q[m]['pool']==o['pool']]
    def lent(s):
        """au plus un appel GeckoTerminal par passage de 10 s"""
        e=s.e;t=s.src.now()
        if t<s.libre: return
        try:
            for m,q in s.q.items():                                    # 1. fiche des jetons qui passent le socle
                if socle(q) and t-e['ok'].get(m,{}).get('t',0)>86400:
                    e['ok'].setdefault(m,dict(ok=False,pool=q['pool'],t=0));e['ok'][m]['t']=t-86400+900   # échec : nouvel essai dans 15 min
                    a=s.src.fiche(m);ok,why=fiche_ok(a,q['pool']);e['ok'][m]=dict(ok=ok,pool=q['pool'],t=t,why=why,nom=q['nom']);return
            h=int(t//3600)*3600-3600
            if 120<=t%3600<1500:                                      # 2. bougies de la règle K
                for m in s.autorises():
                    if e['bougie'].get(m,0)<h:
                        b=s.src.bougies(s.q[m]['pool']);e['bougie'][m]=h
                        if sommet(b,h): s.entre([(m,'K')])
                        return
            if t>=s.decouv:                                           # 3. découverte
                s.decouv=t+120;e['tour']+=1
                for m in s.src.page(e['tour'])+s.src.recherche(e['tour']): e['vus'][m]=t
        except urllib.error.HTTPError as x:
            s.rate('lent',x)
            if x.code==429: s.libre=t+30
        except Exception as x: s.rate('lent',x)
    def entre(s,cand):
        e=s.e;t=s.src.now();aut=s.autorises();prises=[]
        for m,r in cand:
            if e['pause'].get(m+r,0)>t or any(p['mint']==m and p['regle']==r and not p['temoin'] for p in e['pos']+e['ordres']): continue
            autres=[x for x in aut if x!=m];prises.append((m,r,False))
            if autres: prises.append((s.alea.choice(autres),r,True))
        if not prises: return
        e['ordres']+=[dict(mint=m,regle=r,temoin=w,t=t) for m,r,w in prises]
        s.src.sleep(CFG['retard']);s.remplit(s.maj(list({p[0] for p in prises})) or {})
    def remplit(s,R):
        """un ordre n'est servi qu'à un prix plus récent que sa décision ; abandonné après 60 s"""
        e=s.e
        for o in list(e['ordres']):
            m,r,w=o['mint'],o['regle'],o['temoin'];q=R.get(m);t=s.src.now()
            if not q or q['ts']<o['t']+FRAIS:
                if t-o['t']>CFG['attente']: e['ordres'].remove(o);e['perdus']+=1
                continue
            e['ordres'].remove(o)
            if q['liq']<CFG['liq']: continue
            C=[p for p in e['pos'] if p['compte']];g='K' if r=='K' else 'courte'
            c=not w and e['verdict'].get(r) not in('rejetée','non retenue') and e['cash']>=CFG['mise'] and s.valeur()>CFG['plancher'] and sum(('K' if p['regle']=='K' else 'courte')==g for p in C)<CFG['places'][g] and all(p['mint']!=m for p in C)
            k=achat(q,CFG['mise']/s.euro(q))
            if c: e['cash']-=CFG['mise']
            if not w: e['signaux']+=1;e['pause'][m+r]=t+SORTIES[r][2]+CFG['pause']
            e['pos'].append(dict(mint=m,nom=q['nom'],regle=r,temoin=w,compte=c,t=t,re=round(t-o['t'],1),px=q['px'],k=k,val=vente(q,k)*s.euro(q),der=t))
    def sorties(s,R):
        e=s.e;t=s.src.now();fin=[]
        for p in e['pos']:
            tp,sl,mx=SORTIES[p['regle']];q=R.get(p['mint'])
            if not q:
                if t-p['der']>600: p['fin']='disparu';p['tf']=t;fin.append(p)
                continue
            if 'fin' in p: continue                                     # vente déjà décidée, en attente d'un prix récent
            p['der']=t;p['val']=vente(q,p['k'])*s.euro(q);g=q['px']/p['px']-1
            if tp is not None and g>=tp: why='objectif'
            elif g<=sl: why='stop'
            elif t-p['t']>=mx: why='temps'
            else: continue
            p['fin']=why;p['tf']=t;fin.append(p)
        if fin:
            s.src.sleep(CFG['retard']);x=s.maj(list({p['mint'] for p in fin}))
            if x is None: return
            R={**R,**x}
        clos=0
        for p in [p for p in e['pos'] if 'fin' in p]:
            q=R.get(p['mint']);why=p['fin']
            if why!='disparu' and (not q or q['ts']<p['tf']+FRAIS): continue
            clos+=1
            v=vente(q,p['k'])*s.euro(q) if q else 0.0;t=s.src.now()
            if p['compte']: e['cash']+=v
            e['trades'].append(dict(mint=p['mint'],nom=p['nom'],regle=p['regle'],temoin=p['temoin'],compte=p['compte'],t=round(p['t']),tx=round(t),px=p['px'],pxs=q['px'] if q else 0,net=round(v/CFG['mise']-1,5),re=p['re'],rs=round(t-p['tf'],1),why=why))
            if not p['temoin']: e['pause'][p['mint']+p['regle']]=t+CFG['pause']
            e['pos'].remove(p)
        if not clos: return
        for r in SORTIES:
            if r not in e['verdict']:
                if bilan(e['trades'],r)['verdict']=='rejetée': e['verdict'][r]='rejetée'
                elif (x:=examen(e['trades'],r)): e['verdict'][r]=x
    def passage(s):
        e=s.e;t=s.src.now()
        if t-e.get('eur_t',0)>3600:
            try: e['eurusd']=s.src.eur();e['eur_t']=t
            except Exception as x: s.rate('eur',x)
        if 'eurusd' not in e: return
        scan=t>=s.prochain
        if scan:                                                      # jetons vus depuis 3 jours, ou déjà connus du socle
            e['vus']={m:v for m,v in e['vus'].items() if t-v<3*86400 or (m in s.q and socle(s.q[m])) or m in e['ok'] and e['ok'][m]['ok']}
            s.prochain=t+CFG['scan'];s.n=getattr(s,'n',-1)+1
            V=sorted(e['vus']);k=(s.n*60)%max(len(V),1);suivis=list(set(V[k:k+60])|{m for m in V if e['ok'].get(m,{}).get('ok') or m in s.q and s.q[m]['mc']>=CFG['mc'] and s.q[m]['age']>=CFG['age_j']*86400}|{p['mint'] for p in e['pos']+e['ordres']})
        else: suivis=list({p['mint'] for p in e['pos']+e['ordres']})
        if suivis:
            R=s.maj(suivis)
            if R is not None:
                s.sorties(R);s.remplit(R)
                if scan: s.entre([(m,r) for m in s.autorises() if m in R for r in courts(R[m])])
        s.lent()
        if scan and (not e['courbe'] or t-e['courbe'][-1][0]>=300): e['courbe'].append([round(t),round(s.valeur(),3)])
    def tourne(s,secondes):
        fin=s.src.now()+secondes
        while s.src.now()<fin:
            t=s.src.now();s.passage()
            if 'eurusd' in s.e: s.sauve()
            s.src.sleep(CFG['pas']-(s.src.now()-t))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--minutes',type=float,default=15);a.add_argument('--etat',default='etat.json');a=a.parse_args()
    g=os.path.join(os.path.dirname(os.path.abspath(__file__)),'graines.json')
    r=Robot(Direct(),a.etat,random.Random(),json.load(open(g)) if os.path.exists(g) else ());r.tourne(a.minutes*60);e=r.e
    print('valeur',e.get('valeur'),'| autorisés',len(r.autorises()),'| signaux',e['signaux'],'| positions',len(e['pos']),'| trades',len(e['trades']),'| erreurs',e['erreurs'])
