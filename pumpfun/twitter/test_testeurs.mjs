import test from 'node:test'; import a from 'node:assert/strict';
import {Testeurs, neuf, TESTEURS, auteur, bilan, student} from './testeurs.js'; import {Direct, pool_officiel} from './eclaireur.js';
const T0 = 1798700000, A = 'DNMgZfE8MZCGqkubfEDDsxD9MXHL6Y7ed4j9P4jopump', POOL = await pool_officiel(A);
const cot = (px = 1e-6, o = {}) => ({nom: 'AAA', pool: POOL, px, liq: 200, solusd: 60, mc: 1000, v5: 50, b5: 100, s5: 50, c5: .2, age: 600, ...o});
const tw = (t, n = 'bob') => `https://x.com/${n}/status/${(BigInt(Math.round(t * 1000)) - 1288834974657n) << 22n}?s=20`;
/** prix(t) à chaque passage de 10 s ; recherche toutes les 30 s. */
async function joue(prix, lien, {sec = 2000, groupe = 1, vieux = () => 0, vrai = null} = {}) {
  const src = {t: T0, now() { return this.t; }, async prix() { this.t += .3; const q = prix(this.t - T0); return [q ? {[A]: {...q, lu: this.t - vieux(this.t - T0)}} : {}, {}]; }, async auteur() { return vrai; }};
  const {lien_x} = await import('./eclaireur.js'), x = lien_x(lien), g = x ? {[x[0]]: Object.fromEntries(Array.from({length: groupe}, (_, i) => ['m' + i, T0]))} : {};
  const robot = {e: {eurusd: 1, vus: {[A]: {u: lien}}, groupes: g, fiches: {}}, vu: null}, r = new Testeurs(src, neuf(T0), robot);
  for (let k = 0; k * 10 < sec; k++) { src.t = Math.max(src.t, T0 + k * 10); const q = prix(src.t - T0); if (k % 3 === 0 && q) robot.vu = {q: {[A]: q}, t: src.t}; await r.pas(); }
  return r;
}
const tous = r => r.e.signaux.map(s => s.testeur).sort(), noms = r => tous(r).filter(n => !/apide/.test(n)), tri = (...x) => x.sort();
test('chaque testeur prend ce qui le concerne', async () => {
  const s = {sec: 40};
  a.deepEqual(noms(await joue(() => cot(), tw(T0 - 60), s)), tri('Référence', 'Tweet éclair', 'Tweet du jour', 'Entrée précoce', 'Sortie express', 'Laisser courir'));
  a.deepEqual(noms(await joue(() => cot(), tw(T0 - 3600), s)), tri('Référence', 'Tweet du jour', 'Entrée précoce', 'Sortie express', 'Laisser courir'));
  a.deepEqual(noms(await joue(() => cot(), tw(T0 - 50000), s)), ['Tweet du jour']);
  a.deepEqual(noms(await joue(() => cot(), tw(T0 - 60), {...s, prix: 0})).includes('Hype forte'), false);
  a.ok(noms(await joue(() => cot(1e-6, {v5: 150, b5: 300}), tw(T0 - 60), s)).includes('Hype forte'));
  a.deepEqual(noms(await joue(() => cot(1e-6, {v5: 15, b5: 30, s5: 20}), tw(T0 - 60), s)), ['Entrée précoce']);
  a.deepEqual(noms(await joue(() => cot(), null, s)), ['Sans Twitter']);
  a.deepEqual(noms(await joue(() => cot(), 'https://x.com/bob', s)), ['Comptes de projet']);
  a.deepEqual(noms(await joue(() => cot(), 'https://x.com/bob', {...s, groupe: 2})), ['Comptes de projet', 'Meute de deux']);
  a.deepEqual(noms(await joue(() => cot(), 'https://x.com/i/communities/123', s)), ['Communautés']);
});
test('grands comptes : faux auteur refusé, auteur noté', async () => {
  const f = v => joue(() => cot(1e-6, {v5: 15, b5: 30, s5: 20}), tw(T0 - 9000, 'ElonMusk'), {sec: 40, vrai: v});
  a.deepEqual(noms(await f('elonmusk')), ['Grands comptes']); a.equal((await f('elonmusk')).e.signaux[0].auteur, 'vérifié');
  a.deepEqual(noms(await f('escroc')), []); a.equal((await f(null)).e.signaux[0].auteur, 'inconnu');
  a.equal(auteur('https://x.com/i/status/2138322376001773814'), 'i');
});
test('bande d’Orangie, ajoutée à un état existant', async () => {
  const r = await joue(() => cot(1e-6, {v5: 15, b5: 30, s5: 20}), tw(T0 - 9000, 'Orangie'), {sec: 40, vrai: 'orangie'}); a.deepEqual(noms(r), ['Bande d’Orangie']);
  const v = neuf(T0); delete v.comptes['Bande d’Orangie']; v.comptes['Référence'] = 33; new Testeurs({now: () => T0 + 9}, v, null);
  a.equal(v.comptes['Bande d’Orangie'], 40); a.equal(v.comptes['Référence'], 33); a.deepEqual(v.ajoutes, {'Bande d’Orangie': T0 + 9});
});
const R = o => cot(1e-6, {liq: 130, v5: 15, b5: 30, s5: 20, ...o});
test('éclaireur rapide : entrées', async () => {
  const s = {sec: 40};
  for (const l of ['https://x.com/bob', 'https://x.com/i/communities/123', tw(T0 - 5e5)]) a.deepEqual(tous(await joue(() => R({age: 5e6}), l, s)), ['Éclaireur rapide']);
  a.deepEqual(tous(await joue(() => R({}), null, s)), ['Rapide sans Twitter']); a.deepEqual(tous(await joue(() => R({liq: 119}), 'https://x.com/bob', s)), []);
  a.deepEqual(tous(await joue(() => R({s5: 28}), 'https://x.com/bob', s)), []);
});
test('éclaireur rapide : sorties et reprises', async () => {
  const f = async (p, sec = 1500) => (await joue(p, 'https://x.com/bob', {sec})).e, un = async p => (await f(p)).trades.find(t => t.testeur === 'Éclaireur rapide');
  const g = await un(t => t < 25 ? R({}) : {...R({}), px: 1.4e-6}); a.equal(g.why, 'objectif'); a.ok(g.net > .2);
  a.equal((await un(t => t < 25 ? R({}) : {...R({}), px: .85e-6})).why, 'stop');
  const e = await un(t => t < 25 ? R({}) : R({b5: 20, s5: 30})); a.equal(e.why, 'essoufflé'); a.ok(e.tx - e.t >= 60 && e.tx - e.t < 120);
  const l = await un(() => R({})); a.equal(l.why, 'temps'); a.ok(l.tx - l.t >= 600 && l.tx - l.t < 640);
  a.equal((await f(() => R({}), 4000)).signaux.length, 3);      // rachat permis après 30 min
});
test('Nouvel An : recherche par nom, achat, date de fin', async () => {
  const paire = (o = {}, b = {}) => ({chainId: 'solana', dexId: 'pumpswap', pairAddress: POOL, baseToken: {address: A, name: 'NYC Countdown', symbol: '2027NYC', ...b}, quoteToken: {symbol: 'SOL'}, priceNative: '1e-6', priceUsd: '6e-5', liquidity: {quote: 150}, marketCap: 60000, volume: {m5: 3000}, txns: {m5: {buys: 60, sells: 30}}, priceChange: {m5: 20}, pairCreatedAt: (T0 - 600) * 1000, ...o});
  const f = async (p, debut = T0, sec = 40, px = () => 1e-6) => {
    const src = {t: debut, appels: 0, now() { return this.t; }, async essaie() { this.appels++; return {pairs: [p]}; }, async prix() { return [{[A]: {...cot(px(this.t - debut)), lu: this.t}}, {}]; }}, r = new Testeurs(src, neuf(debut), {e: {eurusd: 1, vus: {}, groupes: {}, fiches: {}}, vu: null});
    for (let k = 0; k * 10 < sec; k++) { src.t = debut + k * 10; await r.pas(); } return r;
  };
  const r = await f(paire()); a.deepEqual(tous(r), ['Nouvel An']); a.equal(r.src.appels, 2);
  for (const p of [paire({}, {name: 'Chat', symbol: 'CAT'}), paire({liquidity: {quote: 100}}), paire({pairAddress: 'AUTRE'}), paire({pairCreatedAt: (T0 - 90000) * 1000})]) a.deepEqual(tous(await f(p)), []);
  const fin = await f(paire({pairCreatedAt: 1798876800 * 1000 - 600000}), 1798876800); a.deepEqual(tous(fin), []); a.equal(fin.src.appels, 0);
  const t = (await f(paire(), T0, 400, x => x < 25 ? 1e-6 : x < 100 ? 2e-6 : 1e-9)).e.trades[0]; a.ok(t.mise_reprise && t.why === 'suiveur' && t.net > -.01);
});
test('filtre commun et pool non officiel', async () => {
  for (const o of [{pool: 'AUTRE'}, {liq: 79}, {mc: 7000}, {age: 100}]) a.deepEqual(noms(await joue(() => cot(1e-6, o), tw(T0 - 60), {sec: 60})), [], JSON.stringify(o));
});
test('jamais servi à un prix antérieur à la décision', async () => {
  const r = await joue(t => cot(1e-6 * (1 + t / 1e4)), tw(T0 - 60), {sec: 100, vieux: t => t % 30});
  a.ok(r.e.signaux.length > 0); for (const s of r.e.signaux) { a.ok(s.retard >= 2.5 && s.retard <= 45, s.retard); a.ok(s.px > s.vu); }
  a.deepEqual((await joue(() => cot(), tw(T0 - 60), {sec: 100, vieux: t => t + 5})).e.signaux, []);      // jamais de prix frais : abandon
});
const par = r => Object.fromEntries(r.e.trades.map(t => [t.testeur, t]));
test('sorties', async () => {
  let p = par(await joue(t => t < 25 ? cot() : t < 200 ? cot(1.8e-6) : cot(1e-9, {liq: .001}), tw(T0 - 60)));
  a.equal(p['Sortie express'].why, 'objectif'); a.ok(p['Sortie express'].net > .6); a.ok(Math.abs(p['Référence'].net) < .01 && p['Référence'].mise_reprise); a.equal(p['Référence'].why, 'pool vidé');
  p = par(await joue(t => t < 25 ? cot() : cot(.8e-6), tw(T0 - 60)));
  a.equal(p['Sortie express'].why, 'stop'); a.equal(p['Référence'].why, 'temps');
  p = par(await joue(t => t < 25 ? cot() : t < 100 ? cot(3e-6) : cot(1.9e-6), tw(T0 - 60), {sec: 8000}));
  a.equal(p['Référence'].why, 'suiveur'); a.equal(p['Laisser courir'].why, 'temps');
  p = par(await joue(t => t < 25 ? cot() : null, tw(T0 - 60), {sec: 900})); a.equal(p['Référence'].net, -1); a.equal(p['Référence'].why, 'disparu');
});
test('caisse juste, un achat par pause', async () => {
  const r = await joue(t => cot(1e-6 * (1 + .5 * Math.sin(t / 90))), tw(T0 - 60), {sec: 7000});
  for (const {nom} of TESTEURS) {
    const ts = r.e.trades.filter(t => t.testeur === nom && t.compte), po = r.e.pos.filter(p => p.testeur === nom && p.compte);
    a.ok(Math.abs(r.e.comptes[nom] - 40 - ts.reduce((s, t) => s + t.recu - 4, 0) - po.reduce((s, p) => s + p.encaisse - 4, 0)) < 1e-3, nom); a.ok(r.e.signaux.filter(s => s.testeur === nom).length <= (/apide/.test(nom) ? 4 : 1), nom);
  }
  const b = bilan(r.e.trades, n => r.valeur(n)); a.equal(b.length, 16); JSON.stringify(b);
});
test('recherche : un lot refusé ne perd pas les autres', async () => {
  const d = new Direct({}), ms = Array.from({length: 60}, (_, i) => 'm' + i), vrai = globalThis.fetch;
  globalThis.fetch = async u => String(u).includes('m45') ? new Response('', {status: 429}) : Response.json([]);
  try { a.deepEqual(await d.prix(ms, true), [{}, {}]); a.ok(d.e.relu.m1 && !d.e.relu.m45); a.equal(await d.prix(ms), null); a.equal(await d.prix(ms.slice(30), true), null); } finally { globalThis.fetch = vrai; }
});
test('bilan : positions ouvertes pendant une coupure écartées', () => {
  const t = (t, tx, net) => ({testeur: 'Référence', t, tx, net}), T = [t(10, 90, 5), t(10, 40, .1), t(95, 99, .3), t(50, 90, -1)], c = [{debut: 50, fin: 90}];
  const b = bilan(T, () => 40, c)[0]; a.equal(b.achats, 2); a.equal(b.exclus_coupure, 2); a.ok(Math.abs(b.net_moyen - .2) < 1e-9); a.equal(bilan(T, () => 40)[0].achats, 4);
});
test('seuils de Student', () => { for (const [z, v, t] of [[2.865, 13, 3.46], [2.865, 29, 3.11], [1.96, 13, 2.16]]) a.ok(Math.abs(student(z, v) - t) < .01); });
test('relecture économe', () => {
  const d = new Direct({}); let t = 1000; d.now = () => t; d.e.relu = {A: 1100, B: 1300, Z: 2000};
  a.deepEqual(d.a_relire(['A', 'B', 'C']), ['C']); a.ok(!('Z' in d.e.relu)); t = 1101; a.deepEqual(d.a_relire(['A', 'B', 'C']), ['A', 'C']);
});
