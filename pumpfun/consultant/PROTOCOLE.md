# Consultant à l'aveugle sur les memecoins : protocole écrit avant tout résultat (01/01/2027)

Demandes de Saber, 01/01/2027 : un consultant mis en condition de septembre à maintenant, à l'aveugle ; s'il ne donne rien, en recréer en boucle avec d'autres paramètres jusqu'à un objectif satisfaisant. Tout est fictif.

## Le consultant
Un Claude neuf à chaque fois, sans la mémoire du projet ni l'accès aux notes. Il voit des séances numérotées : ni date, ni nom de jeton, ni adresse, prix en base 100. Il décide séance par séance et reçoit le résultat de ses trades seulement après avoir validé la séance.

## Séances
Une par jour, à une heure pile tirée au hasard entre 7 h et 22 h UTC (graine 20270101). Six jetons par séance, choisis avec le passé seulement : pool officiel PumpSwap, au moins 1 h d'âge, au moins 1 000 SOL de capitalisation, au moins 50 SOL échangés dans la dernière heure ; les 3 plus échangés, puis 3 au hasard parmi les autres.
- 01/09 au 07/10 : tous les jetons (Slinky21/Pumpfun_v2_dataset).
- 08/10 au 30/11 : prix GeckoTerminal des jetons déjà actifs le 07/10 (morts compris). Aucune liste complète et gratuite des jetons nés ensuite n'a été trouvée : cette partie ne montre que des jetons plus anciens.
- 01/12 au 30/12 : EXAMEN, même construction, fermé. Aucun consultant ne le voit avant d'avoir réussi la première période.

## Ordres
Compte de 40 euros (60 euros par SOL, taux fixe), au plus 3 achats par séance, tout est revendu avant la séance suivante. Pour chaque achat : mise, stop, objectif, durée de 5 à 240 min, stop suiveur facultatif.
Achat à la clôture de la minute qui suit la décision. Stop rempli au plus bas entre le niveau et la clôture de la minute, objectif rempli au niveau, les deux dans la même minute = stop. Coûts du robot : frais du pool selon la capitalisation, 0,5 % de service, 1 % de glissement par sens, impact, 0,0005 SOL par ordre.

## Objectif
1. Sélection (01/09 au 30/11) : finir à 80 euros ou plus, au moins 40 trades, gain moyen net positif sans les 3 meilleurs trades.
2. Examen (décembre), une seule lecture par consultant qui a réussi la sélection, mêmes consignes et ses propres notes : gain moyen net positif, positif sans les 3 meilleurs, et mieux que 95 % des tirages au hasard (97,5 % pour le deuxième candidat, puis 98,3 %, etc.).
Tirage au hasard : mêmes séances, mêmes mises et mêmes sorties, mais un jeton pris au hasard dans la séance.
Chaque consultant compte pour un essai. Point avec Saber après 8 consultants au plus. Un succès est une raison de tester en direct en fictif, pas de mettre de l'argent réel.

## Lot 1, résultat (86 séances ; cinq écartées, marché entier manquant)
Libre 33,43 euros (64 trades, -2,5 % net), tireur d'élite 36,63 (44, +0,4 %), petites mises 25,85 (56, -8,3 %). Trois échecs. Mieux que 93, 97 et 68 % des tirages au hasard. Après le 08/10, l'univers de jetons anciens s'éteint (souvent moins de 10 éligibles).

## Changements écrits avant le lot 2 (aucun consultant n'a encore réussi, aucun examen n'a été lu)
- Lot 2 : 01/09 au 07/10 seulement, trois séances par jour à d'autres heures (96 séances), car les données y sont complètes. La période d'après ne montre qu'un marché mort, sans les jetons neufs.
- Les courbes trop lisses (volume presque constant par 5 min, écart relatif sous 0,35) sont écartées d'avance ; la part d'achats et le nombre d'échanges de la dernière heure sont affichés.
- Les consultants du lot 2 reçoivent les leçons générales du lot 1, tirées en partie des mêmes jours : leur sélection est donc flatteuse.
- EXAMEN déplacé au 11/08 au 31/08 (trois séances par jour, données complètes, jamais montrées à un consultant) : décembre n'aurait que de vieux jetons. Mêmes critères. Décembre reste fermé.

