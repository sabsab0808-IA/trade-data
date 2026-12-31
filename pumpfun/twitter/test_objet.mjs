// L'objet hébergé tourne sur une base SQLite réelle et le marché en direct (essai de contrôle : node test_objet.mjs SECONDES).
import {DatabaseSync} from 'node:sqlite'; import {EclaireurFictif} from '../cloudflare/eclaireur_objet.js';
const db = new DatabaseSync(':memory:'); let alarme = null;
const ctx = {storage: {sql: {exec(q, ...a) { const s = db.prepare(q); return /^\s*SELECT/.test(q) ? s.all(...a)[Symbol.iterator]() : (s.run(...a), []); }}, transactionSync: f => f(), getAlarm: async () => alarme, setAlarm: async t => { alarme = t; }}};
const lire = async (o, p) => (await o.fetch({url: 'https://r' + p})).json();
let o = new EclaireurFictif(ctx, {}); const fin = Date.now() + 1000 * +process.argv[2], durees = [];
while (Date.now() < fin) { const t = Date.now(); await o.alarm(); durees.push(Date.now() - t); await new Promise(f => setTimeout(f, Math.max(0, alarme - Date.now()))); }
const s = await lire(o, '/sante'), t = await lire(o, '/testeurs.json');
console.log('suivis', s.suivis, 'recherches', s.scans, 'réseau', s.reseau, 'journal', s.journal.slice(-5));
console.log('durée des passages (ms)', durees.join(' '));
console.log('relectures en attente', Object.keys(JSON.parse(db.prepare('SELECT j FROM etat WHERE id=1').get().j).relu).length);
console.log('testeurs', t.signaux.map(x => [x.testeur, x.nom, x.retard, x.compte].join(' ')), 'attente', t.achats.length, t.bilan.map(b => b.testeur + ' ' + b.solde).join(', '));
o = new EclaireurFictif(ctx, {}); const t2 = await lire(o, '/testeurs.json');      // redémarrage : rien n'est perdu
if (JSON.stringify([t2.comptes, t2.pos, t2.signaux]) !== JSON.stringify([t.comptes, t.pos, t.signaux]) || (await lire(o, '/etat.json')).scans !== s.scans) throw Error('reprise différente');
console.log('reprise identique'); process.exit(0);
