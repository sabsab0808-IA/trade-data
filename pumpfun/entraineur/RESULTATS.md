# Entraîneur : résultats du 01/01/2027

Données : 297 millions d'échanges PumpSwap, 65 715 jetons, 12 millions de portefeuilles, 08/08 au 04/10/2026. 297 403 situations jugées. Protocole écrit avant résultats.

## Modèle d'achat (essai 60) : ÉCHEC selon la barre fixée, le meilleur du projet quand même
| | trades | net par trade | erreur type | avant frais | gagnants | perd > 50 % | sans les 3 meilleurs |
|---|---|---|---|---|---|---|---|
| Mise au point 24/08-13/09 | 340 | -0,3 % | 1,9 | +5,1 % | 36 % | 6 % | -2,9 % |
| **Examen 14/09-04/10** | 140 | **+11,1 %** | 4,3 | +17,9 % | 59 % | 14 % | +6,3 % |
| Examen, sans notes de portefeuilles | 200 | -1,3 % | 4,0 | +4,7 % | 54 % | 18 % | -3,2 % |
| Examen, témoin | 101 735 | -8,2 % | 0,3 | -3,2 % | 17 % | 8 % | |

Bas de la marge à 2,85 erreurs types : -1,3 %, donc pas prouvé. Trois semaines positives : +14,9, +8,1, +6,3 %.
Compte de 40 euros, mises de 8, trois places : finit à 5 euros sur la mise au point, 164 euros sur l'examen.
Contrôles : prix relus en SQL (écart médian 0,6 %) ; retard de 2 à 60 s, +11 à +15 % ; exécution aux vrais ordres suivants, +10,5 % ; quatre autres graines, +5,2 à +10,6 % à l'examen et -0,3 à -1,0 % en mise au point ; mesures refaites sans le futur, 238 identiques sur 240, 2 différences sur « agit » dues à l'ordre d'échanges du même instant.
Il achète surtout des jetons de 11 min diplômés d'un coup (5 acheteurs en médiane sur la courbe), et 46 % de ces choix perdent plus de moitié dans l'heure : il monte avec les organisateurs et doit sortir avant eux.
La période d'examen avait déjà servi à d'autres règles. 05/10 au 08/10 pas ouvert. Lectures : 9 réglages x 2 passages en mise au point (le premier annulé, notes vides), 1 examen, puis descriptions (graines, sans portefeuilles, version lisible en direct).

## Juge anti-rug : tri net, à utiliser pour refuser, pas pour acheter
Examen, 101 735 situations. Modèle complet, sortie 60 min : les 10 % les plus mal notés perdent plus de moitié dans l'heure 87 fois sur 100, les 75 % gardés 4,5 fois sur 100.
Avec seulement ce que DexScreener donne : 84 et 4,6 fois sur 100. Gain moyen des situations gardées : -5,9 % en 60 min, donc refuser ne suffit pas à gagner. Observation faite après l'examen, à confirmer en direct.
Prêt : juge.json, juge.mjs (parité testée, 500 cas).

## Les très gros comptes (14 045 portefeuilles à plus de 300 SOL de gain, jetons passés sur PumpSwap)
- 79 % du gain va à des portefeuilles qui vendent surtout des jetons sans achat visible (reçus d'ailleurs, leur coût peut être sur un autre portefeuille), 11 % aux créateurs, 7 % à ceux qui achètent dans les premiers blocs ou secondes.
- Robots à plus de 1 000 ordres par jour : 0,2 %. Le reste, environ 2,5 %.
- 353 portefeuilles ordinaires (15 jetons ou plus) : 50 % de jetons perdants, mise médiane 3,5 SOL, entrée 8 min après le lancement, sortie 7 min après l'entrée, gagnants +22 % et perdants -17 % en médiane ; 5 % des trades font 76 % des gains.
Choisis sur leur résultat : description, pas preuve de talent.

Ordre : dl, dl2, p1, e0, e1, f1, f2, m1 dev, m1 examen, v1, v2, v3, v3b, g1, g2, export, test_juge.

## Correction du juge, version 2 (01/01/2027, signalée par le Quant)
L'entraînement ignorait les échanges de moins de 0,001 SOL, DexScreener les compte tous. Sur 1 467 situations du 22/09 : écart nul ou faible (x1,04 en médiane), mais x11,6 ou plus dans 10 % des cas, et environ 3,5 % des avis changeaient.
La version 2 n'utilise plus le nombre d'échanges ni la part d'achats. Même période d'examen, sortie 60 min : 10 % les plus mal notés, 83,1 % perdent plus de moitié (84,3 avant) ; 75 % gardés, 4,6 % (4,6 avant), -6,6 % net (-5,9 avant). Aucun avis en direct n'avait été enregistré avec la version 1. Script : n5.py.
