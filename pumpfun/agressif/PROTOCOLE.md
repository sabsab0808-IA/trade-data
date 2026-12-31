# Agressif : passer de 40 à 250 euros fictifs (écrit le 31/12/2026, avant tout résultat)
Demande de Saber : « Agressif ton objectif passer 40 à 250 ». Compte fictif séparé. Ni portefeuille, ni clé, ni ordre réel.

## Principe
Aucune règle testée dans ce projet ne gagne en moyenne après frais. Sans avantage, multiplier les petits trades use le compte : la meilleure chance d'atteindre x6,25 vient de peu de trades, de grosses mises et d'objectifs hauts. Repère : un jeu équitable sans frais donnerait 40/250 = 16 % de réussite. Tout résultat nettement au-dessus serait suspect.

## Tentatives
Une tentative part de 40 euros. Réussie à 250 euros ou plus, une fois tout vendu. Ratée quand il reste moins de 5 euros. Ensuite une nouvelle tentative repart de 40 euros, et le compteur « réussies / ratées / argent engagé » reste affiché. Une seule position à la fois.

## Candidates (8 essais : 2 entrées x 4 sorties ; la mise n'est pas un essai mais un réglage du risque)
Entrée, à la fin d'une minute, avec ce que DexScreener donne en direct : pool officiel PumpSwap de 15 min à 24 h, au moins 120 SOL dans le pool, capitalisation / SOL du pool <= 30, hausse de 5 à 60 % sur 5 min.
- E1 : au moins 50 SOL échangés en 5 min. E2 : au moins 150 SOL.
En direct on demande en plus au moins 1,1 fois plus d'achats que de ventes ; l'historique ne le contient pas.
Sorties, sur le prix :
- S1 : x2 ou -30 %, 2 h au plus. S2 : x3 ou -40 %, 6 h. S3 : x6,5 ou -60 %, 24 h.
- S4 : -30 % jusqu'à x1,5, ensuite vente à 35 % sous le plus haut, 6 h.
- Pour toutes : vente dès que le compte atteindrait 250 euros nets.
Mises : 100 %, 50 % ou 25 % du compte.

## Estimation sur l'historique
Échanges PumpSwap du 10/08 au 04/10/2026 (Slinky21/Pumpfun_v2_dataset, CC BY 4.0), pools officiels, tranches de 15 s. Le 05 au 08/10 reste fermé. Achat et vente au dernier prix 30 s après la décision. SOL à 60 euros. Pool estimé par racine(16,4 x capitalisation), frais du robot : pool, 0,5 % de service, 1 % de glissement par sens, impact, 0,0005 SOL.
Une tentative simulée démarre à une heure tirée au hasard et prend le premier signal disponible, chaque signal n'étant vu qu'avec 30 % de chances (le robot en direct ne voit pas tous les jetons). 4 000 tentatives par réglage, abandonnées et comptées « non finies » après 14 jours ou à la fin de la fenêtre.
1. Découverte, 11/08 au 13/09 : on garde le couple (règle, mise) avec le plus de réussites. À moins d'un point d'écart, la mise la plus petite.
2. Vérification, 14/09 au 04/10, une seule fois, pour ce seul réglage : chances de réussite, de tout perdre, gain moyen par trade, nombre de trades, et par semaine.
Le réglage choisi part en direct quel que soit le résultat, car c'est la demande de Saber, mais avec les chances mesurées annoncées. Ces données ont déjà servi à d'autres rejeux (B1 du rôle TJR y faisait mieux que le hasard, tout en perdant) : l'estimation peut donc être un peu flattée.
Jugement en direct : au moins 30 tentatives finies. Changer un chiffre = nouvelle version, compteurs à zéro.
