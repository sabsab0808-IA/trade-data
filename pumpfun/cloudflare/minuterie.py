# Remplace AbortSignal.timeout dans un code réduit : sa minuterie garde l objet Cloudflare éveillé (et compté) jusqu à son terme.
# python3 minuterie.py entree.js sortie.js 12e3
import sys,hashlib,json
a=open(sys.argv[1]).read();ms=sys.argv[3]
sig=',signal:AbortSignal.timeout(%s)'%ms
assert a.count(sig)==1 and a.count('await fetch(')==1 and 'lisG' not in a
w='async function lisG(u,o){const a=new AbortController,m=setTimeout(()=>a.abort(),%s);try{const r=await fetch(u,{...o,signal:a.signal}),b=await r.text();return new Response(b||null,{status:r.status,headers:r.headers})}finally{clearTimeout(m)}}\n'%ms
b=a.replace('await fetch(','await lisG(').replace(sig,'')+w
open(sys.argv[2],'w').write(b)
print(sys.argv[2],a.index('await fetch('),a.index(sig),len(sig),len(a),hashlib.sha256(b.encode()).hexdigest(),'tail',repr(a[-20:]))
