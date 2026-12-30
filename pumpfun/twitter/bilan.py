"""Bilan selon PROTOCOLE.md : python3 bilan.py etat_twitter.json"""
import json, math, sys, time
def stat(v):
    n = len(v); m = sum(v) / n
    s = math.sqrt(sum((x - m) ** 2 for x in v) / (n - 1)) if n > 1 else float('nan')
    return n, m, m - 1.96 * s / math.sqrt(n), m + 1.96 * s / math.sqrt(n)
def bilan(e):
    L = []; T = e['trades']; jours = lambda ts: len({time.strftime('%F', time.gmtime(t['t'])) for t in ts})
    for r in 'TMXH':
        for so in ('R15', 'R20'):
            ts = [t for t in T if t['regle'] == r and t['sortie'] == so]
            if not ts: continue
            v = sorted(t['net'] for t in ts); n, m, b, h = stat(v)
            L.append(f"{r} {so} : {n} achats, {jours(ts)} j, net moyen {m:+.1%} [{b:+.1%} ; {h:+.1%}], sans les 3 meilleurs {sum(v[:-3]) / (n - 3) if n > 3 else float('nan'):+.1%}, mise reprise {sum(t['mise_reprise'] for t in ts) / n:.0%}")
    P = {}
    for t in T:
        if t['regle'] != 'H': P.setdefault(t['id'], {})[t['sortie']] = t
    P = [p for p in P.values() if len(p) == 2]
    if P:
        n, m, b, h = stat([p['R15']['net'] - p['R20']['net'] for p in P]); j = jours([p['R15'] for p in P])
        v = 'pas encore décidable' if n < 100 or j < 5 else 'R15' if b > 0 else 'R20' if h < 0 else 'R15 par défaut (pas de différence prouvée)'
        L.append(f'R15 moins R20 : {m:+.1%} [{b:+.1%} ; {h:+.1%}] sur {n} achats, {j} j : {v}')
    return '\n'.join(L) or 'Aucun achat fermé.'
if __name__ == '__main__': print(bilan(json.load(open(sys.argv[1]))))
