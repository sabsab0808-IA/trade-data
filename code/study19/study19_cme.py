"""Étude 19 — Partie B : orderflow de volume sur NQ / ES (Databento ohlcv-1m, 2010 -> 10/2026).

Usage : python3 -I study19_cme.py <nq.pkl> <es.pkl> <news_calendar.csv> <fomc_2010_2020.txt> <sortie>
Règles figées dans le doc 26. Train 2010-2019, test 2020 -> 10/2026. Coûts : 1 $ / micro + 1 tick par ordre au marché.
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd

NQP, ESP, NEWS, FOMC_OLD, OUT = sys.argv[1:6]; OUT = Path(OUT); OUT.mkdir(parents=True, exist_ok=True)
SPEC = {"NQ": dict(pv=2.0, tick=0.25, bin=1.0), "ES": dict(pv=5.0, tick=0.25, bin=0.25)}
L = 390; RNG = np.random.default_rng(19)
news = set(pd.to_datetime(pd.read_csv(NEWS).date).dt.date)
try:
    news |= set(pd.to_datetime(pd.read_csv(FOMC_OLD, header=None)[0]).dt.date)
except Exception:  # noqa: BLE001
    pass


def build_days(pkl):
    df = pd.read_pickle(pkl)
    tod = df.ts.dt.hour * 60 + df.ts.dt.minute
    x = df[(tod >= 570) & (tod < 960)].copy(); x["k"] = (tod[x.index] - 570).astype(int); x["d"] = x.ts.dt.date
    days = []
    for d, g in x.groupby("d", sort=True):
        if len(g) < 0.8 * L:
            continue
        o = np.full(L, np.nan); h = o.copy(); l = o.copy(); c = o.copy(); v = np.zeros(L); k = g.k.to_numpy()
        o[k], h[k], l[k], c[k], v[k] = g.open, g.high, g.low, g.close, g.volume
        c = pd.Series(c).ffill().bfill().to_numpy(); m = np.isnan(o); o[m] = h[m] = l[m] = c[m]
        days.append(dict(date=d, o=o, h=h, l=l, c=c, v=v, inst=g.instrument_id.mode().iloc[0]))
    return days


def profile(day, binsz):
    lo, hi = np.floor(np.nanmin(day["l"]) / binsz) * binsz, np.ceil(np.nanmax(day["h"]) / binsz) * binsz
    edges = np.arange(lo, hi + binsz, binsz); vol = np.zeros(len(edges))
    for hh, ll, vv in zip(day["h"], day["l"], day["v"]):
        a, b = int(round((ll - lo) / binsz)), int(round((hh - lo) / binsz))
        vol[a:b + 1] += vv / (b - a + 1)
    poc = int(np.argmax(vol)); tot = vol.sum(); a = b = poc; s = vol[poc]
    while s < 0.7 * tot and (a > 0 or b < len(vol) - 1):
        up = vol[b + 1] if b < len(vol) - 1 else -1; dn = vol[a - 1] if a > 0 else -1
        if up >= dn:
            b += 1; s += up
        else:
            a -= 1; s += dn
    return edges[a], edges[b], edges[poc]


def run(day, i0, d, entry, stop, target, i_exit, sp, check_vwap=None):
    """Retourne (pnl par contrat en $, sortie). Stop et cible dans la même bougie = perte (stop)."""
    o, h, l, c, tk = day["o"], day["h"], day["l"], day["c"], sp["tick"]
    for j in range(i0, L):
        hit_s = (l[j] <= stop) if d > 0 else (h[j] >= stop)
        hit_t = target is not None and ((h[j] >= target) if d > 0 else (l[j] <= target))
        if hit_s:
            px = o[j] if ((d > 0 and o[j] < stop) or (d < 0 and o[j] > stop)) else stop
            return (px - d * tk - entry) * d * sp["pv"] - 1.0, "stop"
        if hit_t:
            return (target - entry) * d * sp["pv"] - 1.0, "cible"
        if check_vwap is not None and check_vwap(j, d):
            return (c[j] - d * tk - entry) * d * sp["pv"] - 1.0, "vwap"
        if j >= i_exit:
            return (c[j] - d * tk - entry) * d * sp["pv"] - 1.0, "temps"
    return (c[L - 1] - d * tk - entry) * d * sp["pv"] - 1.0, "temps"


def trade(day, t, d, risk_pts, tgt_R, H, sp, meta, target_px=None, vwap_exit=None):
    """Entrée ouverture t+1 (+1 tick). Calcule aussi le sens inverse (placebo)."""
    if t + 1 >= L - 2 or risk_pts < 4 * sp["tick"]:
        return None
    res = {}
    for dd in (d, -d):
        entry = day["o"][t + 1] + dd * sp["tick"]; stop = entry - dd * risk_pts
        if target_px is not None:
            tgt = target_px if dd == d else entry - (target_px - entry)
        else:
            tgt = entry + dd * tgt_R * risk_pts if tgt_R else None
        chk = (lambda j, s, _d=dd: vwap_exit(j, _d)) if vwap_exit is not None else None
        pnl, why = run(day, t + 1, dd, entry, stop, tgt, min(L - 2, t + 1 + H), sp, chk)
        res[dd] = (pnl, why)
    rk = risk_pts * sp["pv"] + 1.0
    return dict(meta, t=t, sens=d, R=res[d][0] / rk, R_inverse=res[-d][0] / rk, sortie=res[d][1], pnl_usd=res[d][0], risque_usd=rk)


def strategies(days, mk):
    sp = SPEC[mk]; out = []
    atr14 = [np.nan] * len(days)
    for k in range(14, len(days)):
        atr14[k] = np.mean([np.nanmax(days[k - m]["h"]) - np.nanmin(days[k - m]["l"]) for m in range(1, 15)]) / days[k - 1]["c"][-1]
    for k in range(15, len(days)):
        day, prev = days[k], days[k - 1]
        if day["date"] in news or day["inst"] != prev["inst"]:
            continue
        o, h, l, c, v = day["o"], day["h"], day["l"], day["c"], day["v"]
        base = dict(marche=mk, date=day["date"], annee=day["date"].year, atr=atr14[k])
        dirday = np.sign(c - o[0])
        hod = np.maximum.accumulate(h); lod = np.minimum.accumulate(l)
        v20 = pd.Series(v).shift(1).rolling(20).mean().to_numpy()
        # ---- B1 règle des 80 %
        val, vah, poc = profile(prev, sp["bin"])
        if o[0] > vah or o[0] < val:
            d = -1 if o[0] > vah else 1; cl30 = [c[t] for t in range(29, L, 30)]
            for q in range(1, len(cl30)):
                t = 30 * q + 29
                if t > 270:
                    break
                if all(val <= cl30[z] <= vah for z in (q - 1, q)):
                    entry = o[t + 1] + d * sp["tick"]; ext = hod[t] if d < 0 else lod[t]
                    risk = abs(ext + (-d) * sp["tick"] - entry); tgt = val if d < 0 else vah
                    if (tgt - entry) * d > 0:
                        r = trade(day, t, d, risk, None, L, sp, dict(base, signal="B1 règle des 80 %", force=abs(o[0] - (vah if d < 0 else val)) / (vah - val + 1e-9)), target_px=tgt)
                        if r:
                            out.append(r)
                    break
        # ---- B2 absorption à l'extrême du jour
        busy = -1
        for t in range(30, L - 3):
            if t <= busy or np.isnan(v20[t]) or v20[t] <= 0:
                continue
            mid = (h[t] + l[t]) / 2
            if h[t] > hod[t - 1] and v[t] >= 4 * v20[t] and c[t] < mid:
                d, risk = -1, h[t] + sp["tick"] - o[t + 1]
            elif l[t] < lod[t - 1] and v[t] >= 4 * v20[t] and c[t] > mid:
                d, risk = 1, o[t + 1] - (l[t] - sp["tick"])
            else:
                continue
            r = trade(day, t, d, risk, 2.0, 60, sp, dict(base, signal="B2 absorption extrême du jour", force=v[t] / v20[t], tendance=d * dirday[t]))
            if r:
                out.append(r); busy = t + 60
        # ---- B3 divergence du delta estimé (CLV)
        rng_ = h - l; clv = np.where(rng_ > 0, ((c - l) - (h - c)) / np.where(rng_ > 0, rng_, 1), 0) * v
        d30 = pd.Series(clv).rolling(30).sum().to_numpy(); busy = -1
        for t in range(60, L - 3):
            if t <= busy:
                continue
            if h[t] > hod[t - 1] and d30[t] < 0:
                d = -1
            elif l[t] < lod[t - 1] and d30[t] > 0:
                d = 1
            else:
                continue
            risk = h[t - 29:t + 1].max() - l[t - 29:t + 1].min()
            r = trade(day, t, d, risk, None, 30, sp, dict(base, signal="B3 divergence delta estimé", force=abs(d30[t]) / (v[t - 29:t + 1].sum() + 1e-9), tendance=d * dirday[t]))
            if r:
                out.append(r); busy = t + 30
        # ---- B4 bandes de VWAP
        tp = (h + l + c) / 3; cv = np.cumsum(v); vw = np.cumsum(tp * v) / np.maximum(cv, 1)
        var = np.maximum(np.cumsum(v * tp ** 2) / np.maximum(cv, 1) - vw ** 2, 0); sd = np.sqrt(var)
        for variant in ("a", "b"):
            busy = -1
            for t in range(60, L - 3):
                if t <= busy or np.isnan(v20[t]) or v20[t] <= 0:
                    continue
                up, dn = c[t] > vw[t] + 2 * sd[t], c[t] < vw[t] - 2 * sd[t]
                if not (up or dn):
                    continue
                if variant == "a" and v[t] < v20[t]:
                    d = -1 if up else 1; name = "B4a retour VWAP (volume faible)"
                    tgt = vw[t]
                    r = trade(day, t, d, sd[t], None, 60, sp, dict(base, signal=name, force=v20[t] / max(v[t], 1), tendance=d * dirday[t]), target_px=tgt)
                elif variant == "b" and v[t] >= 2 * v20[t]:
                    d = 1 if up else -1; name = "B4b cassure bande (volume fort)"
                    vwap_exit = (lambda j, dd, _vw=vw, _c=c: (_c[j] < _vw[j]) if dd > 0 else (_c[j] > _vw[j]))
                    r = trade(day, t, d, sd[t], None, 60, sp, dict(base, signal=name, force=v[t] / v20[t], tendance=d * dirday[t]), vwap_exit=vwap_exit)
                else:
                    continue
                if r:
                    out.append(r); busy = t + 60
    return out


def st(R):
    R = np.asarray(R, float)
    if len(R) < 2:
        return dict(n=len(R), moy_R=np.nan, t=np.nan, gagnants=np.nan)
    return dict(n=len(R), moy_R=R.mean(), t=R.mean() / R.std(ddof=1) * np.sqrt(len(R)), gagnants=100 * (R > 0).mean())


def main():
    allt = []
    for mk, p in (("NQ", NQP), ("ES", ESP)):
        days = build_days(p); print(mk, len(days), "séances"); allt += strategies(days, mk)
    T = pd.DataFrame(allt); T["periode"] = np.where(T.annee <= 2019, "train 2010-19", "test 2020-26")
    T.to_csv(OUT / "cme_trades.csv", index=False)
    rows, yrs, grid = [], [], []
    for (mk, sg), g in T.groupby(["marche", "signal"]):
        for per, gp in g.groupby("periode"):
            s = st(gp.R)
            pl = np.array([np.where(RNG.random(len(gp)) < 0.5, gp.R, gp.R_inverse).mean() for _ in range(200)])
            pos_years = np.mean([x.R.mean() > 0 for _, x in gp.groupby("annee")])
            rows.append(dict(marche=mk, signal=sg, periode=per, **s, pnl_moyen_usd=gp.pnl_usd.mean(), placebo_975_R=np.quantile(pl, 0.975),
                             annees_positives_pct=100 * pos_years))
        for y, gy in g.groupby("annee"):
            yrs.append(dict(marche=mk, signal=sg, annee=y, **st(gy.R)))
        # ---- grille de conditions
        if "tendance" in g and g.tendance.notna().any():
            tr = g[g.periode.str.startswith("train")]; te = g[~g.periode.str.startswith("train")]
            vq = tr.atr.quantile([1 / 3, 2 / 3]).to_numpy(); fm = tr.force.median()
            def cells(x):
                hb = np.digitize(x.t, [90, 180, 270]); tdir = np.where(x.tendance > 0, 1, -1); vv = np.digitize(x.atr, vq); ff = (x.force > fm).astype(int)
                return hb, tdir, vv, ff
            a, b = cells(tr), cells(te); best = None
            for h_ in range(4):
                for td in (1, -1):
                    for v_ in range(3):
                        for f_ in (0, 1):
                            m1 = (a[0] == h_) & (a[1] == td) & (a[2] == v_) & (a[3] == f_)
                            if m1.sum() < 100:
                                continue
                            s1 = st(tr.R[m1])
                            if best is None or s1["moy_R"] > best[0]["moy_R"]:
                                m2 = (b[0] == h_) & (b[1] == td) & (b[2] == v_) & (b[3] == f_)
                                best = (s1, st(te.R[m2]), dict(tranche=["10:00-11:00", "11:00-12:30", "12:30-14:00", "14:00-16:00"][h_],
                                                                 tendance_jour="avec" if td > 0 else "contre", volatilite=["basse", "moyenne", "haute"][v_], signal_fort=bool(f_)))
            if best:
                grid.append(dict(marche=mk, signal=sg, **best[2], n_train=best[0]["n"], R_train=best[0]["moy_R"], t_train=best[0]["t"],
                                 n_test=best[1]["n"], R_test=best[1]["moy_R"], t_test=best[1]["t"]))
    R = pd.DataFrame(rows).round(4); R.to_csv(OUT / "cme_resultats.csv", index=False)
    pd.DataFrame(yrs).round(4).to_csv(OUT / "cme_par_annee.csv", index=False)
    G = pd.DataFrame(grid).round(4); G.to_csv(OUT / "cme_grille.csv", index=False)
    pd.set_option("display.width", 250)
    print(R.to_string()); print(G.to_string())


if __name__ == "__main__":
    main()
