// Copieur FICTIF en direct (règle S7, PROTOCOLE_DIRECT.md). Aucune clé de portefeuille, aucun ordre réel : lecture de la chaîne seulement.
import {pool_officiel} from '../../twitter/eclaireur.js';
import {LISTE, BAVARDS} from './wallets.js';
export const SOL = 'So11111111111111111111111111111111111111112';
export {LISTE, BAVARDS};
export const CFG = {sol_eur: 59, depart: 40, mise: 4, places: 10, plancher: 28, secours: 2, max_wallet: 200, max_jour: 10000, max_appels: 3000, max_debit: 300, groupe: 15, pas_groupe: 1800, actif: 48 * 3600, min_sol: .05, min_mc: 1000, tard: 20, duree: 86400, glissement: .01, service: .005, reseau: .0005};
export const neuf = now => ({fictif: true, regle: 'S7', debut: now, solde: CFG.depart, v: 3, exclus: [...BAVARDS], admis: [], debit: {}, palier: null, jour: null, titulaires: [], vu: {}, dernier: {}, attente: [], fait: [], pos: [], trades: [], signaux: [], compteurs: {passages: 0, rpc_ok: 0, rpc_refus: 0, lus: 0, trop_tard: 0, perdus: 0, webhook: 0, appels: 0}, n: 0, revu: 0});
const PALIERS = [[98240, .003], [49120, .0055], [19650, .0085], [9820, .0095], [4420, .01], [2460, .011], [1470, .0115], [420, .012], [0, .0125]];
export const frais = mc => PALIERS.find(p => mc >= p[0])[1];
/** r : {b: jetons du pool, q: SOL effectifs du pool}, déjà en unités entières. */
export const mc = r => r.q / r.b * 1e9;
export function achat(r, sol) { const net = (sol - CFG.reseau) / (1 + frais(mc(r)) + CFG.service); return r.b * net / (r.q + net) / (1 + CFG.glissement); }
export function vente(r, k) { const y = r.q * k / (r.b + k) * (1 - CFG.glissement); return Math.max(0, y * (1 - frais(mc(r)) - CFG.service) - CFG.reseau); }
const u64 = (d, o) => Number(d.getBigUint64(o, true));
const vueDe = a => { const s = atob(a.data[0]), u = Uint8Array.from(s, c => c.charCodeAt(0)); return new DataView(u.buffer); };
/** Réserves à partir des trois comptes (pool, jetons, SOL). SOL effectifs = réels + virtuels (documentation PumpSwap). */
export function reserves(comptes, dec) {
  if (!comptes || comptes.some(a => !a)) return null;
  const [p, b, q] = comptes.map(vueDe), virt = p.byteLength >= 261 ? Number(p.getBigInt64(245, true)) : 0;
  const r = {b: u64(b, 64) / 10 ** dec, q: (u64(q, 64) + virt) / 1e9};
  return r.b > 0 && r.q > 0 ? r : null;
}
/** Échanges d'un wallet sur PumpSwap dans une transaction : [{mint, pool, dk, sol, comptes, dec}]. */
export function lire(tx, w) {
  if (!tx || tx.meta?.err) return [];
  const m = tx.meta, msg = tx.transaction.message, brut = msg.accountKeys;
  const cles = typeof brut[0] === 'string' ? [...brut, ...(m.loadedAddresses?.writable ?? []), ...(m.loadedAddresses?.readonly ?? [])] : brut.map(k => k.pubkey);
  const i = brut.findIndex(k => (k.pubkey ?? k) === w), signe = i >= 0 && (brut[i].signer ?? (msg.header ? i < msg.header.numRequiredSignatures : true)); if (!signe) return [];      // un autre a pu acheter pour lui
  const T = new Map();
  for (const [l, s] of [[m.preTokenBalances, 'a'], [m.postTokenBalances, 'z']]) for (const x of l ?? []) {
    const y = T.get(x.accountIndex) ?? {mint: x.mint, qui: x.owner, dec: x.uiTokenAmount.decimals, cpt: cles[x.accountIndex], a: 0, z: 0}; y[s] = Number(x.uiTokenAmount.amount); T.set(x.accountIndex, y);
  }
  const L = [...T.values()], delta = new Map();
  for (const x of L) if (x.qui === w && x.mint !== SOL) { const d = delta.get(x.mint) ?? {dk: 0, dec: x.dec}; d.dk += x.z - x.a; delta.set(x.mint, d); }
  const R = [];
  for (const [mint, {dk, dec}] of delta) {
    if (!dk || !mint.endsWith('pump')) continue;
    for (const j of L) if (j.mint === mint && j.qui !== w) {
      const s = L.find(x => x.mint === SOL && x.qui === j.qui && x.qui !== w);
      if (s && (s.z - s.a) * dk > 0 && (j.z - j.a) * dk < 0) R.push({mint, pool: j.qui, dk: dk / 10 ** dec, sol: Math.abs(s.z - s.a) / 1e9, comptes: [j.qui, j.cpt, s.cpt], dec});
    }
  }
  return R;
}
/** Tri fait dans le Worker, sans réveiller l'objet : messages comptés par wallet, et seuls les échanges PumpSwap signés sont gardés. */
export function trie(txs) {
  const R = {n: 0, w: {}, inconnus: 0, utiles: []};
  for (const t of txs) {
    if (!t?.transaction?.signatures) continue; R.n++;
    const m = t.meta ?? {}, k = new Set([...t.transaction.message.accountKeys.map(x => x.pubkey ?? x), ...(m.loadedAddresses?.writable ?? []), ...(m.loadedAddresses?.readonly ?? []), ...[...(m.preTokenBalances ?? []), ...(m.postTokenBalances ?? [])].map(x => x.owner)]);      // un envoi de jetons ne cite le wallet que comme propriétaire
    const l = LISTE.filter(w => k.has(w)); if (!l.length) R.inconnus++; for (const w of l) R.w[w] = (R.w[w] ?? 0) + 1;
    if (l.some(w => lire(t, w).length)) R.utiles.push(t);
  }
  return R;
}
export class Copieur {
  /** src : now(), rpc([[methode, params], ...]) -> [resultat ou null, ...] dans le même ordre. */
  constructor(src, etat) { this.src = src; this.e = etat; this.change = false; if (etat.solde === undefined) { etat.solde = CFG.depart; delete etat.comptes; } }
  async rpc(l) {
    if (!l.length) return [];
    const r = await this.src.rpc(l); this.e.compteurs[r ? 'rpc_ok' : 'rpc_refus']++; return r ?? l.map(() => null);
  }
  valeur() { return this.e.solde + this.e.pos.filter(p => p.compte).reduce((s, p) => s + p.val, 0); }
  revoit() {
    const e = this.e, now = this.src.now();
    const l = LISTE.filter(w => this.suivable(w) && now - (e.vu[w] ?? 0) <= CFG.actif);
    if (l.join() !== e.titulaires.join()) { e.titulaires = l; this.change = true; }
    e.revu = now;
  }
  /** Messages reçus dans la journée UTC ; le retrait ne dépend que de leur nombre. */
  compteJour() { const e = this.e, j = Math.floor(this.src.now() / 86400); if (e.jour?.j !== j) e.jour = {j, n: 0, appels: 0, w: {}}; return e.jour; }
  pause() { const J = this.compteJour(); return J.n > CFG.max_jour || (J.appels ?? 0) > CFG.max_appels; }
  suivable(w) { return !this.e.exclus.includes(w) && (!this.pousse_actif || this.e.admis.includes(w)); }
  /** Wallets confiés au webhook par groupes, une fois leur débit mesuré, tant que la dernière demi-heure reste loin des plafonds. */
  palier() {
    const e = this.e, c = e.compteurs, now = this.src.now(), p = e.palier; if (!this.pousse_actif || this.pause() || !LISTE.every(w => w in e.dernier) || p && now - p.t < CFG.pas_groupe) return;
    const f = p ? 86400 / (now - p.t) : 0, ok = !p || (c.webhook - p.n) * f < .8 * CFG.max_jour && (c.appels - p.a) * f < .8 * CFG.max_appels;
    if (ok) e.admis.push(...LISTE.filter(w => !e.admis.includes(w) && !e.exclus.includes(w) && e.debit[w] <= CFG.max_debit).slice(0, CFG.groupe));
    e.palier = {t: now, n: c.webhook, a: c.appels}; this.change = true; if (ok) this.revoit();
  }
  quota() {
    const e = this.e, J = this.compteJour(), x = Object.keys(J.w).filter(w => J.w[w] > CFG.max_wallet && !e.exclus.includes(w));
    if (x.length) { e.exclus.push(...x); e.titulaires = e.titulaires.filter(w => !e.exclus.includes(w)); this.change = true; }
    if (this.pause() && !J.coupe) { const t = this.src.now(); J.coupe = true; (e.coupures ??= []).push({debut: t, fin: t, motif: 'plafond de messages', ouvertes: e.pos.map(p => ({w: p.w, mint: p.mint, t0: p.t0}))}); this.change = true; }
  }
  async pas() {
    const e = this.e; e.compteurs.passages++;
    // au départ tous les wallets sont lus une fois, puis les titulaires à chaque passage et un remplaçant à tour de rôle
    const neufs = LISTE.filter(w => !(w in e.dernier));
    const autres = LISTE.filter(w => !e.titulaires.includes(w) && !neufs.includes(w) && !e.pos.some(p => p.w === w));
    const suivis = LISTE.filter(w => (e.titulaires.includes(w) || e.pos.some(p => p.w === w)) && !neufs.includes(w));
    // avec le webhook : on ne relit que les wallets ayant une position, surtout ceux que le webhook ne suit plus
    const avec = [...new Set(e.pos.map(p => p.w))].filter(w => w in e.dernier), libre = w => !this.suivable(w) || this.pause(), tourne = (l, n) => Array.from({length: Math.min(n, l.length)}, () => l[e.n++ % l.length]);
    const lus = neufs.length ? neufs.slice(0, 5) : this.pousse_actif ? [...new Set([...tourne(avec.filter(libre), 5), ...tourne(avec.filter(w => !libre(w)), CFG.secours)])] : [...suivis, ...(autres.length ? [autres[e.n++ % autres.length]] : [])];
    const S = await this.rpc(lus.map(w => ['getSignaturesForAddress', [w, {limit: w in e.dernier || !this.pousse_actif ? 25 : 1000, commitment: 'confirmed', ...(e.dernier[w] ? {until: e.dernier[w]} : {})}]]));
    lus.forEach((w, i) => {
      const s = S[i]; if (!s) return;
      const premier = !(w in e.dernier);
      if (premier) { e.dernier[w] = ''; e.debit[w] = s.length * 86400 / Math.max(3600, this.src.now() - (s.at(-1)?.blockTime ?? 0)); this.change = true; }
      if (!s.length) return;
      e.dernier[w] = s[0].signature; e.vu[w] = Math.max(e.vu[w] ?? 0, s[0].blockTime ?? 0); this.change = true;
      if (premier || !suivis.includes(w)) return;
      for (const x of s.reverse()) if (!x.err) this.ajoute(x.signature, w, x.blockTime, x.slot);
    });
    if (neufs.length <= 5 && LISTE.every(w => w in e.dernier) && (this.src.now() - e.revu > 3600)) this.revoit();
    await this.traite();
  }
  neuf(sig, w) { const f = this.e.fait, id = sig.slice(0, 20) + w.slice(0, 5); if (f.includes(id)) return false; f.push(id); if (f.length > 3000) f.splice(0, f.length - 3000); return true; }
  ajoute(sig, w, bt, slot, tx = null) {
    if (!this.neuf(sig, w)) return;
    this.e.attente.push({sig, w, bt, slot, vu: this.src.now(), tx}); this.change = true;
  }
  /** Transactions poussées par le webhook : même chemin, sans attendre la lecture suivante. */
  /** Compteurs tenus avant tout traitement ; rend vrai si le plafond du jour est atteint. */
  compte(c) { const e = this.e, J = this.compteJour(); e.compteurs.webhook += c.n; e.compteurs.appels = (e.compteurs.appels ?? 0) + 1; J.n += c.n; J.appels = (J.appels ?? 0) + 1; J.inconnus = (J.inconnus ?? 0) + c.inconnus; for (const w in c.w) J.w[w] = (J.w[w] ?? 0) + c.w[w]; this.quota(); this.change = true; return this.pause(); }
  async pousse(txs, c = null) {
    const e = this.e; if (!c) { c = trie(txs); this.compte(c); }
    for (const t of c.utiles) for (const w of LISTE) {
      const exclu = !this.suivable(w); if (exclu && !e.pos.some(p => p.w === w) || !lire(t, w).length) continue;
      e.vu[w] = Math.max(e.vu[w] ?? 0, t.blockTime ?? 0); if (!exclu && !e.titulaires.includes(w)) e.titulaires.push(w);
      this.ajoute(t.transaction.signatures[0], w, t.blockTime, t.slot, t);
    }
    await this.traite();
  }
  async traite() { for (let n = -1; this.e.attente.length && this.e.attente.length !== n;) { n = this.e.attente.length; await this.lot(); } }
  async lot() {
    const e = this.e;
    const lot = e.attente.slice(0, 8), manque = lot.filter(a => !a.tx);
    const T = await this.rpc(manque.map(a => ['getTransaction', [a.sig, {encoding: 'jsonParsed', commitment: 'confirmed', maxSupportedTransactionVersion: 0}]]));
    manque.forEach((a, i) => { a.tx = T[i]; });
    const O = [];
    for (const a of lot) {
      if (!a.tx) { if (this.src.now() - a.vu > 60) { e.compteurs.perdus++; this.retire(a); } else break; continue; }     // l'ordre des transactions est gardé
      e.compteurs.lus++;
      for (const x of lire(a.tx, a.w)) if (await pool_officiel(x.mint) === x.pool) O.push({...x, a});
      this.retire(a);
    }
    if (!O.length) return;
    const cl = [...new Map(O.map(o => [o.pool, o])).values()];
    const r = await this.rpc(cl.map(o => ['getMultipleAccounts', [o.comptes, {encoding: 'base64', commitment: 'confirmed'}]]));
    const now = this.src.now(), P = Object.fromEntries(cl.map((o, i) => [o.pool, r[i] ? {r: reserves(r[i].value, o.dec), slot: r[i].context?.slot} : null]));
    for (const o of O) this.ordre(o, P[o.pool], now);
  }
  retire(a) { this.e.attente = this.e.attente.filter(x => x !== a); this.change = true; }
  ordre(o, lu, now) {
    const e = this.e, {a} = o, p = e.pos.find(x => x.w === a.w && x.mint === o.mint);
    const retard = {s: a.bt ? Math.round((now - a.bt) * 10) / 10 : null, slots: lu?.slot && a.slot ? lu.slot - a.slot : null, vu: a.bt ? Math.round((a.vu - a.bt) * 10) / 10 : null};
    if (o.dk > 0) {
      if (p) { p.achete += o.dk; return; }
      if (o.sol < CFG.min_sol) return;
      const s = {t: now, w: a.w, mint: o.mint, sol: o.sol, retard, sig: a.sig};
      const r = lu?.r, motif = !r ? 'prix illisible' : !(retard.s <= CFG.tard) ? 'trop tard' : mc(r) < CFG.min_mc ? 'trop petit' : null;
      e.signaux.push({...s, motif}); if (motif) { if (motif === 'trop tard') e.compteurs.trop_tard++; return; }
      const compte = this.valeur() >= CFG.plancher && e.solde >= CFG.mise && e.pos.filter(x => x.compte).length < CFG.places && !e.pos.some(x => x.compte && x.mint === o.mint);
      const k = achat(r, CFG.mise / CFG.sol_eur); if (compte) e.solde -= CFG.mise;
      e.dernier[a.w] = a.sig;       // la lecture de secours repart de là
      e.pos.push({w: a.w, mint: o.mint, pool: o.pool, comptes: o.comptes, dec: o.dec, t0: now, bt: a.bt, k, compte, achete: o.dk, vendu: 0, px0: r.q / r.b, mc0: mc(r), px_lui: o.sol / Math.abs(o.dk), retard, val: vente(r, k) * CFG.sol_eur});
    } else if (p) {
      p.vendu -= o.dk;
      if (p.vendu >= .5 * p.achete) p.sortir = {motif: 'il vend', retard, px_lui: o.sol / Math.abs(o.dk)};
      if (p.sortir && lu?.r) this.ferme(p, lu.r, now);
    }
  }
  ferme(p, r, now) {
    const v = vente(r, p.k) * CFG.sol_eur, {comptes, dec, pool, val, sortir, ...x} = p;
    if (p.compte) this.e.solde += v;
    this.e.trades.push({...x, t1: now, px1: r.q / r.b, recu: v, net: v / CFG.mise - 1, brut: (r.q / r.b) / p.px0 - 1, sortie: sortir});
    this.e.pos = this.e.pos.filter(y => y !== p); this.change = true;
  }
  /** Toutes les minutes : valeur des positions, sorties en attente et 24 h. */
  async surveille() {
    const e = this.e, now = this.src.now(), l = [...e.pos], G = []; if (!l.length) return;
    for (let i = 0; i < l.length; i += 33) G.push(l.slice(i, i + 33));       // 100 comptes au plus par appel
    const r = await this.rpc(G.map(g => ['getMultipleAccounts', [g.flatMap(p => p.comptes), {encoding: 'base64', commitment: 'confirmed'}]]));
    l.forEach((p, i) => {
      const g = r[Math.floor(i / 33)], x = g?.value && reserves(g.value.slice(i % 33 * 3, i % 33 * 3 + 3), p.dec); if (!x) return;
      p.val = vente(x, p.k) * CFG.sol_eur; this.change = true;
      if (now - p.t0 >= CFG.duree) p.sortir ??= {motif: '24 h'};
      if (p.sortir) this.ferme(p, x, now);
    });
  }
}
/** Bilan de toutes les copies : pas de marge avant 5 jours. t : seuil de Student à 97,5 % par journée. */
const ST = [12.71, 4.30, 3.18, 2.78, 2.57, 2.45, 2.36, 2.31, 2.26, 2.23, 2.20, 2.18, 2.16, 2.14, 2.13, 2.12, 2.11, 2.10, 2.09, 2.09, 2.08, 2.07, 2.07, 2.06, 2.06, 2.06, 2.05, 2.05, 2.05, 2.04];
export function bilan(tr) {
  const n = tr.length; if (!n) return {copies: 0};
  const m = tr.reduce((s, x) => s + x.net, 0) / n, J = new Map();
  for (const x of tr) { const j = Math.floor(x.t0 / 86400); J.set(j, (J.get(j) ?? 0) + x.net - m); }
  const g = J.size, tri = tr.map(x => x.net).sort((a, b) => a - b), med = l => { const s = l.filter(x => x != null).sort((a, b) => a - b); return s.length ? s[s.length >> 1] : null; };
  const o = {copies: n, jours: g, net_moyen: m, brut_moyen: tr.reduce((s, x) => s + x.brut, 0) / n, gagnants: tri.filter(x => x > 0).length, sans_3_meilleures: n > 3 ? tri.slice(0, -3).reduce((a, b) => a + b, 0) / (n - 3) : null,
    retard_achat_s: med(tr.map(x => x.retard.s)), retard_achat_slots: med(tr.map(x => x.retard.slots)), retard_vente_s: med(tr.map(x => x.sortie?.retard?.s))};
  if (g >= 5) { const se = Math.sqrt([...J.values()].reduce((s, x) => s + x * x, 0) * g / (g - 1)) / n, t = ST[Math.min(g - 2, ST.length - 1)]; o.bas = m - t * se; o.haut = m + t * se; }
  return o;
}
