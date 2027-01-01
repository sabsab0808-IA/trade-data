# Consultants à l'aveugle : résultats du 01/01/2027

Huit Claude neufs, 40 euros fictifs chacun, sans date ni nom de jeton. Objectif : finir à 80 euros. **Aucun n'y arrive, aucun ne finit au-dessus de 40.**

| Consultant | Style | Période | Trades | Solde final | Net moyen par trade | Bat le hasard dans |
|---|---|---|---|---|---|---|
| 1 | jugement libre | sept. à nov. | 64 | 33,43 | -2,5 % | 93 % des tirages |
| 2 | tireur d'élite | sept. à nov. | 44 | 36,63 | +0,4 % | 97 % |
| 3 | petites mises, gros gains | sept. à nov. | 56 | 25,85 | -8,3 % | 68 % |
| 4 | tireur discipliné, avec leçons | sept. au 07/10 | 65 | 8,38 | -7,9 % | 64 % |
| 5 | chasseur de réveils, avec leçons | sept. au 07/10 | 98 | 7,48 | -9,4 % | 81 % |
| 6 | agressif, une grosse mise | sept. au 07/10 | 45 | 3,51 | -10,4 % | 76 % |
| 7 | patient et rare | sept. au 07/10 | 30 | 37,55 | +0,5 % | 91 % |
| 8 | 5 à 15 minutes | sept. au 07/10 | 55 | 21,82 | -7,2 % | 31 % |

Sans leurs 3 meilleurs trades, tous sont négatifs. Coût d'un aller-retour : 4 à 7 %.
Sorties : parmi 270 réglages essayés après coup, un seul est positif pour les choix 1 à 3 (+0,4 %, erreur type 5,0), aucun pour 4 à 6.
Piste du 7 (chute de 60 %, base d'une heure, plus de 1 000 SOL par heure) sur tous les pools de septembre : 77 trades, -7,4 %. Abandonnée.
Fait utile : 59 % des jetons qui passent les filtres de taille et de volume ont une courbe lisse à volume presque constant, souvent un piège.

Limites : du 08/10 au 30/11, seulement des jetons déjà connus le 07/10, vite éteints. Consultants 4 à 8 : leçons tirées en partie des mêmes jours. Décembre et l'examen du 11 au 31/08 n'ont pas été ouverts.
Ordre : telecharge, seances (a), gt (h, m 0 54), serveur, seances2 (sel, lot3), bilan, sorties_apres_coup, purge. Données préparées : /mnt/project-files/consultant/.

## Suite : trois consultants qui voient aussi les portefeuilles (94 séances, sept. au 07/10)
| Consultant | Style | Trades | Solde final | Net moyen par trade | Bat le hasard dans |
|---|---|---|---|---|---|
| 9 | libre | 69 | 15,25 | -6,6 % | 82 % des tirages |
| 10 | suit les bons portefeuilles | 24 | 35,67 | -3,1 % | 85 % |
| 11 | patient et rare | 30 | 29,34 | -3,4 % | 92 % |

Piste du 10 (au moins 10 bons portefeuilles acheteurs pendant une hausse) sur tous les pools de septembre : 48 trades, -8,2 % net, -2,8 % avant frais. Abandonnée.

**Bilan des 11 consultants : 580 trades, -6,1 % net en moyenne, contre -9,2 % pour un choix au hasard dans les mêmes séances.** Ils évitent une partie des mauvais jetons, pas assez pour payer les frais. 13 essais, 13 échecs. Aucun examen ouvert (août, décembre).
Ordre du lot 4 : telecharge_portefeuilles, p2, e0, e1, seances4 (sel), serveur, bilan, bons.

## Lot 5 : recherche Twitter, jetons ouverts depuis 10 min à 6 h (93 séances, sept. au 07/10)
| Consultant | Style | Trades | Solde final | Net moyen par trade | Bat le hasard dans |
|---|---|---|---|---|---|
| 12 | Twitter pur | 31 | 3,64 | -31,1 % | 13 % des tirages |
| 13 | Twitter confirmé par prix et portefeuilles | 39 | 18,58 | -12,2 % | 58 % |
| 14 | hype rare, gros objectif | 22 | 3,50 | -48,3 % | 31 % |

Matière disponible gratuitement : sur 748 fiches, 366 comptes X et 66 tweets précis ; 44 tweets lisibles parmi les jetons montrés. Pas de mentions ni de vues d'époque.
Hype mesurée par les copies de nom (20 ou plus), sur tous les pools : 652 trades, 60 % de gagnants, mais -10,9 % net à cause des effondrements. Avec moins de copies : -16,2 %.

## Consultant 15 : modèle automatique (situ.py, auto.py, audit15.py)
| | Trades | Net moyen | Sans les 3 meilleurs | Compte de 40 € |
|---|---|---|---|---|
| Sélection, 21/09 au 07/10 (meilleur de 9 réglages) | 54 | +13,5 % (erreur type 5,7) | +9,1 % | 125 |
| **Examen, 20/08 au 31/08, une lecture** | 36 | +2,5 % (erreur type 12,0) | -5,4 % | 36 |

Échec : moins de 40 trades, négatif sans ses 3 meilleurs, compte sous 40. 18 essais, 18 échecs.
Limite de l'examen : en août, les notes de portefeuilles ont moins de jours d'historique.
Il ne reste plus de jours anciens complets, avec jetons neufs, pour confirmer un prochain consultant.

## Version gratuite pour le direct (essais 19 à 23)
Consultant 15 avec les seules mesures DexScreener : 124 trades, -11,8 % net, écarté. Quatre autres jeux de données gratuites comparés sur les mêmes jours déjà vus : les bougies d'une minute font +5,7 % (110 trades, erreur type 7,5) et +5,9 % (35 trades, erreur type 9,4). Ce n'est pas une preuve : le consultant 16 est figé pour être jugé en direct (PROTOCOLE.md).

Contrôle avant mise en ligne : avec de petites différences de bougies, comme celles de GeckoTerminal, le gain du consultant 16 tombait à environ zéro. Réappris pour y résister (essai 24) : +8,8 % net du 21/09 au 07/10 (72 trades), -0,5 % du 20/08 au 31/08 (35 trades). Condition fixée avant (positif sur les deux) manquée de peu. 24 essais, aucun prouvé.
