import json,os,sys
sys.path.insert(0,'/tmp/w')
from telecharge_heures import g,B,FIN,DEB
L=json.load(open('retenus.json'));plan=0;todo=[]
for p in L:
    o=sorted(json.load(open('h/'+p+'.json'))['data']['attributes']['ohlcv_list']);b={int(x[0]):x for x in o};E=[]
    if not b: continue
    c=None
    for t in range(min(b),max(b)+3600,3600):
        c=b[t][4] if t in b else c
        v=sum(b[k][5] for k in range(t-25*3600,t+3600,3600) if k in b)
        hi=b[t][2] if t in b else c
        if t>=1795046400-3600 and hi*1e9>=9820*.97 and v>=450: E.append(t)
    # fenêtres [E-26h, E+4h] fusionnées
    W=[]
    for t in E:
        a,z=t-26*3600,min(t+4*3600,FIN)
        if W and a<=W[-1][1]: W[-1][1]=z
        else: W.append([a,z])
    n=sum((z-a)/300000 for a,z in W);plan+=n;todo.append((p,W));print(p[:6],len(E),'h',round(n,1),flush=True)
print('appels env.',plan,flush=True)
for p,W in todo:
    for a,z in W:
        t=z
        while t>a:
            j=g(B+p+f'/ohlcv/minute?aggregate=5&limit=1000&currency=token&before_timestamp={t}',f's/{p}_{t}.json')
            o=j.get('data',{}).get('attributes',{}).get('ohlcv_list',[])
            if not o: break
            t2=int(min(x[0] for x in o))
            if t2>=t: break
            t=t2
print('fini',flush=True)
