# Règle courte pour remplacer « Tendance calme » : protocole écrit avant tout résultat (31/12/2026)

Quatre règles candidates = 4 essais de plus au registre (32 -> 36). I, R, K et la hype Twitter ne changent pas.

## Données
Bougies de 5 minutes en SOL (GeckoTerminal) du 19/11 au 30/12/2026, jours jamais utilisés pour mesurer un gain. Les bougies horaires du 19 au 26/11 ont seulement servi à compter des effondrements.
Jetons : le groupe du 15/10 (ga.csv, morts compris), plus les jetons suivis aujourd'hui. Ces derniers ont survécu, donc ils flattent les résultats : le groupe du 15/10 est aussi compté seul.
Autorisé à l'instant t, avec le passé seulement : pool d'au moins 30 jours, 9 820 SOL de capitalisation (prix x 1 milliard), 500 SOL échangés en 24 h. Le filtre sur les porteurs ne peut pas être rejoué.

## Candidates, à la clôture d'une bougie de 5 min (c = clôture)
- A Second souffle : c >= 1,20 x clôture d'il y a 24 h ; plus bas des clôtures de 6 h <= 0,90 x plus haut de 24 h ; c > plus haut des 12 bougies précédentes ; volume >= 2 x leur moyenne.
- B Rebond confirmé : plus bas des 12 dernières bougies <= 0,85 x plus haut des 24 dernières ; c >= 1,04 x ce plus bas ; deux dernières bougies en hausse ; volume >= moyenne des 12 précédentes.
- C Ressort : plus haut / plus bas des 72 bougies précédentes <= 1,10 ; c > ce plus haut ; volume >= 3 x leur moyenne.
- D Meneur : plus forte hausse sur 1 h des jetons autorisés (au moins 5 jetons), >= 5 %, quand la hausse médiane sur 1 h est positive.

## Exécution
Achat à l'ouverture de la bougie suivante, abandonné si elle vient plus de 10 min après. Sortie commune : +20 % / -10 %, 120 min au plus. Stop et objectif dans la même bougie = stop. Stop rempli au plus bas entre le niveau et la clôture de la bougie. Une position par jeton et par règle, une heure de pause après la vente. Mise 8 euros, coûts du robot (frais de pool, 0,5 % de service, 1 % de glissement par côté, réseau), pool estimé par racine(16,4 x capitalisation).
Témoin : moyenne de tous les autres jetons autorisés achetés au même instant avec la même sortie.

## Décision
1. Découverte, 19/11 au 10/12 : on garde la meilleure moyenne nette parmi les candidates d'au moins 30 trades. Si elle est négative ou nulle, aucune n'est retenue et la confirmation n'est pas ouverte.
2. Confirmation, 11/12 au 30/12, regardée une seule fois et pour elle seule : il faut au moins 30 trades, une moyenne nette positive, positive sans les 3 meilleurs, supérieure au témoin, et positive sur le groupe du 15/10 seul s'il a au moins 15 trades.
3. Si elle passe, elle part en test fictif en direct. Ce n'est pas une preuve : l'examen reste 100 trades et 14 jours.
Aucun seuil n'est retouché après lecture.
