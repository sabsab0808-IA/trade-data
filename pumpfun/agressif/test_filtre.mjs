// À lancer avec pumpfun/twitter à côté : node test_filtre.mjs
import assert from 'node:assert'; import fs from 'node:fs'; import crypto from 'node:crypto'; import {EtapesFiltre, neuf, note, mesures, MODELE} from './filtre.js'; import {pool_officiel} from '../twitter/eclaireur.js';
const b0 = fs.readFileSync(new URL('filtre.json', import.meta.url)), V = JSON.parse(b0); assert(crypto.createHash('sha256').update(b0).digest('hex') === MODELE.sha);
let d = 0; for (const [x, y] of JSON.parse(fs.readFileSync(new URL('filtre_parite.json', import.meta.url)))) d = Math.max(d, Math.abs(note(V, x) - y)); assert(d < 5e-4, 'parité ' + d); console.log('parité avec l’apprentissage, écart max', d.toExponential(1));
const M = '9Pfync3ejPC9eHqVzq3nYQJAhyhjqpnB9UsaSfLxpump', PO = await pool_officiel(M), T = 1.8e9;
const Q = (px, x = {}) => ({nom: 'X', pool: PO, px, liq: 500, mc: 15000, solusd: 64, v5: 200, b5: 100, s5: 100, c5: .2, age: 3600, lu: 0, ...x});
const P = (x = {}) => ({pairAddress: PO, priceUsd: '0.00064', priceNative: '0.00001', pairCreatedAt: (T - 7200) * 1000, txns: {m5: {buys: 30, sells: 10}}, priceChange: {m5: 20, h1: 50, h24: 300}, volume: {m5: 6400, h1: 64000, h24: 128000}, ...x});
const z = mesures(P(), T); assert(Math.abs(z[1] - 100) < .01 && Math.abs(z[3] - 1000) < .01 && Math.abs(z[2] - .5) < 1e-6 && z[4] === null && Math.abs(z[6] - 10000) < .01 && z[7] === 120 && z[8] === 40 && Math.abs(z[9] - .75) < 1e-6 && z[10] === 8, String(z));
assert(mesures(P({pairCreatedAt: (T - 1800) * 1000}), T)[2] === null);
const banc = (seuil, panne) => { let t = T; const s = {n: 0, q: Q(1e-5), now: () => t, get: async () => { s.n++; if (panne === 'prix') throw new Error('HTTP 429'); return [P()]; }, prix: async () => [{[M]: {...s.q, lu: t}}, {}]}, e = neuf(t), a = new EtapesFiltre(s, e, {e: {eurusd: 1.06, fiches: {}}}, async () => { if (panne === 'modele') throw new Error('modèle'); return {refus25: seuil, arbres: [1]}; });
  return {s, e, a, va: async (dt, q, vu) => { t += dt; if (q !== undefined) s.q = q; await a.pas(vu ? {q: {[M]: vu}, t} : null); }}; };
let b = banc(0); await b.va(10, undefined, Q(1e-5, {pool: 'faux'})); assert(!b.s.n && !b.e.ordre); await b.va(10, undefined, Q(1e-5, {c5: 0})); assert(!b.s.n);      // aucun appel sans candidat
await b.va(10, undefined, Q(1e-5)); assert(b.e.ordre && b.e.acceptes === 1 && b.s.n === 1); await b.va(10); assert(b.e.pos.length === 1);
await b.va(10, Q(3e-5)); await b.va(10, Q(3e-5)); assert(b.e.etape === 2 && b.a.C.cible === 3 && b.a.C.but === 250 && b.e.bilan[0].reussies === 1); const s1 = b.e.solde;
await b.va(7300, Q(1e-5), Q(1e-5)); await b.va(10); assert(b.e.pos[0].mise === s1); await b.va(10, Q(.61e-5)); assert(!b.e.pos[0].ordre); await b.va(10, Q(.59e-5)); assert(b.e.pos[0].ordre[0] === 'stop');
b = banc(2); await b.va(10, undefined, Q(1e-5)); assert(!b.e.ordre && b.e.refuses === 1 && b.e.avis.length === 1); await b.va(3600, undefined, Q(1e-5)); assert(b.s.n === 1); await b.va(3700, undefined, Q(1e-5)); assert(b.s.n === 2);
for (const k of ['prix', 'modele']) { b = banc(0, k); await assert.rejects(b.va(10, undefined, Q(1e-5))); assert(!b.e.ordre && !b.e.pos.length && !Object.keys(b.e.pause).length); }      // panne : pas d'achat
console.log('tout est juste');
