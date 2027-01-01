// Le code réduit, avec un faux objet Cloudflare, de faux nœuds Solana et un faux Helius.
import assert from 'node:assert/strict'; import {DatabaseSync} from 'node:sqlite';
import porte, {CopieurFictif} from './worker.min.js'; import {LISTE, BAVARDS} from './wallets.js';
const fabrique = env => { const db = new DatabaseSync(':memory:'), z = {reveil: null, lues: 0}, ctx = {storage: {sql: {exec: (q, ...a) => { const s = db.prepare(q); return /^SELECT/.test(q) ? (r => { z.lues += r.length; return r; })(s.all(...a)) : (s.run(...a), []); }}, transactionSync: f => f(), getAlarm: async () => z.reveil, setAlarm: async t => { z.reveil = t; }}}; const o = new CopieurFictif(ctx, env); env.ROBOT = {idFromName: x => x, get: () => ({fetch: (r, i) => o.fetch(r instanceof Request ? r : new Request(r, i))})}; return {o, z, ctx, db, env, j: async p => (await porte.fetch(new Request('https://r' + p), env)).json(), poste: (b, h) => porte.fetch(new Request('https://r/helius', {method: 'POST', body: b, headers: h}), env)}; };
const N = LISTE.length - BAVARDS.length, appels = [], sig = x => ({jsonrpc: '2.0', id: x.id, result: x.method === 'getSignaturesForAddress' ? x.params[1].until ? [] : [{signature: 's' + x.params[0], blockTime: Date.now() / 1000 - 100, slot: 1, err: null}] : null});
let mot, refus = false;
globalThis.fetch = async (u, o = {}) => {
  appels.push([u, o]);
  if (u.includes('/v0/webhooks')) { if (o.method !== 'POST') return Response.json([]); mot = JSON.parse(o.body); return Response.json({webhookID: 'h1'}, {status: 201}); }
  const l = JSON.parse(o.body); if (u.includes('mainnet-beta') || refus) return new Response('non', {status: 429});
  if (u.includes('helius-rpc')) { assert.ok(!Array.isArray(l)); return Response.json(sig(l)); }
  return Response.json(l.map(sig));
};
// sans clé
const A = fabrique({}); await A.j('/sante'); assert.ok(A.z.reveil); for (let i = 0; i < 30; i++) await A.o.alarm();
let s = await A.j('/sante'); assert.equal(s.titulaires.length, N); assert.equal(s.erreur, null); assert.equal(s.noeuds['api.mainnet-beta.solana.com'].refus, 1); assert.equal(s.webhook.actif, false);
assert.equal((await A.poste('[]', {Authorization: 'undefined'})).status, 404); assert.ok(A.z.reveil - Date.now() < 4000);
refus = true; await A.o.alarm(); const n = appels.length; await A.o.alarm(); assert.equal(appels.length, n); refus = false;       // repos après refus
// avec clé : webhook créé une fois, réveil par minute, rien de secret publié
const G15 = LISTE.filter(w => !BAVARDS.includes(w)).slice(0, 15), B = fabrique({HELIUS_KEY: 'CLE123'}); await B.j('/sante'); for (let i = 0; i < 31; i++) await B.o.alarm();
s = await B.j('/sante'); assert.equal(s.webhook.actif, true); assert.equal(s.titulaires.length, 15); assert.equal(s.erreur, null); assert.deepEqual(mot.accountAddresses, G15); assert.equal(appels.filter(a => a[1].method === 'POST' && a[0].includes('/v0/')).length, 1);
assert.ok(B.z.reveil - Date.now() > 50000); for (const p of ['/sante', '/etat.json']) { const t = JSON.stringify(await B.j(p)); assert.ok(!t.includes('CLE123') && !t.includes(mot.authHeader)); }
assert.equal((await B.poste('[]', {})).status, 403);
// le spam est compté dans le Worker et transmis par paquets ; un échange utile part tout de suite ; mot de passe faux : rien
{ let n = 0; const f = B.o.fetch.bind(B.o); B.o.fetch = q => { n++; return f(q); }; const h = {Authorization: mot.authHeader}, t = (w, k = {}) => ({slot: 1, blockTime: Date.now() / 1000, meta: {err: null, preTokenBalances: [], postTokenBalances: []}, transaction: {signatures: ['s' + Math.random()], message: {accountKeys: [w], header: {numRequiredSignatures: 1}}}, ...k});
  for (let i = 0; i < 250; i++) assert.equal((await B.poste(JSON.stringify([t(G15[i % 3])]), h)).status, 200); assert.equal(n, 2); assert.equal(B.o.e.jour.n, 200); assert.equal(B.o.e.jour.appels, 2); await B.poste('[]', {Authorization: 'x'}); assert.equal(n, 2);
  // plafond atteint : le Worker ne dérange plus l'objet jusqu'à minuit UTC
  B.o.e.jour.n = 1e6; B.o.encore = 0; for (let i = 0; i < 60; i++) await B.poste(JSON.stringify([t(G15[0])]), h); assert.equal(n, 3); for (let i = 0; i < 500; i++) await B.poste(JSON.stringify([t(G15[0])]), h); assert.equal(n, 3); assert.equal(B.o.crochet, null);
  await B.o.alarm(); assert.ok(B.z.reveil - Date.now() > 50000); B.o.e.jour = null; B.o.encore = 0; await B.o.alarm(); assert.ok(B.o.crochet); B.o.sauve(); B.o.fetch = f; }
