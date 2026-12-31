// À lancer avec pumpfun/twitter à côté : node test_agressif.mjs
import assert from 'node:assert'; import {Agressif, neuf, entree, CFG} from './agressif.js'; import {pool_officiel, achat, vente} from '../twitter/eclaireur.js';
const M = '9Pfync3ejPC9eHqVzq3nYQJAhyhjqpnB9UsaSfLxpump', PO = await pool_officiel(M);
const Q = (px, x = {}) => ({nom: 'X', pool: PO, px, liq: 500, mc: 15000, solusd: 64, v5: 200, b5: 200, s5: 100, c5: .2, age: 3600, lu: 0, ...x});
const banc = (C = {}) => { let t = 1e6; const s = {q: Q(1e-6), now: () => t, prix: async () => { s.n = (s.n ?? 0) + 1; return s.q === null ? null : [s.q.absent ? {} : {[M]: {...s.q, lu: s.vieux ? t - 30 : t}}, {}]; }};
  const e = neuf(t), a = new Agressif(s, e, {e: {eurusd: 1.06, fiches: {}}}, {...CFG, cible: 2, stop: .7, duree: 7200, suiveur: null, mise: 1, v5: 50, ...C});
  return {s, e, a, va: async (dt, q, vu) => { t += dt; if (q !== undefined) s.q = q; await a.pas(vu ? {q: {[M]: vu}, t} : null); }}; };
assert(entree(M, Q(1))); for (const x of [{age: 600}, {age: 90000}, {liq: 390}, {v5: 10}, {c5: .02}, {c5: .7}, {b5: 100}]) assert(!entree(M, Q(1, x)), JSON.stringify(x));
let b = banc(); await b.va(10, undefined, Q(1e-6, {pool: 'faux'})); assert(!b.e.ordre);                         // faux pool refusé
await b.va(10, undefined, Q(1e-6)); assert(b.e.ordre && !b.s.n);                                                 // aucun appel de prix sans position
b.s.vieux = true; await b.va(10); assert(!b.e.pos.length); b.s.vieux = false; await b.va(10);                     // prix d'avant la décision refusé
assert(b.e.pos.length === 1 && b.e.solde === 0 && b.e.valeur < 40 && b.e.valeur > 35);
await b.va(10, Q(2.1e-6)); assert(b.e.pos[0].ordre[0] === 'objectif'); await b.va(10, Q(2.1e-6)); assert(!b.e.pos.length && b.e.solde > 70 && b.e.tentative === 1 && b.e.trades[0].why === 'objectif');
await b.va(10, undefined, Q(1e-6)); assert(!b.e.ordre);                                                           // pause de 2 h
await b.va(7300, undefined, Q(1e-6)); await b.va(10, Q(1e-6)); await b.va(10, Q(1.95e-6)); const av = b.e.valeur;
await b.va(10, Q(9e-6)); await b.va(10, Q(9e-6)); assert(b.e.reussies === 1 && b.e.tentative === 2 && b.e.solde === 40 && b.e.tentatives[0].solde >= 250);
b = banc(); await b.va(10, undefined, Q(1e-6)); await b.va(10); await b.va(10, Q(1e-9, {liq: 1})); await b.va(10); assert(b.e.ratees === 1 && b.e.trades[0].why === 'pool vidé' && b.e.solde === 40);
b = banc(); await b.va(10, undefined, Q(1e-6)); await b.va(60); assert(!b.e.ordre && !b.e.pos.length);           // ordre trop vieux
b = banc(); await b.va(10, undefined, Q(1e-6)); await b.va(10); await b.va(10, Q(1, {absent: 1})); assert(b.e.pos.length); await b.va(700); assert(b.e.ratees === 1 && b.e.trades[0].why === 'disparu');
b = banc({cible: null, suiveur: .35}); await b.va(10, undefined, Q(1e-6)); await b.va(10); await b.va(10, Q(2e-6)); await b.va(10, Q(1.4e-6)); assert(!b.e.pos[0].ordre); await b.va(10, Q(1.29e-6)); assert(b.e.pos[0].ordre[0] === 'suiveur');
b = banc({mise: .5}); await b.va(10, undefined, Q(1e-6)); await b.va(10); assert(b.e.solde === 20); await b.va(7200); await b.va(10); assert(b.e.trades[0].why === 'temps' && b.e.tentative === 1);
b = banc(); await b.va(10, undefined, Q(1e-6)); await b.va(10); b.e.coupures = [{debut: 1e6 + 25, fin: 1e6 + 30}]; await b.va(10, Q(1e-9, {liq: 1})); await b.va(10); assert(b.e.ratees === 0 && b.e.tentatives[0].coupure && b.e.tentative === 2 && !b.e.coupe);
b = banc(); await b.va(10, undefined, Q(1e-6)); await b.va(10, null); assert(b.e.ordre);                          // lecture refusée : on réessaie
b = banc({cible: CFG.cible, stop: CFG.stop, duree: CFG.duree}); await b.va(10, undefined, Q(1e-6)); await b.va(10); await b.va(10, Q(2.9e-6)); assert(!b.e.pos[0].ordre); await b.va(10, Q(.61e-6)); assert(!b.e.pos[0].ordre); await b.va(10, Q(.59e-6)); assert(b.e.pos[0].ordre[0] === 'stop');
console.log('tout est juste');
