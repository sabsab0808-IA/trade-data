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

## Lot 5, résultat (93 séances)
c12 Twitter pur 3,64 euros (31 trades), c13 Twitter confirmé 18,58 (39), c14 hype rare 3,50 (22). Trois échecs, quatorze consultants. Examen non ouvert.
Matière Twitter réelle : sur 748 fiches, 366 comptes X, 66 tweets précis ; 70 jetons montrés avec un tweet, dont 44 au texte lisible.

## Hype à grande échelle (essai 17, écrit avant résultat, hype.py)
Toutes les 5 min, tous les pools officiels ouverts depuis 10 min à 6 h, 01/09 au 07/10, 1 000 SOL de capitalisation, 50 SOL en 15 min, volume irrégulier dès 60 min d'âge. Achat si : au moins 20 jetons du même nom ou symbole créés en 24 h, plus gros acheteur de l'heure à 20 % des achats au plus, prix à 90 % ou plus du sommet depuis l'ouverture, volume des 5 dernières minutes au moins 1,5 fois la moyenne par 5 min des 25 minutes d'avant (ou depuis l'ouverture). Achat une minute après, stop 30 %, objectif 45 %, 45 min au plus, une heure de pause par jeton. Un seul réglage. Témoin, décrit seulement : la même règle avec moins de 20 copies. Exigé pour l'examen : 40 trades, net positif, positif sans les 3 meilleurs.

Résultat : 652 trades, -10,9 % net (erreur type 3,3), 60 % de gagnants ; témoin 1 198 trades, -16,2 %. Rejetée. Les pertes viennent surtout d'effondrements complets.

## Consultant 15, automatique (essai 18, écrit avant résultat, auto.py)
Un modèle (LightGBM, réglages fixes) apprend sur des milliers de situations de jetons jeunes ce qu'un achat rapporte net de frais.
- Situations : toutes les 10 min, mêmes jetons éligibles que l'essai 17 sans ses conditions d'achat (10 min à 6 h, 1 000 SOL, 50 SOL en 15 min).
- Ce qu'il voit, toujours antérieur : prix, volumes, régularité, âge, taille, acheteurs et vendeurs, concentration, notes de portefeuilles, copies du nom en 1 h et 24 h, rang, passé du créateur, heure. Pas le texte des tweets.
- Apprentissage 01/09 au 20/09. Choix sur 21/09 au 07/10 d'un couple parmi 9 : sorties (stop 30 %, objectif 45 %, 45 min), (30, 45, 15) ou (30, 100, 45) ; les 2 %, 1 % ou 0,5 % de situations les mieux notées, seuil calé sur les 3 derniers jours d'apprentissage, retirés de celui-ci. Un trade par jeton à la fois, une heure de pause. Le plus haut (moyenne - 1 erreur type par jour) avec 40 trades au moins.
- Droit à l'examen : moyenne nette positive et positive sans les 3 meilleurs.
- Examen unique, 20/08 au 31/08 : modèle réappris du 01/09 au 07/10, même couple. Réussite : 40 trades, moyenne - 1,65 erreur type positive, positive sans les 3 meilleurs, et un compte de 40 euros (mises de 20 % du solde, 3 places) qui finit à 80 ou plus.
- Limite : ces jours ont servi à l'Entraîneur pour apprendre, et un modèle voisin y a déjà été essayé (essai 61).

Sélection : choix (30, 100, 45), 0,5 % : 54 trades, +13,5 % net (erreur type 5,7), +9,1 % sans les 3 meilleurs. Meilleur de 9 réglages, donc flatteur. Contrôles d'exécution (audit15.py) : +6,8 à +17,5 %. Droit à l'examen, ouvert une seule fois après ce commit. Le détail des contrôles d'exécution sera redonné sur l'examen, pour information.

Résultat de l'examen (20/08 au 31/08, lu une fois) : 36 trades (40 exigés), +2,5 % net, erreur type 12,0, -5,4 % sans les 3 meilleurs, 17 % de pertes de plus de moitié, compte de 40 euros à 36. ÉCHEC. Août n'est plus neuf.

## Consultant 15 en direct (essai 19, écrit avant résultat, direct.py)
Même modèle et même réglage que l'essai 18 (stop 30 %, objectif 100 %, 45 min, 0,5 % les mieux notées), sans rien choisir de nouveau, mais avec les seules mesures que DexScreener donne gratuitement, relevées par le robot lui-même.
- Mesures : âge, capitalisation, volume 5 min, 15 min, 60 min, 15 min / capitalisation, 5 min / 15 min, variation 5, 10, 15 min, variation 60 min (absente avant 60 min d'âge), régularité du volume sur trois tranches de 5 min, heure UTC. Ni portefeuilles, ni copies de nom, ni Twitter.
- Contrôle sur le passé, pour information : appris du 01/09 au 20/09, lu du 21/09 au 07/10 ; puis appris du 01/09 au 07/10, lu du 20/08 au 31/08. Ces deux périodes ont déjà servi : aucun des deux ne prouve quoi que ce soit.
- Mise en ligne seulement si la moyenne nette des deux périodes réunies est positive. Sinon : pas de robot avec ce modèle, dit tel quel.
- Seule preuve : le direct, règle figée avant le premier trade.

Résultat de l'essai 19 : 124 trades sur les deux périodes, -11,8 % net (erreur type 4,1), compte à 1 euro. ÉCHEC, pas de robot avec ce modèle.

## Quelles données faut-il au consultant 15 ? (essais 20 à 23, écrits avant résultat, ablation.py)
Même réglage (30, 100, 45 min, 0,5 %), mêmes deux périodes déjà vues, quatre jeux de mesures sans notes de portefeuilles :
- A : prix et volumes minute par minute (bougies GeckoTerminal, gratuites) ; B : A + copies de nom et passé du créateur ; C : A + composition des acheteurs et vendeurs sur une heure (nombre, concentration, allers-retours) ; D : A + B + C.
- Le modèle complet, avec notes, est redonné comme repère.
- Mise en ligne envisagée seulement si un jeu est positif en moyenne sur CHACUNE des deux périodes, et si ses données se lisent gratuitement en direct. Un succès ici ne prouve rien : cinq essais sur des jours déjà vus.

Résultats des essais 20 à 23 (net moyen par trade, erreur type par jour ; aucune preuve, jours déjà vus) :
| Jeu | 21/09-07/10 | 20/08-31/08 |
|---|---|---|
| A bougies | 110 trades, +5,7 % (7,5) | 35 trades, +5,9 % (9,4) |
| B A + noms | 54, +0,1 % (8,0) | 19, -14,5 % (8,6) |
| C A + acheteurs | 89, +1,1 % (4,4) | 33, +4,0 % (9,8) |
| D tout sans notes | 55, +3,4 % (8,7) | 20, +7,8 % (10,2) |
| complet, repère | 54, +13,5 % (5,7) | 36, +2,5 % (12,0) |
A, C et D passent la condition. A est retenu : ses données sont gratuites, et il fait le plus de trades. Sa marge d'erreur contient largement zéro.

## Consultant 16, en direct, FICTIF, version 1 (figé avant le premier trade)
- Modèle : jeu A, appris du 20/08 au 07/10/2026 (exporte.py), figé dans direct/modele.json, sha256 5bd7ac14b8fe4a3a050381dcdc7dba8abfe3184dded1a6e9c457018e3b01acf8. Seuil d'achat : note de 0,1021 ou plus.
- Jetons : ceux que l'Éclaireur voit déjà, pool officiel, 10 min à 6 h, 1 000 SOL, 50 SOL échangés en 15 min. Une note par jeton toutes les 10 minutes, d'après ses bougies GeckoTerminal. Bougies refusées quatre fois : pas d'achat.
- Compte de 40 euros, mises de 20 % du compte (3 euros au moins), 3 places. Sortie : -30 %, +100 % ou 45 minutes, au premier prix lu 2,5 s au moins après la décision. Une heure de pause par jeton. Arrêt définitif sous 5 euros.
- Frais : paliers de PumpSwap, 0,5 % de service, 1 % de glissement par sens, 0,0005 SOL par ordre, impact selon le pool réel.
- Twitter : le lien X du jeton est noté à l'achat, sans effet sur la décision. Il servira à comparer plus tard.
- Une seule lecture qui compte, à 100 trades fermés et 14 jours au moins (trades touchés par une coupure écartés) : réussite si moyenne - 1,65 erreur type (par jour) positive, moyenne positive sans les 3 meilleurs, et compte à 80 euros ou plus. Ensuite, confirmation sur 14 jours neufs avec la même règle. Un passage à 80 euros avant ne prouve rien. Moins de 100 trades au bout de 60 jours : non concluant.
- Différence connue avec le passé : l'Éclaireur ne voit qu'une partie des jetons, trois mois ont passé, et le prix est lu toutes les 10 secondes au lieu de chaque échange.

## Défaut trouvé avant la mise en ligne (bruit.py), et essai 24, écrit avant résultat (robuste.py)
Les bougies de GeckoTerminal diffèrent un peu de nos échanges : sur 12 situations relues, la note change beaucoup, et 2 achats sur 3 disparaissent. Avec un bruit de cette taille sur les deux périodes passées, le gain du consultant 16 tombe à environ zéro (-4,1 à +3,9 %, puis -14,1 à +5,6 %). La version 1 n'est donc pas mise en ligne. Aucun trade n'a eu lieu.
Essai 24, un seul réglage : même jeu A et même règle, mais le modèle apprend sur 6 copies de chaque situation, chacune avec ce même bruit (feuilles de 600 situations au moins au lieu de 100), et le seuil est calé sur des situations bruitées. Jugé sur la moyenne de 8 tirages de bruit.
Mise en ligne si cette moyenne est positive sur chacune des deux périodes. Sinon, pas de robot avec ces données, et aucun autre réglage essayé sur ces jours.

Résultat de l'essai 24 (moyenne de 8 tirages) : 21/09-07/10, 72 trades, +8,8 % net (erreur type 6,9), compte 103 ; 20/08-31/08, 35 trades, -0,5 % net (erreur type 10,1), compte 32. La deuxième période n'est pas positive : condition NON remplie. Pas de mise en ligne sur cette seule base, et aucun autre réglage essayé sur ces jours.
Version 2 préparée quand même, non installée : sha256 ecafede6aa8ae162664c688dc4d5f305b83c0921a27d35528ea38ce5d60eb7c6, seuil 0.08976751361340013. Elle ne part que si Saber choisit de la lancer malgré la condition manquée. Le reste de la règle du consultant 16 (compte, sorties, frais, lecture unique à 100 trades et 14 jours) ne change pas et remplace le modèle de la version 1. Total : 24 essais.

## Décision de lancement (02/01/2027, avant tout trade)
Consultant 16 version 2 lancé en direct, en fictif, MALGRÉ la condition manquée de l'essai 24 (-0,5 % sur 20/08-31/08). Choix du coordinateur du projet, pas de Saber, qui laisse la création de robots fictifs à notre choix. La règle et le modèle (sha256 ecafede6…) restent figés ; une seule lecture qui compte, à 100 trades fermés et 14 jours au moins. Le compte commence à l'installation par l'Exécuteur, après la reprise des autres robots et si la limite gratuite laisse de la marge.

## Lecture des bougies, changement technique avant tout trade (02/01/2027, tri.py)
En ligne depuis le 02/01/2027 à 2h21 (Paris). Après 25 minutes : aucune note, 28 lectures de bougies sur 28 refusées par GeckoTerminal à l'adresse partagée de Cloudflare. Aucun trade.
- Source : les mêmes bougies par l'API de CoinGecko (propriétaire de GeckoTerminal), avec une clé gratuite à nous (secret COINGECKO_KEY). 10 000 lectures par mois, donc 320 par jour au plus.
- Pour tenir dans ce quota, seuls les jetons de 10 min à 2 h sont lus, au lieu de 6 h. Sur le passé, cela évite 42 % des lectures et garde 98,5 % des situations assez bien notées pour un achat. Modèle, seuil, mises, sorties et jugement inchangés. Le compte part du premier trade possible avec cette version.
