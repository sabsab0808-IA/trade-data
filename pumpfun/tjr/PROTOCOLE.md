# TJR appliqué aux memecoins (protocole figé le 31/12/2026, avant tout résultat)

Tout est fictif. Changer un chiffre après lecture d'un résultat = nouvel essai. Cinq règles = 5 essais de plus (54 -> 59).

## Source
Transcriptions automatiques des vidéos de la chaîne TJR (sozai.app/transcripts/channel/tjr/). TJR trade les indices américains (ES, NQ).
Une seule vidéo porte sur les memecoins : « I Tried Turning $1,000 Into $10,000 Trading Memecoins » (14/12/2026).
Ne se transposent pas : la vente à découvert, la confirmation S&P/Nasdaq (SMT), les annonces économiques.
TJR dit appliquer sa méthode avec jugement. Les chiffres marqués (nous) sont nos choix, pas les siens.

## Données
Slinky21/Pumpfun_v2_dataset (Hugging Face, CC BY 4.0), échanges PumpSwap contre SOL, jetons « pump », pool officiel, 10/08 au 04/10/2026.
Tranches de 15 s. Trous connus les 5, 6, 7 septembre. Du 05/10 au 08/10 : jamais ouvert, gardé pour confirmer.
Heure de New York = UTC - 4.

## Partie A, sa méthode de graphique, à l'achat seulement
Jeton autorisé (nous) : au moins 24 h de cotation, capitalisation >= 1 000 SOL, >= 500 SOL échangés en 24 h.
1. Niveaux de liquidité : plus bas de la dernière séance terminée de chaque type (Asie 18h-3h, Londres 3h-8h30, New York 8h30-18h), plus bas de la veille (18h-18h), derniers creux 1 h et 4 h. Creux = bougie rouge puis bougie verte, au plus bas des deux. Un niveau déjà franchi depuis sa formation ne compte plus. Idem à l'envers pour les sommets.
2. Balayage : une bougie de 5 min descend sous un de ces plus bas.
3. Confirmation dans l'heure (nous) : clôture 5 min au-dessus du dernier sommet 5 min formé (cassure de structure), ou au-dessus du haut du dernier écart baissier de 5 min (fair value gap inversé). Une clôture, pas une mèche.
4. Repli dans l'heure (nous) : le prix revient à la moitié du mouvement (équilibre) ou dans un écart haussier de 5 min, sans passer sous le plus bas du balayage.
5. Entrée dans l'heure (nous) : clôture 1 min au-dessus du dernier sommet 1 min.
6. Stop : sous le deuxième creux, celui du repli. Objectif : le plus proche plus haut de liquidité non franchi qui paie au moins 2 fois le risque. Sinon pas de trade. Au plus 4 h (nous, il ne garde pas la nuit).

- **A1** : toute la journée.
- **A2** : A1, entrées de 9h30 à 10h30 New York seulement, sa fenêtre.
- **A3** : A1, objectif à au moins +15 % (nous), pour laisser de la place aux frais.

## Partie B, sa vidéo memecoins
Ce qu'il dit : petite capitalisation (il achète entre 36 000 et 400 000 $), une attention qui monte, stop serré (-100 $ sur 500 $), viser des x2 faciles, petits gains répétés de 100 $.
Traduction : pool de 15 min à 24 h, capitalisation de 560 à 6 250 SOL (à 64 $ le SOL), volume des 15 dernières minutes >= 150 SOL et >= 3 fois celui des 15 précédentes, clôture 1 min au-dessus du plus haut de l'heure passée (nous). Stop -20 %, 2 h au plus (nous).
- **B1** : objectif +100 %.
- **B2** : objectif +20 %.
Le récit du jeton (« narrative ») et le classement des traders ne peuvent pas être rejoués.

## Exécution
Décision à la clôture d'une minute, achat au dernier prix 15 s plus tard. Sortie décidée sur la clôture d'une tranche de 15 s, faite au dernier prix 15 s plus tard. Un pool vidé est vendu au prix vidé.
Mise 0,1325 SOL (environ 8 €), frais du robot : pool selon capitalisation, 0,5 % de service, 1 % de glissement par sens, impact, 0,0005 SOL par ordre.
Une position par jeton et par règle, 1 h de pause après la vente.
Témoin : au même instant, un autre jeton autorisé par la même partie, tiré au hasard (graine fixe), avec les mêmes stop et objectif en pourcentage.

## Jugement
Réussite si : au moins 100 trades, moyenne nette - 2,58 erreurs types (par journée) > 0, positive sans les 3 meilleurs trades, au moins 5 semaines positives sur 8, et mieux que le témoin.
Une réussite est confirmée une seule fois sur le 05/10 au 08/10, puis part en test fictif en direct. Elle n'autorise aucun argent réel.
Décrits sans servir à choisir : résultat avant frais, part de gagnants, pertes de plus de 50 %.
