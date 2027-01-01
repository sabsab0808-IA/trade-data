# Fiche d'origine (ipfs, j7tracker, uxento) puis tweet lié (oembed gratuit). Entrée : liste de {m,uri}
import json,os,re,sys,requests,time,concurrent.futures as cf
W='/root/w/';D=W+'fi/';os.makedirs(D,exist_ok=True);S=requests.Session();S.mount('https://',requests.adapters.HTTPAdapter(pool_maxsize=24))
def fiche(a):
    m,u=a;f=D+m+'.json'
    if os.path.exists(f): return json.load(open(f))
    x=re.search(r'(?:/ipfs/|ipfs://)(?:ipfs/)?([A-Za-z0-9]{40,}[^?]*)',u or '');v='https://gateway.pinata.cloud/ipfs/'+x[1] if x else u
    if not re.match(r'https://(gateway\.pinata\.cloud|meta\.uxento\.io)/',v or ''): d=dict(etat='hôte')
    else:
        d=dict(etat='échec')
        for e in range(4):
            try:
                r=S.get(v,timeout=25)
                if r.status_code==429 or r.status_code>=500: time.sleep(4*(e+1));continue
                if r.ok: j=r.json();d=dict(etat='ok',**{k:str(j.get(k) or '')[:600] for k in('name','symbol','description','twitter','website','telegram')});break
                d=dict(etat=str(r.status_code));break
            except Exception as x: d=dict(etat='échec '+repr(x)[:60]);time.sleep(1)
    if not d['etat'].startswith('échec'): json.dump(d,open(f,'w'))
    return d
def tweet(i):
    f=D+'t_'+i+'.json'
    if os.path.exists(f): return json.load(open(f))
    d=dict(etat='échec')
    for e in range(4):
        try:
            r=S.get('https://publish.x.com/oembed',params=dict(url=f'https://twitter.com/i/status/{i}',omit_script=1),timeout=20)
            if r.status_code==429: time.sleep(10*(e+1));continue
            if r.ok:
                j=r.json();h=re.sub(r'<[^>]+>',' ',j['html'].split('</p>')[0]);import html;d=dict(etat='ok',auteur=j['author_url'].split('/')[-1],texte=re.sub(r'\s+',' ',html.unescape(h)).strip()[:400])
            else: d=dict(etat=str(r.status_code))
            break
        except Exception as x: time.sleep(1)
    if d['etat']!='échec': json.dump(d,open(f,'w'))
    return d
def quand(i): return (int(i)>>22)+1288834974657
def num(u): x=re.search(r'status/(\d{15,20})',u or '');return x[1] if x else None
