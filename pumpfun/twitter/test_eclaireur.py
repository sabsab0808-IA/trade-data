import json, os, tempfile, unittest
from unittest import mock
import eclaireur as E, bilan
T0 = 1798650000.0; A = 'A' * 40 + 'pump'
def cot(px=1e-6, **k): return {**dict(nom='AAA', pool='P', px=px, liq=200., solusd=60., mc=1000., v5=50., b5=100, s5=50, c5=.2, age=600), **k}
def tweet(t): return f'https://x.com/a/status/{(int(t * 1000) - 1288834974657) << 22}?s=20'
class Faux:
    def __init__(s, prix, lien, liens2=None): s.t = T0; s.p = prix; s.l = lien; s.l2 = liens2 or {}; s.appels = 0; s.pool = 'P'; s.vieux = lambda t: 0; s.m = None
    def now(s): return s.t
    def sleep(s, x): s.t += max(0, x)
    def eur(s): return 1.0
    def decouvre(s): return {A: s.l, **s.l2}
    def prix(s, ms):
        c = s.p(s.t - T0); return ({A: {**c, 'lu': s.t - s.vieux(s.t - T0)}} if c and A in ms else {}), {}
    def fiche(s, m): return s.pool
    def mentions(s, m): s.appels += 1; return s.m
def joue(prix, lien, sec=2400, vieux=None, pool='P', **k):
    f = Faux(prix, lien, **k); f.vieux = vieux or f.vieux; f.pool = pool; r = E.Robot(f, os.path.join(tempfile.mkdtemp(), 'e.json')); r.tourne(sec); return r
