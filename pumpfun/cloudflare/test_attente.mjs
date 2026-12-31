// L'attente « endormie » doit donner exactement les mêmes ordres que l'attente éveillée d'avant.
// node test_attente.mjs ancien.mjs nouveau.mjs
import {pathToFileURL} from 'node:url';
const [A, B] = await Promise.all(process.argv.slice(2, 4).map(f => import(pathToFileURL(f))));
const h = (a, b) => { let x = Math.imul(a ^ 0x9e3779b9, 0x85ebca6b) ^ Math.imul(b + 1, 0xc2b2ae35); x ^= x >>> 13; x = Math.imul(x, 0x5bd1e995); return ((x ^ x >>> 15) >>> 0) / 2 ** 32; };
const M = [...Array(20)].map((_, i) => 'M' + i), T0 = 1e6;
const px = M.map((_, i) => { let p = 1e-6 * (1 + i / 10); return [...Array(9000)].map((_, k) => p *= 1 + (h(i, k) - .5) * .12); });
const cote = (i, t) => { const k = Math.floor((t - T0) / 10), v = n => h(i * 31 + n, Math.floor(k / 6)); return {nom: M[i], px: px[i][k], ts: t, liq: h(i + 900, Math.floor(k / 40)) < .01 ? 1 : 60 + 800 * h(i, 7), solusd: 95, mc: 900, v5: 20 + 300 * v(1), v60: 100 + 1500 * v(2), b5: 10 + 80 * v(3), s5: 5 + 55 * v(4), c5: v(5) - .4, c60: 1.1 * v(6) - .2, age: [1000, 5000, 2e5][i % 3]}; };
const source = () => ({patient: true, t: T0, n: 0, c: {}, now() { return this.t; }, async sleep(x) { this.t += Math.max(0, x); }, async eur() { return 1.1; }, note() {}, async decouvre() { return M; },
  async prix(m) { if (h(++this.n, 77) < .01) throw Error('panne'); const o = {};
    for (const a of m) { const i = +a.slice(1), g = Math.floor(i / 5); if (h(i, Math.floor(this.t / 60)) < .02) continue; if (!this.c[g] || this.t - this.c[g] >= 30) this.c[g] = this.t; o[a] = cote(i, this.c[g]); } return o; }});
const tir = () => { let i = 0; return () => h(++i, 5); }, FIN = T0 + 80000;
const sa = source(), a = new A.Robot(sa, A.neuf(T0), tir()); let actifA = 0;
while (sa.t < FIN) { const t = sa.t; await a.pas(); actifA += sa.t - t; sa.t = Math.max(sa.t + .5, t + 10); }
const sb = source(), hasard = tir(); let e = B.neuf(T0), actifB = 0, reveils = 0, b;
while (sb.t < FIN || e.attente) { b = new B.Robot(sb, e, hasard); const t = sb.t; await b.pas(); actifB += sb.t - t; reveils++; sb.t += b.delai(); e = JSON.parse(JSON.stringify(e)); }   // mémoire perdue à chaque réveil
const sans = l => JSON.stringify(l.map(x => ({...x, t: Math.round(x.t * 10), tx: Math.round((x.tx ?? 0) * 10), der: 0, tf: 0})));
if (sans(a.e.trades) !== sans(e.trades) || a.e.trades.length < 100 || Math.abs(a.e.cash - e.cash) > 1e-9 || a.e.erreurs !== e.erreurs) { const i = a.e.trades.findIndex((x, i) => sans([x]) !== sans([e.trades[i] ?? x])); console.log(a.e.trades.length, e.trades.length, a.e.cash, e.cash, i, a.e.trades[i], e.trades[i]); process.exit(1); }
console.log('identiques :', e.trades.length, 'trades, dont compte', e.trades.filter(t => t.compte).length, '| caisse', e.cash.toFixed(4), '| attente éveillée', Math.round(actifA), 's puis', Math.round(actifB), 's sur', FIN - T0, 's |', reveils, 'réveils');
