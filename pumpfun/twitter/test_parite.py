"""Même marché simulé pour eclaireur.py et eclaireur.js : comptes, signaux et trades doivent être identiques."""
import json, os, random, subprocess, tempfile, collections
os.environ['X_BEARER_TOKEN'] = 'faux'
import eclaireur as E
ici = os.path.dirname(os.path.abspath(__file__)); rnd = random.Random(11); T0 = 1798650000.0; PAS = 3000
M = [f'M{i}' + 'z' * 38 + ('pump' if i % 9 else 'xxxx') for i in range(60)]
tw = lambda t: f'https://x.com/a/status/{(int(t * 1000) - 1288834974657) << 22}'
L = {m: [None, tw(T0 + rnd.uniform(0, 30000)), f'https://x.com/c{i % 7}', 'https://x.com/i/spaces/1'][rnd.randrange(4)] for i, m in enumerate(M)}
S = {m: dict(px=rnd.uniform(1e-7, 1e-6), liq=rnd.uniform(70, 400), ne=T0 + rnd.uniform(-1e5, 25000)) for m in M}; film = []
for i in range(6000):
    o = {}
    for m in M:
        v = S[m]; v['px'] *= 1 + rnd.gauss(.0006, .05)
        if rnd.random() < .0003: v['liq'] = 1.0
        elif v['liq'] < 5 and rnd.random() < .01: v['liq'] = 200.0
        if rnd.random() > .02 and not (m == M[4] and 900 < i < 1200):
            o[m] = dict(nom=m[:4], pool='P' + m, px=v['px'], liq=v['liq'], solusd=60.0, mc=rnd.choice([300., 2000.]), v5=rnd.uniform(10, 300), b5=rnd.randint(40, 200), s5=rnd.randint(20, 100), c5=rnd.uniform(-.2, .5), ne=v['ne'], vieux=rnd.choice([0, 0, 4, 25]))
    film.append(None if rnd.random() < .01 else o)
F = {m: rnd.choice(['P' + m] * 5 + ['', 'autre']) for m in M}; men = [[rnd.randint(0, 20), rnd.randint(0, 8)] for _ in range(997)]
class Src:
    t = T0; n = 0; f = 0; x = 0
    def now(s): return s.t
    def sleep(s, x): s.t += max(0, x)
    def eur(s): return 1.06
    def decouvre(s): s.t += 2; return dict(L)
    def fiche(s, m): s.f += 1; return None if s.f % 5 == 0 else F[m]
    def mentions(s, m): s.x += 1; return men[s.x % 997]
    def prix(s, ms):
        s.t += .5; o = film[s.n % 6000]; s.n += 1
        return None if o is None else ({m: {**{k: v for k, v in o[m].items() if k not in ('ne', 'vieux')}, 'lu': s.t - o[m]['vieux'], 'age': s.t - o[m]['ne']} for m in M if m in ms and m in o}, {})
d = tempfile.mkdtemp(); json.dump(dict(film=film, L=L, M=M, F=F, men=men), open(d + '/d.json', 'w'))
s = Src(); r = E.Robot(s, d + '/e.json'); r.sauve = lambda: None; e = r.e; e['eurusd'] = s.eur(); e['eur_t'] = s.t; proch = 0; ct = 0
for _ in range(PAS):      # même ordre que Robot.tourne
    t = s.t
    if t - e['eur_t'] > 3600: e['eur_t'] = t
    r.sorties()
    if t >= proch: r.scan(); proch = t + 30
    e['pause'] = {k: v for k, v in e['pause'].items() if v > s.t}; s.t = max(s.t, t + 10)
js = """import {Eclaireur,neuf} from %s;import fs from 'fs';const d=JSON.parse(fs.readFileSync(%s));
const s={cle_x:'faux',t:%r,n:0,f:0,x:0,now(){return this.t},async sleep(x){this.t+=Math.max(0,x)},async eur(){return 1.06},note(){},async decouvre(){this.t+=2;return {...d.L}},
async fiche(m){return ++this.f%%5===0?null:d.F[m]},async mentions(){return d.men[++this.x%%997]},
async prix(ms){this.t+=.5;const o=d.film[this.n++%%6000];if(!o)return null;const q={};for(const m of d.M)if(ms.includes(m)&&m in o){const {ne,vieux,...c}=o[m];q[m]={...c,lu:this.t-vieux,age:this.t-ne}}return [q,{}]}};
const r=new Eclaireur(s,neuf(s.t));for(let k=0;k<%d;k++){const t=s.t;await r.pas();s.t=Math.max(s.t,t+10)}console.log(JSON.stringify(r.e))""" % (json.dumps('file://' + ici + '/eclaireur.js'), json.dumps(d + '/d.json'), T0, PAS)
open(d + '/t.mjs', 'w').write(js); j = json.loads(subprocess.run(['node', d + '/t.mjs'], check=True, capture_output=True, text=True).stdout)
def memes(a, b, ou):
    if isinstance(a, dict): assert a.keys() == b.keys(), (ou, a.keys() ^ b.keys()); [memes(a[k], b[k], ou + '.' + k) for k in a]
    elif isinstance(a, (list, tuple)): assert len(a) == len(b), (ou, len(a), len(b)); [memes(x, y, f'{ou}[{i}]') for i, (x, y) in enumerate(zip(a, b))]
    elif isinstance(a, float) and b is not None: assert abs(a - b) <= max(2e-4 if ou.rsplit('.')[-1] in ('recu', 'net') else 1e-9, 1e-9 * abs(a)) or ou.endswith(('haut', 'depuis_decision')) and abs(a - b) < .11, (ou, a, b)
    else: assert a == b, (ou, a, b)
for k in ('signaux', 'trades', 'pos', 'comptes', 'refus', 'fiches', 'x_jour', 'scans'): memes(e[k], j[k], k)
V = ['DNMgZfE8MZCGqkubfEDDsxD9MXHL6Y7ed4j9P4jopump', 'GGUBQzLJSHoKnWj8bTQFTG5cHKS8EM5DD8GjB1rzpump', '5fZGv7jKWGrDTeHxV591JoVzWSfv4vCEjqTp7htiPMjC'] + [E.e58(rnd.randbytes(32)) for _ in range(60)]
js2 = 'import {pool_officiel as p} from %s;console.log(JSON.stringify(await Promise.all(%s.map(p))))' % (json.dumps('file://' + ici + '/eclaireur.js'), json.dumps(V))
assert json.loads(subprocess.run(['node', '--input-type=module', '-e', js2], check=True, capture_output=True, text=True).stdout) == [E.pool_officiel(m) for m in V]
assert len(e['trades']) > 60
print('identiques :', len(e['signaux']), 'signaux', dict(collections.Counter(x['regle'] for x in e['signaux'])), len(e['trades']), 'trades', dict(collections.Counter(t['why'] for t in e['trades'])), 'mise reprise', sum(t['mise_reprise'] for t in e['trades']), {k: round(v, 3) for k, v in e['comptes'].items()})
