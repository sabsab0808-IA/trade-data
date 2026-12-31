# Suiveur : résultats du 31/12/2026 (protocole du commit 6669b35, rien changé après lecture)

Copie de 20 traders choisis sur 14 jours, pendant les 7 jours suivants, six fois (24/08 au 04/10/2026). Retard 20 s, frais compris.

| | trades copiés | jetons | gain moyen net | bas de la marge (2,24 erreurs types) | trades gagnants | trades perdant plus de 50 % | avant frais |
|---|---|---|---|---|---|---|---|
| S1, plus gros gagnants | 3 150 | 1 592 | -42,7 % | -46,7 % | 19 % | 47 % | -39,0 % |
| S2, plus copiables | 1 097 | 475 | -1,6 % | -5,5 % | 33 % | 11 % | +3,8 % |
| Témoin, tous les éligibles | 1 879 060 | 14 984 | -16,2 % | -18,5 % | 24 % | 20 % | -11,4 % |

Semaines (S1) : -9,0 -7,7 -9,0 -5,5 -17,3 -92,9 %. Semaines (S2) : +3,3 -2,6 -5,8 +2,3 +0,4 -2,6 %.
S1 sans la dernière semaine : -9,8 % (1 902 trades). Retard de 5 s au lieu de 20 : S1 -40,7 %, S2 -0,7 %.

**Verdict : S1 et S2 échouent.** S2 n'est pas prouvée perdante (marge à 97,5 % par tirage des jetons : -5,2 à +2,9 %), mais rien ne montre un gain.

- Du 10 au 23 août, sur 90 059 portefeuilles ayant échangé au moins 15 jetons, 15 % gagnent. En médiane ils perdent 14 % de ce qu'ils ont acheté.
- Dernière semaine de S1 : des portefeuilles achètent très gros, revendent tout d'un coup 10 à 20 minutes plus tard, et le prix s'effondre juste après. Exemple : jeton 3DxQLDPQgcv1WqfdWorZxT1P8ts2XDNLau6zv3Jvpump, le 02/10 : 166 SOL achetés à 1 h 59 UTC, 216 SOL revendus à 2 h 10, en un seul ordre.

Contrôles : prix de copie recalculés autrement sur 300 trades (écart 0,6 %, dû à la correction de frais du prix milieu).
Limites : données d'un tiers, trous du 5 au 7 septembre ; prix milieu connu à environ 0,65 % près ; gains des traders vus sur PumpSwap seulement. Fenêtre du 05/10 au 08/10 jamais ouverte.
Ordre des scripts : dl, p1, e0, e1, e2 ; contrôles v, v2.
