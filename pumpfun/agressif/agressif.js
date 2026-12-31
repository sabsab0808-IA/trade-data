// Agressif FICTIF : 40 -> 250 euros, une position à la fois, tentatives comptées. Règles : PROTOCOLE.md. Ni portefeuille, ni clé, ni ordre réel.
// Vit dans l'objet de l'Éclaireur et relit sa dernière recherche : pas de recherche en plus, un appel de prix par passage seulement quand une position est ouverte.
import {achat, vente, pool_officiel} from '../twitter/eclaireur.js';
/** Réglage choisi sur l'historique (PROTOCOLE.md, résultat). */
export const CFG = {version: 1, depart: 40, but: 250, fin: 5, mise: 1, v5: 50, cible: 2, stop: .7, duree: 7200, suiveur: null, frais_apres: 2.5, attente_max: 45, pause: 7200};
const arr = (x, n) => Math.round(x * 10 ** n) / 10 ** n;
export const neuf = now => ({fictif: true, config: CFG, debut: now, tentative: 1, t0: now, solde: CFG.depart, valeur: CFG.depart, nt: 0, reussies: 0, ratees: 0, pos: [], ordre: null, pause: {}, trades: [], tentatives: []});
export const entree = (m, q, C = CFG) => m.endsWith('pump') && q.age >= 900 && q.age <= 86400 && q.liq >= 120 && q.mc / q.liq <= 30 && q.v5 >= C.v5 && q.c5 >= .05 && q.c5 <= .6 && q.b5 >= 1.1 * q.s5;
export class Agressif {
  constructor(src, etat, robot, C = CFG) { this.src = src; this.e = etat; this.robot = robot; this.C = C; }
  euro(q) { return q.solusd / this.robot.e.eurusd; }
  /** vu : dernière recherche de l'Éclaireur ({q, t}) ou null */
  async pas(vu) {
    if (!this.robot.e.eurusd) return;
    const e = this.e, C = this.C, m = e.pos[0]?.mint ?? e.ordre?.mint;
    if (m) {
      const r = await this.src.prix([m]);
      if (r) { if (e.pos.length) this.suit(r[0][m]); else this.achete(r[0][m]); }
    }
    const now = this.src.now();
    if (e.ordre && now - e.ordre.t0 > C.attente_max) e.ordre = null;
    if (vu && !e.pos.length && !e.ordre) await this.cherche(vu);
    for (const [k, v] of Object.entries(e.pause)) if (v <= now) delete e.pause[k];
    e.maj = now;
  }
  async cherche({q: Q, t}) {
    const e = this.e, f = this.robot.e.fiches, now = this.src.now();
    const L = Object.entries(Q).filter(([m, q]) => (e.pause[m] ?? 0) <= now && entree(m, q, this.C)).sort((a, b) => b[1].v5 - a[1].v5);
    for (const [m, q] of L) if ((f[m] ??= await pool_officiel(m)) === q.pool) { e.ordre = {mint: m, t0: Math.max(t, now), vu: q.px}; e.pause[m] = now + this.C.pause; return; }
  }
  achete(q) {
    const e = this.e, o = e.ordre, now = this.src.now();
    if (!q || q.lu < o.t0 + this.C.frais_apres || now - o.t0 > this.C.attente_max) return;
    e.ordre = null;
    if (q.liq < 120) return;
    const mise = Math.max(e.solde * this.C.mise, Math.min(e.solde, 4)), k = achat(q, mise / this.euro(q));
    e.solde -= mise; e.nt++;
    e.pos = [{mint: o.mint, nom: q.nom, t: now, px: q.px, haut: q.px, mise, k, val: vente(q, k) * this.euro(q), der: now, libre: false, ordre: null, retard: arr(q.lu - o.t0, 1), liq: arr(q.liq, 1), mc: arr(q.mc, 1)}];
    e.valeur = e.solde + e.pos[0].val;
  }
  decide(p, q, now) {
    const C = this.C, x = q.px / p.px;
    if (q.liq < 5) return 'pool vidé';
    if (now - p.t >= C.duree) return 'temps';
    if (this.e.solde + p.val >= C.but) return 'but atteint';
    if (C.cible && x >= C.cible) return 'objectif';
    if (p.libre) return q.px <= p.haut * (1 - C.suiveur) ? 'suiveur' : null;
    return x <= C.stop ? 'stop' : null;
  }
  suit(q) {
    const e = this.e, p = e.pos[0], now = this.src.now();
    if (!q) { if (now - p.der > 600) this.vend(0, 'disparu', now); return; }
    p.der = now; p.haut = Math.max(p.haut, q.px); p.val = vente(q, p.k) * this.euro(q); e.valeur = e.solde + p.val;
    if (this.C.suiveur && q.px >= 1.5 * p.px) p.libre = true;
    if (p.ordre && q.lu >= p.ordre[1] + this.C.frais_apres) return this.vend(p.val, p.ordre[0], now);
    if (!p.ordre) { const o = this.decide(p, q, now); if (o) p.ordre = [o, now]; }
  }
  vend(v, why, now) {
    const e = this.e, C = this.C, p = e.pos[0], coupe = (e.coupures ?? []).some(c => p.t <= c.debut && now >= c.fin);
    e.solde += v; e.valeur = e.solde; e.pos = []; e.coupe ||= coupe;
    e.trades.push({tentative: e.tentative, mint: p.mint, nom: p.nom, t: p.t, tx: now, mise: arr(p.mise, 2), recu: arr(v, 2), net: arr(v / p.mise - 1, 4), haut: arr(p.haut / p.px, 3), why, solde: arr(e.solde, 2), ...(coupe && {coupure: true})});
    const r = e.solde >= C.but ? 'réussie' : e.solde < C.fin ? 'ratée' : null;
    if (!r) return;
    e.tentatives.push({n: e.tentative, issue: r, debut: e.t0, fin: now, trades: e.nt, solde: arr(e.solde, 2), ...(e.coupe && {coupure: true})});
    if (!e.coupe) e[r === 'réussie' ? 'reussies' : 'ratees']++;       // une tentative touchée par un arrêt du robot est montrée, pas comptée
    Object.assign(e, {tentative: e.tentative + 1, t0: now, solde: C.depart, valeur: C.depart, nt: 0, coupe: false});
  }
}
