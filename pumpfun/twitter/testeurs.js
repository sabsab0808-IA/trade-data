// Testeurs FICTIFS : plusieurs réglages et comptes X suivis sur une seule lecture du marché. Règles : TESTEURS.md. Ni portefeuille, ni ordre.
import {achat, vente, lien_x, pool_officiel} from './eclaireur.js';
export const CFG = {version: 1, depart: 40, mise: 4, max_pos: 3, plancher: 28, pause: 7200, frais_apres: 2.5, attente_max: 45, pas_courbe: 300};
export const GRANDS = ['elonmusk', 'realdonaldtrump', 'potus', 'whitehouse', 'jdvance', 'donaldjtrumpjr', 'erictrump', 'pumpfun', 'pumpdotfun', 'a1lon9', 'solana', 'toly', 'rajgokal', 'cz_binance',
  'binance', 'coinbase', 'brian_armstrong', 'vitalikbuterin', 'watcherguru', 'unusual_whales', 'polymarket', 'kalshi', 'dexscreener', 'blknoiz06', 'muststopmurad', 'cobratate', 'kanyewest', 'mrbeast',
  'openai', 'sama', 'xai', 'grok', 'anthropicai', 'nasa', 'spacex', 'tesla', 'foxnews', 'cnn', 'nypost', 'dailymail', 'popcrave', 'popbase', 'dexerto', 'visegrad24'];
/** Orangie et ses proches, noms relevés par le fil Suiveur (31/12/2026). */
export const ORANGIE = ['orangie', 'cupseyy', 'kimchi1x', 'cookerflips', 'shockedjs', 'yogurt_eth'];
const NORMALE = {cible: 1.5, part: 'mise', stop: -.25, suiveur: .30, duree: 1800};
const conf = (v, n, r, h) => q => q.v5 >= v && q.b5 + q.s5 >= n && q.b5 >= r * q.s5 && q.c5 > 0 && q.c5 <= h;
const normale = conf(30, 100, 1.3, .6), souple = conf(10, 40, 1.1, 1), forte = conf(100, 300, 1.3, .6);
/** Éclaireur rapide : tout vendre à +20 % net, couper à -12 %, partir dès que les ventes dépassent les achats, 10 min au plus. */
const RAPIDE = {cible: 1.2, part: 'tout', stop: -.12, suiveur: null, duree: 600, essouffle: 60};
const profond = f => q => q.liq >= 120 && f(q), vive = profond(conf(5, 20, 1.1, 1)), SOUVENT = {pause: 1800, max_pos: 5};
/** Nouvel An : une occasion d'une nuit, cherchée par son nom. Jamais retenue comme règle (un seul événement). */
export const MOTS = ['2027', 'new year', 'happy new year', 'countdown', 'midnight', 'fireworks'];
const THEME = /2027|new ?year|\bnye\b|countdown|midnight|firework/i, FIN_NA = 1798876800;      // plus d'achat après le 2 janvier, 9h, heure de Paris
const FETE = {cible: 1.3, part: 'mise', stop: -.15, suiveur: .25, duree: 1800, essouffle: 60};
const tweet = max => s => s.age_tweet !== null && s.age_tweet >= 0 && s.age_tweet <= max;
const genre = g => s => s.genre === g;
const T = (nom, qui, confirme = normale, sortie = NORMALE, plus = {}) => ({nom, qui, confirme, sortie, ...plus});
export const TESTEURS = [
  T('Référence', tweet(7200), normale, NORMALE, {repere: true}),
  T('Sans Twitter', s => s.genre === null && s.q.age <= 86400, normale, NORMALE, {repere: true}),
  T('Tweet éclair', tweet(1800)),
  T('Tweet du jour', tweet(86400)),
  T('Entrée précoce', tweet(7200), souple),
  T('Hype forte', tweet(7200), forte),
  T('Sortie express', tweet(7200), normale, {cible: 1.3, part: 'tout', stop: -.15, suiveur: null, duree: 300}),
  T('Laisser courir', tweet(7200), normale, {...NORMALE, suiveur: .50, duree: 7200}),
  T('Grands comptes', s => tweet(86400)(s) && GRANDS.includes(s.auteur), souple, NORMALE, {verifie: true}),
  T('Comptes de projet', s => s.genre === 'compte' && s.q.age <= 86400),
  T('Communautés', genre('communaute')),
  T('Meute de deux', s => s.meute >= 2),
  T('Bande d’Orangie', s => tweet(86400)(s) && ORANGIE.includes(s.auteur), souple, NORMALE, {verifie: true}),
  T('Éclaireur rapide', s => s.genre !== null, vive, RAPIDE, SOUVENT),
  T('Nouvel An', s => s.theme && s.q.age <= 86400, profond(conf(10, 40, 1.2, 1)), FETE, {...SOUVENT, theme: true}),
  T('Rapide sans Twitter', s => s.genre === null, vive, RAPIDE, {...SOUVENT, repere: true}),
];
const PAR = Object.fromEntries(TESTEURS.map(t => [t.nom, t]));
const arr = (x, n) => Math.round(x * 10 ** n) / 10 ** n;
const sain = (m, q) => m.endsWith('pump') && q.liq >= 80 && q.mc / q.liq <= 30 && q.age >= 180;
export const auteur = u => /^https?:\/\/(?:www\.|mobile\.)?(?:x|twitter)\.com\/(\w+)\/status/i.exec(u ?? '')?.[1].toLowerCase() ?? null;
export const neuf = now => ({fictif: true, config: CFG, debut: now, comptes: Object.fromEntries(TESTEURS.map(t => [t.nom, CFG.depart])), pos: [], achats: [], pause: {}, auteurs: {}, trades: [], signaux: [], courbe: []});