## Lot 2, résultat (96 séances)
Tireur discipliné 8,38 euros (65 trades, -7,9 % net), chasseur de réveils 7,48 (98, -9,4 %), agressif 3,51 (45, -10,4 %). Trois échecs. Mieux que 64, 81 et 76 % des tirages au hasard : pas de talent démontré.
Contrôle après coup (sorties_apres_coup.py) : sur les jetons choisis, parmi 270 réglages de stop, objectif, durée et suiveur, un seul est positif au lot 1 (+0,4 %, erreur type 5,0) et aucun au lot 2 (au mieux -3,7 %). Changer les sorties ne suffit donc pas.

## Lot 3, écrit avant résultat : deux derniers consultants avant le point avec Saber
Mêmes jours de septembre à octobre, mais à d'autres heures que le lot 2 (4 h, 12 h et 20 h UTC, plus 0 à 2 h).
- c7 rare : seulement les deux figures désignées par les consultants 4 à 6, 15 à 30 trades attendus ; pour lui seul, le minimum passe de 40 à 15 trades.
- c8 très court : achat de panique ou d'élan, sortie en 5 à 15 min.
Même objectif et même examen.

## Lot 3, résultat (97 séances)
c7 rare 37,55 euros (30 trades), c8 très court 21,82 (55 trades). Deux échecs, huit en tout. Aucun n'a droit à l'examen, qui reste fermé.

## Piste de c7 vérifiée à grande échelle (essai 9, règle écrite avant résultat, purge.py)
Toutes les 5 min, tous les pools officiels, 01/09 au 07/10 : au moins 6 h d'âge, 1 000 SOL de capitalisation, 1 000 SOL échangés en 1 h, volume irrégulier (écart relatif par 5 min d'au moins 0,35), prix au plus à 40 % du plus haut de 24 h, clôtures de la dernière heure dans une bande de 25 %. Achat une minute après, stop 20 %, objectif 55 %, 240 min au plus, puis une heure de pause par jeton. Un seul réglage. Le mois de septembre a inspiré la règle, donc un bon résultat ne vaudrait que le droit à l'examen d'août ; gain moyen net positif et positif sans les 3 meilleurs exigés.

