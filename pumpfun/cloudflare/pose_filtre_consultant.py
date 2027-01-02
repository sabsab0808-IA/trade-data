# a8 = build en ligne (a6) + filtre.js et consultant16.js tels quels (isolés dans une fonction), pour une mise à jour courte
import re,subprocess
S='/home/user/trade-data/pumpfun/'
def mod(f,params,args,exp):
    s=open(S+f).read(); s=re.sub(r'^import .*\n','',s,flags=re.M); s=re.sub(r'^export ','',s,flags=re.M)
    s='globalThis.zz=((%s)=>{%s\nreturn {%s}})(%s);'%(params,s,exp,args)
    r=subprocess.run(['npx','--prefix','/tmp/es','esbuild','--minify','--charset=utf8','--loader=js'],input=s,capture_output=True,text=True);assert not r.returncode,r.stderr
    x=r.stdout.strip().rstrip(';');assert x.startswith('globalThis.zz=');return x[14:]
F=mod('agressif/filtre.js','CFG,Etapes,ETAPES,neufEtapes,entree,pool_officiel','O,Y,q,we,We,R','EtapesFiltre,MODELE,neuf')
K=mod('consultant/direct/consultant16.js','','','Consultant,MODELE,neuf')
s=open('a6.mjs').read()
def met(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
met('Y=class extends k{constructor(e,t,r){super(e,t,r,q[t.etape-1])}','Y=class extends k{constructor(e,t,r,s=q){super(e,t,r,s[t.etape-1]),this.E=s}')
i=s.index('Y=class extends k'); j=s.index('q[',i+120); assert s[j:].startswith('q[') and s.count('this.C=q[')==1; met('this.C=q[','this.C=this.E[')
met('var Ze=1/0,','var fF='+F+',fK='+K+',Ze=1/0,')
met('Ee(r);let s=','Ee(r);for(let u of["lignes_f(id INTEGER PRIMARY KEY, l TEXT, j TEXT)","lignes_c(id INTEGER PRIMARY KEY, l TEXT, j TEXT)","modele(sha TEXT PRIMARY KEY, j TEXT)"])r.exec("CREATE TABLE IF NOT EXISTS "+u);let s=')
met('this.avis=new W(r);','this.ef=this.lit(5,fF.neuf),this.ef.trades=[],this.ef.tentatives=[],this.filtre=new fF.EtapesFiltre(this.src,this.ef,this.robot,()=>this.modele(fF.MODELE)),this.ec=this.lit(6,fK.neuf),this.ec.trades=[],this.consultant=new fK.Consultant(this.src,this.ec,this.robot,async u=>this.e.fiches[u]??=await R(u),()=>this.modele(fK.MODELE),t.COINGECKO_KEY),this.avis=new W(r);')
met('etats(){return','lit(e,t){let r=[...this.sql.exec("SELECT j FROM etat WHERE id=?",e)];return r.length?JSON.parse(r[0].j):t(Date.now()/1e3)}async modele({url:e,sha:t}){let r=this.mod??={};if(r[t])return r[t];let s=[...this.sql.exec("SELECT j FROM modele WHERE sha=?",t)];if(s.length)return r[t]=JSON.parse(s[0].j);let i=await fetch(e);if(!i.ok)throw await i.body?.cancel(),new Error("modèle HTTP "+i.status);let n=await i.arrayBuffer();if([...new Uint8Array(await crypto.subtle.digest("SHA-256",n))].map(a=>a.toString(16).padStart(2,"0")).join("")!==t)throw new Error("modèle : empreinte inattendue");let c=new TextDecoder().decode(n);return this.sql.exec("INSERT OR REPLACE INTO modele VALUES(?,?)",t,c),r[t]=JSON.parse(c)}etats(){return')
met('[this.ee,4,"lignes_e",C]]','[this.ee,4,"lignes_e",C],[this.ef,5,"lignes_f",C],[this.ec,6,"lignes_c",["trades"]]]')
met('of this.etats()){let i={...e};','of this.etats()){if(e===this.ec&&!this.consultant.sale)continue;let i={...e};')
met('[this.e,this.et,this.ea,this.ee])ye','[this.e,this.et,this.ea,this.ee,this.ef,this.ec])ye')
met('this.src.note("etapes",s)}','this.src.note("etapes",s)}try{await this.filtre.pas(t)}catch(s){this.src.note("filtre",s)}try{await this.consultant.pas(t)}catch(s){this.src.note("consultant",s)}')
H='{headers:{"Access-Control-Allow-Origin":"*","Cache-Control":"no-store"}}'
met('if(new URL(e.url).pathname==="/etapes.json")','if(new URL(e.url).pathname==="/filtre.json"){let{pause:h,...l}={...this.ef,...this.lire(this.ef,"lignes_f",C)};return Response.json(l,%s)}if(new URL(e.url).pathname==="/consultant.json"){let{pause:h,file:l,...p}={...this.ec,...this.lire(this.ec,"lignes_c",["trades"])};return Response.json(p,%s)}if(new URL(e.url).pathname==="/etapes.json")'%(H,H))
met('"/agressif.json","/etapes.json"]','"/agressif.json","/etapes.json","/filtre.json","/consultant.json"]')
met('for(let n of s)delete i[n];','for(let n of s)delete i[n];let c=t>1&&!s.some(n=>e[n].length)&&JSON.stringify({...i,maj:0,passe:0}),a=(this.garde??={})[t];if(c&&a?.[0]===c&&Date.now()-a[1]<24e4)continue;this.garde[t]=[c,Date.now()];')
open('a11.mjs','w').write(s)
