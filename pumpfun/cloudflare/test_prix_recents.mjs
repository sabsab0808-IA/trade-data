// une réponse périmée ne doit jamais servir un ordre ; une vente décidée reste décidée
import {Robot,neuf} from './worker.js';
let px=1e-6,cache=null;const s={patient:true,t:1e6,now(){return this.t},async sleep(x){this.t+=x},async eur(){return 1.1},note(){},async decouvre(){return ['A']},
async prix(m){if(!cache||this.t-cache.ts>=30)cache={ts:this.t,px};return m.includes('A')?{A:{nom:'A',px:cache.px,ts:cache.ts,liq:500,solusd:100,mc:900,v5:100,v60:500,b5:50,s5:40,c5:.05,c60:.1,age:1e6}}:{}}};
const r=new Robot(s,neuf(s.t),()=>1);for(let i=0;!i||r.e.attente;i++){if(i)s.t+=r.delai();await r.pas()}const p=r.e.pos[0];console.log('achat décidé à 0 s, servi à',s.t-1e6,'s, re',p.re,'strats',r.e.pos.map(x=>x.strat+x.compte).join());
s.t+=31;px=.5e-6;for(let i=0;!i||r.e.attente;i++){if(i)s.t+=r.delai();await r.pas()}console.log(JSON.stringify(r.e.trades.map(t=>[t.strat,t.why,t.net,t.rs])));
