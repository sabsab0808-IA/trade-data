// Hébergement Cloudflare du copieur FICTIF. Aucune attente éveillée.
// Avec la clé HELIUS_KEY (secret Cloudflare, posé par Saber) : le robot crée lui-même son webhook, Helius pousse chaque échange sur /helius, et un réveil par minute sert de filet.
// Sans clé : nœuds publics toutes les 3 s, avec un repos qui double à chaque refus.
import {Copieur, neuf, bilan, LISTE, BAVARDS} from './copieur.js';
import {prepare, historique, TROU} from '../../cloudflare/historique.js';
const LISTES = ['trades', 'signaux'], DUREE = Infinity, PAS = 3000, FILET = 60000, HELIUS = 'https://mainnet.helius-rpc.com/?api-key=', CROCHETS = 'https://api-mainnet.helius-rpc.com/v0/webhooks', ICI = 'https://robot-pumpfun-copieur.hautecasse.workers.dev/helius', NOEUDS = ['https://api.mainnet-beta.solana.com', 'https://solana-rpc.publicnode.com'];
async function lis(u, o, ms) { const a = new AbortController, m = setTimeout(() => a.abort(), ms); try { const r = await fetch(u, {...o, signal: a.signal}); return [r.status, await r.text()]; } finally { clearTimeout(m); } }
class Chaine {
  constructor(cle) { this.cle = cle; this.noeuds = cle ? [HELIUS + cle] : NOEUDS; this.etat = {}; }
  now() { return Date.now() / 1000; }
  async envoie(u, corps) {
    const [code, txt] = await lis(u, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(corps)}, 4000);
    if (code !== 200) throw 'HTTP ' + code; return JSON.parse(txt);
  }
  async rpc(l) {
    const Q = l.map(([method, params], id) => ({jsonrpc: '2.0', id, method, params}));
    for (const u of this.noeuds) {
      const nom = new URL(u).host, s = this.etat[nom] ??= {ok: 0, refus: 0, ms: null, erreur: null, repos: 0, suite: 0}, t = Date.now(); if (t < s.repos) continue;
      try {
        let r = [];                                  // l'offre gratuite de Helius : un appel par requête, 10 par seconde
        if (this.cle) for (let k = 0; k < Q.length; k += 5) r.push(...await Promise.all(Q.slice(k, k + 5).map(q => this.envoie(u, q)))); else r = await this.envoie(u, Q);
        if (!Array.isArray(r)) throw String(r.error?.code ?? 'forme');
        const o = l.map(() => null); let bon = 0; for (const x of r) if (!x.error) { o[x.id] = x.result; bon++; } else s.erreur = (x.error.code + ' ' + x.error.message).slice(0, 80);
        if (!bon) throw s.erreur ?? 'vide';
        s.ok++; s.ms = Date.now() - t; s.suite = 0; return o;
      } catch (x) { s.refus++; s.erreur = String(x).replaceAll(this.cle || '\0', '***').slice(0, 100); s.repos = Date.now() + Math.min(600000, (this.cle ? 2000 : 15000) * 2 ** s.suite++); }
    }
    return null;
  }
}
export class CopieurFictif {
  constructor(ctx, env) {
    this.ctx = ctx; this.env = env; const s = this.sql = ctx.storage.sql;
    s.exec('CREATE TABLE IF NOT EXISTS etat(id INTEGER PRIMARY KEY, j TEXT)'); s.exec('CREATE TABLE IF NOT EXISTS lignes(id INTEGER PRIMARY KEY, l TEXT, j TEXT)'); prepare(s);
    const l = [...s.exec('SELECT j FROM etat WHERE id=1')]; this.e = l.length ? JSON.parse(l[0].j) : neuf(Date.now() / 1000);
    const regle = neuf(0).regle; if (this.e.regle !== regle) { s.exec("UPDATE lignes SET l='" + this.e.regle + "_'||l WHERE l IN('trades','signaux')"); this.e = neuf(Date.now() / 1000); }     // nouvelle règle : compte neuf, anciennes lignes gardées à part
    if (this.e.v !== 2) Object.assign(this.e, {v: 2, exclus: [...BAVARDS], jour: null});       // première heure de S7 : wallets calmes retirés à tort
    for (const n of LISTES) this.e[n] = [];
    const k = [...s.exec('SELECT j FROM etat WHERE id=2')]; this.crochet = k.length ? JSON.parse(k[0].j) : null;    // {id, mot} : jamais publié
    this.src = new Chaine(env.HELIUS_KEY); this.c = new Copieur(this.src, this.e); this.file = Promise.resolve();
  }
  sauve() {
    const reste = {...this.e, attente: this.e.attente.map(a => ({...a, tx: null}))}; for (const n of LISTES) delete reste[n];
    this.ctx.storage.transactionSync(() => {
      for (const n of LISTES) for (const x of this.e[n]) this.sql.exec('INSERT INTO lignes(l,j) VALUES(?,?)', n, JSON.stringify(x));
      this.sql.exec('INSERT OR REPLACE INTO etat VALUES(1,?)', JSON.stringify(reste));
    });
    for (const n of LISTES) this.e[n].length = 0; this.c.change = false; this.sauve_t = Date.now();
  }
  /** Un seul travail à la fois : le réveil et le webhook ne se mélangent pas. */
  seul(f) { const p = this.file.then(f).catch(x => { this.err = {t: Date.now() / 1000, x: String(x?.stack ?? x).slice(0, 300)}; }).then(() => { if (this.c.change || Date.now() - (this.sauve_t ?? 0) > 300000) this.sauve(); }); this.file = p.catch(() => {}); return p; }
  /** Crée ou reprend le webhook. Le mot de passe est tiré au sort ici et reste dans l'objet. */
  async accroche() {
    const l = LISTE.filter(w => !this.e.exclus.includes(w)), nom = l.join(); this.c.pousse_actif = !!this.env.HELIUS_KEY;
    if (!this.env.HELIUS_KEY || Date.now() < (this.encore ?? 0) || (this.c.pause() ? !this.crochet : this.crochet?.nom === nom)) return;
    this.encore = Date.now() + 20000;
    const u = CROCHETS + '?api-key=' + this.env.HELIUS_KEY, mot = this.crochet?.mot ?? crypto.randomUUID(), propre = x => String(x).replaceAll(this.env.HELIUS_KEY, '***').slice(0, 200);
    const corps = JSON.stringify({webhookURL: ICI, transactionTypes: ['ANY'], accountAddresses: l, webhookType: 'raw', authHeader: mot});
    try {
      if (this.c.pause()) {
        const [c] = await lis(CROCHETS + '/' + this.crochet.id + '?api-key=' + this.env.HELIUS_KEY, {method: 'DELETE'}, 8000); if (c >= 300 && c !== 404) throw 'suppression ' + c;
        this.crochet = null; this.sql.exec('DELETE FROM etat WHERE id=2'); this.errCrochet = null; return;
      }
      const [c, t] = await lis(u, {}, 8000); if (c !== 200) throw c + ' ' + t; const vieux = JSON.parse(t).find(x => x.webhookURL === ICI);
      const [c2, t2] = await lis(vieux ? CROCHETS + '/' + vieux.webhookID + '?api-key=' + this.env.HELIUS_KEY : u, {method: vieux ? 'PUT' : 'POST', headers: {'Content-Type': 'application/json'}, body: corps}, 8000);
      if (c2 >= 300) throw c2 + ' ' + t2; this.crochet = {id: JSON.parse(t2).webhookID ?? vieux?.webhookID, mot, nom}; this.sql.exec('INSERT OR REPLACE INTO etat VALUES(2,?)', JSON.stringify(this.crochet)); this.errCrochet = null;
    } catch (x) { this.errCrochet = propre(x); this.encore = Date.now() + 60000; }
  }
  fini() { return Date.now() / 1000 - this.e.debut > DUREE; }
  async alarm() {
    if (this.fini()) return; const t = Date.now(), e = this.e;
    if (e.passe && t / 1000 - e.passe > TROU) { (e.coupures ??= []).push({debut: e.passe, fin: t / 1000, ouvertes: e.pos.map(p => ({w: p.w, mint: p.mint, t0: p.t0}))}); this.c.change = true; }
    e.passe = t / 1000;
    try { await this.seul(async () => { this.c.quota(); await this.accroche(); await this.c.pas(); if (this.crochet || this.e.compteurs.passages % 20 === 0 || this.e.pos.some(p => p.sortir)) await this.c.surveille(); }); }
    finally { const presse = !this.crochet || this.e.attente.length || this.e.pos.some(p => p.sortir) || !this.e.titulaires.length && !this.e.revu; await this.ctx.storage.setAlarm(Math.max(Date.now() + 300, t + (presse ? PAS : FILET))); }
  }
  async fetch(req) {
    const u = new URL(req.url).pathname;
    if (u === '/helius') {
      if (!this.crochet) return new Response('Introuvable', {status: 404}); if (req.headers.get('Authorization') !== this.crochet.mot) return new Response('Refusé', {status: 403});
      const x = await req.json(), p = this.seul(async () => { await this.c.pousse(Array.isArray(x) ? x : [x]); await this.accroche(); }); if (this.ctx.waitUntil) this.ctx.waitUntil(p); else await p; return new Response('ok'); }
    const alarme = await this.ctx.storage.getAlarm();
    if (!this.fini() && (alarme === null || alarme < Date.now() - 120000)) await this.ctx.storage.setAlarm(Date.now() + 100);      // absente, ou restée bloquée au passé
    if (u === '/veille') return new Response('ok');      // veilleur : ne lit pas l'historique
    const {fait, attente, dernier, ...r} = this.e, H = historique(this.sql, 'lignes', 'id', 'id,l,j', y => [y.l, JSON.parse(y.j)]), L = n => H.filter(x => x[0] === n).map(x => x[1]).concat(this.e[n]);
    r.valeur = this.c.valeur(); r.trades = L('trades'); r.signaux = L('signaux');
    r.bilan = bilan(r.trades); r.par_wallet = Object.fromEntries([...new Set(r.trades.map(x => x.w))].map(w => [w, bilan(r.trades.filter(x => x.w === w))]));
    r.liste = LISTE.map(w => ({w, titulaire: r.titulaires.includes(w), dernier_echange: r.vu[w] ?? null})); r.noeuds = this.src.etat; r.erreur = this.err ?? null; r.webhook = {actif: !!this.crochet, cle: !!this.env.HELIUS_KEY, erreur: this.errCrochet ?? null}; r.fini = this.fini(); r.alarme = alarme && alarme / 1000; r.attente = attente.length;
    if (u === '/sante') { r.pos = r.pos.length; r.nb_trades = r.trades.length; r.nb_signaux = r.signaux.length; delete r.trades; delete r.signaux; }
    return Response.json(r, {headers: {'Access-Control-Allow-Origin': '*', 'Cache-Control': 'no-store'}});
  }
}
const robot = env => env.ROBOT.get(env.ROBOT.idFromName('compte'), {locationHint: 'enam'});
export default {
  async fetch(req, env) {
    const u = new URL(req.url).pathname;
    if (req.method === 'POST' && u === '/helius' && env.HELIUS_KEY) {
      const corps = await req.text(); if (corps.length > 2e6) return new Response('Trop gros', {status: 413});
      return robot(env).fetch('https://robot/helius', {method: 'POST', body: corps, headers: {Authorization: req.headers.get('Authorization') ?? ''}});
    }
    return req.method === 'GET' && ['/etat.json', '/sante'].includes(u) ? robot(env).fetch(req) : new Response('Introuvable', {status: 404});
  },
  async scheduled(_, env) { await (await robot(env).fetch('https://robot/veille')).text(); },
};
