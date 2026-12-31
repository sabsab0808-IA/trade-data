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

## Découverte, premier passage (31/12/2026) : très mauvais
Les 24 réglages réussissent 0 à 4 fois sur 100 et perdent 17 à 50 % par trade : la plupart des jetons jeunes en hausse s'effondrent. Meilleurs : E1 ou E2 + S4, mise 100 % (4,0 %).

## Découverte, second passage, écrit avant de le lancer ; la vérification reste fermée
But : chercher des jetons encore assez agités pour x6, mais qui se vident moins. Même fenêtre, mise 100 % (toujours la meilleure au premier passage), 90 combinaisons :
- âge du pool : 15 min à 24 h ; 1 à 7 jours ; plus de 7 jours (pour un pool déjà là au début des données, âge compté depuis ce début, donc minimum) ;
- SOL dans le pool : au moins 120, 200 ou 400, sans limite capitalisation / pool (le pool officiel est vérifié par calcul) ;
- mouvement sur 5 min : hausse de 5 à 60 %, ou calme entre -5 et +5 %, avec au moins 50 SOL échangés ;
- sorties S1 à S4, plus S5 : x6,5 sans stop, 24 h.
On garde la combinaison avec le plus de réussites parmi celles d'au moins 200 signaux sur au moins 50 jetons. Avec autant de combinaisons, la meilleure est flattée par la chance : seul le chiffre de la vérification sera annoncé.

## Résultat du second passage et choix (écrit avant la vérification)
Une erreur sur la sortie S5 (valeur lue hors du tableau) a été corrigée et S5 recalculée ; les autres n'étaient pas touchées. Trois combinaisons à égalité, 4,4 % de réussites : jeune + 120 SOL + hausse + S5, jeune + 400 SOL + hausse + S2, jeune + 400 SOL + hausse + S4. L'égalité n'était pas prévue : je prends celle qui perd le moins par trade, **jeune + 400 SOL + hausse + S2, mise 100 %** (x3 ou -40 %, 6 h au plus).

## Vérification (31/12/2026, une seule fois), 14/09 au 04/10
Sur 6 000 tentatives simulées : **3,5 % atteignent 250 euros, 96,5 % perdent tout**, en 1,7 trade et 2 h 25 environ (médiane). Par semaine : 1,0 %, 5,0 % et 4,6 %. Perte moyenne : 43 % de la mise par trade ; il reste 9,30 euros en moyenne sur 40. Il faudrait donc environ 29 tentatives, soit 1 150 euros engagés, pour une réussite à 250.
Limites : les tentatives simulées se partagent 1 487 signaux et ne sont pas indépendantes ; le pool est estimé à partir du prix ; les données ont déjà servi à d'autres rejeux.

## Règle installée, version 1
Achète un jeton dont le pool officiel a de 15 min à 24 h et au moins 400 SOL, en hausse de 5 à 60 % sur 5 min, avec au moins 50 SOL échangés et 1,1 fois plus d'achats que de ventes ; le plus échangé d'abord. Mise : tout le compte. Vente à x3, à -40 %, après 6 h, ou dès que le compte vaudrait 250 euros nets. Ordre exécuté à un prix relevé au moins 2,5 s après la décision, abandonné après 45 s à l'achat. Pas deux fois le même jeton en 2 h.
Une tentative touchée par un arrêt du robot est montrée mais pas comptée.

## Fichiers
agressif.js (robot), test_agressif.mjs, objet.patch (à appliquer sur pumpfun/cloudflare/eclaireur_objet.js, commit 9d0b5ef de claude/project-thread-s5ru5v), simule.py, simule2.py, test_simule.py. Lecture : /agressif.json.
Assemblage contrôlé avec 9d0b5ef (cloudflare) et af5f294 (twitter) : esbuild --bundle --minify --charset=utf8 --format=esm, 25 353 octets, sha256 37daa8f9b862805f7e156ad6b1424fa6bb8ec27c102a097a7e0672e2defdba61.
