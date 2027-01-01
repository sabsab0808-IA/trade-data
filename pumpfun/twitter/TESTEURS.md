# Testeurs : règles figées le 31/12/2026, avant tout résultat des testeurs
Argent fictif. Demande de Saber : plusieurs testeurs sur le modèle de l'Éclaireur, avec d'autres réglages ou d'autres comptes X suivis.
Écrit après avoir vu 8 h de l'Éclaireur (5 achats « Tweet chaud », 57 témoins, témoin à environ -25 % par achat). Seuls les achats faits après la mise en ligne comptent.

## Commun
Filtre, coûts, mise de 4 €, 3 positions, plus d'achat sous 28 €, pause de 2 h par jeton : comme PROTOCOLE.md version 2. Un compte fictif de 40 € par testeur. Tous les signaux sont suivis, même hors compte.
Un ordre décidé à un passage est exécuté au passage suivant (10 s), seulement à un prix relevé au moins 2,5 s après la décision. Un achat non servi en 45 s est abandonné.
- Confirmation normale : 30 SOL et 100 trades en 5 min, achats >= 1,3 x ventes, hausse de 0 à 60 %.
- Confirmation souple : 10 SOL et 40 trades, achats >= 1,1 x ventes, hausse de 0 à 100 %.
- Confirmation forte : 100 SOL et 300 trades, le reste comme la normale.
- Sortie normale : mise reprise à x1,5 net, reste vendu à 30 % sous le plus haut, stop -25 %, 30 min.

## Repères (pas des essais)
- Référence : tweet de moins de 2 h, confirmation et sortie normales.
- Sans Twitter : aucun lien X, pool de moins de 24 h, confirmation et sortie normales.

## Douze testeurs, une idée chacun
| Testeur | Achète | Ce qui change |
|---|---|---|
| Tweet éclair | tweet de moins de 30 min | fraîcheur |
| Tweet du jour | tweet de moins de 24 h | fraîcheur |
| Entrée précoce | tweet de moins de 2 h, confirmation souple | entre plus tôt |
| Hype forte | tweet de moins de 2 h, confirmation forte | attend plus de monde |
| Sortie express | comme la Référence | tout vendu à +30 % net, stop -15 %, 5 min |
| Laisser courir | comme la Référence | mise reprise à x1,5, reste à 50 % sous le plus haut, 2 h |
| Grands comptes | tweet de moins de 24 h d'un compte de la liste, confirmation souple | comptes suivis |
| Comptes de projet | lien vers un compte X, pool de moins de 24 h | comptes suivis |
| Communautés | lien vers une communauté X | comptes suivis |
| Meute de deux | au moins 2 jetons liés au même tweet, compte ou communauté en 6 h | comptes suivis |
| Bande d’Orangie (ajouté le 31/12 vers 3h30) | comme Grands comptes, avec sa propre liste : orangie, cupseyy, kimchi1x, cookerflips, shockedjs, yogurt_eth | comptes suivis |
| Éclaireur rapide (ajouté le 31/12 vers 15h30) | voir plus bas | plus de trades, sorties plus tôt |

### Éclaireur rapide (demande de Saber : plus de trades, fermés plus tôt)
- Achète : tout jeton qui affiche un lien X (tweet, compte ou communauté), sans limite d'âge, avec au moins 120 SOL dans le pool. Sur 5 min : 5 SOL et 20 trades, achats >= 1,1 x ventes, hausse de 0 à 100 %.
- 5 positions au plus, pas deux fois le même jeton à la fois, rachat permis 30 min après la décision précédente.
- Vend tout, à la première de ces conditions : +20 % net de frais ; -12 % sur le prix ; après 1 min, ventes plus nombreuses que les achats sur 5 min (« essoufflé ») ; 10 min.
- Repère de plus, hors essais : Rapide sans Twitter, mêmes règles sur les jetons sans lien X.
- Écrit après avoir lu 12 h des autres testeurs (50 achats fermés). Ce qui a compté : les pools de moins de 120 SOL perdaient 23 % par achat (23 achats) contre 0,5 à 2 % au-dessus (27 achats) ; environ un achat sur trois montait de 30 % ou plus. Petit échantillon, à confirmer.
- Un gain de 20 % net demande environ 27 % de hausse, à cause des frais et du glissement. Avec une perte de même taille, il faut gagner environ une fois sur deux.

Grands comptes : la liste est dans testeurs.js (GRANDS). Un lien peut mentir sur l'auteur : X est interrogé (oEmbed, gratuit), un faux auteur est refusé, un auteur invérifiable est noté « inconnu ».
Limite : sans l'API payante, on ne lit pas le fil de ces comptes. On ne les voit que lorsqu'un jeton affiche leur tweet.

## Décision, fixée d'avance
Douze essais de plus (dix au départ, puis Bande d’Orangie et Éclaireur rapide, demandés par Saber et écrits avant leur mise en ligne). Marge par journée, loi de Student avec (jours - 1) degrés de liberté, 5 % partagés entre douze essais : seuil de 3,47 à 14 jours, 3,11 à 30 jours. Le seuil monte pour tous. Un testeur est retenu avec 100 achats fermés, 14 jours, moyenne positive au bas de la marge, positive sans ses 3 meilleurs, et meilleure que « Sans Twitter » et « Référence » (pour Éclaireur rapide : que « Rapide sans Twitter ») (sauf si la Référence est elle-même perdante). 
Confirmation : un seul testeur, celui dont le bas de la marge est le plus haut, sur 14 jours neufs et 100 achats neufs. Il doit avoir une moyenne positive au bas de la marge à 95 % (seuil de 2,16 à 14 jours), positive sans ses 3 meilleurs, et meilleure que « Sans Twitter ».
 Moins de 100 achats après 30 jours : trop rare, non conclu.
Le solde seul ne décide rien : avec douze comptes, l'un d'eux sera souvent en tête par chance.
Changer un seuil ou la liste = nouveau testeur, compte neuf.
Les positions ouvertes pendant un arrêt du robot sont écartées, gagnantes ou perdantes : écrit le 31/12 à 19h30, pendant le premier arrêt, avant de connaître leur sortie. Le solde du compte les garde.

## Nouvel An (1er janvier 2027, vers 2h45 : écrit avant sa mise en ligne)
Demande de Saber : profiter de la nuit du Nouvel An. Un testeur de circonstance, 40 € fictifs.
- Cherche par le nom, toutes les 30 s (un mot à la fois) : 2027, new year, happy new year, countdown, midnight, fireworks. Le lien X n'est pas exigé.
- Achète : pool officiel de moins de 24 h, au moins 120 SOL. Sur 5 min : 10 SOL, 40 trades, achats >= 1,2 x ventes, hausse de 0 à 100 %. 5 positions au plus, rachat permis après 30 min.
- Vend : mise reprise à x1,3 net, le reste à 25 % sous son plus haut. Avant cela : stop -15 %, ou ventes plus nombreuses que les achats après 1 min. Tout est vendu à 30 min. Plus d'achat après le 2 janvier à 9h (Paris).
- Vu avant d'écrire la règle, à 2h40 : 230 jetons à ce thème créés en 4 jours, 63 arrivés sur PumpSwap, dont 60 presque vides (moins de 20 SOL). Environ 400 000 $ échangés sur la dernière heure.
- Un seul événement : quel que soit son résultat, il ne prouve rien et ne peut pas être retenu comme règle. Le seuil des autres testeurs ne change pas.
