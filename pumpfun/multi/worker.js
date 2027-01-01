// Robot FICTIF à trois règles sur Cloudflare. Traduction fidèle de robot_multi.py (règles : REGLES.md).
// Lit des prix publics. Ni portefeuille, ni clé, ni fonction d'envoi d'ordre.
// Adresses publiques, en lecture seule : /etat.json et /sante.
const SOL = 'So11111111111111111111111111111111111111112', J = 86400;
const CFG = {depart: 40, mise: 8, plancher: 28, places: {courte: 2, K: 1}, service: .005, glissement: .01, reseau_sol: .0005, retard: 3, attente: 60, pas: 10, scan: 60, pause: 3600,
  age_j: 30, mc: 9820, liq: 300, v24: 500, porteurs: 1000, top10: [3, 50], createur: 5};
const SORTIES = {I: [.20, -.10, 3600], R: [.20, -.10, 3600], K: [null, -.15, 14400]};
const DUREE = Infinity;                // demande de Saber (31/12/2026) : tourner sans date de fin
const REGION = 'oc';
const PALIERS = [[98240, .003], [49120, .0055], [19650, .0085], [9820, .0095], [4420, .01], [2460, .011], [1470, .0115], [420, .012], [0, .0125]];
const FRAIS = CFG.retard - .5;          // l'âge donné par le site est arrondi à la seconde : prix publié au moins 2,5 s après la décision
const frais = mc => PALIERS.find(p => mc >= p[0])[1];
const arr = (x, n) => Math.round(x * 10 ** n) / 10 ** n;
const som = L => L.reduce((a, b) => a + b, 0), moy = L => som(L) / L.length;

function achat(q, sol) {
  const net = (sol - CFG.reseau_sol) / (1 + frais(q.mc) + CFG.service);
  return net / (q.px * (1 + net / q.liq) * (1 + CFG.glissement));
}
function vente(q, k) {
  let b = k * q.px; b = b / (1 + b / q.liq) * (1 - CFG.glissement);
  return Math.max(0, b * (1 - frais(q.mc) - CFG.service) - CFG.reseau_sol);
}
function courts(q) {
  const r = [], pace = q.v60 / 12;
  if (q.v5 >= 5) {
    if (.03 <= q.c5 && q.c5 <= .15 && q.v5 >= 3 * pace && q.b5 >= 1.3 * Math.max(q.s5, 1)) r.push('I');
    if (-.30 <= q.c5 && q.c5 <= -.08 && q.v5 >= 2 * pace) r.push('R');
  }
  return r;
}
/** H : {heure: [plus haut, clôture, volume, relevés]} ; h : début de la dernière heure terminée */
export function sommet(H, h) {
  const x = H[h], av = [];
  for (let t = h - J; t < h; t += 3600) if ((H[t]?.[3] ?? 0) >= 20) av.push(H[t]);
  return !!x && x[3] >= 20 && av.length >= 22 && x[1] > Math.max(...av.map(a => a[0])) && x[2] >= 2 * som(av.map(a => a[2])) / av.length;
}
const socle = q => q.mc >= CFG.mc && q.liq >= CFG.liq && q.v24 >= CFG.v24 && q.age >= CFG.age_j * J;
const nombre = x => { if (x === null || x === undefined || x === '' || !Number.isFinite(+x)) throw Error('inconnu'); return +x; };
function fiche_ok(a, pool) {
  let n, t, d;
  try { n = Math.trunc(nombre(a.holders.count)); t = nombre(a.holders.distribution_percentage.top_10); d = nombre(a.developer_holding_percentage); }
  catch { return [false, 'porteurs inconnus']; }
  if (a.launchpad_details?.migrated_destination_pool_address !== pool) return [false, 'pool non officiel'];
  if (a.mint_authority !== 'no' || a.freeze_authority !== 'no') return [false, 'création ou gel possible'];
  if (n < CFG.porteurs) return [false, 'peu de porteurs'];
  if (t < CFG.top10[0] || t > CFG.top10[1]) return [false, 'répartition suspecte'];
  if (d > CFG.createur) return [false, 'créateur trop chargé'];
  return [true, 'ok'];
}
// ---- verdict ----
function marge(T, z) {
  const n = T.length, m = moy(T.map(t => t.net)), P = new Map();
  for (const t of T) { const j = Math.floor(t.t / J); P.set(j, (P.get(j) ?? 0) + t.net - m); }
  const g = P.size;
  if (g < 2) return [m, null, null];
  const e = Math.sqrt(som([...P.values()].map(x => x * x)) * g / (g - 1)) / n;
  return [m, m - z * e, m + z * e];
}
const separe = (tr, r) => [tr.filter(t => t.regle === r && !t.temoin).sort((a, b) => a.tx - b.tx), tr.filter(t => t.regle === r && t.temoin).map(t => t.net)];
export function bilan(tr, regle) {
  const [T, W] = separe(tr, regle);
  if (!T.length) return {n: 0, verdict: 'en test'};
  const [m, b, h] = marge(T, 1.96), h2 = marge(T, 2.8)[2], jours = new Set(T.map(t => Math.floor(t.t / J))).size;
  return {n: T.length, net: m, bas: b, haut: h, gagnants: T.filter(t => t.net > 0).length / T.length, temoin: W.length ? moy(W) : null, verdict: T.length >= 50 && jours >= 7 && h2 !== null && h2 < 0 ? 'rejetée' : 'en test'};
}
export function examen(tr, regle) {
  const [T, W] = separe(tr, regle);
  if (T.length < 100 || T.at(-1).tx - T[0].t < 14 * J) return null;
  const [m, b] = marge(T, 2.39), r = T.map(t => t.net).sort((a, c) => a - c), d = Math.floor(T.length / 2), N = T.map(t => t.net);
  return b !== null && b > 0 && moy(r.slice(0, -3)) > 0 && moy(N.slice(0, d)) > 0 && moy(N.slice(d)) > 0 && W.length > 0 && m > moy(W) ? 'retenue' : 'non retenue';
}

