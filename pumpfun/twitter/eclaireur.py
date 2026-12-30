"""Éclaireur Twitter FICTIF. Lit des données publiques ; ni portefeuille, ni ordre. Règles : PROTOCOLE.md
python3 eclaireur.py --minutes 15 --etat etat_twitter.json"""
import argparse, hashlib, json, os, re, time, urllib.parse, urllib.request
SOL = 'So11111111111111111111111111111111111111112'
CFG = dict(version=2, depart=40.0, mise=4.0, max_pos=3, plancher=28.0, retard=3, pas_scan=30, pas_sortie=10, attente_max=45, pause=7200,
           service=.005, glissement=.01, reseau_sol=.0005, stop=-.25, suiveur=.30, duree=1800, x_par_jour=100)
SORTIES = {'R15': 1.5, 'R20': 2.0}

# ---------- lecture d'un lien X
def lien_x(url):
    """(clé, heure du tweet) ; la clé sert à regrouper les jetons nés du même tweet ou compte."""
    m = re.match(r'https?://(?:www\.|mobile\.)?(?:x|twitter)\.com/([^?#]+)', url or '', re.I)
    if not m: return None
    ch = m[1].strip('/')
    t = re.search(r'status(?:es)?/(\d{15,20})', ch)
    if t: return 'tweet:' + t[1], ((int(t[1]) >> 22) + 1288834974657) / 1000
    c = re.match(r'i/communities/(\d+)', ch, re.I)
    if c: return 'communaute:' + c[1], None
    p = ch.split('/')[0].lower()
    return None if p in ('i', 'search', 'home', 'hashtag', 'intent', '') else ('compte:' + p, None)

# ---------- pool officiel, calculé sans réseau
# Adresse que le programme Pump.fun crée lui-même à la migration (liquidité brûlée, création et gel abandonnés). Un autre pool peut être vidé par son auteur.
B58 = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
def d58(s):
    n = 0
    for c in s: n = n * 58 + B58.index(c)
    return n.to_bytes(32, 'big')
def e58(b):
    n = int.from_bytes(b, 'big'); o = ''
    while n: n, r = divmod(n, 58); o = B58[r] + o
    return '1' * (len(b) - len(b.lstrip(b'\0'))) + o
