// Étapes filtré FICTIF : Étapes, plus un filtre anti-rug appris sur le passé. Règles : FILTRE.md. Ni portefeuille, ni clé, ni ordre réel.
import {CFG} from './agressif.js';
import {Etapes, ETAPES, neuf as neufEtapes, entree} from './etapes.js';
import {pool_officiel} from '../twitter/eclaireur.js';
export const MODELE = {url: 'https://raw.githubusercontent.com/sabsab0808-ia/trade-data/61f6eddec76f9f32e430533fefb4b03efbbb3d83/pumpfun/agressif/filtre.json', sha: '1190e92de3cfcd9a6125b0bdb52b1301fc963c82f1a67e2a5774bac013af9b59'};
export const PAIRES = [ETAPES[0], {...CFG, depart: 80, age: [900, 86400], c5: [.05, .6]}];
export const neuf = now => ({...neufEtapes(now), config: PAIRES, filtre: MODELE.sha.slice(0, 8), refuses: 0, acceptes: 0, avis: []});
/** Note d'une situation : plus c'est bas, plus la chute est probable. Une mesure absente (null) suit la branche prévue à l'apprentissage. */
export function note(M, x) {
  let s = 0;
  for (let n of M.arbres) {
    while (Array.isArray(n)) { const v = x[n[0]]; n = (v == null ? (n[2] === 2 ? 0 <= n[1] : n[2]) : v <= n[1]) ? n[3] : n[4]; }
    s += n;
  }
  return s;
}
/** Mesures d'une paire DexScreener, dans l'ordre de filtre.py ; t en secondes. */
export function mesures(p, t) {
  const sol = p.priceUsd / p.priceNative, age = (t - p.pairCreatedAt / 1000) / 60, a = p.txns?.m5?.buys ?? 0, n = a + (p.txns?.m5?.sells ?? 0);
  const pc = k => p.priceChange?.[k] == null ? null : p.priceChange[k] / 100, v = k => (p.volume?.[k] ?? 0) / sol;
  return [pc('m5'), v('m5'), age < 60 ? null : pc('h1'), v('h1'), age < 1440 ? null : pc('h24'), v('h24'), p.priceNative * 1e9, age, n, a / (n + 1e-9), Math.floor(t / 3600) % 24].map(x => x == null ? null : Math.fround(x));
}
export class EtapesFiltre extends Etapes {
  /** modele : fonction qui rend le filtre vérifié, ou lève une erreur */
  constructor(src, etat, robot, modele) { super(src, etat, robot, PAIRES); this.modele = modele; }
  async cherche({q: Q}) {
    const e = this.e, f = this.robot.e.fiches, now = this.src.now();
    const L = Object.entries(Q).filter(([m, q]) => (e.pause[m] ?? 0) <= now && entree(m, q, this.C)).sort((a, b) => b[1].v5 - a[1].v5).slice(0, 30);
    const B = []; for (const [m, q] of L) if ((f[m] ??= await pool_officiel(m)) === q.pool) B.push([m, q]);
    if (!B.length) return;
    const M = await this.modele(), r = await this.src.get('https://api.dexscreener.com/tokens/v1/solana/' + B.map(x => x[0]).join(','));
    for (const [m, q] of B) {
      const p = r.find(x => x.pairAddress === q.pool), t = this.src.now(); if (!p?.pairCreatedAt) continue;
      const x = mesures(p, t), s = note(M, x), ok = s >= M.refus25;
      e[ok ? 'acceptes' : 'refuses']++; e.avis = [...e.avis, {t: Math.round(t), mint: m, nom: q.nom, note: +s.toFixed(3), ok, x: x.map(y => y == null ? null : +y.toPrecision(4))}].slice(-30); e.pause[m] = t + this.C.pause;
      if (ok) { e.ordre = {mint: m, t0: t, vu: q.px}; return; }
    }
  }
}
