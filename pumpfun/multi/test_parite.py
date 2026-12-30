"""Même marché inventé pour robot_multi.py et worker.js : trades, caisse et verdicts doivent être identiques. python3 -I test_parite.py"""
import sys,os,json,random,subprocess,tempfile,collections;ici=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,ici)
import robot_multi as R
rnd=random.Random(5);M=[f'M{i:02d}' for i in range(40)];N=5000;P={m:rnd.uniform(1.2e-5,6e-5) for m in M};film=[]
for i in range(N):
    o={}
    for m in M:
        P[m]*=2.718**rnd.gauss(0,.006)
        if rnd.random()<.0002: P[m]*=.03
        if rnd.random()<.0012: P[m]*=1.7
        if P[m]>1e-1: P[m]=2e-5
        if P[m]<9e-6 and rnd.random()<.05: P[m]=2e-5
        if m!='M03' or i<900 or i>1100:
            if rnd.random()>.02: o[m]=dict(nom=m,pool='P'+m,px=P[m],liq=rnd.choice([250,800,2000]) if m=='M05' else 900,solusd=60.,mc=P[m]*1e9,v5=rnd.uniform(1,40),v60=rnd.choice([20,60,60,60,400]),v24=2000,b5=rnd.randint(5,40),s5=rnd.randint(5,30),c5=rnd.gauss(0,.05),vieux=rnd.choice([0,0,0,1,2,3,9,28,50]),age=(20 if m=='M07' else 40)*86400)
    film.append(None if rnd.random()<.01 else o)
def fiche(m):
    i=int(m[1:]);return dict(holders=dict(count=[2000,2000,500,2000][i%4] if i<12 else 3000,distribution_percentage=dict(top_10='0.6' if i==1 else '22')),developer_holding_percentage=None if i==15 else '1.5',mint_authority='no',freeze_authority='yes' if i==9 else 'no',launchpad_details=None if i==13 else dict(migrated_destination_pool_address='P'+m))
F={m:fiche(m) for m in M};tir=[rnd.random() for _ in range(200000)]
T0=1.8e9
class Panne(Exception): code=429
class Src:
    t=T0;n=0;g=0;b=0
    def now(s): return s.t
    def sleep(s,x): s.t+=max(0,x)
    def eur(s): return 1.16
    def prix(s,L):
        s.t+=.5;o=film[s.n%N];s.n+=1
        if o is None: raise OSError('panne')
        return {m:dict(o[m],ts=s.t-o[m]['vieux']) for m in sorted(L) if m in o}
    def lent(s):
        s.g+=1
        if s.g%9==0: raise R.urllib.error.HTTPError('u',429,'x',None,None)
    def page(s,i): s.lent();return M[i%4::4]
    def recherche(s,i): return M[:5]
    def fiche(s,m): s.lent();return F[m]
class Alea:
    i=0
    def choice(s,L): x=tir[s.i];s.i+=1;return L[int(x*len(L))]