P = 2 ** 255 - 19; D = -121665 * pow(121666, -1, P) % P
def sur_courbe(b):
    y = int.from_bytes(b, 'little') & (2 ** 255 - 1); x = (y * y - 1) * pow(D * y * y + 1, -1, P) % P
    return x == 0 or pow(x, (P - 1) // 2, P) == 1
def derive(graines, prog):
    for n in range(255, -1, -1):
        h = hashlib.sha256(b''.join(graines) + bytes([n]) + prog + b'ProgramDerivedAddress').digest()
        if not sur_courbe(h): return h
PUMP, AMM = d58('6EF8rrecthR5Dkzon8Nwu78hRvfCKubJ14M5uBEwF6P'), d58('pAMMBay6oceH9fJKBRHGP5D4bD4sWpmSwMn52FMfXEA')
def pool_officiel(mint):
    m = d58(mint); return e58(derive([b'pool', b'\0\0', derive([b'pool-authority', m], PUMP), m, d58(SOL)], AMM))

# ---------- coûts
def frais_pool(mc): return .0125 if mc < 420 else .012
def achat(q, sol):
    net = (sol - CFG['reseau_sol']) / (1 + frais_pool(q['mc']) + CFG['service'])
    return net / (q['px'] * (1 + net / q['liq']) * (1 + CFG['glissement']))
def vente(q, k):
    if k <= 0: return 0.0
    b = k * q['px']; b = b / (1 + b / q['liq']) * (1 - CFG['glissement'])
    return max(0.0, b * (1 - frais_pool(q['mc']) - CFG['service']) - CFG['reseau_sol'])
def part_pour(q, k, voulu):
    """Plus petite part de k dont la vente rapporte `voulu` SOL net (1 si impossible)."""
    if vente(q, k) <= voulu: return 1.0
    a, b = 0.0, 1.0
    for _ in range(40):
        m = (a + b) / 2
        if vente(q, k * m) >= voulu: b = m
        else: a = m
    return b

# ---------- règles
def sain(mint, q): return mint.endswith('pump') and q['liq'] >= 80 and q['mc'] / q['liq'] <= 30 and q['age'] >= 180
def confirme(q): return q['v5'] >= 30 and q['b5'] + q['s5'] >= 100 and q['b5'] >= 1.3 * q['s5'] and 0 < q['c5'] <= .6
def signaux(mint, q, x, meute, mentions, now):
    if not (sain(mint, q) and confirme(q)): return []
    r = []
    if x and x[1] and 0 <= now - x[1] <= 7200: r.append('T')
    if meute >= 3: r.append('M')
    if mentions and mentions[0] >= 10 and mentions[0] >= 3 * mentions[1]: r.append('X')
    if not r and q['age'] <= 86400: r.append('H')
    return r

# ---------- sources
class Direct:
    FLUX = ['token-profiles/latest/v1', 'token-profiles/recent-updates/v1', 'token-boosts/latest/v1', 'community-takeovers/latest/v1']
    PAGES = ['new_pools?page=1', 'trending_pools?page=1&duration=5m', 'dexes/pumpswap/pools?sort=h24_tx_count_desc&page=1', 'new_pools?page=2', 'trending_pools?page=2&duration=5m']
    def __init__(s): s.n = 0; s.erreurs = {}
    def now(s): return time.time()
    def sleep(s, x): time.sleep(max(0, x))
    def get(s, u, h=None):
        r = urllib.request.Request(u, headers={'User-Agent': 'paper-trading-client', 'Accept': 'application/json', **(h or {})})
        with urllib.request.urlopen(r, timeout=10) as f:
            s.age = float(f.headers.get('Age') or 0)      # les réponses gratuites peuvent avoir déjà jusqu'à 30 à 60 s
            return json.load(f)
    def essaie(s, nom, f):
        try: return f()
        except Exception as x:
            s.erreurs[nom] = s.erreurs.get(nom, 0) + 1; print(nom, type(x).__name__, x, flush=True)
    def eur(s):
        r = s.get('https://query1.finance.yahoo.com/v8/finance/chart/EURUSD=X?range=1d&interval=1d', {'User-Agent': 'Mozilla/5.0'})
        return r['chart']['result'][0]['meta']['regularMarketPrice']
    def decouvre(s):
        """{mint: lien X ou None}"""
        out = {}
        for u in s.FLUX if s.n % 2 == 0 else []:      # listes renouvelées une fois par minute
            for p in s.essaie('dexscreener', lambda: s.get('https://api.dexscreener.com/' + u)) or []:
                if p.get('chainId') == 'solana':
                    l = next((l['url'] for l in p.get('links') or [] if l.get('type') == 'twitter'), None)
                    out[p['tokenAddress']] = l or out.get(p['tokenAddress'])
        if s.n % 2 == 0:      # une page par minute, limite gratuite
            u = s.PAGES[s.n // 2 % len(s.PAGES)]
            r = s.essaie('geckoterminal', lambda: s.get('https://api.geckoterminal.com/api/v2/networks/solana/' + u))
            for p in (r or {}).get('data', []): out.setdefault(p['relationships']['base_token']['data']['id'].removeprefix('solana_'), None)
        s.n += 1; out.pop(SOL, None)
        return out
    def prix(s, mints):
        """(cotations PumpSwap, liens X). None si une requête échoue."""
        q, liens = {}, {}
        for i in range(0, len(mints), 30):
            r = s.essaie('prix', lambda: s.get('https://api.dexscreener.com/tokens/v1/solana/' + ','.join(mints[i:i + 30])))
            if r is None: return None
            lu = s.now() - s.age
            for p in r:
                a = p['baseToken']['address']
                for l in (p.get('info') or {}).get('socials') or []:
                    if l.get('type') == 'twitter': liens.setdefault(a, l['url'])
                liq = float((p.get('liquidity') or {}).get('quote') or 0); n = float(p.get('priceNative') or 0); d = float(p.get('priceUsd') or 0)
                if p.get('dexId') != 'pumpswap' or p['quoteToken']['address'] != SOL or min(liq, n, d) <= 0: continue
                if a in q and q[a]['liq'] >= liq: continue
                su = d / n; m5 = p.get('txns', {}).get('m5', {})
                q[a] = dict(nom=p['baseToken'].get('symbol', '?')[:20], pool=p['pairAddress'], lu=lu, px=n, liq=liq, solusd=su, mc=float(p.get('marketCap') or p.get('fdv') or 0) / su,
                            v5=(p.get('volume', {}).get('m5') or 0) / su, b5=m5.get('buys', 0), s5=m5.get('sells', 0), c5=(p.get('priceChange', {}).get('m5') or 0) / 100,
                            age=s.now() - p['pairCreatedAt'] / 1000 if p.get('pairCreatedAt') else 0)   # âge inconnu : refusé
        return q, liens
    def fiche(s, mint): return pool_officiel(mint)
    def mentions(s, mint):
        """API X officielle : tweets citant l'adresse (10 dernières min, 10 min d'avant)."""
        k = os.environ.get('X_BEARER_TOKEN')
        if not k: return None
        r = s.essaie('api_x', lambda: s.get('https://api.x.com/2/tweets/counts/recent?' + urllib.parse.urlencode({'query': f'"{mint}"', 'granularity': 'minute'}), {'Authorization': 'Bearer ' + k}))
        if r is None: return None
        c = [d['tweet_count'] for d in r.get('data', [])]
        return sum(c[-10:]), sum(c[-20:-10])

# ---------- robot
class Robot:
    def __init__(s, src, etat):
        s.src, s.f = src, etat
        if os.path.exists(etat):
            with open(etat) as f: s.e = json.load(f)
            if s.e['config'].get('version') != CFG['version']: raise SystemExit("État d'une autre version des règles : utiliser un nouveau fichier.")
        else: s.e = dict(fictif=True, config=CFG, debut=src.now(), comptes={r: CFG['depart'] for r in SORTIES}, pos=[], trades=[], signaux=[], vus={}, groupes={}, pause={}, fiches={}, refus={}, x={}, x_jour=['', 0], scans=0, courbe=[])
    def sauve(s):
        now = s.src.now(); e = s.e; e['maj'] = now; e['erreurs'] = getattr(s.src, 'erreurs', {})
        e['pause'] = {k: v for k, v in e['pause'].items() if v > now}
        t = s.f + '.tmp'
        with open(t, 'w') as f: json.dump(e, f, ensure_ascii=False)
        os.replace(t, s.f)
    def euro(s, q): return q['solusd'] / s.e['eurusd']
    def valeur(s, r): return s.e['comptes'][r] + sum(p['val'] for p in s.e['pos'] if p['compte'] and p['sortie'] == r)
    def note_liens(s, liens, now):
        e = s.e
        for m, u in liens.items():
            x = lien_x(u)
            if x:
                v = e['vus'].setdefault(m, dict(t=now, u=None)); v['u'] = u; v['t'] = now
                e['groupes'].setdefault(x[0], {}).setdefault(m, now)
        e['groupes'] = {k: g for k, g in ((k, {m: t for m, t in g.items() if now - t < 21600}) for k, g in e['groupes'].items()) if g}
    def mentions(s, mint, now):
        """Une mesure par jeton toutes les 2 min, plafond quotidien d'appels."""
        if not os.environ.get('X_BEARER_TOKEN'): return None
        e = s.e; j = time.strftime('%Y-%m-%d', time.gmtime(now))
        if e['x_jour'][0] != j: e['x_jour'] = [j, 0]
        e['x'] = {m: v for m, v in e['x'].items() if now - v[0] < 120}
        if mint not in e['x']:
            if e['x_jour'][1] >= CFG['x_par_jour']: return None
            e['x_jour'][1] += 1; e['x'][mint] = [now, s.src.mentions(mint)]
        return e['x'][mint][1]
    def officiel(s, mint, pool):
        f = s.e['fiches']
        if not f.get(mint):
            v = s.src.fiche(mint)
            if v is None: return False      # refus temporaire, redemandé au prochain passage
            f[mint] = v or 'refusé'
        return f[mint] == pool
    def execute(s, mints):
        """Prix constatés au moins 3 s APRÈS la décision, jamais une réponse gardée en mémoire d'avant."""
        t0 = s.src.now(); s.src.sleep(CFG['retard']); bons = {}
        while True:
            reste = [m for m in mints if m not in bons]; r = s.src.prix(reste)
            if r: bons.update({m: q for m, q in r[0].items() if q['lu'] >= t0 + CFG['retard'] - .5})
            if len(bons) == len(mints) or s.src.now() - t0 > CFG['attente_max']: return bons
            s.src.sleep(5)
    def scan(s):
        e = s.e; now = s.src.now(); e['scans'] += 1
        d = s.src.decouvre()
        for m in d: e['vus'].setdefault(m, dict(t=now, u=None))['t'] = now
        e['vus'] = {m: v for m, v in e['vus'].items() if now - v['t'] < 7200}
        s.note_liens({m: u for m, u in d.items() if u}, now)
        r = s.src.prix(list(e['vus'])) if e['vus'] else None
        if not r: return
        q, liens = r; s.note_liens(liens, now); now = s.src.now(); cand = []
        for m, c in q.items():
            if not (sain(m, c) and confirme(c)): continue
            x = lien_x(e['vus'][m]['u']); g = len(e['groupes'].get(x[0], {})) if x else 0
            ks = [k for k in signaux(m, c, x, g, s.mentions(m, now), now) if e['pause'].get(m + k, 0) <= now]
            if ks and not s.officiel(m, c['pool']):
                e['refus'].setdefault(m, dict(t=now, nom=c['nom'], regles=ks, fiche=e['fiches'].get(m, 'inconnue')))
            elif ks:
                for k in ks: cand.append((m, k, x, g, c['px'], now))
        if not cand: return
        r = s.execute(sorted({c[0] for c in cand}))
        for m, k, x, g, vu, t0 in cand:
            c = r.get(m)
            if not c or not sain(m, c): continue
            now = s.src.now(); e['pause'][m + k] = now + CFG['pause']
            sig = dict(id=f'{m[:8]}-{k}-{int(now)}', mint=m, nom=c['nom'], regle=k, t=now, vu=vu, px=c['px'], lien=e['vus'][m]['u'], meute=g,
                       depuis_tweet=round(now - x[1]) if x and x[1] else None, depuis_pool=round(c['age']), depuis_decision=round(c['lu'] - t0, 1), liq=c['liq'], mc=c['mc'], c5=c['c5'])
            e['signaux'].append(sig); n = achat(c, CFG['mise'] / s.euro(c))
            for so in SORTIES:
                miens = [p for p in e['pos'] if p['compte'] and p['sortie'] == so]
                ok = k != 'H' and e['comptes'][so] >= CFG['mise'] and s.valeur(so) > CFG['plancher'] and len(miens) < CFG['max_pos'] and all(p['mint'] != m for p in miens)
                if ok: e['comptes'][so] -= CFG['mise']
                e['pos'].append(dict(id=sig['id'], mint=m, nom=c['nom'], regle=k, sortie=so, compte=ok, t=now, px=c['px'], haut=c['px'], k=n, encaisse=0.0, libre=False, val=vente(c, n) * s.euro(c), der=now))
    def ordre(s, p, q, now):
        """Que faire de cette position ? None, 'mise' ou un motif de sortie totale."""
        if q['liq'] < 5: return 'pool vidé'
        if now - p['t'] >= CFG['duree']: return 'temps'
        if p['libre']: return 'suiveur' if q['px'] <= p['haut'] * (1 - CFG['suiveur']) else None
        if vente(q, p['k']) * s.euro(q) >= SORTIES[p['sortie']] * CFG['mise']: return 'mise'
        return 'stop' if q['px'] / p['px'] - 1 <= CFG['stop'] else None
    def ferme(s, p, v, why, now):
        e = s.e; p['encaisse'] += v
        if p['compte']: e['comptes'][p['sortie']] += v
        e['trades'].append({**{k: p[k] for k in ('id', 'mint', 'nom', 'regle', 'sortie', 'compte', 't')}, 'tx': now, 'recu': round(p['encaisse'], 4), 'net': round(p['encaisse'] / CFG['mise'] - 1, 5), 'mise_reprise': p['libre'], 'haut': round(p['haut'] / p['px'], 3), 'why': why})
        e['pos'].remove(p)
    def sorties(s):
        e = s.e
        if not e['pos']: return
        r = s.src.prix(list({p['mint'] for p in e['pos']}))
        if not r: return
        now = s.src.now(); faire = []
        for p in list(e['pos']):
            q = r[0].get(p['mint'])
            if not q:
                if now - p['der'] > 600: s.ferme(p, 0.0, 'disparu', now)
                continue
            p['der'] = now; p['haut'] = max(p['haut'], q['px']); p['val'] = vente(q, p['k']) * s.euro(q)
            o = s.ordre(p, q, now)
            if o: faire.append((p, o))
        if not faire: return
        r = s.execute(sorted({p['mint'] for p, _ in faire}))
        now = s.src.now()
        for p, o in faire:
            q = r.get(p['mint'])
            if not q: continue      # nouvel essai au prochain passage
            if o == 'mise':
                f = part_pour(q, p['k'], CFG['mise'] / s.euro(q)); v = vente(q, p['k'] * f) * s.euro(q)
                if f < 1:
                    p['encaisse'] += v; p['k'] *= 1 - f; p['libre'] = True; p['val'] = vente(q, p['k']) * s.euro(q)
                    if p['compte']: e['comptes'][p['sortie']] += v
                    continue
                o = 'retombé pendant l’ordre'
            s.ferme(p, vente(q, p['k']) * s.euro(q), o, now)
    def tourne(s, secondes):
        fin = s.src.now() + secondes; proch = 0
        while s.src.now() < fin:
            t = s.src.now()
            if t - s.e.get('eur_t', 0) > 3600:
                try: s.e['eurusd'] = s.src.eur(); s.e['eur_t'] = t
                except Exception as x: print('eur', x, flush=True)
            if 'eurusd' in s.e:
                s.sorties()
                if t >= proch:
                    s.scan(); proch = t + CFG['pas_scan']
                    if not s.e['courbe'] or t - s.e['courbe'][-1][0] >= 60: s.e['courbe'] = (s.e['courbe'] + [[round(t)] + [round(s.valeur(r), 3) for r in SORTIES]])[-3000:]
            s.sauve(); s.src.sleep(CFG['pas_sortie'] - (s.src.now() - t))
        s.sauve()

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--minutes', type=float, default=15); a.add_argument('--etat', default='etat_twitter.json'); a = a.parse_args()
    r = Robot(Direct(), a.etat); r.tourne(a.minutes * 60)
    print('comptes', {k: round(r.valeur(k), 2) for k in SORTIES}, 'scans', r.e['scans'], 'signaux', len(r.e['signaux']), 'fermés', len(r.e['trades']), 'jetons suivis', len(r.e['vus']), 'erreurs', r.e['erreurs'])
