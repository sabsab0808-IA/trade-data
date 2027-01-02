// Hébergement de l'Éclaireur Twitter FICTIF sur Cloudflare : même stockage que worker.js, règles inchangées.
// Les testeurs (TESTEURS.md) vivent dans le même objet et relisent la même recherche : pas d'objet ni de recherche en plus.
// Les règles viennent de pumpfun/twitter/eclaireur.js, branche claude/project-thread-xwhkd1. Réduire avec esbuild --bundle.
import {Eclaireur, Direct, neuf} from '../twitter/eclaireur.js';
import {pool_officiel} from '../twitter/eclaireur.js';
import {Testeurs, bilan, neuf as neufTesteurs} from '../twitter/testeurs.js';
import {Agressif, neuf as neufAgressif} from '../agressif/agressif.js';
import {Etapes, neuf as neufEtapes} from '../agressif/etapes.js';
import {EtapesFiltre, MODELE, neuf as neufFiltre} from '../agressif/filtre.js';
import {Consultant, MODELE as MODELE_C, neuf as neufConsultant} from '../consultant/direct/consultant16.js';
import {prepare, historique, coupure} from './historique.js';
import {Avis} from './avis.js';
const DUREE = Infinity, LISTES = ['trades', 'signaux', 'courbe'], LISTES_A = ['trades', 'tentatives'];
export class EclaireurFictif {
  constructor(ctx, env) {
    this.ctx = ctx; const s = this.sql = ctx.storage.sql;
    s.exec('CREATE TABLE IF NOT EXISTS etat(id INTEGER PRIMARY KEY, j TEXT)');
    s.exec('CREATE TABLE IF NOT EXISTS lignes(id INTEGER PRIMARY KEY, l TEXT, j TEXT)');
    s.exec('CREATE TABLE IF NOT EXISTS lignes_t(id INTEGER PRIMARY KEY, l TEXT, j TEXT)');
    s.exec('CREATE TABLE IF NOT EXISTS lignes_a(id INTEGER PRIMARY KEY, l TEXT, j TEXT)');
    s.exec('CREATE TABLE IF NOT EXISTS lignes_e(id INTEGER PRIMARY KEY, l TEXT, j TEXT)');
    s.exec('CREATE TABLE IF NOT EXISTS lignes_f(id INTEGER PRIMARY KEY, l TEXT, j TEXT)');
    s.exec('CREATE TABLE IF NOT EXISTS modele(sha TEXT PRIMARY KEY, j TEXT)'); prepare(s);
    const l = [...s.exec('SELECT j FROM etat WHERE id=1')];
    this.e = l.length ? JSON.parse(l[0].j) : neuf(Date.now() / 1000);
    for (const n of LISTES) this.e[n] = [];              // seulement les nouveaux, écrits à chaque passage
    this.src = new Direct(this.e, env.X_BEARER_TOKEN); this.robot = new Eclaireur(this.src, this.e);
    const lt = [...s.exec('SELECT j FROM etat WHERE id=2')];
    this.et = lt.length ? JSON.parse(lt[0].j) : neufTesteurs(Date.now() / 1000);
    for (const n of LISTES) this.et[n] = [];
    this.testeurs = new Testeurs(this.src, this.et, this.robot);
    const la = [...s.exec('SELECT j FROM etat WHERE id=3')];
    this.ea = la.length ? JSON.parse(la[0].j) : neufAgressif(Date.now() / 1000);
    for (const n of LISTES_A) this.ea[n] = [];
    this.agressif = new Agressif(this.src, this.ea, this.robot);
    const le = [...s.exec('SELECT j FROM etat WHERE id=4')];
    this.ee = le.length ? JSON.parse(le[0].j) : neufEtapes(Date.now() / 1000);
    for (const n of LISTES_A) this.ee[n] = [];
    this.etapes = new Etapes(this.src, this.ee, this.robot);
    const lf = [...s.exec('SELECT j FROM etat WHERE id=5')];
    this.ef = lf.length ? JSON.parse(lf[0].j) : neufFiltre(Date.now() / 1000);
    for (const n of LISTES_A) this.ef[n] = [];
    this.filtre = new EtapesFiltre(this.src, this.ef, this.robot, () => this.modele());
    s.exec('CREATE TABLE IF NOT EXISTS lignes_c(id INTEGER PRIMARY KEY, l TEXT, j TEXT)'); s.exec('CREATE TABLE IF NOT EXISTS modele(sha TEXT PRIMARY KEY, j TEXT)');
    const lc = [...s.exec('SELECT j FROM etat WHERE id=6')];
    this.ec = lc.length ? JSON.parse(lc[0].j) : neufConsultant(Date.now() / 1000); this.ec.trades = [];
    this.consultant = new Consultant(this.src, this.ec, this.robot, async m => this.e.fiches[m] ??= await pool_officiel(m), () => this.modele_c(), env.COINGECKO_KEY);
    this.avis = new Avis(s); const essaie = this.src.essaie.bind(this.src);      // avis du juge : noté, jamais suivi
    this.src.essaie = async (...a) => { const r = await essaie(...a); try { this.avis.retient(r); } catch {} return r; };
  }
  /** filtre anti-rug : lu une fois sur le dépôt public, vérifié, puis gardé (une ligne) */
  async modele() {
    if (this.M) return this.M;
    const l = [...this.sql.exec('SELECT j FROM modele WHERE sha=?', MODELE.sha)];
    if (l.length) return this.M = JSON.parse(l[0].j);
    const r = await fetch(MODELE.url); if (!r.ok) { await r.body?.cancel(); throw new Error('filtre HTTP ' + r.status); }
    const b = await r.arrayBuffer(), h = [...new Uint8Array(await crypto.subtle.digest('SHA-256', b))].map(x => x.toString(16).padStart(2, '0')).join('');
    if (h !== MODELE.sha) throw new Error('filtre : empreinte inattendue');
    const j = new TextDecoder().decode(b); this.sql.exec('INSERT OR REPLACE INTO modele VALUES(?,?)', h, j);
    return this.M = JSON.parse(j);
  }
  etats() { return [[this.e, 1, 'lignes', LISTES], [this.et, 2, 'lignes_t', LISTES], [this.ea, 3, 'lignes_a', LISTES_A], [this.ee, 4, 'lignes_e', LISTES_A], [this.ef, 5, 'lignes_f', LISTES_A], [this.ec, 6, 'lignes_c', ['trades']]]; }
  /** modèle du consultant 16 : lu une fois sur le dépôt public, vérifié, puis gardé (une ligne) */
  async modele_c() {
    if (this.MC) return this.MC;
    const l = [...this.sql.exec('SELECT j FROM modele WHERE sha=?', MODELE_C.sha)];
    if (l.length) return this.MC = JSON.parse(l[0].j);
    const r = await fetch(MODELE_C.url); if (!r.ok) { await r.body?.cancel(); throw new Error('modèle 16 HTTP ' + r.status); }
    const b = await r.arrayBuffer(), h = [...new Uint8Array(await crypto.subtle.digest('SHA-256', b))].map(x => x.toString(16).padStart(2, '0')).join('');
    if (h !== MODELE_C.sha) throw new Error('modèle 16 : empreinte inattendue');
    const j = new TextDecoder().decode(b); this.sql.exec('INSERT OR REPLACE INTO modele VALUES(?,?)', h, j);
    return this.MC = JSON.parse(j);
  }
  garde = {};      // dernier état enregistré de chaque compte, pour ne pas réécrire la même chose
  sauve() {
    this.ctx.storage.transactionSync(() => {
      for (const [e, id, table, LISTES] of this.etats()) {
        if (e === this.ec && !this.consultant.sale) continue;      // rien de neuf : aucune ligne écrite
        const reste = {...e}; for (const n of LISTES) delete reste[n];
        const cle = id > 1 && !LISTES.some(n => e[n].length) && JSON.stringify({...reste, maj: 0, passe: 0}), g = this.garde[id];
        if (cle && g?.[0] === cle && Date.now() - g[1] < 240000) continue;      // compte au repos : une écriture toutes les 4 minutes
        this.garde[id] = [cle, Date.now()];
        for (const n of LISTES) for (const x of e[n]) this.sql.exec(`INSERT INTO ${table}(l,j) VALUES(?,?)`, n, JSON.stringify(x));
        this.sql.exec('INSERT OR REPLACE INTO etat VALUES(?,?)', id, JSON.stringify(reste));
      }
    });
    for (const [e, , , LISTES] of this.etats()) for (const n of LISTES) e[n].length = 0;
  }
  lire(e, table, LISTES = ['trades', 'signaux', 'courbe']) {
    const r = Object.fromEntries(LISTES.map(n => [n, []]));
    for (const [n, x] of historique(this.sql, table, 'id', 'id,l,j', y => [y.l, JSON.parse(y.j)])) r[n].push(x);
    for (const n of LISTES) r[n].push(...e[n]);
    return r;
  }
  fini() { return Date.now() / 1000 - this.e.debut > DUREE; }
  async alarm() {
    if (this.fini()) return;
    const t = Date.now(); this.occupe = true;
    for (const e of [this.e, this.et, this.ea, this.ee, this.ef, this.ec]) coupure(e, t / 1000);
    let vu = null; const quatre = [this.e, this.et, this.ea, this.ee];
    try { await this.avis.charge(); } catch (x) { this.src.note('juge', x); }
    this.avis.avant(quatre);
    try { this.robot.vu = null; await this.robot.pas(); vu = this.robot.vu; } catch (x) { this.src.note('passage', x); }
    try { await this.testeurs.pas(); } catch (x) { this.src.note('testeurs', x); }
    try { await this.agressif.pas(vu); } catch (x) { this.src.note('agressif', x); }
    try { await this.etapes.pas(vu); } catch (x) { this.src.note('etapes', x); }
    try { await this.filtre.pas(vu); } catch (x) { this.src.note('filtre', x); }
    try { await this.consultant.pas(vu); } catch (x) { this.src.note('consultant', x); }
    try { this.avis.apres(quatre); } catch (x) { this.src.note('juge', x); }
    try { this.sauve(); } finally { this.occupe = false; await this.ctx.storage.setAlarm(Math.max(Date.now() + 500, t + 10000)); }
  }
  async fetch(req) {
    if (!this.fini() && !this.occupe && (await this.ctx.storage.getAlarm() ?? 0) < Date.now() - 60000) await this.ctx.storage.setAlarm(Date.now() + 100);
    if (new URL(req.url).pathname === '/veille') return new Response('ok');      // veilleur : ne lit pas l'historique
    if (new URL(req.url).pathname === '/filtre.json') {
      const {pause, ...a} = {...this.ef, ...this.lire(this.ef, 'lignes_f', LISTES_A)};
      return Response.json(a, {headers: {'Access-Control-Allow-Origin': '*', 'Cache-Control': 'no-store'}});
    }
    if (new URL(req.url).pathname === '/consultant.json') {
      const {pause, file, ...a} = {...this.ec, ...this.lire(this.ec, 'lignes_c', ['trades'])};
      return Response.json(a, {headers: {'Access-Control-Allow-Origin': '*', 'Cache-Control': 'no-store'}});
    }
    if (new URL(req.url).pathname === '/etapes.json') {
      const {pause, ...a} = {...this.ee, ...this.lire(this.ee, 'lignes_e', LISTES_A)};
      return Response.json(a, {headers: {'Access-Control-Allow-Origin': '*', 'Cache-Control': 'no-store'}});
    }
    if (new URL(req.url).pathname === '/agressif.json') {
      const {pause, ...a} = {...this.ea, ...this.lire(this.ea, 'lignes_a', LISTES_A)};
      return Response.json({...a, engage: 40 * (a.reussies + a.ratees)}, {headers: {'Access-Control-Allow-Origin': '*', 'Cache-Control': 'no-store'}});
    }
    if (new URL(req.url).pathname === '/testeurs.json') {
      const {pause, auteurs, ...t} = {...this.et, ...this.lire(this.et, 'lignes_t')};
      return Response.json({...t, bilan: bilan(t.trades, n => this.testeurs.valeur(n), t.coupures), fini: this.fini()}, {headers: {'Access-Control-Allow-Origin': '*', 'Cache-Control': 'no-store'}});
    }
    const {vus, groupes, pause, fiches, x, journal, relu, ...r} = this.e;
    Object.assign(r, this.lire(this.e, 'lignes'));
    r.valeurs = {R15: this.robot.valeur('R15'), R20: this.robot.valeur('R20')}; r.fini = this.fini();
    if (new URL(req.url).pathname === '/sante') { for (const n of LISTES) r[n] = r[n].length; r.pos = r.pos.length; r.refus = Object.keys(r.refus).length; r.suivis = Object.keys(vus).length; r.journal = journal; }
    return Response.json(r, {headers: {'Access-Control-Allow-Origin': '*', 'Cache-Control': 'no-store'}});
  }
}
const robot = env => env.ROBOT.get(env.ROBOT.idFromName('compte'), {locationHint: 'oc'});
export default {
  async fetch(req, env) {
    if (req.method !== 'GET' || !['/etat.json', '/sante', '/testeurs.json', '/agressif.json', '/etapes.json', '/consultant.json', '/filtre.json'].includes(new URL(req.url).pathname)) return new Response('Introuvable', {status: 404});
    return robot(env).fetch(req);
  },
  async scheduled(_, env) { await (await robot(env).fetch('https://robot/veille')).text(); },     // veilleur
};
