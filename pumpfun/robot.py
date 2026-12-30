"""Robot FICTIF Pump.fun. Lit des prix publics, n'a ni portefeuille, ni clé, ni fonction d'envoi d'ordre.
python3 robot.py --minutes 55 --etat etat.json"""
import json,time,urllib.request,urllib.parse,argparse,os
SOL='So11111111111111111111111111111111111111112'
CFG=dict(depart=40.0,mise=8.0,max_pos=3,plancher=28.0,compte='D-S1',service=.005,glissement=.01,reseau_sol=.0005,retard=3,pas_sortie=10,pas_scan=60,pause=3600)
SORTIES={'S1':(.20,-.10,900),'S2':(.50,-.20,3600)}
NOMS={'A':'Élan','B':'Repli','C':'Diplômé','D':'Tendance calme','E':'Hasard'}
def frais_pool(mc_sol): return .0125 if mc_sol<420 else .012

class Direct:
    """GeckoTerminal pour trouver les jetons, DexScreener pour les prix."""
    def now(s): return time.time()
    def sleep(s,x): time.sleep(max(0,x))
    def get(s,u):
        r=urllib.request.Request(u,headers={'User-Agent':'paper-trading-client','Accept':'application/json'})
        with urllib.request.urlopen(r,timeout=12) as f: return json.load(f)
    def eur(s):
        r=urllib.request.Request('https://query1.finance.yahoo.com/v8/finance/chart/EURUSD=X?range=1d&interval=1d',headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(r,timeout=12) as f: return json.load(f)['chart']['result'][0]['meta']['regularMarketPrice']
    vus={};tour=0
    PAGES=['new_pools?page=1','dexes/pumpswap/pools?sort=h24_volume_usd_desc&page=1','trending_pools?page=1','dexes/pumpswap/pools?sort=h24_tx_count_desc&page=1','new_pools?page=2','dexes/pumpswap/pools?sort=h24_volume_usd_desc&page=2','trending_pools?page=2','dexes/pumpswap/pools?sort=h24_tx_count_desc&page=2','dexes/pumpswap/pools?sort=h24_volume_usd_desc&page=3']
    def decouvre(s):
        """GeckoTerminal : une page par passage (limite gratuite). DexScreener : listes publiques. Un jeton vu reste suivi 40 minutes."""
        u=s.PAGES[s.tour%len(s.PAGES)]
        try:
            for p in s.get('https://api.geckoterminal.com/api/v2/networks/solana/'+u)['data']:
                s.vus[p['relationships']['base_token']['data']['id'].removeprefix('solana_')]=s.now()
            s.tour+=1
        except Exception as e: print('decouverte',u,e,flush=True)
        L=['token-profiles/latest/v1','token-boosts/latest/v1','token-boosts/top/v1','latest/dex/search?q=pumpswap','latest/dex/search?q=pump%20SOL','latest/dex/search?q=pumpfun']
        s.n=getattr(s,'n',0)+1
        for u in (L[:2] if s.n%2 else [L[2],L[3+s.n//2%3]]):
            try:
                r=s.get('https://api.dexscreener.com/'+u)
                for p in (r.get('pairs') or [] if isinstance(r,dict) else r):
                    if p.get('chainId')=='solana': s.vus[p.get('tokenAddress') or p['baseToken']['address']]=s.now()
            except Exception as e: print('decouverte',u,e,flush=True)
        s.vus={m:t for m,t in s.vus.items() if s.now()-t<2400 and m!=SOL}
        return list(s.vus)
    def prix(s,mints):
        out={}
        for i in range(0,len(mints),30):
            for p in s.get('https://api.dexscreener.com/tokens/v1/solana/'+','.join(mints[i:i+30])):
                if p.get('dexId')!='pumpswap' or p['quoteToken']['address']!=SOL or not p.get('liquidity'): continue
                a=p['baseToken']['address']; l=float(p['liquidity'].get('quote') or 0)
                if a in out and out[a]['liq']>=l: continue
                n=float(p['priceNative']);
                if n<=0 or l<=0: continue
                out[a]=dict(nom=p['baseToken'].get('symbol','?')[:20],px=n,liq=l,solusd=float(p['priceUsd'])/n,mc=float(p.get('marketCap') or p.get('fdv') or 0)/(float(p['priceUsd'])/n),
                  v5=p['volume'].get('m5',0)/(float(p['priceUsd'])/n),v60=p['volume'].get('h1',0)/(float(p['priceUsd'])/n),
                  b5=p['txns']['m5']['buys'],s5=p['txns']['m5']['sells'],c5=p.get('priceChange',{}).get('m5',0)/100,c60=p.get('priceChange',{}).get('h1',0)/100,
                  age=s.now()-p['pairCreatedAt']/1000 if p.get('pairCreatedAt') else 1e9)
        return out

def signaux(q,tirage):
    if q['liq']<50 or q['v5']<20 or q['b5']+q['s5']<30: return []
    r=[]
    if .1<=q['c5']<=.6 and q['b5']>=1.3*max(q['s5'],1) and q['v5']>=1.5*q['v60']/12: r.append('A')
    if q['c60']>=.5 and -.35<=q['c5']<=-.1: r.append('B')
    if 300<=q['age']<=1800 and q['b5']>=q['s5'] and q['c5']>0: r.append('C')
    if q['age']>86400 and q['liq']>=200 and .05<=q['c60']<=.25 and .01<=q['c5']<=.1: r.append('D')
    if tirage<1/100: r.append('E')
    return r
# exécution : frais du pool, frais du service d'exécution, réseau, impact sur le pool, glissement
def achat(q,sol):
    net=(sol-CFG['reseau_sol'])/(1+frais_pool(q['mc'])+CFG['service'])
    return net/(q['px']*(1+net/q['liq'])*(1+CFG['glissement']))
def vente(q,k):
    brut=k*q['px']; brut=brut/(1+brut/q['liq'])*(1-CFG['glissement'])
    return max(0,brut*(1-frais_pool(q['mc'])-CFG['service'])-CFG['reseau_sol'])

class Robot:
    def __init__(s,src,etat,tirage):
        s.src=src;s.f=etat;s.tirage=tirage;s.q={}
        if os.path.exists(etat): s.e=json.load(open(etat))
        else: s.e=dict(fictif=True,config=CFG,debut=src.now(),cash=CFG['depart'],pos=[],trades=[],courbe=[],pause={},scans=0,candidats=0,erreurs=0)
        s.eur=s.e.get('eurusd',1.0)
        if hasattr(src,'vus'): src.vus=dict(s.e.get('vus',{}));src.tour=s.e.get('tour',0)
    def sauve(s):
        s.e['maj']=s.src.now()
        if hasattr(s.src,'vus'): s.e['vus']={k:round(v) for k,v in s.src.vus.items()};s.e['tour']=s.src.tour
        s.e['pause']={k:v for k,v in s.e['pause'].items() if v>s.src.now()}
        t=s.f+'.tmp';json.dump(s.e,open(t,'w'),ensure_ascii=False);os.replace(t,s.f)
    def euro(s,q): return q['solusd']/s.eur      # euros pour 1 SOL
    def valeur(s):
        return s.e['cash']+sum(p.get('val',p['mise']) for p in s.e['pos'] if p['compte'])
    def maj(s,mints):
        try: r=s.src.prix(mints);s.q.update(r);return r
        except Exception as x: s.e['erreurs']+=1;print('prix',x,flush=True);return None
    def scan(s):
        e=s.e;m=s.src.decouvre();r=s.maj(m) if m else {}
        e['scans']+=1;cand=[]
        for a,q in (r or {}).items():
            for k in signaux(q,s.tirage()):
                for x in SORTIES:
                    if e['pause'].get(f'{a}|{k}-{x}',0)<=s.src.now(): cand.append((a,k+'-'+x,q['px']))
        if not cand: return
        e['candidats']+=len(cand);s.src.sleep(CFG['retard'])          # le retard d'un vrai ordre
        r=s.maj(list({c[0] for c in cand})) or {}
        for a,strat,vu in cand:
            q=r.get(a)
            if not q or q['liq']<50: continue
            now=s.src.now()
            c=strat==CFG['compte'] and e['cash']>=CFG['mise'] and s.valeur()>CFG['plancher'] and sum(p['compte'] for p in e['pos'])<CFG['max_pos'] and not any(p['compte'] and p['mint']==a for p in e['pos'])
            k=achat(q,CFG['mise']/s.euro(q))
            if c: e['cash']-=CFG['mise']
            e['pos'].append(dict(mint=a,nom=q['nom'],strat=strat,compte=bool(c),t=now,px=q['px'],vu=vu,k=k,mise=CFG['mise'],val=vente(q,k)*s.euro(q),der=now))
            e['pause'][f'{a}|{strat}']=now+SORTIES[strat[-2:]][2]+CFG['pause']
    def sorties(s):
        e=s.e
        if not e['pos']: return
        r=s.maj(list({p['mint'] for p in e['pos']}))
        if r is None: return
        now=s.src.now();fin=[]
        for p in e['pos']:
            tp,sl,mx=SORTIES[p['strat'][-2:]];q=r.get(p['mint'])
            if not q:
                if now-p['der']>600: fin.append((p,'disparu'))
                continue
            p['der']=now;p['val']=vente(q,p['k'])*s.euro(q);g=q['px']/p['px']-1;p['var']=g
            if q['liq']<5: fin.append((p,'pool vidé'))     # liquidité retirée : le prix affiché ne veut plus rien dire
            elif g>=tp: fin.append((p,'objectif'))
            elif g<=sl: fin.append((p,'stop'))
            elif now-p['t']>=mx: fin.append((p,'temps'))
        if not fin: return
        s.src.sleep(CFG['retard']);r=s.maj(list({p['mint'] for p,_ in fin}))
        if r is None: return
        for p,why in fin:
            q=r.get(p['mint'])
            if not q and why!='disparu': continue
            v=vente(q,p['k'])*s.euro(q) if q else 0.0
            if p['compte']: e['cash']+=v
            e['trades'].append(dict(mint=p['mint'],nom=p['nom'],strat=p['strat'],compte=p['compte'],t=p['t'],tx=s.src.now(),px=p['px'],pxs=q['px'] if q else 0,mise=p['mise'],recu=round(v,4),net=round(v/p['mise']-1,5),why=why))
            e['pos'].remove(p)
    def tourne(s,secondes):
        fin=s.src.now()+secondes;prochain=0
        while s.src.now()<fin:
            t=s.src.now()
            if t>=prochain:
                if t-s.e.get('eur_t',0)>3600:
                    try: s.eur=s.e['eurusd']=s.src.eur();s.e['eur_t']=t
                    except Exception as x: print('eur',x,flush=True)
                if 'eurusd' in s.e: s.scan()
                prochain=t+CFG['pas_scan'];s.e['courbe'].append([round(s.src.now()),round(s.valeur(),3)])
                s.e['courbe']=s.e['courbe'][-3000:]
            s.sorties();s.sauve();s.src.sleep(CFG['pas_sortie']-(s.src.now()-t)%CFG['pas_sortie'])
        s.sauve()
if __name__=='__main__':
    import random
    a=argparse.ArgumentParser();a.add_argument('--minutes',type=float,default=55);a.add_argument('--etat',default='etat.json');a=a.parse_args()
    r=Robot(Direct(),a.etat,random.random);r.tourne(a.minutes*60)
    print(json.dumps({k:r.e[k] for k in('cash','scans','candidats','erreurs')}),'valeur',round(r.valeur(),2),'trades',len(r.e['trades']),'positions',len(r.e['pos']))
