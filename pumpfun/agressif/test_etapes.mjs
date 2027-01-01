// À lancer avec pumpfun/twitter à côté : node test_etapes.mjs
import assert from 'node:assert'; import {Etapes, neuf, entree, ETAPES} from './etapes.js'; import {pool_officiel} from '../twitter/eclaireur.js';
const M = '9Pfync3ejPC9eHqVzq3nYQJAhyhjqpnB9UsaSfLxpump', PO = await pool_officiel(M);
const Q = (px, x = {}) => ({nom: 'X', pool: PO, px, liq: 500, mc: 15000, solusd: 64, v5: 200, b5: 100, s5: 100, c5: .2, age: 3600, lu: 0, ...x}), V = (px, x = {}) => Q(px, {age: 3 * 86400, c5: 0, ...x});
const banc = () => { let t = 1e6; const s = {q: Q(1e-6), now: () => t, prix: async () => [{[M]: {...s.q, lu: t}}, {}]}, e = neuf(t), a = new Etapes(s, e, {e: {eurusd: 1.06, fiches: {}}});
  return {s, e, a, va: async (dt, q, vu) => { t += dt; if (q !== undefined) s.q = q; await a.pas(vu ? {q: {[M]: vu}, t} : null); }}; };
const [A, B] = ETAPES;
assert(entree(M, Q(1), A) && !entree(M, Q(1), B) && entree(M, V(1), B) && !entree(M, V(1), A));
for (const x of [{age: 800}, {age: 90000}, {liq: 390}, {v5: 10}, {c5: .02}, {c5: .7}]) assert(!entree(M, Q(1, x), A)); for (const x of [{age: 80000}, {age: 700000}, {liq: 110}, {v5: 10}, {c5: .06}, {c5: -.06}]) assert(!entree(M, V(1, x), B));
let b = banc(); await b.va(10, undefined, Q(1e-6, {pool: 'faux'})); assert(!b.e.ordre);
await b.va(10, undefined, Q(1e-6)); await b.va(10); assert(b.e.pos.length === 1 && b.e.solde === 0);
await b.va(10, Q(1.49e-6)); assert(!b.e.pos[0].ordre); await b.va(10, Q(1.51e-6)); assert(b.e.pos[0].ordre[0] === 'objectif'); await b.va(10, Q(1.51e-6)); assert(!b.e.pos.length && b.e.etape === 1 && b.e.solde > 50 && b.e.solde < 60);
await b.va(7300, Q(1e-6), Q(1e-6)); await b.va(10); await b.va(10, Q(3e-6)); await b.va(10, Q(3e-6));           // étape 1 réussie, le solde est gardé
assert(b.e.etape === 2 && b.e.tentative === 1 && b.e.solde > 100 && b.e.bilan[0].reussies === 1 && b.a.C === B); const s1 = b.e.solde;
await b.va(7300, undefined, Q(1e-6)); assert(!b.e.ordre); await b.va(10, V(1e-6), V(1e-6)); await b.va(10); assert(b.e.pos[0].mise === s1);
const r = new Etapes(b.s, JSON.parse(JSON.stringify(b.e)), b.a.robot); assert(r.C === B);                         // reprise à la bonne étape
await b.va(10, V(.41e-6)); assert(!b.e.pos[0].ordre); await b.va(10, V(1.6e-6)); assert(!b.e.pos[0].ordre); await b.va(10, V(5e-6)); assert(b.e.pos[0].ordre[0] === 'but atteint'); await b.va(10);
assert(b.e.tentative === 2 && b.e.etape === 1 && b.e.solde === 40 && b.e.bilan[1].reussies === 1 && b.a.C === A);
await b.va(7300, Q(1e-6), Q(1e-6)); await b.va(10); await b.va(10, Q(.69e-6)); assert(b.e.pos[0].ordre[0] === 'stop'); await b.va(10, Q(1e-9, {liq: 1})); assert(b.e.bilan[0].ratees === 1 && b.e.tentative === 3);
b = banc(); await b.va(604000); assert(b.e.tentative === 1); await b.va(900); assert(b.e.tentative === 2 && b.e.bilan[0].non_finies === 1 && b.e.solde === 40);
b = banc(); await b.va(604000, undefined, Q(1e-6)); await b.va(10); await b.va(900); assert(b.e.tentative === 1 && b.e.pos.length); await b.va(21600); await b.va(10); assert(b.e.trades[0].why === 'temps'); await b.va(10); assert(b.e.bilan[0].non_finies === 1);
b = banc(); await b.va(10, undefined, Q(1e-6)); await b.va(10); b.e.coupures = [{debut: 1e6 + 25, fin: 1e6 + 30}]; await b.va(10, Q(1e-9, {liq: 1})); await b.va(10); assert(b.e.bilan[0].ratees === 0 && b.e.tentatives[0].coupure && b.e.tentative === 2);
console.log('tout est juste');
