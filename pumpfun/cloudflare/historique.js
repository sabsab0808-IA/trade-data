// Lecture économe de l'historique. L'offre gratuite de Cloudflare compte chaque ligne LUE (5 millions par jour, tous robots confondus) :
// le 31/12/2026, le veilleur relisait tout chaque minute et a arrêté tous les robots de 19h à 1h.
// Les lignes d'origine ne sont jamais effacées : elles sont recopiées par paquets, et seules les plus récentes sont relues une à une.
export const PAQUET = 200, TROU = 600;
export const prepare = sql => sql.exec('CREATE TABLE IF NOT EXISTS blocs(l TEXT, fin INTEGER, j TEXT, PRIMARY KEY(l, fin))');
export function historique(sql, table, cle, champs, forme) {
  const B = [...sql.exec('SELECT fin,j FROM blocs WHERE l=? ORDER BY fin', table)];
  const r = [...sql.exec(`SELECT ${champs} FROM ${table} WHERE ${cle}>? ORDER BY ${cle}`, B.length ? B[B.length - 1].fin : -1)], v = r.map(forme);
  for (let i = 0; r.length - i >= PAQUET + 10; i += PAQUET) sql.exec('INSERT INTO blocs VALUES(?,?,?)', table, r[i + PAQUET - 1][cle], JSON.stringify(v.slice(i, i + PAQUET)));
  return B.flatMap(b => JSON.parse(b.j)).concat(v);
}
/** Au réveil : note une coupure de plus de 10 minutes. Trades à exclure : ceux ouverts avant « debut » et fermés après « fin ». */
export function coupure(e, now) {
  const d = e.passe ?? e.maj; e.passe = now;
  if (!d || now - d <= TROU) return false;
  (e.coupures ??= []).push({debut: d, fin: now, ouvertes: e.pos.map(p => ({mint: p.mint, t: p.t}))});
  return true;
}
