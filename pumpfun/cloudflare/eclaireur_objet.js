// Hébergement de l'Éclaireur Twitter FICTIF sur Cloudflare : même stockage que worker.js, règles inchangées.
// Les testeurs (TESTEURS.md) vivent dans le même objet et relisent la même recherche : pas d'objet ni de recherche en plus.
// Les règles viennent de pumpfun/twitter/eclaireur.js, branche claude/project-thread-xwhkd1. Réduire avec esbuild --bundle.
import {Eclaireur, Direct, neuf} from '../twitter/eclaireur.js';
import {Testeurs, bilan, neuf as neufTesteurs} from '../twitter/testeurs.js';
import {Agressif, neuf as neufAgressif} from '../agressif/agressif.js';
import {Etapes, neuf as neufEtapes} from '../agressif/etapes.js';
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
    s.exec('CREATE TABLE IF NOT EXISTS lignes_e(id INTEGER PRIMARY KEY, l TEXT, j TEXT)'); prepare(s);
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
    this.avis = new Avis(s); const essaie = this.src.essaie.bind(this.src);      // avis du juge : noté, jamais suivi
    this.src.essaie = async (...a) => { const r = await essaie(...a); try { this.avis.retient(r); } catch {} return r; };
  }
  etats() { return [[this.e, 1, 'lignes', LISTES], [this.et, 2, 'lignes_t', LISTES], [this.ea, 3, 'lignes_a', LISTES_A], [this.ee, 4, 'lignes_e', LISTES_A]]; }
  sauve() {
    this.ctx.storage.transactionSync(() => {
      for (const [e, id, table, LISTES] of this.etats()) {
        const reste = {...e}; for (const n of LISTES) delete reste[n];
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
    for (const e of [this.e, this.et, this.ea, this.ee]) coupure(e, t / 1000);
    let vu = null; const quatre = [this.e, this.et, this.ea, this.ee];
    try { await this.avis.charge(); } catch (x) { this.src.note('juge', x); }
    this.avis.avant(quatre);
    try { this.robot.vu = null; await this.robot.pas(); vu = this.robot.vu; } catch (x) { this.src.note('passage', x); }
    try { await this.testeurs.pas(); } catch (x) { this.src.note('testeurs', x); }
    try { await this.agressif.pas(vu); } catch (x) { this.src.note('agressif', x); }
    try { await this.etapes.pas(vu); } catch (x) { this.src.note('etapes', x); }
    try { this.avis.apres(quatre); } catch (x) { this.src.note('juge', x); }
    try { this.sauve(); } finally { this.occupe = false; await this.ctx.storage.setAlarm(Math.max(Date.now() + 500, t + 10000)); }
  }
  async fetch(req) {
    if (!this.fini() && !this.occupe && (await this.ctx.storage.getAlarm() ?? 0) < Date.now() - 60000) await this.ctx.storage.setAlarm(Date.now() + 100);
    if (new URL(req.url).pathname === '/veille') return new Response('ok');      // veilleur : ne lit pas l'historique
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
    if (req.method !== 'GET' || !['/etat.json', '/sante', '/testeurs.json', '/agressif.json', '/etapes.json'].includes(new URL(req.url).pathname)) return new Response('Introuvable', {status: 404});
    return robot(env).fetch(req);
  },
  async scheduled(_, env) { await (await robot(env).fetch('https://robot/veille')).text(); },     // veilleur
};
