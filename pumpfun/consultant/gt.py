# GeckoTerminal : bougies horaires de l'univers B, puis minutes des jetons choisis. python3 gt.py h | m DEBUT FIN
import json,os,sys,time,requests
from seances import T,FA,choix,W
B='https://api.geckoterminal.com/api/v2/networks/solana/pools/';D=W+'gt/';os.makedirs(D,exist_ok=True);P=[4.2]
def g(u,f):
    if os.path.exists(D+f): return json.load(open(D+f))
    for e in range(40):
        time.sleep(P[0])
        try: r=requests.get(B+u,timeout=30)
        except Exception as x: print(repr(x)[:80],flush=True);continue
        if r.status_code==429: time.sleep(12);continue
        if r.status_code==404: o=[];break
        if r.ok: o=r.json()['data']['attributes']['ohlcv_list'];break
    else: raise SystemExit('bloqué '+u)
    json.dump(o,open(D+f,'w'));return o
U=json.load(open(W+'ub.json'))[:120];FIN=T[90]+5*3600   # les 120 plus échangés le 07/10 ; décembre se télécharge à part (FIN=T[-1]+5*3600) si un consultant y a droit
if os.environ.get('EXAMEN'): FIN=T[-1]+5*3600
def heures(p):
    o=[];z=FIN
    while z>FA-86400:
        x=g(f'{p}/ohlcv/hour?aggregate=1&limit=1000&currency=token&before_timestamp={z}',f'h_{p}_{z}.json')
        if not x: break
        o+=x;n=min(int(k[0]) for k in x)
        if n>=z or len(x)<1000: break
        z=n
    return {int(k[0]):k for k in o}
if sys.argv[1]=='h':
    for i,u in enumerate(U): h=heures(u[1]);print(i,len(h),flush=True) if i%10==0 else 0
    print('FIN')
else:
    a,b=int(sys.argv[2]),int(sys.argv[3]);H={u[1]:heures(u[1]) for u in U};S=[]
    for t in [x for x in T if x>=FA][a:b]:
        L=[]
        for m,p,_,n in U:
            k=H[p].get(t-3600)
            if k and k[5]>=50 and k[4]*1e9>=1000: L.append((m,p,k[5]))
        C=[]
        for m,p,v in choix(L,t):
            x=sorted(g(f'{p}/ohlcv/minute?aggregate=1&limit=1000&currency=token&before_timestamp={t+15000}',f'm_{p}_{t}.json'))
            h=[[(k-t)//60]+H[p][k][1:] for k in sorted(H[p]) if t-90000<=k<t]
            C.append(dict(m=m,p=p,age_min=t//60-next(u[3] for u in U if u[1]==p),h=h,b=[[(int(k[0])-t)//60]+k[1:] for k in x if k[0]<=t+15000]))
        S.append(dict(t=t,n=len(L),C=C));print(len(S),len(L),flush=True);json.dump(S,open(W+f'sb_{a}_{b}.t','w'));os.replace(W+f'sb_{a}_{b}.t',W+f'sb_{a}_{b}.json')
    print('FIN')
