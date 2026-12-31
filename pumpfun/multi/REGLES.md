# Robot fictif à trois règles, figé avant tout résultat (30/12/2026)
Argent fictif. Aucun portefeuille, aucune clé, aucun ordre.
Toute modification d'un chiffre ci-dessous crée une nouvelle règle, qui repart de zéro trade.

## Filtre anti-rug, commun aux trois règles
- pool PumpSwap en SOL, créé depuis au moins 30 jours ;
- c'est le pool de migration officiel du jeton (sa liquidité ne peut pas être retirée) ;
- capitalisation >= 9 820 SOL, au moins 300 SOL dans le pool, volume 24 h >= 500 SOL ;
- création de jetons et gel désactivés ;
- au moins 1 000 porteurs ; les 10 premiers détiennent entre 3 et 50 % ; le créateur 5 % au plus.
Une information manquante vaut refus. Fiche du jeton relue toutes les 24 h, valable 48 h si GeckoTerminal refuse de répondre.

Origine. Le 15/10/2026, 121 jetons PumpSwap migrés avant ce jour, au moins 9 820 SOL de capitalisation et 300 SOL de pool à midi UTC, au moins 250 SOL échangés de minuit à midi. Effondrement = au moins 50 % sous le plus haut des 10 minutes précédentes, entre midi et minuit : 16 des 81 de moins de 7 jours, 0 des 40 autres. La Contre-expertise trouve 17 sur 87 et 0 sur 30 avec un volume d'au moins 500 SOL avant midi.
Ce n'est pas un risque nul : un jeton de 40 jours, hors de ces 121, a perdu 56 % en une seconde ce jour-là avant de remonter en partie.
Du 16/10 au 26/11, clôtures horaires, jetons d'au moins 30 jours tant qu'ils valent 9 820 SOL : 2 sur 28 perdent 50 % en une heure, 5 sur 28 en 12 heures ou moins. Entre 7 et 14 jours : 3 sur 9.
Les seuils de porteurs sont des repères, pas des seuils prouvés. Un top 10 sous 3 % est refusé, car des jetons très jeunes à capitalisation démesurée affichent moins de 1 %.

## Règles
I « Impulsion » (courte), contrôlée chaque minute : 5 min entre +3 et +15 %, volume 5 min >= 3 fois le rythme de l'heure et >= 5 SOL, achats >= 1,3 fois les ventes. Sortie +20 % / -10 %, 60 min au plus.
R « Rebond » (courte), contrôlée chaque minute : 5 min entre -30 et -8 %, volume 5 min >= 2 fois le rythme de l'heure et >= 5 SOL. Sortie +20 % / -10 %, 60 min au plus.
K « Nouveau sommet », contrôlée une fois par heure, entre la 1re et la 25e minute, sur la dernière heure terminée : clôture au-dessus du plus haut des 24 h précédentes, volume >= 2 fois la moyenne horaire de ces 24 h. Sortie -15 % ou 4 h (12 h dans la première proposition, raccourci car Saber ne veut pas garder longtemps).
Pause d'une heure par jeton et par règle après une sortie.

Les bougies de K sont construites avec les relevés du robot, un par minute : au moins 20 relevés dans l'heure et 22 des 24 heures précédentes. K ne peut donc rien acheter le premier jour.

## Pourquoi +20 / -10 (version 2 du 30/12, avant tout trade)
La version 1 visait +12/-6 et +8/-8. La Contre-expertise a montré qu'après frais il fallait 59 à 66 % et 78 à 87 % de sorties gagnantes, contre 33 et 50 % pour un prix sans tendance. Avec +20/-10, il en faut 49 à 53 %, contre 33 %. L'écart reste grand : ces règles peuvent très bien perdre. Les entrées n'ont pas changé.
Cette sortie n'est pas neuve : le 15/10, +20/-10 a déjà été essayée avec des entrées proches et des jetons moins filtrés, et elle perdait après frais (Élan -4,7 %, Repli -6,1 % par trade). Les deux règles modifiées comptent donc comme deux nouveaux essais au registre.

## Compte de 40 euros
8 euros par trade, 3 positions au plus : 2 pour les règles courtes, 1 pour K. Un seul trade à la fois par jeton. Plus d'achat sous 28 euros. Tous les signaux sont notés, même hors compte : le verdict porte sur tous.

## Coûts
Par côté : barème du pool, service 0,5 %, glissement 1 %, réseau 0,0005 SOL, impact du pool. Retard de 3 s au moins à l'entrée et à la sortie, et toujours à un prix publié au moins 2,5 s après la décision (l'âge est arrondi à la seconde) : DexScreener peut servir une réponse gardée jusqu'à 30 s, son âge est donc contrôlé. Un achat non servi en 60 s est abandonné, une vente attend le premier prix récent. Le retard réel est noté pour chaque trade (correction du 30/12, avant le premier trade). Sorties contrôlées toutes les 10 s. Un jeton sans prix depuis 10 minutes compte comme une perte totale.

## Témoin
À chaque signal, le robot note aussi l'achat d'un autre jeton autorisé tiré au hasard, avec la même sortie.

## Verdict, séparé pour chaque règle
Rejetée à partir de 50 trades sur au moins 7 jours, si la moyenne plus 2,8 erreurs types (calculées par journée) est négative : elle quitte alors le compte toute seule. En simulation, une règle de moyenne nulle est ainsi rejetée à tort environ 5 % du temps.
Retenue si, à partir de 100 trades sur au moins 14 jours : bas de la marge positif (marge calculée par journée), moyenne positive sans les 3 meilleurs trades et dans les deux moitiés, et supérieure au témoin. Avec trois règles testées ensemble, la marge du succès est à 98,3 % et non 95 %.
Examen du succès une seule fois, dès que les 100 trades et les 14 jours sont atteints. Retenue ne veut pas dire argent réel : cela demande l'accord écrit de Saber.

## Verdict de succès plus strict (31/12/2026, avant tout verdict)
Avec 14 journées, la loi normale est trop indulgente. Une règle marquée « retenue » par le robot (z = 2,39) ne l'est vraiment que si la moyenne moins 2,75 erreurs types reste positive (loi de Student, 13 degrés de liberté, trois règles). Ce second calcul est fait à la main par le Quant. Le robot installé, ses achats et ses ventes ne changent pas.