export const neuf = now => ({fictif: true, debut: now, cash: CFG.depart, pos: [], trades: [], courbe: [], pause: {}, verdict: {}, vus: {}, ok: {}, ordres: [], perdus: 0, bougie: {}, heures: {}, tour: 0, erreurs: 0, signaux: 0});
export class Robot {
  constructor(src, etat, choix, graines = []) {
    this.src = src; this.e = etat; this.choix = choix;
    etat.q ??= {}; etat.libre ??= 0; etat.prochain ??= 0; etat.decouv ??= 0; etat.n ??= -1;
    for (const m of graines) etat.vus[m] ??= src.now();
  }
  euro(q) { return q.solusd / this.e.eurusd; }
  valeur() { return this.e.cash + som(this.e.pos.filter(p => p.compte).map(p => p.val)); }
  rate(ou, x) { this.e.erreurs++; this.src.note(ou, x); }
  async maj(mints) {
    try { const r = await this.src.prix(mints); Object.assign(this.e.q, r); return r; }
    catch (x) { this.rate('prix', x); return null; }
  }
  autorises() {
    const e = this.e, t = this.src.now();
    return Object.entries(e.ok).filter(([m, o]) => o.ok && t - o.t < 2 * J && m in e.q && socle(e.q[m]) && e.q[m].pool === o.pool).map(x => x[0]);
  }
  /** au plus un appel GeckoTerminal par passage */
  async lent() {
    const e = this.e, t = this.src.now();
    try {
      if (t >= e.libre) {                                            // 1. fiche des jetons qui passent le socle, la moins récemment demandée d'abord
        const F = Object.keys(e.q).filter(m => socle(e.q[m]) && t - (e.ok[m]?.t ?? 0) > J);
        if (F.length) {
          const essai = m => e.ok[m]?.essai ?? 0, m = F.reduce((a, b) => essai(b) < essai(a) ? b : a), q = e.q[m];
          (e.ok[m] ??= {ok: false, pool: q.pool, t: 0}).essai = t;
          const [ok, why] = fiche_ok(await this.src.fiche(m), q.pool);
          e.ok[m] = {ok, pool: q.pool, t, essai: t, why, nom: q.nom}; return;
        }
      }
      if (t >= e.decouv) {                                           // 2. découverte
        e.decouv = t + 120; e.tour++;
        for (const m of await this.src.recherche(e.tour)) e.vus[m] = t;
        if (e.tour % 5 === 0 && t >= e.libre) for (const m of await this.src.page(e.tour / 5)) e.vus[m] = t;
      }
    } catch (x) { this.rate('lent', x); if (x.code === 429) e.libre = t + 20; }
  }
  /** bougies d'une heure construites avec nos propres relevés, un par minute */
  heures(R) {
    const e = this.e, t = this.src.now(), A = this.autorises(), c = [];
    for (const m of A) if (m in R) {
      const q = R[m], h = Math.floor(q.ts / 3600) * 3600, H = e.heures[m] ??= {}, x = H[h] ?? [0, 0, 0, 0];
      H[h] = [Math.max(x[0], q.px), q.px, q.v60, x[3] + 1];
    }
    for (const [m, H] of Object.entries(e.heures)) {
      for (const h of Object.keys(H)) if (t - h >= 27 * 3600) delete H[h];
      if (!Object.keys(H).length) delete e.heures[m];
    }
    const h = Math.floor(t / 3600) * 3600 - 3600;
    if (60 <= t % 3600 && t % 3600 < 1500) for (const m of A) if (m in R && (e.bougie[m] ?? 0) < h) {
      e.bougie[m] = h;
      if (sommet(e.heures[m] ?? {}, h)) c.push([m, 'K']);
    }
    return c;
  }
  async entre(cand) {
    const e = this.e, t0 = this.src.now(), aut = this.autorises(), prises = [];
    for (const [m, r] of cand) {
      if ((e.pause[m + r] ?? 0) > t0 || [...e.pos, ...e.ordres].some(p => p.mint === m && p.regle === r && !p.temoin)) continue;
      const autres = aut.filter(x => x !== m); prises.push([m, r, false]);
      if (autres.length) prises.push([this.choix(autres), r, true]);
    }
    if (!prises.length) return;
    for (const [mint, regle, temoin] of prises) e.ordres.push({mint, regle, temoin, t: t0});
    await this.src.sleep(CFG.retard);
    this.remplit(await this.maj([...new Set(prises.map(p => p[0]))]) ?? {});
  }
  /** un ordre n'est servi qu'à un prix plus récent que sa décision ; abandonné après 60 s */
  remplit(R) {
    const e = this.e;
    for (const o of [...e.ordres]) {
      const {mint: m, regle: r, temoin: w} = o, q = R[m], t = this.src.now(), ote = () => e.ordres.splice(e.ordres.indexOf(o), 1);
      if (!q || q.ts < o.t + FRAIS) { if (t - o.t > CFG.attente) { ote(); e.perdus++; } continue; }
      ote();
      if (q.liq < CFG.liq) continue;
      const C = e.pos.filter(p => p.compte), g = r === 'K' ? 'K' : 'courte';
      const c = !w && !['rejetée', 'non retenue'].includes(e.verdict[r]) && e.cash >= CFG.mise && this.valeur() > CFG.plancher
        && C.filter(p => (p.regle === 'K' ? 'K' : 'courte') === g).length < CFG.places[g] && C.every(p => p.mint !== m);
      const k = achat(q, CFG.mise / this.euro(q));
      if (c) e.cash -= CFG.mise;
      if (!w) { e.signaux++; e.pause[m + r] = t + SORTIES[r][2] + CFG.pause; }
      e.pos.push({mint: m, nom: q.nom, regle: r, temoin: w, compte: c, t, re: arr(t - o.t, 1), px: q.px, k, val: vente(q, k) * this.euro(q), der: t});
    }
  }
  async sorties(R) {
    const e = this.e, now = this.src.now(), fin = [];
    for (const p of e.pos) {
      const [tp, sl, mx] = SORTIES[p.regle], q = R[p.mint];
      if (!q) { if (now - p.der > 600) { p.fin = 'disparu'; p.tf = now; fin.push(p); } continue; }
      if (p.fin) continue;                                           // vente déjà décidée, en attente d'un prix récent
      p.der = now; p.val = vente(q, p.k) * this.euro(q); const g = q.px / p.px - 1;
      if (tp !== null && g >= tp) p.fin = 'objectif';
      else if (g <= sl) p.fin = 'stop';
      else if (now - p.t >= mx) p.fin = 'temps';
      else continue;
      p.tf = now; fin.push(p);
    }
    if (fin.length) {
      await this.src.sleep(CFG.retard);
      const x = await this.maj([...new Set(fin.map(p => p.mint))]);
      if (!x) return;
      R = {...R, ...x};
    }
    let clos = 0;
    for (const p of e.pos.filter(p => p.fin)) {
      const q = R[p.mint], why = p.fin;
      if (why !== 'disparu' && (!q || q.ts < p.tf + FRAIS)) continue;
      clos++;
      const v = q ? vente(q, p.k) * this.euro(q) : 0, t = this.src.now();
      if (p.compte) e.cash += v;
      e.trades.push({mint: p.mint, nom: p.nom, regle: p.regle, temoin: p.temoin, compte: p.compte, t: Math.round(p.t), tx: Math.round(t), px: p.px, pxs: q ? q.px : 0, net: arr(v / CFG.mise - 1, 5), re: p.re, rs: arr(t - p.tf, 1), why});
      if (!p.temoin) e.pause[p.mint + p.regle] = t + CFG.pause;
      e.pos.splice(e.pos.indexOf(p), 1);
    }
    if (!clos) return;
    for (const r of Object.keys(SORTIES)) if (!(r in e.verdict)) {
      if (bilan(e.trades, r).verdict === 'rejetée') e.verdict[r] = 'rejetée';
      else { const x = examen(e.trades, r); if (x) e.verdict[r] = x; }
    }
  }
  async passage() {
    const e = this.e, t = this.src.now();
    if (t - (e.eur_t ?? 0) > 3600) try { e.eurusd = await this.src.eur(); e.eur_t = t; } catch (x) { this.rate('eur', x); }
    if (!e.eurusd) return;
    const scan = t >= e.prochain, P = [...e.pos, ...e.ordres].map(p => p.mint);
    let suivis = [...new Set(P)];
    if (scan) {
      for (const [m, v] of Object.entries(e.vus)) if (!(t - v < 3 * J || (m in e.q && socle(e.q[m])) || e.ok[m]?.ok)) delete e.vus[m];
      e.prochain = t + CFG.scan; e.n++;
      const V = Object.keys(e.vus).sort(), k = (e.n * 60) % Math.max(V.length, 1);
      suivis = [...new Set([...V.slice(k, k + 60), ...V.filter(m => e.ok[m]?.ok || (m in e.q && e.q[m].mc >= CFG.mc && e.q[m].age >= CFG.age_j * J)), ...P])];
    }
    if (suivis.length) {
      const R = await this.maj(suivis);
      if (R) {
        await this.sorties(R); this.remplit(R);
        if (scan) await this.entre(this.autorises().filter(m => m in R).flatMap(m => courts(R[m]).map(r => [m, r])).concat(this.heures(R)));
      }
    }
    await this.lent();
    if (scan && (!e.courbe.length || t - e.courbe.at(-1)[0] >= 300)) e.courbe.push([Math.round(t), arr(this.valeur(), 3)]);
    e.maj = this.src.now();
    for (const [k, v] of Object.entries(e.pause)) if (v <= e.maj) delete e.pause[k];
  }
}

