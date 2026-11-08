"""Distribution historique : toutes les fenêtres de 48 séances (2021 -> 10/2026) pour l'agent S1+S2 et pour B4b, mêmes règles de compte."""
import sys, importlib.util
from datetime import date
import numpy as np, pandas as pd
sys.argv = ["x", "nq_all.pkl", "nq_yahoo.pkl", "outsim"]
spec = importlib.util.spec_from_file_location("sim", "code/sim_sept_nov_2026.py"); sim = importlib.util.module_from_spec(spec); spec.loader.exec_module(sim)
df = pd.read_pickle("nq_all.pkl"); df = df[df.ts.dt.date >= date(2020, 11, 1)]
days = sim.sessions(df)
sim.START, sim.END = date(2021, 1, 1), date(2026, 10, 30)
c12 = sim.s1_noise(days) + sim.s2_monday(days); cb = sim.b4b(days)
dl = [d["date"] for d in days if sim.START <= d["date"] <= sim.END and d["complete"]]
rng = np.random.default_rng(19)
def zero_edge(c):  # même volatilité, espérance ramenée à -coûts : on recentre le P&L
    out = [dict(x) for x in c if not x.get("saute")]; mu = np.mean([x["pnl_usd"] for x in out])
    for x in out: x["pnl_usd"] -= mu + 2 * x["n"]   # ~ coût d'un aller-retour (2 x 1 $ commission/glissement approx) ; espérance négative
    return out
res = []
for name, c in (("agent S1+S2", c12), ("B4b", cb), ("agent + B4b", c12 + cb), ("zéro edge (agent)", zero_edge(c12))):
    for s in range(0, len(dl) - 48, 5):
        w = dl[s:s + 48]; sub = [x for x in c if w[0] <= x["date"] <= w[-1]]
        _, _, eod = sim.ledger(sub, w)
        res.append(dict(strat=name, debut=w[0], pnl=eod.solde.iloc[-1] - 50000, reussi=eod.statut.str.startswith("OBJECTIF").any(), echoue=eod.statut.str.startswith("ÉCHOUÉ").any()))
R = pd.DataFrame(res)
print(R.groupby("strat").agg(fenetres=("pnl", "size"), p5=("pnl", lambda x: x.quantile(.05)), mediane=("pnl", "median"), p95=("pnl", lambda x: x.quantile(.95)),
      perdantes=("pnl", lambda x: (x < 0).mean()), objectif=("reussi", "mean"), echec=("echoue", "mean")).round(2).to_string())
for name, val in (("agent S1+S2", 2277.39), ("B4b", 1637.20), ("agent + B4b", 3472.68)):
    x = R[R.strat == name].pnl; print(name, "rang centile du résultat sept-nov :", round(100 * (x < val).mean(), 1))
R.to_csv("outsim/fenetres_48_seances.csv", index=False)