export class Testeurs {
  /** etat : le sien. robot : l'Éclaireur, dont on lit la dernière recherche (robot.vu) sans rien y changer. */
  constructor(src, etat, robot) {
    this.src = src; this.e = etat; this.robot = robot;
    for (const t of TESTEURS) if (!(t.nom in etat.comptes)) { etat.comptes[t.nom] = CFG.depart; (etat.ajoutes ??= {})[t.nom] = Math.round(src.now()); }      // testeur ajouté en route : compte neuf
  }
  euro(q) { return q.solusd / this.robot.e.eurusd; }
  valeur(nom) { return this.e.comptes[nom] + this.e.pos.filter(p => p.compte && p.testeur === nom).reduce((s, p) => s + p.val, 0); }
  async pas() {
    if (!this.robot.e.eurusd) return;
    const e = this.e, mints = [...new Set([...e.pos, ...e.achats].map(p => p.mint))].sort();
    if (mints.length) {
      const r = await this.src.prix(mints);
      if (r) { this.sorties(r[0]); this.entrees(r[0]); }
    }
    const now = this.src.now();
    e.achats = e.achats.filter(o => now - o.t0 <= CFG.attente_max);
    if (this.robot.vu) { const v = this.robot.vu; this.robot.vu = null; await this.cherche(v); }
    if (now < FIN_NA && now >= (e.na_t ?? 0) && this.src.essaie) { e.na_t = now + 30; e.na_n = (e.na_n ?? 0) + 1; await this.cherche({q: await this.fete(MOTS[e.na_n % MOTS.length]), t: this.src.now()}, true); }
    for (const [k, v] of Object.entries(e.pause)) if (v <= now) delete e.pause[k];
    if (now - (e.courbe_t ?? 0) >= CFG.pas_courbe) { e.courbe_t = now; e.courbe.push([Math.round(now), ...TESTEURS.map(t => arr(this.valeur(t.nom), 2))]); }
    e.maj = now;
  }
  /** Un seul appel : la recherche de DexScreener donne déjà le prix et l'activité de chaque pool. */
  async fete(mot) {
    const r = await this.src.essaie('fete', 'https://api.dexscreener.com/latest/dex/search?q=' + encodeURIComponent(mot)), Q = {};
    for (const p of r?.pairs ?? []) {
      const liq = +(p.liquidity?.quote || 0), n = +(p.priceNative || 0), d = +(p.priceUsd || 0), b = p.baseToken, su = d / n;
      if (p.chainId !== 'solana' || p.dexId !== 'pumpswap' || p.quoteToken.symbol !== 'SOL' || !(Math.min(liq, n, d) > 0) || !THEME.test(b.name + ' ' + b.symbol) || Q[b.address]?.liq >= liq) continue;
      Q[b.address] = {nom: (b.symbol ?? '?').slice(0, 20), pool: p.pairAddress, px: n, liq, solusd: su, mc: +(p.marketCap || p.fdv || 0) / su, v5: (p.volume?.m5 || 0) / su,
        b5: p.txns?.m5?.buys ?? 0, s5: p.txns?.m5?.sells ?? 0, c5: (p.priceChange?.m5 || 0) / 100, age: p.pairCreatedAt ? this.src.now() - p.pairCreatedAt / 1000 : 0, lien: p.info?.socials?.find(l => l.type === 'twitter')?.url ?? null};
    }
    return Q;
  }
  async cherche({q: Q, t}, theme = false) {
    const e = this.e, r = this.robot.e;
    for (const [m, q] of Object.entries(Q)) {
      if (!sain(m, q)) continue;
      const lien = r.vus[m]?.u ?? q.lien ?? null, x = lien_x(lien);
      const s = {q, lien, theme, genre: x ? x[0].split(':')[0] : null, age_tweet: x?.[1] ? t - x[1] : null, auteur: auteur(lien), meute: x ? Object.keys(r.groupes[x[0]] ?? {}).length : 0};
      const qui = TESTEURS.filter(k => !!k.theme === theme && (e.pause[m + k.nom] ?? 0) <= t && k.confirme(q) && k.qui(s));
      if (!qui.length || (r.fiches[m] ??= await pool_officiel(m)) !== q.pool) continue;
      for (const k of qui) {
        let v = null;
        if (k.verifie) { v = await this.verifie(lien, s.auteur); if (v === 'faux') { e.pause[m + k.nom] = t + (k.pause ?? CFG.pause); continue; } }
        e.pause[m + k.nom] = t + (k.pause ?? CFG.pause);      // posée à la décision : pas de second ordre pendant l'attente
        e.achats.push({testeur: k.nom, mint: m, t0: t, vu: q.px, lien, meute: s.meute, age_tweet: s.age_tweet === null ? null : Math.round(s.age_tweet), ...(v && {auteur: v})});
      }
    }
  }
  async verifie(lien, nom) {
    const a = this.e.auteurs, k = lien_x(lien)[0];
    return a[k] ??= await this.src.auteur(lien).then(v => v === null ? 'inconnu' : v === nom ? 'vérifié' : 'faux');
  }
  entrees(Q) {
    const e = this.e, now = this.src.now(), reste = [];
    for (const o of e.achats) {
      const q = Q[o.mint];
      if (!q || q.lu < o.t0 + CFG.frais_apres) { reste.push(o); continue; }
      if (now - o.t0 > CFG.attente_max || !sain(o.mint, q)) continue;
      const nom = o.testeur, miens = e.pos.filter(p => p.compte && p.testeur === nom), n = achat(q, CFG.mise / this.euro(q));
      const ok = e.comptes[nom] >= CFG.mise && this.valeur(nom) > CFG.plancher && miens.length < (PAR[nom].max_pos ?? CFG.max_pos) && miens.every(p => p.mint !== o.mint);
      if (ok) e.comptes[nom] -= CFG.mise;
      e.signaux.push({...o, nom: q.nom, t: now, px: q.px, retard: arr(q.lu - o.t0, 1), liq: arr(q.liq, 1), mc: arr(q.mc, 1), age_pool: Math.round(q.age), compte: ok});
      e.pos.push({testeur: nom, mint: o.mint, nom: q.nom, compte: ok, t: now, px: q.px, haut: q.px, k: n, encaisse: 0, libre: false, val: vente(q, n) * this.euro(q), der: now, ordre: null});
    }
    e.achats = reste;
  }
  decide(p, q, now) {
    const s = PAR[p.testeur].sortie;
    if (q.liq < 5) return 'pool vidé';
    if (now - p.t >= s.duree) return 'temps';
    if (p.libre) return q.px <= p.haut * (1 - s.suiveur) ? 'suiveur' : null;
    if (vente(q, p.k) * this.euro(q) >= s.cible * CFG.mise) return s.part === 'tout' ? 'objectif' : 'mise';
    if (q.px / p.px - 1 <= s.stop) return 'stop';
    return s.essouffle && now - p.t >= s.essouffle && q.s5 > q.b5 ? 'essoufflé' : null;
  }
  sorties(Q) {
    const e = this.e, now = this.src.now();
    for (const p of [...e.pos]) {
      const q = Q[p.mint];
      if (!q) { if (now - p.der > 600) this.ferme(p, 0, 'disparu', now); continue; }
      p.der = now; p.haut = Math.max(p.haut, q.px); p.val = vente(q, p.k) * this.euro(q);
      if (p.ordre && q.lu >= p.ordre[1] + CFG.frais_apres) {
        const [o] = p.ordre; p.ordre = null;
        if (o !== 'mise') { this.ferme(p, p.val, o, now); continue; }
        const f = this.part(q, p.k, CFG.mise / this.euro(q));
        if (f >= 1) { this.ferme(p, p.val, 'retombé pendant l’ordre', now); continue; }
        const v = vente(q, p.k * f) * this.euro(q);
        p.encaisse += v; p.k *= 1 - f; p.libre = true; p.val = vente(q, p.k) * this.euro(q);
        if (p.compte) e.comptes[p.testeur] += v;
      } else if (!p.ordre) { const o = this.decide(p, q, now); if (o) p.ordre = [o, now]; }
    }
  }
  part(q, k, voulu) {
    if (vente(q, k) <= voulu) return 1;
    let a = 0, b = 1;
    for (let i = 0; i < 40; i++) { const m = (a + b) / 2; if (vente(q, k * m) >= voulu) b = m; else a = m; }
    return b;
  }
  ferme(p, v, why, now) {
    const e = this.e; p.encaisse += v;
    if (p.compte) e.comptes[p.testeur] += v;
    e.trades.push({testeur: p.testeur, mint: p.mint, nom: p.nom, compte: p.compte, t: p.t, tx: now, recu: arr(p.encaisse, 4), net: arr(p.encaisse / CFG.mise - 1, 5), mise_reprise: p.libre, haut: arr(p.haut / p.px, 3), why});
    e.pos.splice(e.pos.indexOf(p), 1);
  }
}
/** Seuil de Student (développement de Cornish-Fisher) : z = 2,865 donne 3,47 à 14 jours. Sans valeur sous 5 jours. */
export const student = (z, v) => z + (z ** 3 + z) / (4 * v) + (5 * z ** 5 + 16 * z ** 3 + 3 * z) / (96 * v ** 2) + (3 * z ** 7 + 19 * z ** 5 + 17 * z ** 3 - 15 * z) / (384 * v ** 3);
/** Bilan par testeur, marge calculée par journée (TESTEURS.md). */
export function bilan(tous, valeur, coupures = []) {
  // une position ouverte pendant un arrêt du robot n'a pas été surveillée : hors bilan, quel que soit son résultat
  const coupe = t => coupures.some(c => t.t <= c.debut && t.tx >= c.fin), trades = tous.filter(t => !coupe(t));
  return TESTEURS.map(({nom, repere}) => {
    const ts = trades.filter(t => t.testeur === nom), n = ts.length, v = ts.map(t => t.net).sort((a, b) => a - b), som = x => x.reduce((a, b) => a + b, 0), J = {};
    const m = n ? som(v) / n : null;
    for (const t of ts) J[Math.floor(t.t / 86400)] = (J[Math.floor(t.t / 86400)] ?? 0) + t.net - m;
    const j = Object.keys(J).length, g = j > 4 ? student(2.865, j - 1) * Math.sqrt(j / (j - 1) * som(Object.values(J).map(x => x * x))) / n : null;
    return {testeur: nom, repere: !!repere, solde: arr(valeur(nom), 2), achats: n, exclus_coupure: tous.filter(t => t.testeur === nom && coupe(t)).length, jours: j, net_moyen: m, bas: g === null ? null : m - g, haut: g === null ? null : m + g, sans_3_meilleurs: n > 3 ? som(v.slice(0, -3)) / (n - 3) : null, mise_reprise: ts.filter(t => t.mise_reprise).length,
      a_juger: n >= 100 && j >= 14};
  });
}
