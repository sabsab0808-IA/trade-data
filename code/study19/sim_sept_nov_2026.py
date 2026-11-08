"""Simulation du 01/09/2026 au 06/11/2026 sur un compte fictif de 50 000 $ (règles Topstep 50K du projet).

Stratégies : S1 noise area V4 + S2 lundi acheteur, code identique à l'agent (doc 16), START avancé au 01/09/2026.
En plus, à titre indicatif : B4b (cassure de bande VWAP + volume fort, NQ), meilleure variante de l'étude 19 en test, non retenue.
Données : Databento NQ (jusqu'au 30/10) + Yahoo NQ=F 1 min (02/11 -> 06/11).
Usage : python3 -I sim_sept_nov_2026.py <nq.pkl databento> <nq_yahoo.pkl> <sortie>
"""
import sys
from datetime import date
from pathlib import Path
import numpy as np, pandas as pd

DB, YH, OUT = sys.argv[1], sys.argv[2], Path(sys.argv[3]); OUT.mkdir(parents=True, exist_ok=True)
START, END = date(2026, 9, 1), date(2026, 11, 6)
SP = dict(pv=2.0, tick=0.25, comm=1.0)
S0, S1_ = 570, 960; L = S1_ - S0
FOMC = {date(2026, 9, 16): 14 * 60, date(2026, 10, 28): 14 * 60}
TOP = dict(capital=50_000.0, mll=2_000.0, objectif=3_000.0, consistance=0.55, dll=1_000.0, max_trades_jour=2,
           risque_max_trade=250.0, risque_max_lundi=600.0, risque_ouvert_max=850.0)


def sessions(df):
    tod = df.ts.dt.hour * 60 + df.ts.dt.minute
    x = df[(tod >= S0) & (tod < S1_)].copy(); x["k"] = (tod[x.index] - S0).astype(int); x["d"] = x.ts.dt.date
    out = []
    for d, g in x.groupby("d"):
        if len(g) < 30:
            continue
        o = np.full(L, np.nan); h = o.copy(); l = o.copy(); c = o.copy(); v = np.zeros(L); k = g.k.to_numpy()
        o[k], h[k], l[k], c[k], v[k] = g.open, g.high, g.low, g.close, g.volume
        first = np.flatnonzero(~np.isnan(c))[0]
        o[:first] = h[:first] = l[:first] = c[:first] = o[first]
        c = pd.Series(c).ffill().to_numpy(); m = np.isnan(o); o[m] = h[m] = l[m] = c[m]
        out.append(dict(date=d, o=o, h=h, l=l, c=c, v=v, n=len(g), complete=len(g) >= 0.8 * L,
                        close=g[g.k <= L - 2].close.iloc[-1] if (g.k <= L - 2).any() else g.close.iloc[-1]))
    for i in range(1, len(out)):
        out[i]["pc"] = out[i - 1]["close"]
    out[0]["pc"] = np.nan
    return out


def run_trade(day, i0, d, entry, stop, i_exit, sp, check=None):
    o, h, l, c, tick = day["o"], day["h"], day["l"], day["c"], sp["tick"]; mae = 0.0
    for j in range(i0, L):
        mae = max(mae, (entry - l[j]) if d > 0 else (h[j] - entry))
        if (l[j] <= stop) if d > 0 else (h[j] >= stop):
            px = o[j] if ((d > 0 and o[j] < stop) or (d < 0 and o[j] > stop)) else stop
            return px - d * tick, "stop", j, mae
        if j >= i_exit:
            return c[j] - d * tick, "fin de séance", j, mae
        if check is not None and check(j, d):
            return o[j + 1] - d * tick, "repasse la bande/VWAP", j + 1, mae
    return c[L - 1] - d * tick, "fin de séance", L - 1, mae


def exit_index(dd):
    i = L - 2; t = FOMC.get(dd)
    if t is not None:
        i = min(i, min(13 * 60 + 55, t - 5) - S0 - 1)
    return i


def hhmm(i):
    m = S0 + i
    return f"{m // 60:02d}:{m % 60:02d}"


