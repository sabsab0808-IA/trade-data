"""Bilan selon PROTOCOLE.md : python3 bilan.py etat_twitter.json"""
import json, math, sys, time
Z = 2.64
def student(z, v):
    """Seuil de Student (Cornish-Fisher) pour v degrés de liberté : z = 2,64 donne 3,11 à 14 jours."""
    return z + (z**3 + z) / (4 * v) + (5 * z**5 + 16 * z**3 + 3 * z) / (96 * v**2) + (3 * z**7 + 19 * z**5 + 17 * z**3 - 15 * z) / (384 * v**3)
def stat(v):
    """v : [(heure, gain)]. Rend n, moyenne, bornes et jours, avec une erreur calculée par journée."""
    n = len(v); m = sum(x for _, x in v) / n; J = {}
    for t, x in v: J.setdefault(int(t // 86400), []).append(x - m)
    g = len(J)
    e = student(Z, g - 1) * math.sqrt(g / (g - 1) * sum(sum(x) ** 2 for x in J.values())) / n if g > 4 else math.inf
    return n, m, m - e, m + e, g
def bilan(e):
    L = []; T = [t for t in e['trades'] if not any(t['t'] <= c['debut'] and t['tx'] >= c['fin'] for c in e.get('coupures', []))]      # positions sans surveillance pendant un arrêt
    if len(T) < len(e['trades']): L.append(f"{len(e['trades']) - len(T)} ventes écartées, ouvertes pendant un arrêt du robot")
    for r in 'TMXH':
        for so in ('R15', 'R20'):
            ts = [t for t in T if t['regle'] == r and t['sortie'] == so]
            if not ts: continue
            n, m, b, h, j = stat([(t['t'], t['net']) for t in ts]); v = sorted(t['net'] for t in ts)
            L.append(f"{r} {so} : {n} achats, {j} j, net moyen {m:+.1%} [{b:+.1%} ; {h:+.1%}], sans les 3 meilleurs {sum(v[:-3]) / (n - 3) if n > 3 else math.nan:+.1%}, mise reprise {sum(t['mise_reprise'] for t in ts) / n:.0%}")
    P = {}
    for t in T:
        if t['regle'] != 'H': P.setdefault((t['mint'], int(t['t'])), {})[t['sortie']] = t
    P = [p for p in P.values() if len(p) == 2]
    if P:
        n, m, b, h, j = stat([(p['R15']['t'], p['R15']['net'] - p['R20']['net']) for p in P])
        v = 'pas encore décidable' if n < 100 or j < 14 else 'R15' if b > 0 else 'R20' if h < 0 else 'R15 par défaut (pas de différence prouvée)'
        L.append(f'R15 moins R20 : {m:+.1%} [{b:+.1%} ; {h:+.1%}] sur {n} achats, {j} j : {v}')
    return '\n'.join(L) or 'Aucun achat fermé.'
if __name__ == '__main__':
    with open(sys.argv[1]) as f: print(bilan(json.load(f)))
