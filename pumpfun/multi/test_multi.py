"""python3 -I test_multi.py : contrôles des règles, du filtre, des frais, de la caisse et du verdict (prix inventés)."""
import sys,os,random,tempfile,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import robot_multi as R
b=dict(nom='X',pool='P',px=1e-5,liq=800,solusd=60.,mc=12000,v5=30,v60=60,v24=2000,b5=20,s5=10,c5=.05,age=40*86400)
assert R.courts(b)==['I'];assert R.courts({**b,'c5':.2})==[];assert R.courts({**b,'c5':-.1})==['R'];assert R.courts({**b,'c5':-.4})==[];assert R.courts({**b,'v5':4})==[]
assert R.socle(b) and not R.socle({**b,'age':20*86400}) and not R.socle({**b,'mc':9000}) and not R.socle({**b,'liq':299})
a=dict(holders=dict(count=2000,distribution_percentage=dict(top_10='20')),developer_holding_percentage='1',mint_authority='no',freeze_authority='no',launchpad_details=dict(migrated_destination_pool_address='P'))
assert R.fiche_ok(a,'P')[0]
for k,v in dict(holders={},developer_holding_percentage='9',mint_authority='yes',freeze_authority=None,launchpad_details=None).items(): assert not R.fiche_ok({**a,k:v},'P')[0],k
assert not R.fiche_ok({**a,'developer_holding_percentage':None},'P')[0];assert not R.fiche_ok(a,'Q')[0];assert not R.fiche_ok({**a,'holders':dict(count=2000,distribution_percentage=dict(top_10='0.65'))},'P')[0]
h=30*3600;H={str(i*3600):[2,1.5,10,60] for i in range(6,30)};assert not R.sommet(H,h);H[str(h)]=[3,2.5,20,60];assert R.sommet(H,h)
assert not R.sommet({**H,str(h):[3,2.5,19,60]},h) and not R.sommet({**H,str(h):[3,2,20,60]},h) and not R.sommet({**H,str(h):[3,2.5,20,19]},h)
assert R.sommet({k:x for k,x in H.items() if int(k)>=8*3600},h) and not R.sommet({k:x for k,x in H.items() if int(k)>=9*3600},h)
assert [R.frais_pool(x) for x in(100,500,9820,20000,1e6)]==[.0125,.012,.0095,.0085,.003]
q=b;c=1-R.vente(q,R.achat(q,.15))/.15;assert .05<c<.06,c;print('aller-retour sans mouvement : -%.1f %%'%(100*c))
s0=type('S',(),dict(now=lambda s:1003.4))();r0=R.Robot(s0,tempfile.mktemp(),random)
r0.e.update(eurusd=1.16,ordres=[dict(mint='M',regle='I',temoin=False,t=1000.)])
r0.remplit({'M':{**b,'ts':1000.4}});assert not r0.e['pos'] and r0.e['ordres']            # réponse d'avant l'attente : refusée
r0.remplit({'M':{**b,'ts':1002.5}});assert r0.e['pos'] and not r0.e['ordres']
p=r0.e['pos'][0];p.update(fin='stop',tf=1000.)
r0.sorties({'M':{**b,'ts':1000.4}});assert r0.e['pos'];r0.sorties({'M':{**b,'ts':1002.5}});assert not r0.e['pos'] and r0.e['trades'][0]['why']=='stop'
class Faux:
    """40 jetons, marche au hasard ; pannes et un effondrement"""
    def __init__(s): s.t=1.8e9;s.r=random.Random(2);s.n=0;s.p={f'M{i}':1e-5*(1+i) for i in range(40)};s.h={m:[] for m in s.p};s.mort=set();s.maj=s.t
    def now(s): return s.t
    def sleep(s,x):
        s.t+=max(0,x)
        while s.maj+10<=s.t:
            s.maj+=10
            for m in s.p: s.p[m]*=2.718**s.r.gauss(0,.012);s.h[m].append(s.p[m])
            if s.r.random()<.012: s.p[s.r.choice(list(s.p))]*=1.7
            if s.r.random()<.0005: m=s.r.choice(list(s.p));s.p[m]*=.02
    def eur(s): return 1.16
    def prix(s,L):
        s.sleep(.3);s.n+=1
        if s.n%50==0: raise OSError('panne simulée')
        return {m:dict(nom=m,pool='P'+m,px=s.p[m],liq=800,solusd=60.,mc=max(s.p[m]*1e9,1),v5=30,v60=60 if s.r.random()<.9 else 300,v24=2000,b5=20,s5=10,c5=s.p[m]/(s.h[m][-30] if len(s.h[m])>30 else s.p[m])-1,ts=s.t-s.r.choice([0,0,8,25]),age=40*86400) for m in L if m in s.p and m!='M7'}
    def page(s,i): return list(s.p)
    def recherche(s,i): return []
    def fiche(s,m): return {**a,'launchpad_details':dict(migrated_destination_pool_address='P'+m)}
f=tempfile.mktemp();S=Faux();r=R.Robot(S,f,random.Random(1));mx={'K':0,'courte':0}
n=0
for tour in range(3):
    fin=S.t+13*3600
    while S.t<fin:
        x=S.t;r.passage();n+=1;C=[p for p in r.e['pos'] if p['compte']]
        for g in mx: mx[g]=max(mx[g],sum((p['regle']=='K')==(g=='K') for p in C))
        assert r.e['cash']>=-1e-9 and len({p['mint'] for p in C})==len(C)
        if n%30==0: r.sauve()
        S.sleep(10-(S.t-x))
    r.sauve()
    r=R.Robot(S,f,random.Random(1))          # coupure et reprise
e=r.e;C=[t for t in e['trades'] if t['compte']]
att=40+sum(8*t['net'] for t in C)-8*sum(p['compte'] for p in e['pos']);assert abs(att-e['cash'])<.01,(att,e['cash'])
assert mx['K']<=1 and mx['courte']<=2 and not any(t['temoin'] for t in C);assert {t['regle'] for t in e['trades']}=={'I','R','K'} and any(t['temoin'] for t in e['trades'])
assert all(t['re']>=3 and t['rs']>=0 for t in e['trades']) and any(t['re']>10 for t in e['trades']) and any(t['rs']>10 for t in e['trades'])
print('caisse juste',round(e['cash'],2),'| trades',len(e['trades']),'dont compte',len(C),'| max',mx,'| erreurs',e['erreurs'])
def T(net,n,j): return [dict(regle='I',temoin=w,t=i*j*86400/n,tx=i*j*86400/n+60,net=(net if not w else -.05)+(.02 if i%2 else -.02)) for i in range(n) for w in(False,True)]
assert R.bilan(T(-.05,60,10),'I')['verdict']=='rejetée' and R.bilan(T(-.05,40,10),'I')['verdict']=='en test'
assert R.examen(T(.05,120,16),'I')=='retenue' and R.examen(T(.05,120,10),'I') is None and R.examen(T(.001,90,20),'I') is None and R.examen(T(0,120,16),'I')=='non retenue'
print('tout est juste')