d=tempfile.mkdtemp();K=16000
json.dump(dict(film=film,F=F,tir=tir,M=M,T0=T0,K=K),open(d+'/d.json','w'));s=Src();r=R.Robot(s,d+'/e.json',Alea(),M[:3]);R.print=lambda *a,**k:None
for _ in range(K): t=s.t;r.passage();s.t=max(s.t,t+10)
r.sauve();e=r.e
open(d+'/t.mjs','w').write("import fs from 'fs';import {Robot,neuf,bilan,examen,sommet} from "+json.dumps('file://'+ici+'/worker.js')+";const d=JSON.parse(fs.readFileSync("+json.dumps(d+'/d.json')+"""));let i=0;const {M,film}=d,N=film.length;
const p=()=>{if(++s.g%9===0)throw Object.assign(Error('429'),{code:429})};
const s={t:d.T0,n:0,g:0,b:0,now(){return this.t},async sleep(x){this.t+=Math.max(0,x)},async eur(){return 1.16},note(){},
async prix(L){this.t+=.5;const o=film[this.n++%N];if(!o)throw Error('panne');return Object.fromEntries(L.filter(m=>m in o).sort().map(m=>[m,{...o[m],ts:this.t-o[m].vieux}]))},
async page(i){p();return M.filter((_,j)=>j>=i%4&&(j-i%4)%4===0)},async recherche(){return M.slice(0,5)},async fiche(m){p();return d.F[m]}};
let e=neuf(s.t),r=new Robot(s,e,L=>L[Math.floor(d.tir[i++]*L.length)],M.slice(0,3));
for(let k=0;k<d.K;k++){const t=s.t;await r.passage();s.t=Math.max(s.t,t+10);if(k%500===499){e=JSON.parse(JSON.stringify(e));r=new Robot(s,e,L=>L[Math.floor(d.tir[i++]*L.length)])}}
const X=JSON.parse(fs.readFileSync(process.argv[2])),{S,X:XX}=X;
console.log(JSON.stringify({e,b:Object.fromEntries(['I','R','K'].map(k=>[k,bilan(e.trades,k)])),so:S.map(([H,h])=>sommet(H,h)),x:XX.map(t=>[bilan(t,'I').verdict,examen(t,'I')])}))""")
def T(net,n,j): return [dict(regle='I',temoin=w,t=i*j*86400/n,tx=i*j*86400/n+60,net=(net if not w else -.05)+(.02 if i%2 else -.02)) for i in range(n) for w in(False,True)]
X=[T(-.05,60,10),T(-.05,40,10),T(.05,120,16),T(.05,120,10),T(0,120,16),T(.001,90,20)];S=[]
for _ in range(4000):
    h=60*3600;H={str(i*3600):[(p:=rnd.uniform(1,1.3)),p*.97,rnd.uniform(5,15),rnd.choice([60]*30+[5])] for i in range(rnd.choice([30,36,37,38,39]),60)};H[str(h)]=[2,rnd.uniform(1.2,1.4),rnd.uniform(15,28),rnd.choice([60,60,60,19])];S.append([H,h])
K0=[R.sommet(*x) for x in S];assert 200<sum(K0)<3800;json.dump(dict(X=X,S=S),open(d+'/x.json','w'))
o=json.loads(subprocess.run(['node',d+'/t.mjs',d+'/x.json'],check=True,capture_output=True,text=True).stdout);j=o['e']
assert [[R.bilan(t,'I')['verdict'],R.examen(t,'I')] for t in X]==o['x'],o['x']
def pareil(a,b): return abs(a-b)<=1e-4*max(1,abs(a)) if isinstance(a,(int,float)) and not isinstance(a,bool) and b is not None else a==b
assert K0==o['so']
assert len(e['trades'])==len(j['trades'])>100,(len(e['trades']),len(j['trades']))
for a,b in zip(e['trades'],j['trades']):
    for k in a: assert (abs(a[k]-b[k])<=2 if k in('t','tx') else pareil(a[k],b[k])),(k,a,b)
assert e['heures'].keys()==j['heures'].keys() and all(e['heures'][m].keys()==j['heures'][m].keys() for m in e['heures'])
assert abs(e['cash']-j['cash'])<1e-6 and all(e[k]==j[k] for k in('signaux','perdus','erreurs','tour','verdict')) and {m:(x['ok'],x.get('why')) for m,x in e['ok'].items()}=={m:(x['ok'],x.get('why')) for m,x in j['ok'].items()}
for k in 'IRK':
    for c,v in e['bilan'][k].items():
        if c!='verdict': assert pareil(v,o['b'][k][c]),(k,c)
C=collections.Counter((t['regle'],'témoin' if t['temoin'] else 'signal') for t in e['trades'])
print('règle K : 4000 cas identiques, dont',sum(K0),'achats');print('identiques :',len(e['trades']),'trades |',dict(C),'| caisse',round(e['cash'],3),'| fins',dict(collections.Counter(t['why'] for t in e['trades'])),'| refus',collections.Counter(x.get('why') for x in e['ok'].values()),'| verdicts',e['verdict'],'| ordres perdus',e['perdus'],'| retards max',max(t['re'] for t in e['trades']),max(t['rs'] for t in e['trades']))
