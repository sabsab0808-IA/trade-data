// L'avis est noté à l'achat, recopié à la vente, et ne change rien d'autre. node test_avis.mjs juge.json nouveau.min.js
import {DatabaseSync} from 'node:sqlite'; import {readFileSync} from 'node:fs'; import {pathToFileURL} from 'node:url'; import assert from 'node:assert';
import {Avis} from './avis.js'; import {juge} from '../entraineur/juge.mjs';
const J = readFileSync(process.argv[2]), db = new DatabaseSync(':memory:'), SOL = 'So11111111111111111111111111111111111111112';
const sql = {exec(q, ...a) { const s = db.prepare(q); if (/^\s*SELECT/.test(q)) return s.all(...a); s.run(...a); return []; }};
sql.exec('CREATE TABLE etat(id INTEGER PRIMARY KEY, j TEXT)');
let lus = 0; const A = new Avis(sql, async () => { lus++; return new Response(J); });
await A.charge(); await A.charge(); assert.equal(lus, 1); assert.deepEqual(new Avis(sql).M, JSON.parse(J));
const faux = new Avis({exec: () => []}, async () => new Response('{}')); await assert.rejects(faux.charge()); assert.equal(faux.M, null);
const p = {dexId: 'pumpswap', pairAddress: 'P', baseToken: {address: 'M'}, quoteToken: {address: SOL}, priceNative: '0.00001', priceUsd: '0.0006', liquidity: {quote: 500}, pairCreatedAt: Date.now() - 7200000,
  volume: {m5: 6000, h1: 60000, h24: 90000}, priceChange: {m5: 12, h1: 40}, txns: {m5: {buys: 80, sells: 40}}};
const e = {pos: [{mint: 'V', t: 1}], trades: []}; A.avant([e]); A.retient([p, {...p, pairAddress: 'Q', liquidity: {quote: 1}, priceNative: '9'}]); e.pos.push({mint: 'M', t: Date.now() / 1000}, {mint: 'X', t: Date.now() / 1000}); A.apres([e]);
const q = juge(JSON.parse(J), p, 60, Date.now()); assert.equal(e.pos[0].avis, undefined); assert.equal(e.pos[1].avis, q.avis); assert(Math.abs(e.pos[1].note - q.note) < 1e-3); assert.equal(e.pos[2].avis, 'absent');
A.avant([e]); const v = e.pos.splice(1, 1)[0]; e.trades.push({mint: 'M', t: v.t}, {mint: 'V', t: 1}); A.apres([e]); assert.equal(e.trades[0].avis, q.avis); assert.equal(e.trades[0].note, v.note); assert(!('avis' in e.trades[1]));
console.log('avis ok', q);
if (process.argv[3]) {      // passage réel de l'objet, 70 s, avec le vrai réseau
  const C = Object.values(await import(pathToFileURL(process.argv[3]))).find(c => c.prototype?.alarm), d2 = new DatabaseSync(':memory:'), x = {exec(q, ...a) { const s = d2.prepare(q); if (/^\s*SELECT/.test(q)) return s.all(...a); s.run(...a); return []; }};
  const o = new C({storage: {sql: x, transactionSync: f => f(), getAlarm: async () => 1, setAlarm: async () => {}}}, {}); let n = 0;
  for (let i = 0; i < 9; i++) { await o.alarm(); n = [o.e, o.et, o.ea, o.ee].flatMap(e => e.pos); await new Promise(r => setTimeout(r, 7000)); }
  console.log('modèle', !!o.avis?.M, 'positions', n.length, n.map(p => [p.nom, p.avis, p.note]).slice(0, 8), o.e.journal.slice(-5)); }
process.exit(0);
