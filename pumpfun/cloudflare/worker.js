// Robot FICTIF Pump.fun sur Cloudflare. Traduction fidèle de pumpfun/robot.py (mêmes règles, frais et retards).
// Seule différence, voulue : un ordre n'est servi qu'à un prix relevé APRÈS la décision (DexScreener garde ses réponses jusqu'à 30 s).
// Lit des prix publics. Ni portefeuille, ni clé, ni fonction d'envoi d'ordre.
// Adresses publiques, en lecture seule : /etat.json (même format que robot.py) et /sante.
const SOL = 'So11111111111111111111111111111111111111112';
const CFG = {depart: 40, mise: 8, max_pos: 3, plancher: 28, compte: 'D-S1', service: .005, glissement: .01, reseau_sol: .0005, retard: 3, pas_sortie: 10, pas_scan: 60, pause: 3600};
const SORTIES = {S1: [.20, -.10, 900], S2: [.50, -.20, 3600]};
const DUREE = Infinity;            // sans date de fin (demande de Saber, 31/12/2026)
const frais = mc => mc < 420 ? .0125 : .012;
const arr = (x, n) => Math.round(x * 10 ** n) / 10 ** n;

function signaux(q, tirage) {
  if (q.liq < 50 || q.v5 < 20 || q.b5 + q.s5 < 30) return [];
  const r = [];
  if (.1 <= q.c5 && q.c5 <= .6 && q.b5 >= 1.3 * Math.max(q.s5, 1) && q.v5 >= 1.5 * q.v60 / 12) r.push('A');
  if (q.c60 >= .5 && -.35 <= q.c5 && q.c5 <= -.1) r.push('B');
  if (300 <= q.age && q.age <= 1800 && q.b5 >= q.s5 && q.c5 > 0) r.push('C');
  if (q.age > 86400 && q.liq >= 200 && .05 <= q.c60 && q.c60 <= .25 && .01 <= q.c5 && q.c5 <= .1) r.push('D');
  if (tirage < 1 / 100) r.push('E');
  return r;
}
// exécution : frais du pool, frais du service, réseau, impact sur le pool, glissement
function achat(q, sol) {
  const net = (sol - CFG.reseau_sol) / (1 + frais(q.mc) + CFG.service);
  return net / (q.px * (1 + net / q.liq) * (1 + CFG.glissement));
}
function vente(q, k) {
  let b = k * q.px; b = b / (1 + b / q.liq) * (1 - CFG.glissement);
  return Math.max(0, b * (1 - frais(q.mc) - CFG.service) - CFG.reseau_sol);
}
export const neuf = now => ({fictif: true, config: CFG, debut: now, cash: CFG.depart, pos: [], trades: [], courbe: [], pause: {}, scans: 0, candidats: 0, erreurs: 0});

