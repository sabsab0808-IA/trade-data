// Étapes FICTIF : 40 -> 80, puis 80 -> 250 euros. Règles : ETAPES.md. Ni portefeuille, ni clé, ni ordre réel.
// Même exécution qu'Agressif (héritée) ; seuls changent l'entrée, les sorties et la fin d'une étape.
import {Agressif, CFG} from './agressif.js';
import {pool_officiel} from '../twitter/eclaireur.js';
const base = {...CFG, suiveur: null, mise: 1, v5: 50, fin: 5};
export const ETAPES = [
  {...base, depart: 40, but: 80, liq: 400, age: [900, 86400], c5: [.05, .6], cible: 1.5, stop: .7, duree: 21600},
  {...base, depart: 80, but: 250, liq: 120, age: [86400, 604800], c5: [-.05, .05], cible: null, stop: .4, duree: 259200}];
export const LIMITE = 7 * 86400;
const arr = (x, n) => Math.round(x * 10 ** n) / 10 ** n, zero = () => ({reussies: 0, ratees: 0, non_finies: 0});
export const neuf = now => ({fictif: true, version: 1, config: ETAPES, debut: now, tentative: 1, etape: 1, t0: now, solde: 40, valeur: 40, nt: 0, bilan: [zero(), zero()], pos: [], ordre: null, pause: {}, trades: [], tentatives: []});
export const entree = (m, q, C) => m.endsWith('pump') && q.age >= C.age[0] && q.age <= C.age[1] && q.liq >= C.liq && q.v5 >= C.v5 && q.c5 >= C.c5[0] && q.c5 <= C.c5[1];
export class Etapes extends Agressif {
  constructor(src, etat, robot, E = ETAPES) { super(src, etat, robot, E[etat.etape - 1]); this.E = E; }
  async pas(vu) {
    const e = this.e, now = this.src.now();
    if (!e.pos.length && !e.ordre && now - e.t0 >= LIMITE) this.clot('non finie', now);
    await super.pas(vu);
  }
  async cherche({q: Q, t}) {
    const e = this.e, f = this.robot.e.fiches, now = this.src.now();
    const L = Object.entries(Q).filter(([m, q]) => (e.pause[m] ?? 0) <= now && entree(m, q, this.C)).sort((a, b) => b[1].v5 - a[1].v5);
    for (const [m, q] of L) if ((f[m] ??= await pool_officiel(m)) === q.pool) { e.ordre = {mint: m, t0: Math.max(t, now), vu: q.px}; e.pause[m] = now + this.C.pause; return; }
  }
  vend(v, why, now) {
    const e = this.e, p = e.pos[0], coupe = (e.coupures ?? []).some(c => p.t <= c.debut && now >= c.fin);
    e.solde += v; e.valeur = e.solde; e.pos = []; e.coupe ||= coupe;
    e.trades.push({tentative: e.tentative, etape: e.etape, mint: p.mint, nom: p.nom, t: p.t, tx: now, mise: arr(p.mise, 2), recu: arr(v, 2), net: arr(v / p.mise - 1, 4), haut: arr(p.haut / p.px, 3), why, solde: arr(e.solde, 2), ...(coupe && {coupure: true})});
    if (e.solde >= this.C.but) this.clot('réussie', now); else if (e.solde < this.C.fin) this.clot('ratée', now);
  }
  /** fin d'une étape ; une étape touchée par un arrêt du robot est montrée, pas comptée */
  clot(issue, now) {
    const e = this.e, suite = issue === 'réussie' && e.etape === 1;
    e.tentatives.push({n: e.tentative, etape: e.etape, issue, debut: e.t0, fin: now, trades: e.nt, solde: arr(e.solde, 2), ...(e.coupe && {coupure: true})});
    if (!e.coupe) e.bilan[e.etape - 1][{'réussie': 'reussies', 'ratée': 'ratees', 'non finie': 'non_finies'}[issue]]++;
    Object.assign(e, {t0: now, nt: 0, coupe: false}, suite ? {etape: 2} : {tentative: e.tentative + 1, etape: 1, solde: 40, valeur: 40});
    this.C = this.E[e.etape - 1];
  }
}
