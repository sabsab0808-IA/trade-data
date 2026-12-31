import json,urllib.request,urllib.error,time,os,sys
def g(u,f):
    if os.path.exists(f): return json.load(open(f))
    for a in range(12):
        try:
            j=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'paper-trading-client','Accept':'application/json'}),timeout=20));json.dump(j,open(f,'w'));time.sleep(2);return j
        except urllib.error.HTTPError as e:
            if e.code!=429: print(e.code,f,flush=True);json.dump({'err':e.code},open(f,'w'));return {'err':e.code}
            time.sleep(12)
        except Exception as e: print(e,flush=True);time.sleep(4)
    return {'err':'abandon'}
B='https://api.geckoterminal.com/api/v2/networks/solana/pools/'
FIN=1798675200  # 31/12 00:00 UTC
DEB=1795046400-86400*2 # 19/11 moins 2 jours d'historique
if __name__=='__main__':
    P={}
    for l in open('ga.csv').read().split('\n')[1:]:
        if l: m,p,*r=l.split(',');P[p]=(m,r[0],'cohorte',float(r[-1]) if r[-1] else None)
    e=json.load(open('m.json'))
    for m,v in e['ok'].items(): P.setdefault(v['pool'],(m,v.get('nom'),'actuel',None))
    json.dump(P,open('univers.json','w'));L=[]
    n=0
    for p in P:
        j=g(B+p+f'/ohlcv/hour?limit=1000&currency=token&before_timestamp={FIN}','h/'+p+'.json')
        o=j.get('data',{}).get('attributes',{}).get('ohlcv_list',[]);
        if any(x[0]>=1795046400 and x[4]*1e9>=9820*.9 for x in o): L.append(p)
    json.dump(L,open('retenus.json','w'));print(len(P),'pools, retenus',len(L),flush=True)
    for p in L:
        o=json.load(open('h/'+p+'.json'))['data']['attributes']['ohlcv_list']
        H=[x[0] for x in o if x[4]*1e9>=9820*.9]; b,fin=max(min(H)-2*86400,DEB),min(max(H)+7200,FIN);t=fin
        while t>b:
            j=g(B+p+f'/ohlcv/minute?aggregate=5&limit=1000&currency=token&before_timestamp={t}',f's/{p}_{t}.json')
            o=j.get('data',{}).get('attributes',{}).get('ohlcv_list',[])
            if not o: break
            t2=min(x[0] for x in o)
            if t2>=t: break
            t=t2
    print('fini',flush=True)
