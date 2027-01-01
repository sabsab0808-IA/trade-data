// Après une panne, le réveil enregistré peut rester dans le passé sans jamais sonner : le veilleur doit le remplacer. node test_veilleur.mjs code.mjs ...
import {DatabaseSync} from 'node:sqlite'; import {pathToFileURL} from 'node:url';
globalThis.fetch = async () => { throw Error('hors ligne'); }; let mal = 0;
for (const f of process.argv.slice(2)) {
  const M = await import(pathToFileURL(f)), C = Object.values(M).find(c => typeof c === 'function' && c.prototype?.alarm), db = new DatabaseSync(':memory:'); let al;
  const ctx = {storage: {sql: {exec(q, ...a) { const s = db.prepare(q); if (!/^\s*SELECT/.test(q)) { s.run(...a); return []; } const r = s.all(...a), i = r[Symbol.iterator](); i.one = () => r[0]; return i; }}, transactionSync: x => x(), getAlarm: async () => al, setAlarm: async t => { al = t; }}};
  const R = []; for (const [nom, x, change] of [['aucun', null, true], ['périmé', Date.now() - 2e7, true], ['à venir', Date.now() + 9000, false], ['tout juste dû', Date.now() - 2000, false]]) {
    al = x; await (await new C(ctx, {}).fetch(new Request('https://robot/veille'))).text(); const ok = (al !== x) === change && al !== null; if (!ok) mal++; R.push(nom + (ok ? ' ok' : ' RATÉ')); }
  console.log(f.split('/').pop(), R.join(', '));
}
process.exit(mal ? 1 : 0);