const B2 = new CopieurFictif(B.ctx, {HELIUS_KEY: 'CLE123'}); assert.equal(B2.crochet.id, 'h1'); assert.equal(B2.e.titulaires.length, 15);
// S7 d'avant la coupure en mémoire : compte gardé, mesures refaites, webhook oublié puis recréé ; un bavard sort dès le paquet suivant
const V = fabrique({HELIUS_KEY: 'CLE123'}); V.db.prepare('INSERT INTO etat VALUES(1,?)').run(JSON.stringify({regle: 'S7', v: 2, debut: 1, solde: 39, pos: [], attente: [], fait: [], n: 0, revu: 9e9, vu: {}, titulaires: [LISTE[0]], exclus: [LISTE[0]], dernier: Object.fromEntries(LISTE.map(w => [w, 'x'])), jour: {j: 1, n: 1, w: {}}, compteurs: {webhook: 44000, passages: 1}})); V.db.prepare('INSERT INTO etat VALUES(2,?)').run(JSON.stringify({id: 'h0', mot: 'ancien', nom: 'x'}));
V.o = new CopieurFictif(V.ctx, V.env); assert.equal(V.o.e.solde, 39); assert.deepEqual(V.o.e.exclus, BAVARDS); assert.equal(V.o.crochet, null); for (let i = 0; i < 31; i++) await V.o.alarm(); assert.ok(V.o.crochet); assert.deepEqual(mot.accountAddresses, G15);
V.o.encore = 0; await V.o.fetch(new Request('https://r/helius', {method: 'POST', body: JSON.stringify({n: 300, w: {[G15[3]]: 300}, inconnus: 0, utiles: []})})); assert.equal(mot.accountAddresses.length, 14); assert.ok(!mot.accountAddresses.includes(G15[3]));
// historique : mêmes listes, peu de lignes lues ; veilleur sans lecture et fermé à l'extérieur
const M = 1200; for (let i = 0; i < M; i++) A.db.prepare('INSERT INTO lignes(l,j) VALUES(?,?)').run(i % 3 ? 'signaux' : 'trades', JSON.stringify(i % 3 ? {i} : {i, t0: i, net: .1, brut: .1, w: 'x', retard: {}}));
let x = await A.j('/etat.json'); A.z.lues = 0; const y = await A.j('/etat.json'); assert.deepEqual(y.trades, x.trades); assert.deepEqual(y.signaux, x.signaux); assert.equal(y.trades.length, 400); assert.deepEqual(y.trades.map(t => t.i), Array.from({length: 400}, (_, i) => 3 * i)); assert.ok(A.z.lues < 220, A.z.lues);
A.z.lues = 0; A.z.reveil = null; await porte.scheduled(null, A.env); assert.equal(A.z.lues, 0); assert.ok(A.z.reveil); assert.equal((await porte.fetch(new Request('https://r/veille'), A.env)).status, 404);
// alarme restée au passé (vu le 01/01 après la limite Cloudflare) : le veilleur la repose ; une alarme à venir n'est pas touchée
A.z.reveil = Date.now() - 300000; await porte.scheduled(null, A.env); assert.ok(A.z.reveil > Date.now() - 1000); const futur = A.z.reveil = Date.now() + 50000; await porte.scheduled(null, A.env); assert.equal(A.z.reveil, futur); assert.equal((await A.j('/sante')).alarme, futur / 1000);
// coupure notée une fois ; un arrêt normal entre deux enregistrements n'en est pas une
A.o.e.passe = Date.now() / 1000 - 400; await A.o.alarm(); assert.equal(A.o.e.coupures, undefined); A.o.e.passe -= 7000; await A.o.alarm(); await A.o.alarm(); assert.equal(A.o.e.coupures.length, 1);
console.log('OK objet');