## Lot 4, écrit avant résultat : les consultants voient les portefeuilles
Choix du coordinateur, d'après la consigne de Saber (recréer en boucle, paramètres à notre choix). Les 9 essais perdants restent comptés ; ceux-ci sont les essais 10 à 12. Données passées gratuites, tout est fictif.
- Notes de portefeuilles, méthode de l'Entraîneur (e0, e1) : gain d'un copieur 20 s derrière lui, frais compris, plafonné à +100 %, divisé par (trades + 20), au moins 15 trades dénoués. Chaque note n'utilise que les trades dénoués avant 0 h UTC du jour de la séance. Bon : note > 0. Mauvais : note < -0,10.
- Affichés pour chaque jeton, sur la dernière heure : acheteurs et vendeurs distincts, part du plus gros acheteur et du plus gros vendeur, part des achats et des ventes faite par des portefeuilles bons, mauvais, sans note, note moyenne des acheteurs, part de robots (plus de 500 trades dénoués). Sur 24 h : ce que les 10 plus gros acheteurs ont déjà revendu.
- Sélection : 01/09 au 07/10, trois séances par jour à de nouvelles heures (2, 10, 18 h UTC plus 0 ou 1 h). Six jetons : 2 plus échangés, 2 dont les acheteurs ont la meilleure note moyenne (au moins 3 acheteurs notés), 2 au hasard. Mêmes filtres que le lot 2.
- Trois consultants neufs, sans les leçons des précédents : c9 libre, c10 suit les bons portefeuilles sur 15 à 60 min, c11 rare (graphique et portefeuilles d'accord). Au moins 40 trades, 15 pour c11.
- Objectif inchangé : finir à 80 euros ou plus, positif sans les 3 meilleurs trades.
- EXAMEN du lot 4 : 20/08 au 31/08, cinq séances par jour. Le début d'août ne convient plus, car les notes demandent des jours d'avance (données depuis le 10/08) ; les notes y seront plus pauvres qu'en septembre. Jours jamais montrés à un consultant, mais déjà lus par d'autres fils du projet. Mêmes critères d'examen, une lecture par consultant reçu.

## Lot 4, résultat (94 séances)
c9 libre 15,25 euros (69 trades), c10 suiveur 35,67 (24), c11 rare 29,34 (30). Trois échecs, onze consultants en tout. Examen non ouvert.

## Piste de c10 vérifiée à grande échelle (essai 13, écrit avant résultat, bons.py)
Toutes les 5 min, tous les pools officiels, 01/09 au 07/10, filtres du lot 4 : au moins 10 bons portefeuilles acheteurs en 1 h, leurs achats au moins 2 fois leurs ventes (en SOL), prix au moins 10 % plus haut qu'il y a 15 min, volume des 15 dernières minutes au moins 2 fois la moyenne des trois quarts d'heure précédents. Achat une minute après, stop 17 %, objectif 35 %, 30 min au plus, une heure de pause par jeton. Un seul réglage. La piste vient des mêmes jours : un bon résultat ne donne que le droit à l'examen du 20 au 31/08. Exigé : au moins 40 trades, gain moyen net positif et positif sans les 3 meilleurs.

Résultat : 48 trades, -8,2 % net, -2,8 % avant frais. Rejetée, examen non ouvert.

## Lot 5, écrit avant résultat : la recherche Twitter d'abord
Demandes de Saber (01/01/2027, 23 h 53) : continuer la boucle, « bcq dans de la recherche de twitter ». Essais 14 à 16, les 13 échecs restent comptés.
- Source gratuite : la fiche d'origine de chaque jeton (écrite à sa création) donne son lien X ; le texte et l'auteur du tweet viennent du lecteur public de X ; l'heure du tweet est dans son numéro. Pas de recherche de mentions dans le passé : c'est payant. Vues, j'aime et abonnés d'époque : introuvables gratuitement, donc non affichés (jamais les chiffres d'aujourd'hui).
- Mesure de hype : combien de jetons du même nom ou symbole ont été créés en 1 h et 24 h avant la séance, et le rang de celui-ci. Et les jetons déjà lancés par le même créateur.
- Jetons jeunes : pool officiel ouvert depuis 10 min à 6 h, 1 000 SOL de capitalisation, 50 SOL échangés en 15 min, volume irrégulier (règle habituelle dès 60 min d'âge). Six par séance : jusqu'à 3 avec un tweet lié, par nombre de copies en 24 h puis volume ; les plus échangés jusqu'à 5 ; le reste au hasard.
- Trois séances par jour du 01/09 au 07/10, à 0, 14 et 19 h UTC plus 0 ou 1 h. Portefeuilles du lot 4 affichés aussi.
- c12 Twitter pur, c13 Twitter confirmé par graphique et portefeuilles, sorties rapides, c14 hype rare, gros objectif. Au moins 40 trades, 15 pour c14.
- À l'aveugle : ni date, ni adresse, mais le nom et le tweet sont visibles, sinon il n'y a rien à juger. Un Claude pourrait reconnaître un événement de 2026 : limite acceptée. Un tweet effacé depuis est noté « texte indisponible ».
- Objectif et examen inchangés : 80 euros, puis 20/08 au 31/08 construit pareil, jamais montré.
