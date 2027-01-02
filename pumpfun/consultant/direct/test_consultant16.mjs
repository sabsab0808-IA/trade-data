// node test_consultant16.mjs : achats, sorties, attentes, pannes, avec des prix inventés.
import assert from 'node:assert'; import fs from 'node:fs'; import crypto from 'node:crypto'; import {Consultant, neuf, achat, vente, MODELE, CFG} from './consultant16.js';
const b = fs.readFileSync(new URL('modele.json', import.meta.url)); assert.equal(crypto.createHash('sha256').update(b).digest('hex'), MODELE.sha);
const A = 'AAApump', PO = 'pool', Q = (px = 1e-5, x = {}) => ({nom: 'X', pool: PO, px, liq: 500, mc: 1e4, solusd: 64, v5: 200, age: 3600, lu: 0, ...x});
const banc = (seuil, o = {}) => { let t = 1.8e9 + 5; const s = {gt: 0, px: 0, q: Q(), now: () => t, essaie: async (n, u, h) => { s.gt++; s.u = u; s.h = h; if (o.gt) return null; const m = Math.floor(t / 60); return {data: {attributes: {ohlcv_list: Array.from({length: 61}, (_, i) => [(m - i) * 60, 1e-5, 1e-5, 1e-5, 1e-5, o.v ?? 10])}}}; },
  prix: async () => { s.px++; return s.q ? [{[A]: {...s.q, lu: s.vieux ? t - 30 : t}}, {}] : [{}, {}]; }}, e = neuf(t);
  const c = new Consultant(s, e, {e: {eurusd: 1.06, vus: {[A]: {u: 'https://x.com/a/status/1'}}}}, async () => o.faux ? 'autre' : PO, async () => { if (o.modele) throw new Error('modèle'); return {seuil, arbres: [1]}; }, o.cle);
  return {s, e, c, va: async (dt, q, vu) => { t += dt; if (q !== undefined) s.q = q; await c.pas(vu ? {q: {[A]: vu}, t} : null); }}; };
// frais d'un aller-retour à prix égal : entre 4 et 7 %
{ const q = Q(), r = vente(q, achat(q, .13)) / .13 - 1; assert(r < -.04 && r > -.07, r); }
let z = banc(0); await z.va(0, undefined, Q(1e-5, {age: 300})); assert(!z.e.file.length && z.c.sale);      // trop jeune
await z.va(10); assert(!z.c.sale && !z.s.gt && !z.s.px);                                                      // rien à faire : aucun appel, rien à enregistrer
await z.va(600, undefined, Q()); assert(z.e.file.length === 1 && !z.s.gt); await z.va(10, undefined, Q()); assert(z.e.file.length === 1);
await z.va(10); assert(z.s.gt === 1 && z.e.ordres.length === 1 && !z.e.pos.length); z.s.vieux = true; await z.va(10); assert(!z.e.pos.length);      // prix d'avant la décision : refusé
z.s.vieux = false; await z.va(10); assert(z.e.pos.length === 1 && z.e.pos[0].mise === 8 && z.e.pos[0].lien); const s0 = z.e.solde; assert.equal(s0, 32);
await z.va(10, Q(.71e-5)); assert(!z.e.pos[0].ordre); await z.va(10, Q(.69e-5)); assert(z.e.pos[0].ordre[0] === 'stop'); await z.va(10, Q(.6e-5)); assert(!z.e.pos.length && z.e.trades[0].why === 'stop' && z.e.trades[0].net < -.4);
await z.va(600, Q(), Q()); assert(!z.e.file.length); await z.va(3600, undefined, Q()); assert(z.e.file.length === 1);      // une heure de pause
await z.va(10); await z.va(10); await z.va(10, Q(2.1e-5)); await z.va(10); assert(z.e.trades[1].why === 'objectif' && z.e.trades[1].net > .9);
z = banc(0); await z.va(0, undefined, Q()); await z.va(10); await z.va(10); await z.va(2701); await z.va(10); assert(z.e.trades[0].why === 'temps');
z = banc(0); await z.va(0, undefined, Q()); await z.va(10); await z.va(10); await z.va(300, null); assert(z.e.pos.length); await z.va(400); assert(z.e.trades[0].why === 'disparu' && z.e.trades[0].net === -1);
z = banc(2); await z.va(0, undefined, Q()); await z.va(10); assert(z.e.compte.notes === 1 && !z.e.ordres.length);      // note trop basse
z = banc(0, {v: 1}); await z.va(0, undefined, Q()); await z.va(10); assert(z.e.compte.hors_domaine === 1 && !z.e.ordres.length);
z = banc(0, {faux: 1}); await z.va(0, undefined, Q()); await z.va(10); assert(!z.s.gt && !z.e.ordres.length);      // pool non officiel
z = banc(0, {gt: 1}); await z.va(0, undefined, Q()); for (let i = 0; i < 6; i++) await z.va(10); assert(z.s.gt === CFG.essais && z.e.compte.sans_bougies === 1 && !z.e.ordres.length);      // GeckoTerminal refuse : abandon
z = banc(0, {modele: 1}); await z.va(0, undefined, Q()); await assert.rejects(z.va(10)); assert(z.e.file.length === 1 && !z.e.ordres.length);
z = banc(0); z.e.solde = 4; await z.va(0, undefined, Q()); assert(z.e.fini && !z.e.file.length);      // compte ruiné : arrêt définitif
for (const cle of [undefined, 'K']) { z = banc(0, {cle}); await z.va(0, undefined, Q()); await z.va(10); assert(z.s.u.startsWith(cle ? 'https://api.coingecko.com/api/v3/onchain/networks/solana/pools/pool/' : 'https://api.geckoterminal.com/api/v2/networks/solana/pools/pool/') && z.s.h?.['x-cg-demo-api-key'] === cle && z.e.ordres.length === 1 && !JSON.stringify(z.e).includes('"K"')); }      // la clé ne va jamais dans l'état public
z = banc(0); await z.va(0, undefined, Q(1e-5, {age: 7300})); assert(!z.e.file.length);      // plus de 2 h : pas lu
z = banc(0, {cle: 'K'}); z.e.jour = [Math.floor(z.s.now() / 86400), CFG.lectures_jour, 'cle']; await z.va(0, undefined, Q()); await z.va(10); assert(!z.s.gt && z.e.compte.plafond === 1); await z.va(86400, undefined, Q()); await z.va(10); assert(z.s.gt === 1 && z.e.jour[1] === 1);      // plafond du jour
for (const cle of [undefined, 'K']) { z = banc(0, {cle}); z.e.jour = [Math.floor(z.s.now() / 86400), 320]; await z.va(0, undefined, Q()); await z.va(10); assert(z.s.gt === 1 && z.e.jour[1] === (cle ? 1 : 320)); }      // les lectures faites sans clé ne mangent pas le quota
{ const e = neuf(0); delete e.compte.lectures; delete e.compte.plafond; z = banc(0); Object.assign(z.e.compte, {lectures: undefined}); await z.va(0, undefined, Q()); await z.va(10); assert(z.e.compte.lectures === 1); }      // état déjà en ligne, sans ces compteurs
console.log('tout est juste');
