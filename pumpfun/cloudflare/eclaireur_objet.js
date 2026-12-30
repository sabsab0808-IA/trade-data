// Hébergement de l'Éclaireur Twitter FICTIF sur Cloudflare : même stockage que worker.js, règles inchangées.
// Les règles viennent de pumpfun/twitter/eclaireur.js, branche claude/project-thread-xwhkd1. Réduire avec esbuild --bundle.
import {Eclaireur, Direct, neuf} from '../twitter/eclaireur.js';
const DUREE = 7 * 86400, LISTES = ['trades', 'signaux', 'courbe'];
export class EclaireurFictif {
  constructor(ctx, env) {
    this.ctx = ctx; const s = this.sql = ctx.storage.sql;
    s.exec('CREATE TABLE IF NOT EXISTS etat(id INTEGER PRIMARY KEY, j TEXT)');
    s.exec('CREATE TABLE IF NOT EXISTS lignes(id INTEGER PRIMARY KEY, l TEXT, j TEXT)');
    const l = [...s.exec('SELECT j FROM etat WHERE id=1')];
    this.e = l.length ? JSON.parse(l[0].j) : neuf(Date.now() / 1000);
    for (const n of LISTES) this.e[n] = [];              // seulement les nouveaux, écrits à chaque passage
    this.src = new Direct(this.e, env.X_BEARER_TOKEN); this.robot = new Eclaireur(this.src, this.e);
  }
  sauve() {
    const reste = {...this.e}; for (const n of LISTES) delete reste[n];
    this.ctx.storage.transactionSync(() => {
      for (const n of LISTES) for (const x of this.e[n]) this.sql.exec('INSERT INTO lignes(l,j) VALUES(?,?)', n, JSON.stringify(x));
      this.sql.exec('INSERT OR REPLACE INTO etat VALUES(1,?)', JSON.stringify(reste));
    });
    for (const n of LISTES) this.e[n].length = 0;
  }
  fini() { return Date.now() / 1000 - this.e.debut > DUREE; }
  async alarm() {
    if (this.fini()) return;
    const t = Date.now(); this.occupe = true;
    try { await this.robot.pas(); } catch (x) { this.src.note('passage', x); }
    try { this.sauve(); } finally { this.occupe = false; await this.ctx.storage.setAlarm(Math.max(Date.now() + 500, t + 10000)); }
  }
  async fetch(req) {
    if (!this.fini() && !this.occupe && await this.ctx.storage.getAlarm() === null) await this.ctx.storage.setAlarm(Date.now() + 100);
    const {vus, groupes, pause, fiches, x, journal, ...r} = this.e;
    for (const n of LISTES) r[n] = [...this.sql.exec('SELECT j FROM lignes WHERE l=? ORDER BY id', n)].map(y => JSON.parse(y.j)).concat(this.e[n]);
    r.valeurs = {R15: this.robot.valeur('R15'), R20: this.robot.valeur('R20')}; r.fini = this.fini();
    if (new URL(req.url).pathname === '/sante') { for (const n of LISTES) r[n] = r[n].length; r.pos = r.pos.length; r.refus = Object.keys(r.refus).length; r.suivis = Object.keys(vus).length; r.journal = journal; }
    return Response.json(r, {headers: {'Access-Control-Allow-Origin': '*', 'Cache-Control': 'no-store'}});
  }
}
const robot = env => env.ROBOT.get(env.ROBOT.idFromName('compte'), {locationHint: 'oc'});
export default {
  async fetch(req, env) {
    if (req.method !== 'GET' || !['/etat.json', '/sante'].includes(new URL(req.url).pathname)) return new Response('Introuvable', {status: 404});
    return robot(env).fetch(req);
  },
  async scheduled(_, env) { await (await robot(env).fetch('https://robot/sante')).text(); },     // veilleur
};
