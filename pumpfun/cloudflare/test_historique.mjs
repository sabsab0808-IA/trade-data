// Même contenu qu'avant dans les relevés, beaucoup moins de lignes rendues, coupure notée. node test_historique.mjs ancien.mjs nouveau.mjs
import {DatabaseSync} from 'node:sqlite'; import {pathToFileURL} from 'node:url'; import assert from 'node:assert';
const T0 = Date.now() / 1000;
globalThis.fetch = async () => { throw Error('hors ligne'); };
const monte = (M, db) => { const c = {lues: 0, al: 1}; const C = Object.values(M).find(c => typeof c === 'function' && c.prototype?.alarm);
  const ctx = {storage: {sql: {exec(q, ...a) { const s = db.prepare(q); if (!/^\s*SELECT/.test(q)) { s.run(...a); return []; } const r = s.all(...a); c.lues += r.length; if (/count\(\*\)/.test(q)) c.lues += r[0].n; const i = r[Symbol.iterator](); i.one = () => r[0]; return i; }},
    transactionSync: f => f(), getAlarm: async () => c.al, setAlarm: async t => { c.al = t; }}};
  c.neuf = () => new C(ctx, {}); c.va = async p => { c.lues = 0; const r = await (await c.neuf().fetch(new Request('https://r' + p))).text(); return p === '/veille' ? r : JSON.parse(r); }; return c; };
const [A, B] = await Promise.all(process.argv.slice(2, 4).map(f => import(pathToFileURL(f)))), db = new DatabaseSync(':memory:');
const a = monte(A, db), b = monte(B, db); let o = a.neuf(); const ecl = 'et' in o;
o.e.maj = T0 - 20000; if (ecl) o.et.maj = T0 - 20000; else o.e.attente = {quoi: 'achat', mints: ['M'], t0: T0 - 20000, bons: {}};
o.sauve();
const ajoute = (d, n) => { for (let i = d; i < d + n; i++) if (ecl) for (const t of ['lignes', 'lignes_t']) db.prepare(`INSERT INTO ${t}(l,j) VALUES(?,?)`).run(['trades', 'signaux', 'courbe'][i % 3], JSON.stringify(i % 3 ? [i, 'é' + i] : {testeur: 'x', net: .1, t: i, tx: i + 5, compte: false}));
  else { db.prepare('INSERT INTO trades(j) VALUES(?)').run(JSON.stringify({i, nom: 'é' + i})); db.prepare('INSERT INTO courbe VALUES(?,?)').run(i * 7, i / 3); } };
const pages = ecl ? ['/etat.json', '/testeurs.json', '/sante'] : ['/etat.json', '/sante']; let n = 0;
for (const pas of [1, 208, 1, 1, 200, 3000, 137, 700]) { ajoute(n, pas); n += pas;
  for (const p of pages) { const va = await a.va(p), la = a.lues; for (let k = 0; k < 2; k++) { const vb = await b.va(p); if (vb.bilan) {      // un testeur ajouté depuis l'ancien code part avec 40 €, sans toucher aux autres
      for (const x of vb.bilan.filter(x => !va.bilan.some(y => y.testeur === x.testeur))) { assert.equal(x.solde, 40); delete vb.comptes[x.testeur]; }
      vb.bilan = vb.bilan.filter(x => va.bilan.some(y => y.testeur === x.testeur)); delete vb.ajoutes; delete va.ajoutes; }
    for (const x of vb.bilan ?? []) if (!('exclus_coupure' in (va.bilan.find(y => y.testeur === x.testeur)))) delete x.exclus_coupure; assert.deepStrictEqual(vb, va); } assert(b.lues < 480, p + ' lit ' + b.lues); if (pas === 700) console.log(p, 'lignes', la, 'puis', b.lues); } }
assert.equal(await b.va('/veille'), 'ok'); assert(b.lues <= 3); console.log('veilleur', b.lues, 'ligne(s)');
o = b.neuf(); await o.alarm(); o = b.neuf(); await o.alarm();
const e = (await b.va('/etat.json')); assert.equal(e.coupures.length, 1); assert(Math.abs(e.coupures[0].debut - (T0 - 20000)) < 1);
if (ecl) assert.equal((await b.va('/testeurs.json')).coupures.length, 1); else assert.equal(b.neuf().e.attente, undefined);
if (ecl) {
  const c = e.coupures[0], nom = (await b.va('/testeurs.json')).bilan[0].testeur;
  for (const [t, tx] of [[c.debut - 5, c.fin + 5], [c.debut - 5, c.debut - 1], [c.fin + 1, c.fin + 5]]) db.prepare('INSERT INTO lignes_t(l,j) VALUES(?,?)').run('trades', JSON.stringify({testeur: nom, net: .1, t, tx, compte: false}));
  const x = (await b.va('/testeurs.json')).bilan[0]; assert.equal(x.exclus_coupure, 1); assert.equal(x.achats, 2);
}
console.log('OK', ecl ? 'éclaireur' : 'tendance calme'); process.exit(0);
