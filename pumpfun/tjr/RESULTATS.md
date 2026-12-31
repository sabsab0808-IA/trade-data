# TJR : résultats du 31/12/2026 (protocole du commit 97c110d, rien changé après lecture)

Prix du 09/08 au 04/10/2026, 32 184 pools officiels. Gains moyens par trade.

| Règle | Trades | Jetons | Net | Erreur type | Avant frais | Témoin (net) | Gagnants | Sans les 3 meilleurs |
|---|---|---|---|---|---|---|---|---|
| A1 balayage, toute la journée | 7 359 | 682 | -6,3 % | 0,13 | -0,9 % | -6,9 % | 12 % | -6,4 % |
| A2 9h30-10h30 New York | 467 | 226 | -6,3 % | 0,49 | -0,8 % | -7,1 % | 10 % | -6,9 % |
| A3 objectif >= 15 % | 6 377 | 647 | -6,5 % | 0,15 | -1,0 % | -7,0 % | 11 % | -6,6 % |
| B1 vidéo memecoins, x2 / -20 % | 2 410 | 2 097 | -8,1 % | 1,89 | -2,1 % | -13,6 % | 22 % | -9,1 % |
| B2 vidéo memecoins, +20 / -20 % | 2 426 | 2 097 | -6,7 % | 0,74 | -0,7 % | -8,0 % | 48 % | -7,0 % |

**Verdict : les cinq échouent.** Toutes sont négatives même avant frais. B1 n'a qu'une semaine positive sur 8, les autres aucune.
La période du 05/10 au 08/10 n'a pas été ouverte.

- Frais et glissement : environ 5,5 % par aller-retour (partie A). Le stop médian de A1 est à 2,1 % du prix : les frais coûtent plus que le risque pris.
- B1 : les perdants perdent 31 % en moyenne au lieu de 20 %, car le prix a déjà traversé le stop au moment de vendre. 10 % des trades perdent plus de moitié.
- B1 fait mieux que le hasard (+5,7 points, erreur type 1,7 par trade) : acheter un volume qui triple et un nouveau sommet trie un peu les jetons jeunes, pas assez pour payer les frais. Constat fait après lecture, à ne pas prendre pour une règle.

Contrôle : 300 trades relus par un autre chemin (prix et frais), écart nul. Le code des signaux est testé contre la lecture du futur, mais n'a pas été réécrit par un tiers.
Limites : les séances et seuils marqués (nous) sont notre traduction ; TJR applique sa méthode avec jugement ; le récit du jeton et le flair ne se rejouent pas ; un jeton ancien réveillé après le 11/08 peut passer pour jeune ; le témoin de B est tiré parmi 5 jetons par minute en médiane.
Transcriptions lues par un outil de résumé, 19 sur les 33 trouvées ; YouTube n'est pas accessible depuis nos machines.

Ordre : k.json (liste des fichiers Hugging Face), dl.py, prep.py, test_moteur.py, rejeu.py, controle.py.
