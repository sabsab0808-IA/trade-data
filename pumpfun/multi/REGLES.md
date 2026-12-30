# Robot fictif à trois règles, figé avant tout résultat (30/12/2026)
Argent fictif. Aucun portefeuille, aucune clé, aucun ordre.
Toute modification d'un chiffre ci-dessous crée une nouvelle règle, qui repart de zéro trade.

## Filtre anti-rug, commun aux trois règles
- pool PumpSwap en SOL, créé depuis au moins 30 jours ;
- c'est le pool de migration officiel du jeton (sa liquidité ne peut pas être retirée) ;
- capitalisation >= 9 820 SOL, au moins 300 SOL dans le pool, volume 24 h >= 500 SOL ;
- création de jetons et gel désactivés ;
- au moins 1 000 porteurs ; les 10 premiers détiennent entre 3 et 50 % ; le créateur 5 % au plus.
Une information manquante vaut refus. Fiche du jeton relue toutes les 24 h.

Origine : le 15/10/2026, sur 121 jetons installés à midi, 16 se sont effondrés d'au moins 50 % avant minuit, tous âgés de moins de 7 jours. Du 16/10 au 26/11, sur les jetons d'au moins 30 jours : 2 effondrements en environ 21 900 heures-jeton. Les seuils de porteurs sont des repères, pas des seuils prouvés. Un top 10 sous 3 % est refusé, car des jetons très jeunes à capitalisation démesurée affichent moins de 1 % (jetons répartis sur des milliers de portefeuilles).

## Règles
I « Impulsion » (courte), contrôlée chaque minute : 5 min entre +3 et +15 %, volume 5 min >= 3 fois le rythme de l'heure et >= 5 SOL, achats >= 1,3 fois les ventes. Sortie +12 % / -6 %, 30 min au plus.
R « Rebond » (courte), contrôlée chaque minute : 5 min entre -30 et -8 %, volume 5 min >= 2 fois le rythme de l'heure et >= 5 SOL. Sortie +8 % / -8 %, 30 min au plus.
K « Nouveau sommet », contrôlée une fois par heure sur la dernière bougie terminée : clôture au-dessus du plus haut des 24 h précédentes, volume >= 2 fois la moyenne horaire de ces 24 h. Sortie -15 % ou 4 h (12 h dans la première proposition, raccourci car Saber ne veut pas garder longtemps).
Pause d'une heure par jeton et par règle après une sortie.

## Compte de 40 euros
8 euros par trade, 3 positions au plus : 2 pour les règles courtes, 1 pour K. Un seul trade à la fois par jeton. Plus d'achat sous 28 euros. Tous les signaux sont notés, même hors compte : le verdict porte sur tous.

## Coûts
Par côté : barème du pool, service 0,5 %, glissement 1 %, réseau 0,0005 SOL, impact du pool. Retard de 3 s au moins à l'entrée et à la sortie, et toujours à un prix publié au moins 2,5 s après la décision (l'âge est arrondi à la seconde) : DexScreener peut servir une réponse gardée jusqu'à 30 s, son âge est donc contrôlé. Un achat non servi en 60 s est abandonné, une vente attend le premier prix récent. Le retard réel est noté pour chaque trade (correction du 30/12, avant le premier trade). Sorties contrôlées toutes les 10 s. Un jeton sans prix depuis 10 minutes compte comme une perte totale.

## Témoin
À chaque signal, le robot note aussi l'achat d'un autre jeton autorisé tiré au hasard, avec la même sortie.

## Verdict, séparé pour chaque règle
Rejetée à partir de 50 trades si le haut de la marge à 95 % est négatif : elle quitte alors le compte toute seule.
Retenue si, à partir de 100 trades sur au moins 14 jours : bas de la marge positif (marge calculée par journée), moyenne positive sans les 3 meilleurs trades et dans les deux moitiés, et supérieure au témoin. Avec trois règles testées ensemble, la marge du succès est à 98,3 % et non 95 %.
Examen du succès une seule fois, dès que les 100 trades et les 14 jours sont atteints. Retenue ne veut pas dire argent réel : cela demande l'accord écrit de Saber.