export class Robot {
  constructor(src, etat, tirage) { this.src = src; this.e = etat; this.tirage = tirage; }
  euro(q) { return q.solusd / this.e.eurusd; }          // euros pour 1 SOL
  valeur() { return this.e.cash + this.e.pos.filter(p => p.compte).reduce((s, p) => s + (p.val ?? p.mise), 0); }
  async maj(mints) {
    try { return await this.src.prix(mints); }
    catch (x) { this.e.erreurs++; this.src.note('prix', x); return null; }
  }
  /** Ordre décidé à t0. En direct, il est mis en attente et le robot se rendort : attendre éveillé épuise l'hébergement gratuit. */
  async execute(a) {
    if (this.src.patient) { this.e.attente = {...a, bons: {}}; return; }
    await this.src.sleep(CFG.retard);                    // le retard d'un vrai ordre
    this.sert(a, await this.maj(a.mints));
  }
  /** Un relevé pour l'ordre en attente. Vrai quand il est servi, ou abandonné après 40 s. */
  async sonde() {
    const a = this.e.attente;
    for (const [m, q] of Object.entries(await this.maj(a.mints.filter(m => !(m in a.bons))) ?? {})) if (q.ts >= a.t0 + CFG.retard - .5) a.bons[m] = q;    // l'âge est donné à la seconde près
    if (!a.mints.every(m => m in a.bons) && this.src.now() - a.t0 <= 40) return false;
    delete this.e.attente;
    this.sert(a, a.bons);
    return true;
  }
  sert(a, r) { if (a.quoi === 'achat') this.achete(a, r ?? {}); else if (r) this.vend(a, r); }
  async scan() {
    const e = this.e, m = await this.src.decouvre();
    const r = m.length ? await this.maj(m) : {};
    e.scans++;
    const cand = [];
    for (const [a, q] of Object.entries(r ?? {}))
      for (const k of signaux(q, this.tirage()))
        for (const x of Object.keys(SORTIES))
          if ((e.pause[`${a}|${k}-${x}`] ?? 0) <= this.src.now()) cand.push([a, `${k}-${x}`, q.px]);
    if (!cand.length) return;
    e.candidats += cand.length;
    const t0 = this.src.now();
    await this.execute({quoi: 'achat', liste: cand, mints: [...new Set(cand.map(c => c[0]))], t0});
  }
  achete({liste, t0}, r) {
    const e = this.e;
    for (const [a, strat, vu] of liste) {
      const q = r[a];
      if (!q || q.liq < 50) continue;
      const now = this.src.now(), c = strat === CFG.compte && e.cash >= CFG.mise && this.valeur() > CFG.plancher
        && e.pos.filter(p => p.compte).length < CFG.max_pos && !e.pos.some(p => p.compte && p.mint === a);
      const k = achat(q, CFG.mise / this.euro(q));
      if (c) e.cash -= CFG.mise;
      e.pos.push({mint: a, nom: q.nom, strat, compte: c, t: now, px: q.px, vu, k, mise: CFG.mise, val: vente(q, k) * this.euro(q), der: now, re: arr(now - t0, 1)});
      e.pause[`${a}|${strat}`] = now + SORTIES[strat.slice(-2)][2] + CFG.pause;
    }
  }
  async sorties() {
    const e = this.e;
    if (!e.pos.length) return;
    const r = await this.maj([...new Set(e.pos.map(p => p.mint))]);
    if (!r) return;
    const now = this.src.now(), fin = [];
    for (const p of e.pos) {
      const [tp, sl, mx] = SORTIES[p.strat.slice(-2)], q = r[p.mint];
      if (!q) { if (now - p.der > 600) fin.push([p, 'disparu']); continue; }
      const deja = this.src.patient && p.fin;            // vente décidée mais pas encore servie : on ne change pas d'avis
      p.der = now; p.val = vente(q, p.k) * this.euro(q); const g = q.px / p.px - 1; p.var = g;
      if (deja) fin.push([p, deja]);
      else if (q.liq < 5) fin.push([p, 'pool vidé']);         // liquidité retirée : le prix affiché ne veut plus rien dire
      else if (g >= tp) fin.push([p, 'objectif']);
      else if (g <= sl) fin.push([p, 'stop']);
      else if (now - p.t >= mx) fin.push([p, 'temps']);
    }
    if (!fin.length) return;
    for (const [p, why] of fin) { p.fin = why; p.tf ??= now; }
    await this.execute({quoi: 'vente', liste: fin.map(([p, why]) => [e.pos.indexOf(p), why]), mints: [...new Set(fin.map(f => f[0].mint))], t0: now});
  }
  vend({liste}, r) {
    const e = this.e;                                    // les positions ne bougent pas pendant l'attente : leur rang suffit
    for (const [p, why] of liste.map(([i, why]) => [e.pos[i], why])) {
      const q = r[p.mint];
      if (!q && why !== 'disparu') continue;
      const v = q ? vente(q, p.k) * this.euro(q) : 0;
      if (p.compte) e.cash += v;
      e.trades.push({mint: p.mint, nom: p.nom, strat: p.strat, compte: p.compte, t: p.t, tx: this.src.now(), px: p.px, pxs: q ? q.px : 0, mise: p.mise, recu: arr(v, 4), net: arr(v / p.mise - 1, 5), re: p.re, rs: arr(this.src.now() - p.tf, 1), why});
      e.pos.splice(e.pos.indexOf(p), 1);
    }
  }
  /** Un passage : scan chaque minute, sorties toutes les 10 s. */
  async pas() {
    const e = this.e, t = this.src.now();
    if (e.attente) {
      const achat = e.attente.quoi === 'achat', servi = await this.sonde();
      e.maj = this.src.now();
      if (!servi) return;
      if (achat) { e.courbe.push([Math.round(e.maj), arr(this.valeur(), 3)]); await this.sorties(); }
      return this.finit();
    }
    e.t_pas = t;
    if (t >= (e.prochain ?? 0)) {
      if (t - (e.eur_t ?? 0) > 3600) try { e.eurusd = await this.src.eur(); e.eur_t = t; } catch (x) { this.src.note('eur', x); }
      e.prochain = t + CFG.pas_scan;
      if (e.eurusd) await this.scan();
      if (e.attente) return this.finit();                // la suite du passage vient après l'ordre
      e.courbe.push([Math.round(this.src.now()), arr(this.valeur(), 3)]);
    } else await this.src.rattrape?.();
    await this.sorties();
    this.finit();
  }
  /** Secondes avant le prochain réveil. */
  delai() {
    const e = this.e, t = this.src.now();
    if (e.attente) return t < e.attente.t0 + CFG.retard ? e.attente.t0 + CFG.retard - t : 5;
    return Math.max(.5, (e.t_pas ?? t) + CFG.pas_sortie - t);
  }
  finit() {
    const e = this.e; e.maj = this.src.now();
    for (const [k, v] of Object.entries(e.pause)) if (v <= e.maj) delete e.pause[k];
  }
}

