"""Même marché simulé pour robot.py et worker.js : les deux comptes doivent être identiques.
python3 test_parite.py chemin/robot.py"""
import sys,os,json,random,subprocess,tempfile,importlib.util
ici=os.path.dirname(os.path.abspath(__file__))
sp=importlib.util.spec_from_file_location('robot',sys.argv[1]);robot=importlib.util.module_from_spec(sp);sp.loader.exec_module(robot)
rnd=random.Random(7);N=2000;M=[f'M{i}' for i in range(25)]
def q(m,px,v): return dict(nom=m,px=px,liq=v['liq'],solusd=95.0,mc=px*1e9,v5=rnd.uniform(10,300),v60=rnd.uniform(100,1500),b5=rnd.randint(10,90),s5=rnd.randint(5,60),c5=rnd.uniform(-.4,.6),c60=rnd.uniform(-.2,.9),age=rnd.choice([1000,5000,2e5]))
S={m:dict(px=rnd.uniform(1e-7,1e-6),liq=rnd.uniform(40,900)) for m in M};film=[]
for i in range(N):
    o={}
    for m in M:
        v=S[m];v['px']*=1+rnd.gauss(0,.03)
        if rnd.random()<.0005: v['liq']=1.0
        if rnd.random()>.02 and not(m=='M3' and i>300): o[m]=q(m,v['px'],v)
    film.append(None if rnd.random()<.01 else o)
tir=[rnd.random() for _ in range(200000)]
class Src:
    t=1000000.0;n=0
    def now(s): return s.t
    def sleep(s,x): s.t+=max(0,x)
    def eur(s): return 1.16
    def decouvre(s): s.t+=2;return M
    def prix(s,mints):
        s.t+=.5;o=film[s.n%N];s.n+=1
        if o is None: raise OSError('panne')
        return {m:o[m] for m in mints if m in o}
d=tempfile.mkdtemp();json.dump(dict(film=film,tir=tir),open(d+'/d.json','w'))
s=Src();it=iter(tir);r=robot.Robot(s,d+'/e.json',lambda:next(it))
prochain=0
for _ in range(1500):       # même ordre que Robot.tourne
    t=s.now()
    if t>=prochain:
        if t-r.e.get('eur_t',0)>3600: r.eur=r.e['eurusd']=s.eur();r.e['eur_t']=t
        r.scan();prochain=t+60;r.e['courbe'].append([round(s.now()),round(r.valeur(),3)])
    r.sorties();s.t=max(s.t,t+10)
js=f"""import {{Robot,neuf}} from {json.dumps('file://'+ici+'/worker.js')};import fs from 'fs';
const d=JSON.parse(fs.readFileSync({json.dumps(d+'/d.json')}));let i=0;const M={json.dumps(M)};
const s={{t:1000000,n:0,now(){{return this.t}},async sleep(x){{this.t+=Math.max(0,x)}},async eur(){{return 1.16}},note(){{}},async decouvre(){{this.t+=2;return M}},
async prix(m){{this.t+=.5;const o=d.film[this.n++%d.film.length];if(!o)throw Error('panne');return Object.fromEntries(m.filter(x=>x in o).map(x=>[x,o[x]]))}}}};
const r=new Robot(s,neuf(s.t),()=>d.tir[i++]);for(let k=0;k<1500;k++){{const t=s.t;await r.pas();s.t=Math.max(s.t,t+10)}}
console.log(JSON.stringify(r.e))"""
open(d+'/t.mjs','w').write(js);j=json.loads(subprocess.run(['node',d+'/t.mjs'],check=True,capture_output=True,text=True).stdout);e=r.e
import collections
assert len(e['trades'])==len(j['trades'])>50,(len(e['trades']),len(j['trades']))
for a,b in zip(e['trades'],j['trades']):
    for k in a: assert (abs(a[k]-b[k])<=2e-4 if isinstance(a[k],float) else a[k]==b[k]),(k,a,b)
assert abs(e['cash']-j['cash'])<1e-6 and len(e['pos'])==len(j['pos']) and all(e[k]==j[k] for k in('scans','candidats','erreurs'))
print('identiques :',len(e['trades']),'trades, dont compte',sum(t['compte'] for t in e['trades']),'| caisse',round(e['cash'],4),'| erreurs',e['erreurs'],'|',dict(collections.Counter(t['why'] for t in e['trades'])))
