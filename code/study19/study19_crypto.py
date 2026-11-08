"""Étude 19 — Partie A : vrai orderflow (delta acheteur/vendeur agressif) sur BTCUSDT / ETHUSDT perpétuels Binance.

Usage : python3 -I study19_crypto.py <dossier zips klines> <dossier sortie>
Règles figées dans le doc 26 (pré-enregistrement). Train 2021-2023, test 2024 -> 10/2026.
"""
import sys, zipfile, io
from pathlib import Path
import numpy as np, pandas as pd

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
COST, COST_MAKER = 0.0012, 0.0004
RNG = np.random.default_rng(19)
TRAIN_END = pd.Timestamp("2024-01-01", tz="UTC"); TEST_END = pd.Timestamp("2026-11-01", tz="UTC")


def load(sym):
    parts = []
    for f in sorted(SRC.glob(f"{sym}-1m-*.zip")):
        with zipfile.ZipFile(f) as z:
            raw = z.read(z.namelist()[0])
        first = raw[:20].decode()
        df = pd.read_csv(io.BytesIO(raw), header=0 if first.startswith("open_time") else None)
        df = df.iloc[:, :11]; df.columns = ["ot", "o", "h", "l", "c", "v", "ct", "qv", "n", "tb", "tbq"]
        parts.append(df[["ot", "o", "h", "l", "c", "v", "tb"]])
    df = pd.concat(parts).drop_duplicates("ot").sort_values("ot")
    unit = "us" if df.ot.iloc[-1] > 1e14 else "ms"
    df["ts"] = pd.to_datetime(df.ot, unit=unit, utc=True)
    df = df.set_index("ts").drop(columns="ot")
    full = pd.date_range(df.index[0], df.index[-1], freq="1min")
    df = df.reindex(full); df["c"] = df.c.ffill()
    for k in "ohl":
        df[k] = df[k].fillna(df.c)
    df[["v", "tb"]] = df[["v", "tb"]].fillna(0)
    return df


def features(df):
    f = pd.DataFrame(index=df.index)
    c, v = df.c, df.v
    delta = 2 * df.tb - v
    f["c"], f["o"] = c, df.o
    f["delta1"], f["v1"] = delta, v
    f["d5"], f["v5"] = delta.rolling(5).sum(), v.rolling(5).sum()
    f["ratio5"] = f.d5 / f.v5.replace(0, np.nan)
    f["r5"] = c / c.shift(5) - 1
    f["amp5"] = (c / c.shift(5) - 1).abs().rolling(1440).mean()
    f["d60"] = delta.rolling(60).sum()
    f["hi60"] = c.shift(1).rolling(60).max(); f["lo60"] = c.shift(1).rolling(60).min()
    f["vavg60"] = v.shift(1).rolling(60).mean()
    f["r24"] = c / c.shift(1440) - 1
    f["ratio1"] = delta / v.replace(0, np.nan)
    ny = f.index.tz_convert("America/New_York"); m = ny.hour * 60 + ny.minute
    f["ny"] = (m >= 570) & (m < 960)
    f["hb"] = f.index.hour // 6           # tranche horaire UTC (4)
    return f


def signals(f, q95):
    s = {}
    a = f.ratio5.abs(); sg = np.sign(f.ratio5)
    strong = a >= q95
    moved = sg * f.r5 > 0.1 * f.amp5
    s["A1 continuation delta"] = (strong & moved) * sg
    s["A2 absorption"] = (strong & ~moved) * (-sg)
    up = (f.c > f.hi60) & (f.d60 < 0); dn = (f.c < f.lo60) & (f.d60 > 0)
    s["A3 divergence CVD"] = pd.Series(np.where(up, -1, np.where(dn, 1, 0)), index=f.index)
    clim = (f.v1 >= 5 * f.vavg60) & (f.ratio1.abs() >= 0.3)
    s["A4 climax volume"] = clim * (-np.sign(f.ratio1))
    return {k: v.fillna(0).astype(int).to_numpy() for k, v in s.items()}


def simulate(sig, o, H):
    """Une position à la fois. Signal à la clôture de t -> entrée ouverture t+1 -> sortie ouverture t+1+H."""
    idx, out = np.flatnonzero(sig), []
    nxt = -1; n = len(o)
    for t in idx:
        if t < nxt or t + 1 + H >= n:
            continue
        g = sig[t] * (o[t + 1 + H] / o[t + 1] - 1)
        out.append((t, sig[t], g)); nxt = t + 1 + H
    return out


def stats(g, cost):
    g = np.asarray(g)
    if len(g) < 2:
        return dict(n=len(g), net_pct=np.nan, t=np.nan, gagnants=np.nan)
    net = g - cost
    return dict(n=len(g), brut_pct=100 * g.mean(), net_pct=100 * net.mean(), t=net.mean() / net.std(ddof=1) * np.sqrt(len(net)),
                gagnants=100 * (net > 0).mean())


