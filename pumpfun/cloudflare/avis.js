// Avis du juge anti-rug de l'Entraîneur (pumpfun/entraineur/), noté à chaque achat FICTIF. Ne change aucune décision : deux champs en plus
// (« avis » et « note ») dans la position puis dans la ligne du trade. Aucune requête de prix ni ligne écrite en plus.
// Le modèle (235 Ko, des nombres seulement) est lu une fois sur notre dépôt à une version figée, vérifié par sha256, puis gardé dans l'objet.
import {juge} from '../entraineur/juge.mjs';
const MODELE = 'https://raw.githubusercontent.com/sabsab0808-IA/trade-data/ac8a713b6863615dbaac34083ac4cb30c46f8994/pumpfun/entraineur/juge.json', SHA = '44651978e272e6cf72f9e37bdf722f28c66b80aa4259d1dcea0740c7dd01217a', LIGNE = 9;
const SOL = 'So11111111111111111111111111111111111111112', cle = p => p.mint + '|' + p.t;
export class Avis {
  constructor(sql, lit = u => fetch(u)) {
    this.sql = sql; this.lit = lit; this.paires = new Map; this.encore = 0;
    try { const l = [...sql.exec('SELECT j FROM etat WHERE id=' + LIGNE)]; this.M = l.length ? JSON.parse(l[0].j) : null; } catch { this.M = null; }
    if (this.M?.version !== 2) this.M = null;      // modèle d'avant : relu
  }
  async charge() {
    if (this.M || Date.now() < this.encore) return; this.encore = Date.now() + 3600000;
    const a = new AbortController, m = setTimeout(() => a.abort(), 8000);
    try {
      const r = await this.lit(MODELE, {signal: a.signal}), b = await r.arrayBuffer(), h = [...new Uint8Array(await crypto.subtle.digest('SHA-256', b))].map(x => x.toString(16).padStart(2, '0')).join('');
      if (h !== SHA) throw new Error('modèle du juge inattendu : ' + r.status);
      const t = new TextDecoder().decode(b); this.M = JSON.parse(t); this.sql.exec('INSERT OR REPLACE INTO etat VALUES(' + LIGNE + ',?)', t);
    } finally { clearTimeout(m); }
  }
  /** Garde, le temps d'un passage, la paire DexScreener la plus liquide de chaque jeton. */
  retient(r) {
    for (const p of Array.isArray(r) ? r : r?.pairs ?? []) {
      if (p?.dexId !== 'pumpswap' || p.quoteToken?.address !== SOL || !(+p.priceNative > 0) || !(+p.priceUsd > 0)) continue;
      const a = p.baseToken.address, v = this.paires.get(a);
      if (!v || v.p.pairAddress === p.pairAddress || (p.liquidity?.quote || 0) > (v.p.liquidity?.quote || 0)) this.paires.set(a, {p, t: Date.now()});
    }
  }
  avant(etats) { this.paires.clear(); this.debut = Date.now() / 1000; this.ouvertes = etats.map(e => new Map(e.pos.filter(p => p.avis).map(p => [cle(p), p]))); }
  apres(etats) {
    etats.forEach((e, i) => {
      for (const p of e.pos) if (!p.avis && p.t >= this.debut) {
        const v = this.M && this.paires.get(p.mint), j = v ? juge(this.M, v.p, v.p.priceUsd / v.p.priceNative, v.t) : {avis: 'absent'};
        p.avis = j.avis; if (j.note != null) p.note = Math.round(j.note * 1e4) / 1e4;
      }
      for (const x of e.trades) { const p = this.ouvertes[i].get(cle(x)); if (p) { x.avis = p.avis; if (p.note != null) x.note = p.note; } }
    });
    this.paires.clear();
  }
}