def s1_noise(days):
    cand = []
    for k in range(14, len(days)):
        day = days[k]
        if not (START <= day["date"] <= END) or not day["complete"] or any(not days[k - m]["complete"] for m in range(1, 15)):
            continue
        O, PC = day["o"][0], day["pc"]
        sig = np.mean([np.abs(days[k - m]["c"] / days[k - m]["o"][0] - 1) for m in range(1, 15)], axis=0)
        ub, lb = max(O, PC) * (1 + 1.5 * sig), min(O, PC) * (1 - 1.5 * sig)
        o, h, l, c, v = day["o"], day["h"], day["l"], day["c"], day["v"]
        cv = np.cumsum(v); vwap = np.where(cv > 0, np.cumsum((h + l + c) / 3 * v) / np.maximum(cv, 1e-9), c)
        ie = exit_index(day["date"]); checks = set(range(29, L - 30, 30)); last_entry = max([t for t in checks if t < ie] + [-1])

        def check(j, d):
            return j in checks and (c[j] < max(ub[j], vwap[j]) if d > 0 else c[j] > min(lb[j], vwap[j]))
        n_ent, t, forbid = 0, 29, (None, 0)
        while t <= last_entry and n_ent < 3:
            if t in checks:
                d = 1 if c[t] > ub[t] else (-1 if c[t] < lb[t] else 0)
                if forbid[0] == t and d == forbid[1]:
                    d = 0
                if d:
                    entry = o[t + 1] + d * SP["tick"]; risk = sig[t] * O; n = int(TOP["risque_max_trade"] // (risk * SP["pv"]))
                    if risk >= 4 * SP["tick"] and n >= 1:
                        x, why, jx, mae = run_trade(day, t + 1, d, entry, entry - d * risk, ie, SP, check)
                        cand.append(dict(date=day["date"], heure=hhmm(t + 1), i=t + 1, strat="S1 noise area", sens=d, n=n, entree=entry,
                                         stop=entry - d * risk, sortie=x, heure_sortie=hhmm(jx), j_out=jx, raison=why, risque_usd=n * risk * SP["pv"],
                                         mae_usd=n * mae * SP["pv"], pnl_usd=n * ((x - entry) * d * SP["pv"] - SP["comm"])))
                        n_ent += 1
                        if why.startswith("repasse"):
                            t = jx - 1; forbid = (t, d); continue
                        t = jx
            t += 1
    return cand


def s2_monday(days):
    cand = []
    for k in range(14, len(days)):
        day = days[k]
        if not (START <= day["date"] <= END) or day["date"].weekday() != 0 or not day["complete"]:
            continue
        atr = np.mean([days[k - m]["h"].max() - days[k - m]["l"].min() for m in range(1, 15)])
        entry = day["o"][0] + SP["tick"]; risk = 0.5 * atr
        if risk * SP["pv"] > TOP["risque_max_lundi"]:
            cand.append(dict(date=day["date"], heure="09:30", i=0, strat="S2 lundi acheteur", sens=1, n=0, entree=entry, stop=entry - risk, sortie=np.nan,
                             heure_sortie="", j_out=0, raison=f"sauté : stop {risk * SP['pv']:.0f} $ > 600 $", risque_usd=0, mae_usd=0, pnl_usd=0.0, saute=True))
            continue
        x, why, jx, mae = run_trade(day, 0, 1, entry, entry - risk, L - 2, SP)
        cand.append(dict(date=day["date"], heure="09:30", i=0, strat="S2 lundi acheteur", sens=1, n=1, entree=entry, stop=entry - risk, sortie=x,
                         heure_sortie=hhmm(jx), j_out=jx, raison=why, risque_usd=risk * SP["pv"], mae_usd=mae * SP["pv"], pnl_usd=(x - entry) * SP["pv"] - SP["comm"]))
    return cand


def b4b(days):
    """Étude 19, B4b (indicatif) : clôture au-delà de VWAP ± 2 σ après 10:30 avec volume ≥ 2 × moyenne 20 min -> on suit.
    Stop 1 σ, sortie au retour sous/sur la VWAP ou à 60 min. Taille : nombre de MNQ pour ≤ 250 $ de risque."""
    cand = []
    for day in days:
        if not (START <= day["date"] <= END) or not day["complete"]:
            continue
        o, h, l, c, v = day["o"], day["h"], day["l"], day["c"], day["v"]
        v20 = pd.Series(v).shift(1).rolling(20).mean().to_numpy()
        tp = (h + l + c) / 3; cv = np.cumsum(v); vw = np.cumsum(tp * v) / np.maximum(cv, 1)
        sd = np.sqrt(np.maximum(np.cumsum(v * tp ** 2) / np.maximum(cv, 1) - vw ** 2, 0)); busy = -1
        for t in range(60, L - 3):
            if t <= busy or np.isnan(v20[t]) or v20[t] <= 0 or v[t] < 2 * v20[t]:
                continue
            d = 1 if c[t] > vw[t] + 2 * sd[t] else (-1 if c[t] < vw[t] - 2 * sd[t] else 0)
            if not d:
                continue
            risk = sd[t]; n = int(TOP["risque_max_trade"] // (risk * SP["pv"]))
            if risk < 4 * SP["tick"] or n < 1:
                busy = t + 60; continue
            entry = o[t + 1] + d * SP["tick"]
            chk = lambda j, dd, _c=c, _vw=vw: (_c[j] < _vw[j]) if dd > 0 else (_c[j] > _vw[j])
            # sortie au retour VWAP : à la clôture de la bougie (comme l'étude 19)
            x, why, jx, mae = None, None, None, 0.0
            for j in range(t + 1, L):
                mae = max(mae, (entry - l[j]) if d > 0 else (h[j] - entry)); stop = entry - d * risk
                if (l[j] <= stop) if d > 0 else (h[j] >= stop):
                    px = o[j] if ((d > 0 and o[j] < stop) or (d < 0 and o[j] > stop)) else stop
                    x, why, jx = px - d * SP["tick"], "stop", j; break
                if chk(j, d):
                    x, why, jx = c[j] - d * SP["tick"], "retour VWAP", j; break
                if j >= min(L - 2, t + 61):
                    x, why, jx = c[j] - d * SP["tick"], "60 min", j; break
            cand.append(dict(date=day["date"], heure=hhmm(t + 1), i=t + 1, strat="B4b orderflow VWAP (indicatif)", sens=d, n=n, entree=entry, stop=entry - d * risk,
                             sortie=x, heure_sortie=hhmm(jx), j_out=jx, raison=why, risque_usd=n * risk * SP["pv"], mae_usd=n * mae * SP["pv"],
                             pnl_usd=n * ((x - entry) * d * SP["pv"] - SP["comm"])))
            busy = t + 60
    return cand


def ledger(cands, days_list):
    bal, peak_eod, best_day, status = TOP["capital"], TOP["capital"], 0.0, "En cours"
    taken, refused, eod = [], [], []
    by_day = {d: [] for d in days_list}
    for t in sorted([c for c in cands if not c.get("saute")], key=lambda r: (r["date"], r["i"])):
        by_day[t["date"]].append(t)
    for num, dd in enumerate(sorted(by_day), 1):
        if status.startswith("ÉCHOUÉ"):
            refused += [dict(t, refus="compte clôturé") for t in by_day[dd]]
            eod.append(dict(jour=num, date=dd, pnl_jour=0.0, solde=round(bal, 2), trades=0, statut=status)); continue
        floor = min(peak_eod - TOP["mll"], TOP["capital"]); day_pnl, n, worst, open_until = 0.0, 0, bal, []
        for t in by_day[dd]:
            open_risk = sum(r["risque_usd"] for r in open_until if r["_fin"] > t["i"])
            if n >= TOP["max_trades_jour"]:
                refused.append(dict(t, refus="2 trades max par jour")); continue
            if day_pnl <= -TOP["dll"]:
                refused.append(dict(t, refus="perte journalière max")); continue
            if open_risk + t["risque_usd"] > TOP["risque_ouvert_max"]:
                refused.append(dict(t, refus="risque ouvert > 850 $")); continue
            worst = min(worst, bal + day_pnl - t["mae_usd"]); day_pnl += t["pnl_usd"]; n += 1
            t2 = dict(t); t2["_fin"] = t["j_out"]; open_until.append(t2); taken.append(t)
        bal += day_pnl; best_day = max(best_day, day_pnl)
        if worst <= floor or bal <= floor:
            status = "ÉCHOUÉ (perte max touchée)"
        peak_eod = max(peak_eod, bal); target = max(TOP["objectif"], best_day / TOP["consistance"])
        if status == "En cours" and bal - TOP["capital"] >= target:
            status = f"OBJECTIF ATTEINT (jour {num})"
        eod.append(dict(jour=num, date=dd, pnl_jour=round(day_pnl, 2), solde=round(bal, 2), plancher=round(min(peak_eod - TOP["mll"], TOP["capital"]), 2),
                        objectif=round(target, 2), trades=n, statut=status))
    return taken, refused, pd.DataFrame(eod)


def main():
    db = pd.read_pickle(DB); yh = pd.read_pickle(YH)
    yh = yh[yh.ts.dt.date > db.ts.dt.date.max()]
    df = pd.concat([db[["ts", "open", "high", "low", "close", "volume"]], yh[["ts", "open", "high", "low", "close", "volume"]]]).sort_values("ts").reset_index(drop=True)
    df = df[df.ts.dt.date >= date(2026, 7, 15)]
    days = sessions(df); dl = [d["date"] for d in days if START <= d["date"] <= END and d["complete"]]
    print("séances simulées :", len(dl), dl[0], "->", dl[-1])
    c1, c2, c3 = s1_noise(days), s2_monday(days), b4b(days)
    res = {}
    for name, cands in (("agent (S1 + S2)", c1 + c2), ("S1 seule", c1), ("S2 seule", c2), ("B4b orderflow seule (indicatif)", c3), ("agent + B4b (indicatif)", c1 + c2 + c3)):
        taken, refused, eod = ledger(cands, dl); res[name] = (taken, refused, eod)
        pnl = eod.solde.iloc[-1] - TOP["capital"]; dd = (eod.solde.cummax() - eod.solde).max()
        w = [t for t in taken if t["pnl_usd"] > 0]
        print(f"{name:35s} trades {len(taken):3d} refusés {len(refused):2d} gagnants {len(w):3d} P&L {pnl:9.2f} $  solde {eod.solde.iloc[-1]:10.2f}  "
              f"pire baisse {dd:8.2f}  plus bas {eod.solde.min():10.2f}  statut {eod.statut.iloc[-1]}")
    taken, refused, eod = res["agent (S1 + S2)"]
    J = pd.DataFrame(taken + [dict(c, refus=c["raison"]) for c in c2 if c.get("saute")] + refused).sort_values(["date", "i"])
    J.to_csv(OUT / "sim_trades_agent.csv", index=False); eod.to_csv(OUT / "sim_jours_agent.csv", index=False)
    pd.DataFrame(res["agent + B4b (indicatif)"][0]).to_csv(OUT / "sim_trades_agent_b4b.csv", index=False)
    res["agent + B4b (indicatif)"][2].to_csv(OUT / "sim_jours_agent_b4b.csv", index=False)
    pd.DataFrame(c3).to_csv(OUT / "sim_trades_b4b.csv", index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
    print(eod.to_string(index=False))
    print(J[["date", "heure", "strat", "sens", "n", "entree", "stop", "sortie", "heure_sortie", "raison", "risque_usd", "pnl_usd"] + (["refus"] if "refus" in J else [])].to_string(index=False))
    m = eod.copy(); m["mois"] = pd.to_datetime(m.date).dt.to_period("M"); print(m.groupby("mois").pnl_jour.agg(["sum", "count"]))


if __name__ == "__main__":
    main()