const PAGES = ['new_pools?page=1', 'dexes/pumpswap/pools?sort=h24_volume_usd_desc&page=1', 'trending_pools?page=1', 'dexes/pumpswap/pools?sort=h24_tx_count_desc&page=1', 'new_pools?page=2', 'dexes/pumpswap/pools?sort=h24_volume_usd_desc&page=2', 'trending_pools?page=2', 'dexes/pumpswap/pools?sort=h24_tx_count_desc&page=2', 'dexes/pumpswap/pools?sort=h24_volume_usd_desc&page=3'];
const LISTES = ['token-profiles/latest/v1', 'token-boosts/latest/v1', 'token-boosts/top/v1', 'latest/dex/search?q=pumpswap', 'latest/dex/search?q=pump%20SOL', 'latest/dex/search?q=pumpfun'];
const AGES = new WeakMap();              // âge d'une réponse gardée en mémoire par le site
async function lire(u, e) {
  const h = new URL(u).hostname.split('.').at(-2), c = (e.reseau ??= {})[h] ??= [0, 0];      // [appels, refus]
  c[0]++;
  const stop = new AbortController(), minuterie = setTimeout(() => stop.abort(), 12000);     // AbortSignal.timeout garderait l'objet éveillé, donc compté, 12 s après chaque réponse
  try {
  const r = await fetch(u, {headers: {'User-Agent': 'paper-trading-client', Accept: 'application/json'}, signal: stop.signal});
  if (!r.ok) { c[1]++; await r.body?.cancel(); throw new Error('HTTP ' + r.status + ' ' + new URL(u).hostname); }
  const j = await r.json();
  if (j && typeof j === 'object') AGES.set(j, +(r.headers.get('Age') ?? (r.headers.get('cf-cache-status') === 'HIT' ? 30 : 0)));
  return j;
  } finally { clearTimeout(minuterie); }
}
class Direct {
  patient = true;
  constructor(e) { this.e = e; e.vus ??= {}; e.tour ??= 0; e.n ??= 0; e.journal ??= []; }
  now() { return Date.now() / 1000; }
  sleep(s) { return new Promise(f => setTimeout(f, Math.max(0, s) * 1000)); }
  note(ou, x) { this.e.journal.push([Math.round(this.now()), ou, String(x?.message ?? x).slice(0, 120)]); this.e.journal = this.e.journal.slice(-40); }
  async eur() {
    try { return (await lire('https://query1.finance.yahoo.com/v8/finance/chart/EURUSD=X?range=1d&interval=1d', this.e)).chart.result[0].meta.regularMarketPrice; }
    catch (x) { this.note('eur yahoo', x); return (await lire('https://open.er-api.com/v6/latest/EUR', this.e)).rates.USD; }
  }
  /** Une page GeckoTerminal par minute. Refusée (limite gratuite), elle est redemandée au passage suivant, 10 s plus tard. */
  async gecko() {
    const e = this.e, u = PAGES[e.tour % PAGES.length];
    try {
      for (const p of (await lire('https://api.geckoterminal.com/api/v2/networks/solana/' + u, e)).data) e.vus[p.relationships.base_token.data.id.replace(/^solana_/, '')] = Math.round(this.now());
      e.tour++; e.a_refaire = false;
    } catch (x) { e.a_refaire = true; this.note('decouverte', x); }
  }
  async rattrape() { if (this.e.a_refaire) await this.gecko(); }
  async decouvre() {
    const e = this.e;
    await this.gecko();
    e.n++;
    for (const l of e.n % 2 ? LISTES.slice(0, 2) : [LISTES[2], LISTES[3 + Math.floor(e.n / 2) % 3]])
      try {
        const r = await lire('https://api.dexscreener.com/' + l, e);
        for (const p of Array.isArray(r) ? r : r.pairs ?? []) if (p.chainId === 'solana') e.vus[p.tokenAddress || p.baseToken.address] = Math.round(this.now());
      } catch (x) { this.note('decouverte', x); }
    for (const [m, t] of Object.entries(e.vus)) if (this.now() - t >= 2400 || m === SOL) delete e.vus[m];
    return Object.keys(e.vus);
  }
  async prix(mints) {
    const out = {};
    for (let i = 0; i < mints.length; i += 30) {
      const L = await lire('https://api.dexscreener.com/tokens/v1/solana/' + mints.slice(i, i + 30).join(','), this.e), ts = this.now() - (AGES.get(L) ?? 0);
      for (const p of L) {
        if (p.dexId !== 'pumpswap' || p.quoteToken.address !== SOL || !p.liquidity) continue;
        const a = p.baseToken.address, l = +(p.liquidity.quote || 0), n = +p.priceNative;
        if ((a in out && out[a].liq >= l) || !(n > 0) || !(l > 0)) continue;
        const su = +p.priceUsd / n;
        out[a] = {nom: (p.baseToken.symbol ?? '?').slice(0, 20), px: n, liq: l, solusd: su, ts, mc: +(p.marketCap || p.fdv || 0) / su,
          v5: (p.volume.m5 ?? 0) / su, v60: (p.volume.h1 ?? 0) / su, b5: p.txns.m5.buys, s5: p.txns.m5.sells,
          c5: (p.priceChange?.m5 ?? 0) / 100, c60: (p.priceChange?.h1 ?? 0) / 100,
          age: p.pairCreatedAt ? this.now() - p.pairCreatedAt / 1000 : 1e9};
      }
    }
    return out;
  }
}

