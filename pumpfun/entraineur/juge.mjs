// Juge anti-rug de l'Entraîneur. Ne dit pas quoi acheter : dit quoi refuser.
// Valable seulement si : pool officiel, âge >= 10 min, capitalisation >= 1000 SOL, >= 20 SOL échangés en 5 min.
export function note(M, x) {
  let s = 0;
  for (let n of M.arbres) {
    while (Array.isArray(n)) { const v = x[n[0]]; n = v == null ? (n[2] === 2 ? (0 <= n[1] ? n[3] : n[4]) : (n[2] ? n[3] : n[4])) : (v <= n[1] ? n[3] : n[4]); }
    s += n;
  }
  return s;
}
// p : une paire DexScreener ; sol : prix du SOL en dollars ; t : ms
export function juge(M, p, sol, t) {
  const age = (t - p.pairCreatedAt) / 60000, mc = p.priceNative * 1e9, v5 = (p.volume?.m5 ?? 0) / sol;
  if (!(age >= 10 && mc >= 1000 && v5 >= 20)) return { avis: 'hors domaine' };
  const pc = k => p.priceChange?.[k] == null ? null : p.priceChange[k] / 100, a = p.txns?.m5?.buys ?? 0, b = p.txns?.m5?.sells ?? 0;
  const s = note(M, [pc('m5'), v5, age < 60 ? null : pc('h1'), (p.volume?.h1 ?? 0) / sol, age < 1440 ? null : pc('h24'), (p.volume?.h24 ?? 0) / sol, mc, age, a + b, a / (a + b + 1e-9), Math.floor(t / 3600000) % 24]);
  return { avis: s < M.refus10 ? 'rug probable' : s < M.refus25 ? 'refusé' : 'passe', note: s };
}