// ---- sources publiques ----
const G = 'https://api.geckoterminal.com/api/v2/networks/solana/';
const PAGES = [1, 2, 3, 4, 5, 6, 7].map(i => `dexes/pumpswap/pools?sort=h24_volume_usd_desc&page=${i}`).concat([1, 2, 3].map(i => `trending_pools?page=${i}`));
const RECH = ['search?q=pumpswap', 'search?q=pump%20SOL', 'search?q=pumpfun'];
const AGES = new WeakMap();
/** fetch limité à 12 s ; le minuteur est arrêté après lecture, sinon il garde l'objet Cloudflare éveillé (et compté) jusqu'à son terme */
async function lisG(u, o) {
  const a = new AbortController(), m = setTimeout(() => a.abort(), 12000);
  try { const r = await fetch(u, {...o, signal: a.signal}), b = await r.text(); return new Response(b || null, {status: r.status, headers: r.headers}); }
  finally { clearTimeout(m); }
}
class Direct {
  constructor(e) { this.e = e; e.journal ??= []; e.reseau ??= {}; }
  now() { return Date.now() / 1000; }
  sleep(s) { return new Promise(f => setTimeout(f, Math.max(0, s) * 1000)); }
  note(ou, x) { this.e.journal.push([Math.round(this.now()), ou, String(x?.message ?? x).slice(0, 120)]); this.e.journal = this.e.journal.slice(-40); }
  async lire(u) {
    const h = new URL(u).hostname, c = this.e.reseau[h] ??= [0, 0]; c[0]++;         // [appels, refus]
    const r = await lisG(u, {headers: {'User-Agent': 'paper-trading-client', Accept: 'application/json'}});
    if (!r.ok) { c[1]++; await r.body?.cancel(); throw Object.assign(Error('HTTP ' + r.status + ' ' + h), {code: r.status}); }
    const j = await r.json();
    if (j && typeof j === 'object') AGES.set(j, +(r.headers.get('Age') ?? (r.headers.get('cf-cache-status') === 'HIT' ? 30 : 0)));          // âge de la réponse gardée en cache par le site
    return j;
  }
  async eur() {
    try { return (await this.lire('https://query1.finance.yahoo.com/v8/finance/chart/EURUSD=X?range=1d&interval=1d')).chart.result[0].meta.regularMarketPrice; }
    catch (x) { this.note('eur yahoo', x); return (await this.lire('https://open.er-api.com/v6/latest/EUR')).rates.USD; }
  }
  async prix(mints) {
    const out = {}, lots = [];
    for (let i = 0; i < mints.length; i += 30) lots.push(this.lire('https://api.dexscreener.com/tokens/v1/solana/' + mints.slice(i, i + 30).join(',')).then(L => { const ts = this.now() - (AGES.get(L) || 0); return L.map(p => [p, ts]); }));
    for (const [p, ts] of (await Promise.all(lots)).flat()) {
      if (p.dexId !== 'pumpswap' || p.quoteToken.address !== SOL || !p.liquidity || !p.priceUsd) continue;
      const a = p.baseToken.address, l = +(p.liquidity.quote || 0), n = +p.priceNative;
      if (!(n > 0) || !(l > 0) || (a in out && out[a].liq >= l)) continue;
      const su = +p.priceUsd / n, v = p.volume ?? {}, x = p.txns?.m5 ?? {};
      out[a] = {nom: (p.baseToken.symbol ?? '?').slice(0, 20), pool: p.pairAddress, px: n, liq: l, solusd: su, mc: +(p.marketCap || 0) / su, v5: (v.m5 ?? 0) / su, v60: (v.h1 ?? 0) / su, v24: (v.h24 ?? 0) / su,
        b5: x.buys ?? 0, s5: x.sells ?? 0, c5: (p.priceChange?.m5 ?? 0) / 100, ts, age: p.pairCreatedAt ? this.now() - p.pairCreatedAt / 1000 : 0};
    }
    return out;
  }
  async page(i) { return (await this.lire(G + PAGES[i % PAGES.length])).data.map(p => p.relationships.base_token.data.id.replace(/^solana_/, '')); }
  async recherche(i) { return ((await this.lire('https://api.dexscreener.com/latest/dex/' + RECH[i % 3])).pairs ?? []).filter(p => p.chainId === 'solana').map(p => p.baseToken.address); }
  async fiche(m) { return (await this.lire(G + `tokens/${m}/info`)).data.attributes; }
}
const GRAINES = ['5GefefPX1mDs6ZJB1apYmz6fCTCiNJpHturZ9bvFpump', '5UUH9RTDiSpq6HKS6bp4NdU9PNJpXRXuiw6ShBTBhgH2', '69LjZUUzxj3Cb3Fxeo1X4QpYEQTboApkhXTysPpbpump', '6NwarBvDkXhByqVp2Qkq5i9XbtA2B3Bwe8SWGu9vpump', '6nR8wBnfsmXfcdDr1hovJKjvFQxNSidN6XFyfAFZpump', '739dnZEG4yaBWFsY8L8ZwrfhGG6dhtCSercW8Umspump', '8J69rbLTzWWgUJziFY8jeu5tDwEPBwUz4pKBMr5rpump', '9Pfync3ejPC9eHqVzq3nYQJAhyhjqpnB9UsaSfLxpump', '9cRCn9rGT8V2imeM2BaKs13yhMEais3ruM3rPvTGpump', 'A13oRB9FFaiUjfi6LdCg6p9ka1u8SfGkUFs4SKvPpump', 'Ai66LHZG9MCzg1WKdawwqduVAXpNDUuV8M3uyq5ppump', 'Am8iBffqgaedfdK5XhtorbcRrKzwH9nyL3ySikQfpump', 'BCdwQBAn8dYB5YjTsoB6TdHAWokxv28k2oZUodERpump', 'BsbsB3WLq7vbY5En3MBCAsTrcwaCxNKY2Mp5pGuLpump', 'CSRRgTwf9o5KLgguS2M16aEAhV5PUUzfshrAAQ8opump', 'CTPoyCwkjMvoJwU4xvZZqoD8tiYk6yDchySiN5gGpump', 'Ce2gx9KGXJ6C9Mp5b5x1sn9Mg87JwEbrQby4Zqo3pump', 'Cm6fNnMk7NfzStP9CZpsQA2v3jjzbcYGAxdJySmHpump', 'DLGRpmkMGr7J4KD1xR5x2XjaGeQH64PLFQkyxNNSpump', 'EN2nnxrg8uUi6x2sJkzNPd2eT6rB9rdSoQNNaENA4RZA', 'Eg2ymQ2aQqjMcibnmTt8erC6Tvk9PVpJZCxvVPJz2agu', 'EpXtn6xGoZ4Y45vRjiDUHSCGbBoJD5FaEqZbF98YswH1', 'FeMbDoX7R1Psc4GEcvJdsbNbZA3bfztcyDCatJVJpump', 'Ge87EtsjwRQbHaqQmKRno69RFTwh9bfSsm99XNxTpump', 'GkyPYa7NnCFbduLknCfBfP7p8564X1VZhwZYJ6CZpump', 'H74CYmXgMkYHYuSRsZt6RJb4NYp2u72Vw8BS5huApump', 'HKZDfZnkHZxd9agRDNPyDv4iT6LmAurJnpRtj9wpump', 'J8PSdNP3QewKq2Z1JJJFDMaqF7KcaiJhR7gbr5KZpump', 'MukLDtJ8Cx9DxLbeyLRSWPSposTMWuwHANbuaudpump', 'XkeTXo1125vz5H9svJpGiw4JvLbN8VmMu9cmMvspump'];

