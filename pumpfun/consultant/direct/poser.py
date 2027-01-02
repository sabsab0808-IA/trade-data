# Ajoute le consultant 16 à l'objet de l'Éclaireur, avec ou sans « Étapes filtré ». python3 poser.py chemin/eclaireur_objet.js
import sys,re
f=sys.argv[1];s=open(f).read()
def met(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
met("import {prepare, historique, coupure} from './historique.js';","import {Consultant, MODELE as MODELE_C, neuf as neufConsultant} from '../consultant/direct/consultant16.js';\nimport {prepare, historique, coupure} from './historique.js';")
met("from '../twitter/eclaireur.js';","from '../twitter/eclaireur.js';\nimport {pool_officiel} from '../twitter/eclaireur.js';") if s.count("from '../twitter/eclaireur.js';")==1 else None
met("    this.avis = new Avis(s);","""    s.exec('CREATE TABLE IF NOT EXISTS lignes_c(id INTEGER PRIMARY KEY, l TEXT, j TEXT)'); s.exec('CREATE TABLE IF NOT EXISTS modele(sha TEXT PRIMARY KEY, j TEXT)');
    const lc = [...s.exec('SELECT j FROM etat WHERE id=6')];
    this.ec = lc.length ? JSON.parse(lc[0].j) : neufConsultant(Date.now() / 1000); this.ec.trades = [];
    this.consultant = new Consultant(this.src, this.ec, this.robot, async m => this.e.fiches[m] ??= await pool_officiel(m), () => this.modele_c(), env.COINGECKO_KEY);
    this.avis = new Avis(s);""")
met("  sauve() {","""  /** modèle du consultant 16 : lu une fois sur le dépôt public, vérifié, puis gardé (une ligne) */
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
  sauve() {""")
met("for (const [e, id, table, LISTES] of this.etats()) {","for (const [e, id, table, LISTES] of this.etats()) {\n        if (e === this.ec && !this.consultant.sale) continue;      // rien de neuf : aucune ligne écrite")
s,n=re.subn(r"(etats\(\) \{ return \[.*?)\]; \}",r"\1, [this.ec, 6, 'lignes_c', ['trades']]]; }",s);assert n==1
s,n=re.subn(r"(for \(const e of \[this\.e, .*?)\]\) coupure",r"\1, this.ec]) coupure",s);assert n==1
met("    try { this.avis.apres(quatre); }","    try { await this.consultant.pas(vu); } catch (x) { this.src.note('consultant', x); }\n    try { this.avis.apres(quatre); }")
met("    if (new URL(req.url).pathname === '/etapes.json') {","""    if (new URL(req.url).pathname === '/consultant.json') {
      const {pause, file, ...a} = {...this.ec, ...this.lire(this.ec, 'lignes_c', ['trades'])};
      return Response.json(a, {headers: {'Access-Control-Allow-Origin': '*', 'Cache-Control': 'no-store'}});
    }
    if (new URL(req.url).pathname === '/etapes.json') {""")
met("'/etapes.json'","'/etapes.json', '/consultant.json'") if s.count("'/etapes.json'")==1 else None
s,n=re.subn(r"(!\[[^\]]*'/etapes\.json')",r"\1, '/consultant.json'",s);assert n==1
open(f,'w').write(s)