def par(r): return {t['sortie']: t for t in r.e['trades']}
class Tests(unittest.TestCase):
    def test_liens(s):
        k, t = E.lien_x(tweet(T0)); s.assertTrue(k.startswith('tweet:')); s.assertAlmostEqual(t, T0, places=2)
        s.assertEqual(E.lien_x('http://twitter.com/Bob?s=11'), ('compte:bob', None))
        for u in (None, '', 'https://x.com/i/spaces/1N', 'https://faux.com/x.com/a'): s.assertIsNone(E.lien_x(u))
    def test_filtre(s):
        x = E.lien_x(tweet(T0 - 600)); ok = lambda m=A, x=x, g=1, me=None, **k: E.signaux(m, cot(**k), x, g, me, T0)
        s.assertEqual(ok(), ['T']); s.assertEqual(ok(g=3), ['T', 'M']); s.assertEqual(ok(x=None), ['H'])
        s.assertEqual(ok(x=E.lien_x(tweet(T0 - 7300))), ['H']); s.assertEqual(ok(x=None, me=(12, 3)), ['X']); s.assertEqual(ok(x=None, me=(12, 5)), ['H'])
        for bad in (dict(m='A' * 44), dict(liq=79), dict(mc=7000), dict(age=100), dict(v5=5), dict(b5=60), dict(c5=.7), dict(c5=0)): s.assertEqual(ok(**bad), [], bad)
    def test_part(s):
        q = cot(liq=80); k = E.achat(q, .1); q2 = cot(2.5e-6, liq=126); f = E.part_pour(q2, k, .1)
        s.assertLess(f, 1); s.assertAlmostEqual(E.vente(q2, k * f), .1, places=9)
    def test_x15_puis_chute(s):     # monte à x1,8 puis pool vidé : R15 a repris sa mise, R20 perd tout
        r = joue(lambda t: cot() if t < 30 else cot(1.8e-6) if t < 200 else cot(1e-9, liq=.001), tweet(T0 - 60)); p = par(r)
        s.assertTrue(p['R15']['mise_reprise']); s.assertAlmostEqual(p['R15']['net'], 0, delta=.01)
        s.assertFalse(p['R20']['mise_reprise']); s.assertLess(p['R20']['net'], -.99)
    def test_x3_puis_suiveur(s):
        r = joue(lambda t: cot() if t < 30 else cot(3e-6) if t < 300 else cot(2e-6), tweet(T0 - 60)); p = par(r)
        s.assertEqual({t['why'] for t in p.values()}, {'suiveur'}); s.assertTrue(all(t['mise_reprise'] and t['net'] > .5 for t in p.values()))
    def test_stop_temps_et_caisse(s):
        r = joue(lambda t: cot() if t < 30 else cot(.7e-6), tweet(T0 - 60)); s.assertEqual({t['why'] for t in r.e['trades']}, {'stop'})
        for so in E.SORTIES: s.assertAlmostEqual(r.e['comptes'][so], 40 + sum(t['recu'] - 4 for t in r.e['trades'] if t['sortie'] == so and t['compte']), places=3)
        r = joue(lambda t: cot(), tweet(T0 - 60)); s.assertEqual({t['why'] for t in r.e['trades']}, {'temps'}); s.assertTrue(all(-.08 < t['net'] < -.03 for t in r.e['trades']))
    def test_temoin_hors_compte_et_meute(s):
        r = joue(lambda t: cot(), None, 60); s.assertEqual([x['regle'] for x in r.e['signaux']], ['H']); s.assertFalse(any(p['compte'] for p in r.e['pos'])); s.assertEqual(r.e['comptes'], {'R15': 40, 'R20': 40})
        r = joue(lambda t: cot(), 'https://x.com/bob', 60, liens2={'B' * 44: 'https://twitter.com/Bob', 'C' * 44: 'https://x.com/bob/'}); s.assertEqual([x['regle'] for x in r.e['signaux']], ['M'])
    def test_disparu_et_reprise(s):
        r = joue(lambda t: cot() if t < 30 else None, tweet(T0 - 60)); s.assertEqual({(t['why'], t['net']) for t in r.e['trades']}, {('disparu', -1.0)})
        r2 = E.Robot(r.src, r.f); s.assertEqual(r2.e['trades'], r.e['trades'])
    def test_budget_x(s):
        with mock.patch.dict(os.environ, {'X_BEARER_TOKEN': 'faux'}), mock.patch.dict(E.CFG, {'x_par_jour': 3}):
            r = joue(lambda t: cot(), 'https://x.com/bob', 1200); s.assertEqual(r.src.appels, 3)
    def test_bilan(s):
        r = joue(lambda t: cot() if t < 30 else cot(3e-6), tweet(T0 - 60)); s.assertIn('pas encore décidable', bilan.bilan(r.e))
    def test_prix_perime_refuse(s):      # réponse gardée 30 s : l'achat attend un prix postérieur à la décision
        r = joue(lambda t: cot(1e-6 * (1 + t / 1000)), tweet(T0 - 60), 100, vieux=lambda t: (t + 20) % 30)
        s.assertGreaterEqual(r.e['signaux'][0]['depuis_decision'], 2.5); s.assertGreater(r.e['signaux'][0]['px'], r.e['signaux'][0]['vu'])
    def test_pool_non_officiel(s):      # noté comme refus, jamais acheté
        for p in ('', 'AUTRE', None):
            r = joue(lambda t: cot(), tweet(T0 - 60), 100, pool=p); s.assertEqual(r.e['signaux'], []); s.assertEqual(r.e['pos'], []); s.assertEqual(len(r.e['refus']), 1)
    def test_pool_officiel(s):      # deux pools confirmés par GeckoTerminal le 30/12 ; James a été vidé par son auteur
        for m, p in {'DNMgZfE8MZCGqkubfEDDsxD9MXHL6Y7ed4j9P4jopump': 'wp8K3hZamQeq3qBd633VQcyJfSB5jpY2p8dbjEvGcQT', 'GGUBQzLJSHoKnWj8bTQFTG5cHKS8EM5DD8GjB1rzpump': '8HENqQoaGxJ3G9wgX1dgPB5X6YxpdYFzjK3nfZq2Giym'}.items(): s.assertEqual(E.pool_officiel(m), p)
        s.assertNotEqual(E.pool_officiel('5fZGv7jKWGrDTeHxV591JoVzWSfv4vCEjqTp7htiPMjC'), 'G3GCVJJgPyJGNqujnwAUpeHyiN5arqpLENNvLC8ZshZh')
    def test_marge_par_jour(s):
        T = [dict(t=T0 + 86400 * (i // 10), net=.1 if i // 10 % 2 else -.1) for i in range(100)]
        n, m, b, h, j = bilan.stat([(t['t'], t['net']) for t in T]); s.assertEqual((n, j), (100, 10)); s.assertAlmostEqual(m, 0); s.assertLess(b, -.08)
if __name__ == '__main__': unittest.main()
