// Hébergement Cloudflare du copieur FICTIF. Un réveil toutes les 3 s, sans attente éveillée. /helius : webhook, fermé tant que HELIUS_SECRET n'existe pas.
import {Copieur, neuf, bilan, LISTE} from './copieur.js';
const LISTES = ['trades', 'signaux'], DUREE = 30 * 86400, PAS = 3000, NOEUDS = ['https://api.mainnet-beta.solana.com', 'https://solana-rpc.publicnode.com'];
async function lis(u, o, ms) { const a = new AbortController, m = setTimeout(() => a.abort(), ms); try { const r = await fetch(u, {...o, signal: a.signal}); return [r.status, await r.text()]; } finally { clearTimeout(m); } }
class Chaine {
  constructor(env) { this.noeuds = env.RPC_URL ? [env.RPC_URL, ...NOEUDS] : NOEUDS; this.i = 0; this.etat = {}; }
  now() { return Date.now() / 1000; }
  async rpc(l) {
    const corps = JSON.stringify(l.map(([method, params], id) => ({jsonrpc: '2.0', id, method, params})));
    for (let k = 0; k < this.noeuds.length; k++) {
      const i = (this.i + k) % this.noeuds.length, nom = this.noeuds[i].replace(/^https:\/\//, '').split(/[/?]/)[0], s = this.etat[nom] ??= {ok: 0, refus: 0, ms: null, erreur: null}, t = Date.now();
      try {
        const [code, txt] = await lis(this.noeuds[i], {method: 'POST', headers: {'Content-Type': 'application/json'}, body: corps}, 4000);
        if (code !== 200) throw code; const r = JSON.parse(txt); if (!Array.isArray(r)) throw r.error?.code ?? 'forme';
        const o = l.map(() => undefined); for (const x of r) if (!x.error) o[x.id] = x.result; else s.erreur = String(x.error.code) + ' ' + String(x.error.message).slice(0, 80);
        if (o.every(x => x === undefined)) throw s.erreur ?? 'vide';
        s.ok++; s.ms = Date.now() - t; this.i = i; return o.map(x => x ?? null);
      } catch (x) { s.refus++; s.erreur = String(x).slice(0, 100); }
    }
    return null;
  }
}
export class CopieurFictif {
  constructor(ctx, env) {
    this.ctx = ctx; this.env = env; const s = this.sql = ctx.storage.sql;
    s.exec('CREATE TABLE IF NOT EXISTS etat(id INTEGER PRIMARY KEY, j TEXT)'); s.exec('CREATE TABLE IF NOT EXISTS lignes(id INTEGER PRIMARY KEY, l TEXT, j TEXT)');
    const l = [...s.exec('SELECT j FROM etat WHERE id=1')]; this.e = l.length ? JSON.parse(l[0].j) : neuf(Date.now() / 1000);
    for (const n of LISTES) this.e[n] = [];
    this.src = new Chaine(env); this.c = new Copieur(this.src, this.e); this.file = Promise.resolve();
  }
  sauve() {
    const reste = {...this.e, attente: this.e.attente.map(a => ({...a, tx: null}))}; for (const n of LISTES) delete reste[n];
    this.ctx.storage.transactionSync(() => {
      for (const n of LISTES) for (const x of this.e[n]) this.sql.exec('INSERT INTO lignes(l,j) VALUES(?,?)', n, JSON.stringify(x));
      this.sql.exec('INSERT OR REPLACE INTO etat VALUES(1,?)', JSON.stringify(reste));
    });
    for (const n of LISTES) this.e[n].length = 0; this.c.change = false;
  }
  /** Un seul travail à la fois : le réveil et le webhook ne se mélangent pas. */
  seul(f) { const p = this.file.then(f).catch(x => { this.err = {t: Date.now() / 1000, x: String(x?.stack ?? x).slice(0, 300)}; }).then(() => { if (this.c.change || this.e.compteurs.passages % 100 === 0) this.sauve(); }); this.file = p.catch(() => {}); return p; }
  fini() { return Date.now() / 1000 - this.e.debut > DUREE; }
  async alarm() {
    if (this.fini()) return; const t = Date.now();
    try { await this.seul(async () => { await this.c.pas(); if (this.e.compteurs.passages % 20 === 0) await this.c.surveille(); }); }
    finally { await this.ctx.storage.setAlarm(Math.max(Date.now() + 300, t + PAS)); }
  }
  async fetch(req) {
    const u = new URL(req.url).pathname;
    if (u === '/helius') { const x = await req.json(); await this.seul(() => this.c.pousse(Array.isArray(x) ? x : [x])); return new Response('ok'); }
    if (!this.fini() && await this.ctx.storage.getAlarm() === null) await this.ctx.storage.setAlarm(Date.now() + 100);
    const {fait, attente, ...r} = this.e, L = n => [...this.sql.exec('SELECT j FROM lignes WHERE l=? ORDER BY id', n)].map(y => JSON.parse(y.j)).concat(this.e[n]);
    r.valeurs = Object.fromEntries(Object.keys(this.e.comptes).map(w => [w, this.c.valeur(w)])); r.trades = L('trades'); r.signaux = L('signaux');
    r.bilan = bilan(r.trades); r.par_wallet = Object.fromEntries(Object.keys(this.e.comptes).map(w => [w, bilan(r.trades.filter(x => x.w === w))]));
    r.liste = LISTE.map(w => ({w, titulaire: r.titulaires.includes(w), dernier_echange: r.vu[w] ?? null})); r.noeuds = this.src.etat; r.erreur = this.err ?? null; r.fini = this.fini(); r.attente = attente.length;
    if (u === '/sante') { r.pos = r.pos.length; r.nb_trades = r.trades.length; r.nb_signaux = r.signaux.length; delete r.trades; delete r.signaux; }
    return Response.json(r, {headers: {'Access-Control-Allow-Origin': '*', 'Cache-Control': 'no-store'}});
  }
}
const robot = env => env.ROBOT.get(env.ROBOT.idFromName('compte'), {locationHint: 'enam'});
export default {
  async fetch(req, env) {
    const u = new URL(req.url).pathname;
    if (req.method === 'POST' && u === '/helius' && env.HELIUS_SECRET) {
      if (req.headers.get('Authorization') !== env.HELIUS_SECRET) return new Response('Refusé', {status: 403});
      const corps = await req.text(); if (corps.length > 1e6) return new Response('Trop gros', {status: 413});
      return robot(env).fetch('https://robot/helius', {method: 'POST', body: corps});
    }
    return req.method === 'GET' && ['/etat.json', '/sante'].includes(u) ? robot(env).fetch(req) : new Response('Introuvable', {status: 404});
  },
  async scheduled(_, env) { await (await robot(env).fetch('https://robot/sante')).text(); },
};
