// Hébergement Cloudflare du copieur FICTIF. Aucune attente éveillée.
// Avec la clé HELIUS_KEY (secret Cloudflare, posé par Saber) : le robot crée lui-même son webhook, Helius pousse chaque échange sur /helius, et un réveil par minute sert de filet.
// Sans clé : nœuds publics toutes les 3 s, avec un repos qui double à chaque refus.
import {Copieur, neuf, bilan, trie, LISTE, BAVARDS} from './copieur.js';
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
    if (this.e.v !== 3) { Object.assign(this.e, {v: 3, exclus: [...BAVARDS], admis: [], debit: {}, palier: null, dernier: {}, jour: null, titulaires: [], revu: 0}); this.e.compteurs.appels ??= 0; s.exec('DELETE FROM etat WHERE id=2'); }       // après la coupure du 01/01 : compte gardé, débits remesurés, webhook à recréer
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
  /** Crée, met à jour ou supprime le webhook. */
  async accroche() {
    this.c.pousse_actif = !!this.env.HELIUS_KEY; this.c.palier(); const l = LISTE.filter(w => this.c.suivable(w)), nom = l.join();
    if (!this.env.HELIUS_KEY || !l.length || Date.now() < (this.encore ?? 0) || (this.c.pause() ? !this.crochet : this.crochet?.nom === nom)) return;
    this.encore = Date.now() + 20000;
    const u = CROCHETS + '?api-key=' + this.env.HELIUS_KEY, mot = await motDe(this.env.HELIUS_KEY), propre = x => String(x).replaceAll(this.env.HELIUS_KEY, '***').slice(0, 200);
    const corps = JSON.stringify({webhookURL: ICI, transactionTypes: ['ANY'], accountAddresses: l, webhookType: 'raw', authHeader: mot});
    try {
      if (this.c.pause()) {
        const [c] = await lis(CROCHETS + '/' + this.crochet.id + '?api-key=' + this.env.HELIUS_KEY, {method: 'DELETE'}, 8000); if (c >= 300 && c !== 404) throw 'suppression ' + c;
        this.crochet = null; this.sql.exec('DELETE FROM etat WHERE id=2'); this.errCrochet = null; return;
      }
      const [c, t] = await lis(u, {}, 8000); if (c !== 200) throw c + ' ' + t; const vieux = JSON.parse(t).find(x => x.webhookURL === ICI);
      const [c2, t2] = await lis(vieux ? CROCHETS + '/' + vieux.webhookID + '?api-key=' + this.env.HELIUS_KEY : u, {method: vieux ? 'PUT' : 'POST', headers: {'Content-Type': 'application/json'}, body: corps}, 8000);
      if (c2 >= 300) throw c2 + ' ' + t2; this.crochet = {id: JSON.parse(t2).webhookID ?? vieux?.webhookID, nom}; this.sql.exec('INSERT OR REPLACE INTO etat VALUES(2,?)', JSON.stringify(this.crochet)); this.errCrochet = null;
    } catch (x) { this.errCrochet = propre(x); this.encore = Date.now() + 60000; }
  }
  fini() { return Date.now() / 1000 - this.e.debut > DUREE; }
  async alarm() {
    if (this.fini()) return; const t = Date.now(), e = this.e;
    if (e.passe && t / 1000 - e.passe > TROU) { (e.coupures ??= []).push({debut: e.passe, fin: t / 1000, ouvertes: e.pos.map(p => ({w: p.w, mint: p.mint, t0: p.t0}))}); this.c.change = true; }
    e.passe = t / 1000;
    try { await this.seul(async () => { this.c.quota(); this.c.pousse_actif = !!this.env.HELIUS_KEY; await this.c.pas(); await this.accroche(); if (this.c.pousse_actif || this.e.compteurs.passages % 20 === 0 || this.e.pos.some(p => p.sortir)) await this.c.surveille(); }); }
    finally { const presse = !this.env.HELIUS_KEY || LISTE.some(w => !(w in this.e.dernier)) || this.e.attente.length || this.e.pos.some(p => p.sortir); await this.ctx.storage.setAlarm(Math.max(Date.now() + 300, t + (presse ? PAS : FILET))); }
  }
  async fetch(req) {
    const u = new URL(req.url).pathname;
    if (u === '/helius') {
      const c = await req.json(), plein = this.c.compte(c), p = this.seul(async () => { if (c.utiles.length) await this.c.pousse([], c); await this.accroche(); });
      if (this.ctx.waitUntil) this.ctx.waitUntil(p); else await p; return Response.json({stop: plein ? (Math.floor(Date.now() / 86400000) + 1) * 86400000 : 0}); }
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
const G = {stop: 0, t: 0, n: 0, inconnus: 0, w: {}};
/** Mot de passe du webhook, tiré de la clé : le Worker le vérifie sans appeler l'objet. */
async function motDe(cle) { const k = await crypto.subtle.importKey('raw', new TextEncoder().encode(cle), {name: 'HMAC', hash: 'SHA-256'}, false, ['sign']); return [...new Uint8Array(await crypto.subtle.sign('HMAC', k, new TextEncoder().encode('webhook du copieur')))].map(b => b.toString(16).padStart(2, '0')).join(''); }
const robot = env => env.ROBOT.get(env.ROBOT.idFromName('compte'), {locationHint: 'enam'});
export default {
  async fetch(req, env) {
    const u = new URL(req.url).pathname;
    if (req.method === 'POST' && u === '/helius' && env.HELIUS_KEY) {
      if (req.headers.get('Authorization') !== await motDe(env.HELIUS_KEY)) return new Response('Refusé', {status: 403});
      if (Date.now() < G.stop) return new Response('ok');                       // plafond du jour : l'objet n'est plus appelé
      const corps = await req.text(); if (corps.length > 2e6) return new Response('ok');
      const x = JSON.parse(corps), c = trie(Array.isArray(x) ? x : [x]); G.t ||= Date.now(); G.n += c.n; G.inconnus += c.inconnus; for (const w in c.w) G.w[w] = (G.w[w] ?? 0) + c.w[w];
      if (!c.utiles.length && G.n < 100 && Date.now() - G.t < 60000) return new Response('ok');      // spam : compté ici, transmis par paquets
      const envoi = JSON.stringify({n: G.n, w: G.w, inconnus: G.inconnus, utiles: c.utiles}); Object.assign(G, {t: 0, n: 0, inconnus: 0, w: {}});
      try { G.stop = (await (await robot(env).fetch('https://robot/helius', {method: 'POST', body: envoi})).json()).stop; } catch { G.stop = Date.now() + 60000; }      // objet en panne ou limite atteinte : une minute de silence
      return new Response('ok');
    }
    return req.method === 'GET' && ['/etat.json', '/sante'].includes(u) ? robot(env).fetch(req) : new Response('Introuvable', {status: 404});
  },
  async scheduled(_, env) { await (await robot(env).fetch('https://robot/veille')).text(); },
};
