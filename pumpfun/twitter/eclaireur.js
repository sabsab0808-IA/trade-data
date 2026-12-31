// Éclaireur Twitter FICTIF : traduction de eclaireur.py pour Cloudflare. Règles : PROTOCOLE.md. Ni portefeuille, ni ordre.
// Même interface que la classe Robot de l'Exécuteur : new Eclaireur(src, etat).pas() à chaque réveil (10 s).
export const SOL = 'So11111111111111111111111111111111111111112';
export const CFG = {version: 2, depart: 40, mise: 4, max_pos: 3, plancher: 28, retard: 3, pas_scan: 30, pas_sortie: 10, attente_max: 45, pause: 7200,
  service: .005, glissement: .01, reseau_sol: .0005, stop: -.25, suiveur: .30, duree: 1800, x_par_jour: 100};
export const SORTIES = {R15: 1.5, R20: 2.0};
const arr = (x, n) => Math.round(x * 10 ** n) / 10 ** n;
export function lien_x(url) {
  const m = /^https?:\/\/(?:www\.|mobile\.)?(?:x|twitter)\.com\/([^?#]+)/i.exec(url ?? '');
  if (!m) return null;
  const ch = m[1].replace(/^\/+|\/+$/g, ''), t = /status(?:es)?\/(\d{15,20})/.exec(ch);
  if (t) return ['tweet:' + t[1], (Number(BigInt(t[1]) >> 22n) + 1288834974657) / 1000];
  const c = /^i\/communities\/(\d+)/i.exec(ch);
  if (c) return ['communaute:' + c[1], null];
  const p = ch.split('/')[0].toLowerCase();
  return ['i', 'search', 'home', 'hashtag', 'intent', ''].includes(p) ? null : ['compte:' + p, null];
}
// Pool officiel, calculé sans réseau : l'adresse que le programme Pump.fun crée lui-même à la migration.
const B58 = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz', P = 2n ** 255n - 19n;
const big = b => b.reduce((n, x) => n * 256n + BigInt(x), 0n);
function d58(s) { let n = 0n; for (const c of s) n = n * 58n + BigInt(B58.indexOf(c)); return Uint8Array.from({length: 32}, (_, i) => Number(n >> BigInt(8 * (31 - i)) & 255n)); }
function e58(b) { let n = big(b), o = ''; while (n) { o = B58[Number(n % 58n)] + o; n /= 58n; } for (const x of b) { if (x) break; o = '1' + o; } return o; }
function puis(a, e) { let r = 1n; a %= P; if (a < 0n) a += P; for (; e; e >>= 1n) { if (e & 1n) r = r * a % P; a = a * a % P; } return r; }
const D = (P - 121665n) * puis(121666n, P - 2n) % P;
function sur_courbe(b) { const y = big([...b].reverse()) & (2n ** 255n - 1n), x = (y * y - 1n) * puis(D * y * y + 1n, P - 2n) % P; return x === 0n || puis(x, (P - 1n) / 2n) === 1n; }
const oct = s => new TextEncoder().encode(s);
async function derive(graines, prog) {
  for (let n = 255; n >= 0; n--) {
    const h = new Uint8Array(await crypto.subtle.digest('SHA-256', Uint8Array.from([...graines, [n], prog, oct('ProgramDerivedAddress')].flatMap(x => [...x]))));
    if (!sur_courbe(h)) return h;
  }
}
export async function pool_officiel(mint) {
  const m = d58(mint), aut = await derive([oct('pool-authority'), m], d58('6EF8rrecthR5Dkzon8Nwu78hRvfCKubJ14M5uBEwF6P'));
  return e58(await derive([oct('pool'), [0, 0], aut, m, d58(SOL)], d58('pAMMBay6oceH9fJKBRHGP5D4bD4sWpmSwMn52FMfXEA')));
}
const frais = mc => mc < 420 ? .0125 : .012;
export function achat(q, sol) {
  const net = (sol - CFG.reseau_sol) / (1 + frais(q.mc) + CFG.service);
  return net / (q.px * (1 + net / q.liq) * (1 + CFG.glissement));
}
export function vente(q, k) {
  if (k <= 0) return 0;
  let b = k * q.px; b = b / (1 + b / q.liq) * (1 - CFG.glissement);
  return Math.max(0, b * (1 - frais(q.mc) - CFG.service) - CFG.reseau_sol);
}
function part_pour(q, k, voulu) {
  if (vente(q, k) <= voulu) return 1;
  let a = 0, b = 1;
  for (let i = 0; i < 40; i++) { const m = (a + b) / 2; if (vente(q, k * m) >= voulu) b = m; else a = m; }
  return b;
}
const sain = (m, q) => m.endsWith('pump') && q.liq >= 80 && q.mc / q.liq <= 30 && q.age >= 180;
const confirme = q => q.v5 >= 30 && q.b5 + q.s5 >= 100 && q.b5 >= 1.3 * q.s5 && 0 < q.c5 && q.c5 <= .6;
export function signaux(mint, q, x, meute, men, now) {
  if (!(sain(mint, q) && confirme(q))) return [];
  const r = [];
  if (x?.[1] && now - x[1] >= 0 && now - x[1] <= 7200) r.push('T');
  if (meute >= 3) r.push('M');
  if (men && men[0] >= 10 && men[0] >= 3 * men[1]) r.push('X');
  if (!r.length && q.age <= 86400) r.push('H');
  return r;
}
export const neuf = now => ({fictif: true, config: CFG, debut: now, comptes: Object.fromEntries(Object.keys(SORTIES).map(r => [r, CFG.depart])), pos: [], trades: [], signaux: [],
  vus: {}, groupes: {}, pause: {}, fiches: {}, refus: {}, x: {}, x_jour: ['', 0], scans: 0, courbe: []});

export class Eclaireur {
  constructor(src, etat) { this.src = src; this.e = etat; }
  euro(q) { return q.solusd / this.e.eurusd; }
  valeur(r) { return this.e.comptes[r] + this.e.pos.filter(p => p.compte && p.sortie === r).reduce((s, p) => s + p.val, 0); }
  note_liens(liens, now) {
    const e = this.e;
    for (const [m, u] of Object.entries(liens)) {
      const x = lien_x(u);
      if (!x) continue;
      Object.assign(e.vus[m] ??= {}, {u, t: now});
      (e.groupes[x[0]] ??= {})[m] ??= now;
    }
    for (const [k, g] of Object.entries(e.groupes)) {
      for (const [m, t] of Object.entries(g)) if (now - t >= 21600) delete g[m];
      if (!Object.keys(g).length) delete e.groupes[k];
    }
  }
  async mentions(mint, now) {
    if (!this.src.cle_x) return null;
    const e = this.e, j = new Date(now * 1000).toISOString().slice(0, 10);
    if (e.x_jour[0] !== j) e.x_jour = [j, 0];
    for (const [m, v] of Object.entries(e.x)) if (now - v[0] >= 120) delete e.x[m];
    if (!(mint in e.x)) {
      if (e.x_jour[1] >= CFG.x_par_jour) return null;
      e.x_jour[1]++; e.x[mint] = [now, await this.src.mentions(mint)];
    }
    return e.x[mint][1];
  }
  async officiel(mint, pool) {
    const f = this.e.fiches;
    if (!f[mint]) {
      const v = await this.src.fiche(mint);
      if (v === null) return false;
      f[mint] = v || 'refusé';
    }
    return f[mint] === pool;
  }
  /** Prix constatés au moins 3 s APRÈS la décision, jamais une réponse gardée en mémoire d'avant. */
  async execute(mints) {
    const t0 = this.src.now(), bons = {}; await this.src.sleep(CFG.retard);
    for (;;) {
      const r = await this.src.prix(mints.filter(m => !(m in bons)));
      if (r) for (const [m, q] of Object.entries(r[0])) if (q.lu >= t0 + CFG.retard - .5) bons[m] = q;
      if (Object.keys(bons).length === mints.length || this.src.now() - t0 > CFG.attente_max) return bons;
      await this.src.sleep(5);
    }
  }
  async scan() {
    const e = this.e; let now = this.src.now(); e.scans++;
    const d = await this.src.decouvre();
    for (const m of Object.keys(d)) (e.vus[m] ??= {u: null}).t = now;
    for (const [m, v] of Object.entries(e.vus)) if (now - v.t >= 7200) delete e.vus[m];
    this.note_liens(Object.fromEntries(Object.entries(d).filter(x => x[1])), now);
    const suivis = Object.keys(e.vus), r = suivis.length ? await this.src.prix(this.src.a_relire?.(suivis) ?? suivis, true) : null;
    if (!r) return;
    this.note_liens(r[1], now); now = this.src.now();
    this.vu = {q: r[0], t: now};                         // relu par testeurs.js, sans effet ici
    const cand = [];
    for (const [m, c] of Object.entries(r[0])) {
      if (!(sain(m, c) && confirme(c))) continue;
      const x = lien_x(e.vus[m].u), g = x ? Object.keys(e.groupes[x[0]] ?? {}).length : 0;
      const ks = signaux(m, c, x, g, await this.mentions(m, now), now).filter(k => (e.pause[m + k] ?? 0) <= now);
      if (!ks.length) continue;
      if (await this.officiel(m, c.pool)) for (const k of ks) cand.push([m, k, x, g, c.px, now]);
      else e.refus[m] ??= {t: now, nom: c.nom, regles: ks, fiche: e.fiches[m] ?? 'inconnue'};
    }
    if (!cand.length) return;
    const p2 = await this.execute([...new Set(cand.map(c => c[0]))].sort());
    for (const [m, k, x, g, vu, t0] of cand) {
      const c = p2[m];
      if (!c || !sain(m, c)) continue;
      now = this.src.now(); e.pause[m + k] = now + CFG.pause;
      const id = `${m.slice(0, 8)}-${k}-${Math.floor(now)}`, n = achat(c, CFG.mise / this.euro(c));
      e.signaux.push({id, mint: m, nom: c.nom, regle: k, t: now, vu, px: c.px, lien: e.vus[m].u, meute: g, depuis_tweet: x?.[1] ? Math.round(now - x[1]) : null,
        depuis_pool: Math.round(c.age), depuis_decision: arr(c.lu - t0, 1), liq: c.liq, mc: c.mc, c5: c.c5});
      for (const so of Object.keys(SORTIES)) {
        const miens = e.pos.filter(p => p.compte && p.sortie === so);
        const ok = k !== 'H' && e.comptes[so] >= CFG.mise && this.valeur(so) > CFG.plancher && miens.length < CFG.max_pos && miens.every(p => p.mint !== m);
        if (ok) e.comptes[so] -= CFG.mise;
        e.pos.push({id, mint: m, nom: c.nom, regle: k, sortie: so, compte: ok, t: now, px: c.px, haut: c.px, k: n, encaisse: 0, libre: false, val: vente(c, n) * this.euro(c), der: now});
      }
    }
  }
  ordre(p, q, now) {
    if (q.liq < 5) return 'pool vidé';
    if (now - p.t >= CFG.duree) return 'temps';
    if (p.libre) return q.px <= p.haut * (1 - CFG.suiveur) ? 'suiveur' : null;
    if (vente(q, p.k) * this.euro(q) >= SORTIES[p.sortie] * CFG.mise) return 'mise';
    return q.px / p.px - 1 <= CFG.stop ? 'stop' : null;
  }
  ferme(p, v, why, now) {
    const e = this.e; p.encaisse += v;
    if (p.compte) e.comptes[p.sortie] += v;
    e.trades.push({id: p.id, mint: p.mint, nom: p.nom, regle: p.regle, sortie: p.sortie, compte: p.compte, t: p.t, tx: now, recu: arr(p.encaisse, 4), net: arr(p.encaisse / CFG.mise - 1, 5), mise_reprise: p.libre, haut: arr(p.haut / p.px, 3), why});
    e.pos.splice(e.pos.indexOf(p), 1);
  }
  async sorties() {
    const e = this.e;
    if (!e.pos.length) return;
    const r = await this.src.prix([...new Set(e.pos.map(p => p.mint))]);
    if (!r) return;
    let now = this.src.now(); const faire = [];
    for (const p of [...e.pos]) {
      const q = r[0][p.mint];
      if (!q) { if (now - p.der > 600) this.ferme(p, 0, 'disparu', now); continue; }
      p.der = now; p.haut = Math.max(p.haut, q.px); p.val = vente(q, p.k) * this.euro(q);
      const o = this.ordre(p, q, now);
      if (o) faire.push([p, o]);
    }
    if (!faire.length) return;
    const p2 = await this.execute([...new Set(faire.map(f => f[0].mint))].sort());
    now = this.src.now();
    for (let [p, o] of faire) {
      const q = p2[p.mint];
      if (!q) continue;                                  // nouvel essai au prochain passage
      if (o === 'mise') {
        const f = part_pour(q, p.k, CFG.mise / this.euro(q)), v = vente(q, p.k * f) * this.euro(q);
        if (f < 1) {
          p.encaisse += v; p.k *= 1 - f; p.libre = true; p.val = vente(q, p.k) * this.euro(q);
          if (p.compte) e.comptes[p.sortie] += v;
          continue;
        }
        o = 'retombé pendant l’ordre';
      }
      this.ferme(p, vente(q, p.k) * this.euro(q), o, now);
    }
  }
  /** Un passage : sorties toutes les 10 s, recherche toutes les 30 s. */
  async pas() {
    const e = this.e, t = this.src.now();
    if (t - (e.eur_t ?? 0) > 3600) try { e.eurusd = await this.src.eur(); e.eur_t = t; } catch (x) { this.src.note('eur', x); }
    if (e.eurusd) {
      await this.sorties();
      if (t >= (e.prochain ?? 0)) {
        await this.scan(); e.prochain = t + CFG.pas_scan;
        if (t - (e.courbe_t ?? 0) >= 60) { e.courbe_t = t; e.courbe.push([Math.round(t), ...Object.keys(SORTIES).map(r => arr(this.valeur(r), 3))]); }
      }
    }
    e.maj = this.src.now();
    for (const [k, v] of Object.entries(e.pause)) if (v <= e.maj) delete e.pause[k];
  }
}

const FLUX = ['token-profiles/latest/v1', 'token-profiles/recent-updates/v1', 'token-boosts/latest/v1', 'community-takeovers/latest/v1'];
const PAGES = ['new_pools?page=1', 'trending_pools?page=1&duration=5m', 'dexes/pumpswap/pools?sort=h24_tx_count_desc&page=1', 'new_pools?page=2', 'trending_pools?page=2&duration=5m'];
/** Données publiques. cle_x (secret X_BEARER_TOKEN) est facultatif : sans lui la règle X reste éteinte. */
export class Direct {
  constructor(e, cle_x) { this.e = e; this.cle_x = cle_x; e.n ??= 0; e.reseau ??= {}; e.journal ??= []; }
  now() { return Date.now() / 1000; }
  sleep(s) { return new Promise(f => setTimeout(f, Math.max(0, s) * 1000)); }
  note(ou, x) { this.e.journal.push([Math.round(this.now()), ou, String(x?.message ?? x).slice(0, 120)]); this.e.journal = this.e.journal.slice(-40); }
  async get(u, h = {}) {
    const c = this.e.reseau[new URL(u).hostname.split('.').at(-2)] ??= [0, 0]; c[0]++;      // [appels, refus]
    // pas de AbortSignal.timeout : son minuteur garde l'objet Cloudflare éveillé, donc compté, même après la réponse
    const coupe = new AbortController(), minuteur = setTimeout(() => coupe.abort(), 10000);
    try {
      const r = await fetch(u, {headers: {'User-Agent': 'paper-trading-client', Accept: 'application/json', ...h}, signal: coupe.signal});
      if (!r.ok) { c[1]++; await r.body?.cancel(); throw new Error('HTTP ' + r.status); }
      const age = +(r.headers.get('Age') ?? 0), j = await r.json();
      if (Array.isArray(j)) j.lu = this.now() - age;         // heure réelle du relevé, propre à chaque réponse
      return j;
    } finally { clearTimeout(minuteur); }
  }
  async essaie(nom, u, h) { try { return await this.get(u, h); } catch (x) { this.note(nom, x); return null; } }
  async eur() { return (await this.get('https://query1.finance.yahoo.com/v8/finance/chart/EURUSD=X?range=1d&interval=1d')).chart.result[0].meta.regularMarketPrice; }
  async decouvre() {
    const out = {}, e = this.e;
    if (e.n % 2 === 0) {
      // en parallèle : Cloudflare compte la durée de chaque passage
      const listes = await Promise.all(FLUX.map(u => this.essaie('dexscreener', 'https://api.dexscreener.com/' + u)));
      for (const p of listes.flatMap(l => l ?? []))
        if (p.chainId === 'solana') out[p.tokenAddress] = p.links?.find(l => l.type === 'twitter')?.url || out[p.tokenAddress] || null;
      const r = await this.essaie('geckoterminal', 'https://api.geckoterminal.com/api/v2/networks/solana/' + PAGES[e.n / 2 % PAGES.length]);
      for (const p of r?.data ?? []) out[p.relationships.base_token.data.id.replace(/^solana_/, '')] ??= null;
    }
    e.n++; delete out[SOL];
    return out;
  }
  /** Économie d'appels : un jeton encore sur la courbe est relu toutes les 2 min (il faut 3 min de pool pour être acheté), un pool sous 20 SOL toutes les 5 min.
   *  Gardé dans l'état : l'objet Cloudflare s'endort entre deux passages et perd sa mémoire vive. */
  a_relire(mints) {
    const t = this.now(), R = this.e.relu ??= {}, garde = new Set(mints);
    for (const m of Object.keys(R)) if (!garde.has(m)) delete R[m];
    return mints.filter(m => !(R[m] > t));
  }
  /** partiel : pour la recherche, un lot refusé ne fait pas perdre les autres. Pour les ordres, tout ou rien. */
  async prix(mints, partiel = false) {
    const q = {}, liens = {}, R = this.e.relu ??= {};
    const lots = []; for (let i = 0; i < mints.length; i += 30) lots.push(mints.slice(i, i + 30));
    const rs = await Promise.all(lots.map(l => this.essaie('prix', 'https://api.dexscreener.com/tokens/v1/solana/' + l.join(','))));
    if (partiel ? lots.length && rs.every(r => !r) : rs.includes(null)) return null;
    const refuses = new Set(lots.filter((_, i) => !rs[i]).flat());
    for (const r of rs) {
      if (!r) continue;
      const lu = r.lu;
      for (const p of r) {
        const a = p.baseToken.address, liq = +(p.liquidity?.quote || 0), n = +(p.priceNative || 0), d = +(p.priceUsd || 0);
        for (const l of p.info?.socials ?? []) if (l.type === 'twitter') liens[a] ??= l.url;
        if (p.dexId !== 'pumpswap' || p.quoteToken.address !== SOL || !(Math.min(liq, n, d) > 0) || (a in q && q[a].liq >= liq)) continue;
        const su = d / n;
        if (liq >= 20) delete R[a]; else R[a] = Math.round(this.now()) + 285;
        q[a] = {nom: (p.baseToken.symbol ?? '?').slice(0, 20), pool: p.pairAddress, lu, px: n, liq, solusd: su, mc: +(p.marketCap || p.fdv || 0) / su, v5: (p.volume?.m5 || 0) / su,
          b5: p.txns?.m5?.buys ?? 0, s5: p.txns?.m5?.sells ?? 0, c5: (p.priceChange?.m5 || 0) / 100, age: p.pairCreatedAt ? this.now() - p.pairCreatedAt / 1000 : 0};
      }
    }
    for (const a of mints) if (!(a in q) && !refuses.has(a)) R[a] = Math.round(this.now()) + 105;
    return [q, liens];
  }
  /** Auteur réel d'un tweet selon X (oEmbed, public). null si X ne répond pas. */
  async auteur(lien) {
    const r = await this.essaie('auteur', 'https://publish.twitter.com/oembed?omit_script=1&url=' + encodeURIComponent(lien.split('?')[0]));
    return /\.com\/(\w+)/.exec(r?.author_url ?? '')?.[1].toLowerCase() ?? null;
  }
  fiche(mint) { return pool_officiel(mint); }
  async mentions(mint) {
    const r = await this.essaie('api_x', 'https://api.x.com/2/tweets/counts/recent?' + new URLSearchParams({query: `"${mint}"`, granularity: 'minute'}), {Authorization: 'Bearer ' + this.cle_x});
    if (!r) return null;
    const c = (r.data ?? []).map(d => d.tweet_count), s = v => v.reduce((a, b) => a + b, 0);
    return [s(c.slice(-10)), s(c.slice(-20, -10))];
  }
}
