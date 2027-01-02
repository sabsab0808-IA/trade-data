// Consultant 16 FICTIF : un modèle note chaque jeton jeune sur ses bougies d'une minute, et achète les rares très bien notés.
// Règles : ../PROTOCOLE.md. Ni portefeuille, ni clé, ni ordre réel. Vit dans l'objet de l'Éclaireur et relit sa dernière recherche.
export const MODELE = {url: 'https://raw.githubusercontent.com/sabsab0808-ia/trade-data/e9af9c204dcaf3b453691d6ab7c18f184fc35c13/pumpfun/consultant/direct/modele.json', sha: 'ecafede6aa8ae162664c688dc4d5f305b83c0921a27d35528ea38ce5d60eb7c6'};
export const CFG = {version: 2, depart: 40, but: 80, plancher: 5, part: .2, mise_min: 3, places: 3, stop: .7, cible: 2, duree: 2700, pause: 3600, frais_apres: 2.5, attente_max: 45,
  age: [600, 7260], lectures_jour: 320, cap: 1000, v15: 50, v5: 5, pas: 600, essais: 4, par_passage: 2, service: .005, glissement: .01, reseau_sol: .0005};
const PALIERS = [[98240, .003], [49120, .0055], [19650, .0085], [9820, .0095], [4420, .01], [2460, .011], [1470, .0115], [420, .012], [0, .0125]];
const frais = px => PALIERS.find(p => px * 1e9 >= p[0])?.[1] ?? .0125, arr = (x, n) => Math.round(x * 10 ** n) / 10 ** n;
export function achat(q, sol) { const n = (sol - CFG.reseau_sol) / (1 + frais(q.px) + CFG.service); return n / (q.px * (1 + n / q.liq) * (1 + CFG.glissement)); }
export function vente(q, k) { let b = k * q.px; b = b / (1 + b / q.liq) * (1 - CFG.glissement); return Math.max(0, b * (1 - frais(q.px) - CFG.service) - CFG.reseau_sol); }
export const neuf = now => ({fictif: true, config: CFG, modele: MODELE.sha.slice(0, 8), debut: now, solde: CFG.depart, valeur: CFG.depart, pos: [], ordres: [], file: [], tranche: 0, pause: {}, fini: null,
  compte: {notes: 0, lectures: 0, plafond: 0, hors_domaine: 0, sans_bougies: 0, histo: {}}, meilleures: [], trades: []});