import {prepare, historique, coupure} from './historique.js';
export class RobotFictif {
  constructor(ctx) {
    this.ctx = ctx; const s = this.sql = ctx.storage.sql;
    s.exec('CREATE TABLE IF NOT EXISTS etat(id INTEGER PRIMARY KEY, j TEXT)');
    s.exec('CREATE TABLE IF NOT EXISTS trades(id INTEGER PRIMARY KEY, j TEXT)');
    s.exec('CREATE TABLE IF NOT EXISTS courbe(t INTEGER PRIMARY KEY, v REAL)'); prepare(s);
    const l = [...s.exec('SELECT j FROM etat WHERE id=1')];
    this.e = l.length ? JSON.parse(l[0].j) : neuf(Date.now() / 1000);
    this.e.trades = []; this.e.courbe = [];              // seulement les nouveaux, écrits à chaque passage
    this.robot = new Robot(new Direct(this.e), this.e, Math.random);
  }
  sauve() {
    const {trades, courbe, ...reste} = this.e;
    this.ctx.storage.transactionSync(() => {
      for (const t of trades) this.sql.exec('INSERT INTO trades(j) VALUES(?)', JSON.stringify(t));
      for (const [t, v] of courbe) this.sql.exec('INSERT OR REPLACE INTO courbe VALUES(?,?)', t, v);
      this.sql.exec('INSERT OR REPLACE INTO etat VALUES(1,?)', JSON.stringify(reste));
    });
    this.e.trades.length = 0; this.e.courbe.length = 0;
  }
  fini() { return Date.now() / 1000 - this.e.debut > DUREE; }
  async efface() { this.mort = true; await this.ctx.storage.deleteAlarm(); await this.ctx.storage.deleteAll(); return new Response('efface'); }
  async reveil() { if (!this.fini() && (await this.ctx.storage.getAlarm() ?? 0) < Date.now() - 60000 && !this.occupe) await this.ctx.storage.setAlarm(Date.now() + 100); }
  async alarm() {
    if (this.mort || this.fini()) return;
    this.occupe = true;
    if (coupure(this.e, Date.now() / 1000)) delete this.e.attente;    // un ordre décidé avant la coupure n'est pas servi des heures après
    try { await this.robot.pas(); } catch (x) { this.e.erreurs++; this.robot.src.note('passage', x); }
    try { this.sauve(); } finally { this.occupe = false; await this.ctx.storage.setAlarm(Date.now() + this.robot.delai() * 1000); }
  }
  async fetch(req) {
    const u = new URL(req.url);
    if (u.pathname === '/efface') return this.efface();   // jamais accessible de l'extérieur, voir plus bas
    await this.reveil();
    if (u.pathname === '/veille') return new Response('ok');      // veilleur : ne lit pas l'historique
    const h = {'Access-Control-Allow-Origin': '*', 'Cache-Control': 'no-store', 'Content-Type': 'application/json; charset=utf-8'};
    if (u.pathname === '/sante') {
      const {vus, pause, pos, trades, courbe, config, attente, ...r} = this.e;
      return Response.json({...r, suivis: Object.keys(vus ?? {}).length, positions: pos.length, trades: this.sql.exec('SELECT max(id) n FROM trades').one().n ?? 0, fini: this.fini()}, {headers: h});
    }
    const {vus, pause, journal, attente, ...r} = this.e;
    r.trades = historique(this.sql, 'trades', 'id', 'id,j', x => JSON.parse(x.j)).concat(this.e.trades);
    r.courbe = historique(this.sql, 'courbe', 't', 't,v', x => [x.t, x.v]).slice(-3000).concat(this.e.courbe);
    return new Response(JSON.stringify(r), {headers: h});
  }
}
// Les sources gratuites limitent les appels par adresse, partagée entre clients de Cloudflare.
// Essai du 30/12/2026, 250 s, refus DexScreener : oc 0 %, eeur 15 %, enam 54 %, weur 68 %. Région choisie sur ces refus, pas sur les gains.
const REGIONS = ['oc'];
const PERIMES = [];                    // noms d'objets à effacer au prochain passage du veilleur
const robot = (env, r) => env.ROBOT.get(env.ROBOT.idFromName('compte2-' + r), {locationHint: r});
export default {
  async fetch(req, env) {
    const u = new URL(req.url), r = u.searchParams.get('region') ?? REGIONS[0];
    if (req.method !== 'GET' || !['/etat.json', '/sante'].includes(u.pathname) || !REGIONS.includes(r)) return new Response('Introuvable', {status: 404});
    return robot(env, r).fetch(req);
  },
  // veilleur : relance le robot s'il s'est arrêté, efface les essais périmés
  async scheduled(_, env) {
    for (const r of REGIONS) await (await robot(env, r).fetch('https://robot/veille')).text();
    for (const n of PERIMES) await (await env.ROBOT.get(env.ROBOT.idFromName(n)).fetch('https://robot/efface')).text();
  },
};