def main():
    rows, years, grid, ics = [], [], [], []
    for sym in ("BTCUSDT", "ETHUSDT"):
        df = load(sym); f = features(df)
        f = f[f.index < TEST_END]
        tr = f.index < TRAIN_END
        q95 = f.ratio5[tr].abs().quantile(0.95)
        voltr = f.amp5[tr].quantile([1 / 3, 2 / 3]).to_numpy()
        # ---- A0 diagnostic : corrélation de rang delta -> rendement futur (échantillon toutes les 5 min)
        c = f.c
        for per, mask in (("train", tr), ("test", ~tr)):
            sub = slice(None, None, 5)
            for dk, dname in (("ratio1", "delta 1 min"), ("ratio5", "delta 5 min")):
                x = f[dk][mask].iloc[sub]
                for H in (0, 1, 5, 15, 60):
                    if H == 0:
                        y = (c / c.shift(1 if dk == "ratio1" else 5) - 1)[mask].iloc[sub]; lab = "simultané"
                    else:
                        y = (c.shift(-H) / c - 1)[mask].iloc[sub]; lab = f"futur {H} min"
                    j = pd.concat([x, y], axis=1).dropna()
                    ics.append(dict(marche=sym, periode=per, mesure=dname, horizon=lab, corr_rang=round(j.iloc[:, 0].rank().corr(j.iloc[:, 1].rank()), 4), n=len(j)))
        S = signals(f, q95); o = f.o.to_numpy(); years_arr = f.index.year.to_numpy(); ny = f.ny.to_numpy()
        hb, trend, volq = f.hb.to_numpy(), np.sign(f.r24.fillna(0)).to_numpy(), np.digitize(f.amp5.fillna(0).to_numpy(), voltr)
        strength = (f.ratio5.abs() >= f.ratio5[tr].abs().quantile(0.975)).to_numpy()
        trmask = tr
        for name, sig in S.items():
            for H in ((30, 60) if name.startswith("A3") else (15, 60)):
                tt = simulate(sig, o, H)
                if not tt:
                    continue
                T = np.array([t for t, _, _ in tt]); D = np.array([d for _, d, _ in tt]); G = np.array([g for _, _, g in tt])
                is_tr = trmask[T]
                for scope, m_scope in (("toutes heures", np.ones(len(T), bool)), ("séance NY", ny[T])):
                    for per, mper in (("train 2021-23", is_tr), ("test 2024-26", ~is_tr)):
                        m = m_scope & mper; g = G[m]
                        st = stats(g, COST); stm = stats(g, COST_MAKER)
                        # placebo : sens au hasard, mêmes moments
                        if len(g) > 10:
                            pl = np.array([(RNG.choice([-1, 1], len(g)) * np.abs(g) * np.sign(g * 1)).mean() for _ in range(200)])
                            p975 = 100 * (np.quantile(pl, 0.975) - COST)
                        else:
                            p975 = np.nan
                        rows.append(dict(marche=sym, signal=name, sortie_min=H, heures=scope, periode=per, **st,
                                         net_pct_entree_passive=stm["net_pct"], t_passive=stm["t"], placebo_975_net_pct=p975))
                    mt = m_scope & ~is_tr
                    for y in sorted(set(years_arr[T[mt]])):
                        g = G[mt & (years_arr[T] == y)]; st = stats(g, COST)
                        years.append(dict(marche=sym, signal=name, sortie_min=H, heures=scope, annee=y, n=st["n"], net_pct=st["net_pct"]))
                # ---- C : grille de conditions (48 cases)
                best = None
                for h_ in range(4):
                    for tdir in (1, -1):
                        for vq in range(3):
                            for stg in (0, 1):
                                cell = (hb[T] == h_) & ((trend[T] * D) == tdir) & (volq[T] == vq) & (strength[T] == bool(stg))
                                gtr, gte = G[cell & is_tr], G[cell & ~is_tr]
                                if len(gtr) < 100:
                                    continue
                                str_ = stats(gtr, COST)
                                if best is None or str_["net_pct"] > best[0]["net_pct"]:
                                    best = (str_, stats(gte, COST), dict(tranche_utc=f"{6*h_:02d}-{6*h_+6:02d}h", tendance_24h="avec" if tdir > 0 else "contre",
                                                                         volatilite=["basse", "moyenne", "haute"][vq], signal_tres_fort=bool(stg)))
                if best:
                    grid.append(dict(marche=sym, signal=name, sortie_min=H, **best[2], n_train=best[0]["n"], net_train_pct=best[0]["net_pct"], t_train=best[0]["t"],
                                     n_test=best[1]["n"], net_test_pct=best[1]["net_pct"], t_test=best[1]["t"]))
        print(sym, "ok", len(f))
    R = pd.DataFrame(rows).round(4); R.to_csv(OUT / "crypto_resultats.csv", index=False)
    pd.DataFrame(years).round(4).to_csv(OUT / "crypto_par_annee.csv", index=False)
    pd.DataFrame(grid).round(4).to_csv(OUT / "crypto_grille.csv", index=False)
    pd.DataFrame(ics).to_csv(OUT / "crypto_diagnostic_ic.csv", index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
    print(pd.DataFrame(ics).pivot_table(index=["marche", "mesure", "horizon"], columns="periode", values="corr_rang"))
    print(R[["marche", "signal", "sortie_min", "heures", "periode", "n", "brut_pct", "net_pct", "t", "gagnants", "net_pct_entree_passive", "t_passive", "placebo_975_net_pct"]].to_string())
    print(pd.DataFrame(grid).to_string())


if __name__ == "__main__":
    main()