const stat = a => { const m = a.reduce((x, y) => x + y, 0) / a.length; return [m, Math.sqrt(a.reduce((x, y) => x + (y - m) ** 2, 0) / a.length)]; };
/** B : bougies [minute, haut, bas, clôture, volume en SOL] complètes et avec échanges, de la plus ancienne à la plus récente ; q : minute en cours, exclue. Même calcul que situ.py. */
export function mesures(B, q) {
  B = B.filter(b => b[0] < q && b[4] > 0); const n = B.length; if (!n) return null;
  const d = B[0][0], at = z => { let i = 0; while (i < n && B[i][0] < q - z) i++; return i; }, som = z => B.slice(at(z)).reduce((s, b) => s + b[4], 0), px = B[n - 1][3];
  const u = Array(12).fill(0), w = Array(10).fill(0);
  for (const b of B) { if (b[0] >= q - 60) u[Math.floor((b[0] - q + 60) / 5)] += b[4]; if (b[0] >= q - 10) w[b[0] - q + 10] += b[4]; }
  const n5 = Math.min(12, Math.floor((q - d + 4) / 5)), [um, us] = stat(u.slice(12 - n5)), [wm, ws] = stat(w), R = [1, 3, 5, 10, 15, 30, 60].map(z => px / B[Math.max(0, at(z) - 1)][3] - 1);
  const c = B.slice(at(30)).map(b => Math.log(Math.max(b[3], 1e-15))), l = c.slice(1).map((x, i) => x - c[i]), v15 = som(15);
  return {v15, cap: px * 1e9, age: q - d, x: [q - d, px * 1e9, v15, som(5), som(60), v15 / (px * 1e9), us / Math.max(um, 1e-9), ws / Math.max(wm, 1e-9), px / Math.max(...B.map(b => b[1])) - 1, px / Math.min(...B.map(b => b[2])), ...R,
    l.length ? stat(l)[1] : 0, l.length ? l.filter(y => y > 0).length / l.length : 0, l.length ? Math.min(...l) : 0, Math.floor(q / 60) % 24]};
}
export function note(M, x) { let s = 0; for (let n of M.arbres) { while (Array.isArray(n)) n = x[n[0]] <= n[1] ? n[2] : n[3]; s += n; } return s; }
export class Consultant {
  /** cle : clé gratuite CoinGecko (mêmes bougies que GeckoTerminal, quota à nous). Sans elle, GeckoTerminal, souvent refusé depuis Cloudflare. officiel(mint) : adresse du pool officiel ; modele() : modèle vérifié, ou erreur */
  constructor(src, etat, robot, officiel, modele, cle) { this.cle = cle; this.src = src; this.e = etat; this.robot = robot; this.officiel = officiel; this.modele = modele; this.sale = false; }
  euro(q) { return q.solusd / this.robot.e.eurusd; }
  /** vu : dernière recherche de l'Éclaireur ({q, t}) ou null. this.sale dit s'il faut enregistrer l'état. */
  async pas(vu) {
    const e = this.e, t0 = this.src.now(); this.sale = t0 - (e.maj ?? 0) >= 240; if (this.sale) e.maj = t0;      // au repos : un enregistrement toutes les 4 minutes
    if (!this.robot.e.eurusd) return;
    const M = [...new Set([...e.pos, ...e.ordres].map(p => p.mint))];
    if (M.length) {
      this.sale = true; const r = await this.src.prix(M);
      if (r) { for (const p of [...e.pos]) this.suit(p, r[0][p.mint]); for (const o of [...e.ordres]) this.achete(o, r[0][o.mint]); }
      const t = this.src.now(); e.ordres = e.ordres.filter(o => t - o.t0 <= CFG.attente_max);
      e.valeur = e.solde + e.pos.reduce((s, p) => s + p.val, 0);
    }
    if (!e.fini && !e.pos.length && e.solde < CFG.plancher) { e.fini = this.src.now(); this.sale = true; }
    if (e.fini) return;
    if (vu) this.repere(vu); else if (e.file.length) await this.examine();
  }
  /** Toutes les 10 minutes : la liste des jetons à noter. Aucun appel. */
  repere({q: Q, t}) {
    const e = this.e, k = Math.floor(t / CFG.pas); if (k === e.tranche) return;
    e.tranche = k; this.sale = true; for (const [m, v] of Object.entries(e.pause)) if (v <= t) delete e.pause[m];
    const pris = new Set([...e.pos, ...e.ordres].map(p => p.mint));
    e.compte.sans_bougies += e.file.length;
    e.file = Object.entries(Q).filter(([m, q]) => m.endsWith('pump') && !pris.has(m) && !(m in e.pause) && q.age >= CFG.age[0] && q.age <= CFG.age[1] && q.px * 1e9 >= CFG.cap && q.v5 >= CFG.v5)
      .sort((a, b) => b[1].v5 - a[1].v5).slice(0, 30).map(([m, q]) => ({m, p: q.pool, n: 0}));
  }
  /** Au plus deux lectures de bougies par passage ; un refus est retenté au passage suivant. */
  lit(pool) {
    const c = `/networks/solana/pools/${pool}/ohlcv/minute?aggregate=1&limit=1000&currency=token`;
    return this.cle ? this.src.essaie('bougies', 'https://api.coingecko.com/api/v3/onchain' + c, {'x-cg-demo-api-key': this.cle}) : this.src.essaie('bougies', 'https://api.geckoterminal.com/api/v2' + c);
  }
  /** Plafond par jour UTC : l'offre gratuite donne 10 000 lectures par mois, refus compris. */
  permis() {
    const e = this.e, j = Math.floor(this.src.now() / 86400); if (!this.cle) { e.compte.lectures = (e.compte.lectures ?? 0) + 1; return true; }      // sans clé : hors quota CoinGecko
    if (e.jour?.[0] !== j || e.jour[2] !== 'cle') e.jour = [j, 0, 'cle'];
    if (e.jour[1] >= CFG.lectures_jour) return false; e.jour[1]++; e.compte.lectures = (e.compte.lectures ?? 0) + 1; return true;
  }
  async examine() {
    const e = this.e, L = e.file.splice(0, CFG.par_passage); this.sale = true;
    const V = []; for (const f of L) if (await this.officiel(f.m) === f.p) V.push(f);
    if (!V.length) return;
    let M; try { M = await this.modele(); } catch (x) { e.file.push(...V); throw x; }
    await Promise.all(V.map(async f => {
      if (!this.permis()) { e.compte.plafond = (e.compte.plafond ?? 0) + 1; return; }
      const r = await this.lit(f.p), t = this.src.now(), L = r?.data?.attributes?.ohlcv_list;
      if (!L) { if (++f.n < CFG.essais) e.file.push(f); else e.compte.sans_bougies++; return; }
      const q = Math.floor(t / 60), z = mesures(L.map(b => [Math.floor(b[0] / 60), b[2], b[3], b[4], b[5]]).sort((a, b) => a[0] - b[0]), q);
      if (!z || z.v15 < CFG.v15 || z.cap < CFG.cap || z.age < 10 || z.age > 121) { e.compte.hors_domaine++; return; }
      const s = note(M, z.x), h = (Math.floor(s * 50) / 50).toFixed(2); e.compte.notes++; e.compte.histo[h] = (e.compte.histo[h] ?? 0) + 1;
      e.meilleures = [...e.meilleures, {t: Math.round(t), mint: f.m, note: arr(s, 4), cap: Math.round(z.cap)}].sort((a, b) => b.note - a.note).slice(0, 20);
      if (s >= M.seuil) e.ordres.push({mint: f.m, pool: f.p, t0: t, note: arr(s, 4), px: z.cap / 1e9});
    }));
  }
  achete(o, q) {
    const e = this.e, now = this.src.now();
    if (!q || q.pool !== o.pool || q.lu < o.t0 + CFG.frais_apres || now - o.t0 > CFG.attente_max) return;
    e.ordres.splice(e.ordres.indexOf(o), 1);
    const tot = e.solde + e.pos.reduce((s, p) => s + p.mise, 0), mise = Math.max(CFG.mise_min, CFG.part * tot);
    if (e.pos.length >= CFG.places || e.solde < mise || e.pos.some(p => p.mint === o.mint)) return;
    const k = achat(q, mise / this.euro(q)); e.solde -= mise;
    e.pos.push({mint: o.mint, nom: q.nom, pool: q.pool, t: now, px: q.px, haut: q.px, mise, k, val: vente(q, k) * this.euro(q), der: now, ordre: null, note: o.note, retard: arr(q.lu - o.t0, 1), ecart: arr(q.px / o.px - 1, 4), liq: arr(q.liq, 1), mc: arr(q.px * 1e9, 0), lien: this.robot.e.vus?.[o.mint]?.u ?? null});
  }
  decide(p, q, now) { const x = q.px / p.px; return q.liq < 5 ? 'pool vidé' : x >= CFG.cible ? 'objectif' : x <= CFG.stop ? 'stop' : now - p.t >= CFG.duree ? 'temps' : null; }
  suit(p, q) {
    const now = this.src.now();
    if (!q || q.pool !== p.pool) { if (now - p.der > 600) this.vend(p, 0, 'disparu', now); return; }
    p.der = now; p.haut = Math.max(p.haut, q.px); p.val = vente(q, p.k) * this.euro(q);
    if (p.ordre && q.lu >= p.ordre[1] + CFG.frais_apres) return this.vend(p, p.val, p.ordre[0], now);
    if (!p.ordre) { const o = this.decide(p, q, now); if (o) p.ordre = [o, now]; }
  }
  vend(p, v, why, now) {
    const e = this.e, coupe = (e.coupures ?? []).some(c => p.t <= c.debut && now >= c.fin); e.solde += v; e.pos.splice(e.pos.indexOf(p), 1); e.pause[p.mint] = now + CFG.pause;
    e.trades.push({mint: p.mint, nom: p.nom, t: p.t, tx: now, mise: arr(p.mise, 2), recu: arr(v, 2), net: arr(v / p.mise - 1, 4), haut: arr(p.haut / p.px, 3), why, note: p.note, retard: p.retard, ecart: p.ecart, liq: p.liq, mc: p.mc, lien: p.lien, solde: arr(e.solde, 2), ...(coupe && {coupure: true})});
  }
}
