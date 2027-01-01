# Étapes fictives : 40 à 80 €, puis 80 à 250 €
Demande de Saber du 01/01/2027 : « objectif 40 a 80 d'abord puis a 250 ». Écrit avant tout calcul. Argent fictif uniquement. Agressif v1 n'est pas modifié.

## Ce qui est comparé
Mêmes frais, glissement, retard d'exécution et données que PROTOCOLE.md. Mise : tout le compte, une position à la fois.
- Étape 1 : départ 40, réussite à 80 nets, échec sous 5. Étape 2 : départ 80, réussite à 250 nets, échec sous 5. Une étape non finie après 7 jours n'est pas une réussite.
- Entrées (18) : âge 15 min-24 h / 1-7 jours / plus de 7 jours ; pool d'au moins 120, 200 ou 400 SOL ; hausse de 5 à 60 % ou calme (±5 %) sur 5 min, avec au moins 50 SOL échangés.
- Sorties (5), en plus de « l'étape est atteinte » : P1 sans stop, 24 h ; P2 stop -40 %, 24 h ; P3 stop -60 %, 72 h ; P4 sans stop, 72 h ; P5 x1,5 ou -30 %, 6 h.
Soit 90 réglages par étape.

## Choix
Découverte : 11/08 au 13/09/2026, départs limités pour que 7 jours + 72 h tiennent dans la fenêtre. Au moins 200 signaux sur 50 jetons. Par étape, je garde le plus haut taux de réussite ; à 1 point près, celui qui perd le moins par trade. Puis une seule lecture de la vérification, 14/09 au 04/10. Seul ce chiffre est annoncé.
Limite connue : cette fenêtre de vérification a déjà servi à Agressif v1 et aux essais de TJR. Les jours du 05/10 au 08/10 et du 11/12 au 30/12 restent fermés.

## Repère
Un jeu équitable sans frais réussit l'étape 1 une fois sur deux, l'étape 2 environ une fois sur trois (80/250 = 32 %), les deux 16 % du temps. Au-dessous, la règle perd de l'argent en moyenne.

## Choix fait avant la vérification
Découverte, étape 1 : au mieux 28,0 % de réussites ; retenu à 1 point près, le moins perdant : jeune, 400 SOL, hausse, P5 (27,4 %, -12,0 % par trade). Étape 2 : au mieux 14,2 % ; retenu : semaine, 120 SOL, calme, P3 (13,2 %, -23,4 % par trade). Aucun des 180 réglages n'atteint le repère de 50 % ou de 32 %.

## Vérification (01/01/2027, une seule fois), 14/09 au 04/10
- Étape 1 : **23,1 % atteignent 80 euros, 77 % perdent tout**, en 2,3 trades et 3 h 50 (médiane). Selon les jours de départ : 17 à 29 %. Perte moyenne par trade : 20,5 %.
- Étape 2 : **9,2 % passent de 80 à 250 euros**, 60 % perdent tout, 31 % ne finissent pas en 7 jours. Perte moyenne par trade : 35 %.
- Les deux à la suite : environ 2 %. C'est moins qu'Agressif v1 (3,5 %), qui joue l'objectif de 250 d'un coup.
Une étape réussie moins d'une fois sur deux perd de l'argent : 100 tentatives de 40 euros engagent 4 000 euros et en rendent environ 1 950. Les tentatives simulées partagent les mêmes signaux : ces taux sont approximatifs.

## Robot « Étapes », version 1 (fictif, compte à part)
Étape 1 (40 à 80) : jeton de 15 min à 24 h, pool officiel d'au moins 400 SOL, hausse de 5 à 60 % sur 5 min, 50 SOL échangés ; vente à x1,5, à -30 %, après 6 h, ou compte à 80 nets. Étape 2 (80 à 250) : jeton de 1 à 7 jours, pool d'au moins 120 SOL, prix calme (±5 % sur 5 min), 50 SOL échangés ; vente à -60 %, après 72 h, ou compte à 250 nets. Le plus échangé d'abord, tout le compte sur un jeton, mêmes règles d'exécution qu'Agressif. Sous 5 euros : ratée, on repart de 40. Étape pas finie après 7 jours et sans position : « non finie », on repart de 40.

## Ce qui prouverait que 80 euros n'est pas de la chance
Un compte qui arrive à 80 ne prouve rien : un jeu sans avantage ni frais y arrive une fois sur deux, et une trentaine de comptes tournent. Il faut un taux de réussite, sur des tentatives répétées, règle figée.
- Succès, étape 1, examiné une seule fois à 50 tentatives finies : au moins 37 réussites (moins de 5 chances sur 100 de le voir par hasard, même avec 40 comptes). Une règle qui réussit vraiment 70 % du temps ne passerait cet examen qu'environ 1 fois sur 3 à 1 fois sur 2.
- Abandon : 5 réussites ou moins à 20 tentatives finies.
- Pour les robots sans tentatives répétées, 80 euros ne compte pas ; seule compte la moyenne par trade, aux seuils du registre.
- Ensuite seulement, confirmation sur des jours neufs, avant toute discussion d'argent réel.

## Fichiers
etapes.js (robot, hérite d'agressif.js inchangé), test_etapes.mjs, etapes.patch (à appliquer sur pumpfun/cloudflare/eclaireur_objet.js, commit 87f0539 de claude/project-thread-s5ru5v), etapes.py (estimation). Lecture : /etapes.json. Assemblage contrôlé avec twitter bd373e2 : 29 127 octets, sha256 2d2a213bc373da21f520ddb3d8a1d1c60b089c502e480fbe36d1c2b73a17d7f7.