export class RobotMulti {
  constructor(ctx) {
    this.ctx = ctx; const s = this.sql = ctx.storage.sql;
    s.exec('CREATE TABLE IF NOT EXISTS etat(id INTEGER PRIMARY KEY, j TEXT)');
    s.exec('CREATE TABLE IF NOT EXISTS trades(id INTEGER PRIMARY KEY, j TEXT)');
    s.exec('CREATE TABLE IF NOT EXISTS courbe(t INTEGER PRIMARY KEY, v REAL)');
    const l = [...s.exec('SELECT j FROM etat WHERE id=1')], e = this.e = l.length ? JSON.parse(l[0].j) : neuf(Date.now() / 1000);
    e.trades = [...s.exec('SELECT j FROM trades ORDER BY id')].map(x => JSON.parse(x.j));
    e.courbe = [...s.exec('SELECT t,v FROM courbe ORDER BY t')].map(x => [x.t, x.v]);
    this.nt = e.trades.length; this.nc = e.courbe.length;
    this.robot = new Robot(new Direct(e), e, L => L[Math.floor(Math.random() * L.length)], l.length ? [] : GRAINES);
  }
  sauve() {
    const e = this.e;
    for (const [m, q] of Object.entries(e.q)) if (!(q.mc >= CFG.mc && q.age >= CFG.age_j * J)) delete e.q[m];   // sans effet sur les décisions
    const {trades, courbe, ...reste} = e;
    this.ctx.storage.transactionSync(() => {
      for (const t of trades.slice(this.nt)) this.sql.exec('INSERT INTO trades(j) VALUES(?)', JSON.stringify(t));
      for (const [t, v] of courbe.slice(this.nc)) this.sql.exec('INSERT OR REPLACE INTO courbe VALUES(?,?)', t, v);
      this.sql.exec('INSERT OR REPLACE INTO etat VALUES(1,?)', JSON.stringify(reste));
    });
    this.nt = trades.length; this.nc = courbe.length;
  }
  fini() { return Date.now() / 1000 - this.e.debut > DUREE; }
  async alarm() {
    if (this.fini()) return;
    const t = Date.now(); this.occupe = true;
    try { await this.robot.passage(); } catch (x) { this.robot.rate('passage', x); }
    try { this.sauve(); } finally { this.occupe = false; await this.ctx.storage.setAlarm(Math.max(Date.now() + 500, t + CFG.pas * 1000)); }
  }
  async fetch(req) {
    if (!this.fini() && !this.occupe && (await this.ctx.storage.getAlarm() ?? 0) < Date.now() - 60000) await this.ctx.storage.setAlarm(Date.now() + 100);
    const {vus, pause, q, bougie, heures, journal, ...r} = this.e, a = this.robot.autorises();
    r.valeur = arr(this.robot.valeur(), 3); r.autorises = a.map(m => q[m].nom); r.fini = this.fini();
    r.bilan = Object.fromEntries(Object.keys(SORTIES).map(k => [k, {...bilan(r.trades, k), ...(k in r.verdict ? {verdict: r.verdict[k]} : {})}]));
    if (new URL(req.url).pathname === '/sante') { r.trades = r.trades.length; delete r.courbe; r.journal = journal; r.suivis = Object.keys(vus).length; r.heures = Object.fromEntries(Object.entries(heures ?? {}).map(([m, H]) => [q[m]?.nom ?? m, Object.keys(H).length])); }
    return Response.json(r, {headers: {'Access-Control-Allow-Origin': '*', 'Cache-Control': 'no-store'}});
  }
}
const robot = env => env.ROBOT.get(env.ROBOT.idFromName('compte'), {locationHint: REGION});
export default {
  async fetch(req, env) {
    if (req.method !== 'GET' || !['/etat.json', '/sante'].includes(new URL(req.url).pathname)) return new Response('Introuvable', {status: 404});
    return robot(env).fetch(req);
  },
  async scheduled(_, env) { await (await robot(env).fetch('https://robot/sante')).text(); },     // veilleur
};
