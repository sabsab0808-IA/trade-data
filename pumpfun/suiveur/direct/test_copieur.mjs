import assert from 'node:assert/strict';
import {Copieur, neuf, lire, reserves, achat, vente, mc, bilan, LISTE, SOL, CFG} from './copieur.js';
import {pool_officiel} from '../../twitter/eclaireur.js';
const M = 'D7Qo7ymhMyJm8ZfhMtX8Jo7wnr5UggRXx3LsVDpspJbd'.slice(0, 40) + 'pump', W = LISTE[0], P = await pool_officiel('3DxQLDPQgcv1WqfdWorZxT1P8ts2XDNLau6zv3Jvpump'), MINT = '3DxQLDPQgcv1WqfdWorZxT1P8ts2XDNLau6zv3Jvpump';
const b64 = u => Buffer.from(u).toString('base64');
const jeton = n => { const b = new Uint8Array(165); new DataView(b.buffer).setBigUint64(64, BigInt(Math.round(n)), true); return {data: [b64(b), 'base64']}; };
const pool = v => { const b = new Uint8Array(301); new DataView(b.buffer).setBigInt64(245, BigInt(v), true); return {data: [b64(b), 'base64']}; };
let R = {b: 1e8, q: 200, virt: 17.5};                 // jetons, SOL réels, SOL virtuels
const comptes = () => [pool(R.virt * 1e9), jeton(R.b * 1e6), jeton(R.q * 1e9)];
const tx = (sig, dk, dq, o = {}) => ({slot: 100, blockTime: T, meta: {err: o.err ?? null, preTokenBalances: bal(0, 0), postTokenBalances: bal(dk, dq)}, transaction: {signatures: [sig], message: {accountKeys: o.brut ? [W, 'uw', 'vb', 'vq'] : [W, 'uw', 'vb', 'vq'].map(pubkey => ({pubkey}))}}});
const bal = (dk, dq) => [[1, MINT, W, 5e6 + dk, 6], [2, MINT, P, 1e8 - dk, 6], [3, SOL, P, 200 + dq, 9]].map(([accountIndex, mint, owner, n, decimals]) => ({accountIndex, mint, owner, uiTokenAmount: {amount: String(Math.round(n * 10 ** decimals)), decimals}}));
let T = 1e9, sigs = [], txs = {}, panne = false, appels = 0;
const src = {now: () => T, rpc: async l => { appels++; if (panne) return null; return l.map(([m, p]) => m === 'getSignaturesForAddress' ? (p[0] === W ? (i => i < 0 ? [...sigs] : sigs.slice(0, i))(sigs.findIndex(s => s.signature === p[1].until)) : []) : m === 'getTransaction' ? txs[p[0]] ?? null : {context: {slot: 103}, value: comptes()}); }};
const ajoute = (sig, dk, dq, o = {}) => { txs[sig] = o.absent ? undefined : tx(sig, dk, dq, o); sigs.unshift({signature: sig, blockTime: o.bt ?? T, slot: 100, err: o.err ?? null}); };
// lecture d'une transaction
let x = lire(tx('a', 1000, 2), W); assert.equal(x.length, 1); assert.equal(x[0].dk, 1000); assert.ok(Math.abs(x[0].sol - 2) < 1e-9); assert.deepEqual(x[0].comptes, [P, 'vb', 'vq']);
assert.equal(lire(tx('a', 1000, 2, {brut: true}), W)[0].comptes[2], 'vq'); assert.equal(lire(tx('a', 1000, 2, {err: {}}), W).length, 0); assert.equal(lire(tx('a', 1000, -2), W).length, 0);
assert.equal(lire(tx('a', -1000, -2), W)[0].dk, -1000);
// réserves virtuelles et coûts : aller-retour comme le rejeu (environ -5 à -6 %)
let r = reserves(comptes(), 6); assert.ok(Math.abs(r.q - 217.5) < 1e-6 && r.b === 1e8);
const ar = vente(r, achat(r, 8 / 59)) / (8 / 59) - 1; assert.ok(ar < -.045 && ar > -.07, ar); assert.equal(reserves([null, 1, 2], 6), null);
// démarrage : l'historique n'est pas copié, le wallet actif devient titulaire
const e = neuf(T), c = new Copieur(src, e); ajoute('vieux', 1000, 2);
for (let i = 0; i < 4; i++) { await c.pas(); T += 3; } assert.deepEqual(e.titulaires, [W]); assert.equal(e.pos.length, 0);
// achat copié, pas deux fois
ajoute('s1', 1000, 2); T += 1; await c.pas(); assert.equal(e.pos.length, 1); assert.equal(e.pos[0].retard.slots, 3); assert.equal(e.pos[0].retard.s, 1); assert.equal(e.solde, 32);
T += 3; await c.pas(); assert.equal(e.pos.length, 1);
ajoute('s2', 1000, 2); T += 1; await c.pas(); assert.equal(e.pos[0].achete, 2000);                                      // il renforce : pas de second achat
ajoute('s3', -400, -1); await c.pas(); assert.equal(e.pos.length, 1); R.q = 300;                                         // 20 % vendus : on garde
ajoute('s4', -700, -1); await c.pas(); assert.equal(e.pos.length, 0); assert.equal(e.trades.length, 1); assert.ok(e.trades[0].net > 0); assert.ok(e.solde > 40); assert.equal(e.trades[0].sortie.motif, 'il vend');
// trop tard, trop petit achat, échec
ajoute('s5', 1000, 2, {bt: T - 30}); await c.pas(); assert.equal(e.pos.length, 0); assert.equal(e.signaux.at(-1).motif, 'trop tard');
ajoute('s6', 10, .01); ajoute('s7', 1000, 2, {err: {}}); await c.pas(); assert.equal(e.pos.length, 0);
// transaction pas encore lisible : reprise au passage suivant ; achat puis vente dans le même passage
ajoute('s8', 1000, 2, {absent: true}); await c.pas(); assert.equal(e.attente.length, 1); txs.s8 = tx('s8', 1000, 2); T += 3; await c.pas(); assert.equal(e.pos.length, 1); assert.equal(e.attente.length, 0);
ajoute('s9', -1000, -2); await c.pas(); assert.equal(e.pos.length, 0);
ajoute('t1', 1000, 2); ajoute('t2', -1000, -2); await c.pas(); assert.equal(e.trades.length, 3); assert.ok(e.trades[2].net < 0);
// panne du nœud : rien de perdu, l'ordre est vu ensuite
panne = true; ajoute('u1', 1000, 2); await c.pas(); assert.equal(e.pos.length, 0); panne = false; T += 3; await c.pas(); assert.equal(e.pos.length, 1);
// vente vue pendant que le prix est illisible : sortie faite par la surveillance
const v = R; R = {b: 0, q: 0, virt: 0}; ajoute('u2', -1000, -2); await c.pas(); assert.equal(e.pos.length, 1); R = v; await c.surveille(); assert.equal(e.pos.length, 0);
// webhook : une transaction poussée est copiée tout de suite, puis ignorée à la lecture
const avant = appels, t = tx('w1', 1000, 2, {brut: true}); await c.pousse([t]); assert.equal(e.pos.length, 1); assert.equal(appels, avant + 1); txs.w1 = t; sigs.unshift({signature: 'w1', blockTime: T, slot: 100, err: null}); await c.pas(); assert.equal(e.pos[0].achete, 1000);
// 24 h
T += 86401; await c.surveille(); assert.equal(e.pos.length, 0); assert.equal(e.trades.at(-1).sortie.motif, '24 h');
// plancher et places
e.solde = 20; ajoute('x1', 1000, 2); await c.pas(); assert.equal(e.pos[0].compte, false); assert.equal(e.solde, 20);
e.pos = [40, 32, 24].slice(1).map((_, i) => ({w: W, mint: 'm' + i, compte: true, val: 7.6})); e.solde = 24; ajoute('x2', 1000, 2); await c.pas();   // 3e place utilisable : la valeur compte, pas l'argent libre
assert.equal(e.pos.at(-1).mint, MINT); assert.equal(e.pos.at(-1).compte, true); assert.equal(e.solde, 16);
// un seul compte pour tous les wallets : 3 places en tout, la 4e copie est suivie hors compte
e.pos = ['A', 'B', 'C'].map((w, i) => ({w, mint: 'n' + i, compte: true, val: 8})); e.solde = 16; ajoute('x3', 1000, 2); await c.pas();
assert.equal(e.pos.at(-1).mint, MINT); assert.equal(e.pos.at(-1).compte, false); assert.equal(e.solde, 16); assert.equal(c.valeur(), 40); e.pos = [];
// état enregistré par l'ancienne version (un compte par wallet, aucun trade) : repart sur un compte de 40 €
const vieil = {...neuf(T), comptes: {[W]: 40}}; delete vieil.solde; new Copieur(src, vieil); assert.equal(vieil.solde, 40); assert.equal(vieil.comptes, undefined);
JSON.parse(JSON.stringify(e)); assert.equal(bilan([]).copies, 0); assert.equal(bilan(e.trades).copies, e.trades.length); assert.ok(e.titulaires.includes(W));
console.log('OK', e.trades.length, 'copies, aller-retour', ar.toFixed(4));
