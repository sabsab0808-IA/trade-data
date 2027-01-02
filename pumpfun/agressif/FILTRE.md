# Essai : filtre anti-rug de l'Entraîneur sur Étapes et Agressif
Écrit le 01/01/2027 avant tout résultat. Fictif. Étapes v1 et Agressif v1 ne changent pas.

**Filtre.** Même méthode que le juge de l'Entraîneur (pumpfun/entraineur, branche claude/project-thread-8exfg1), réentraînée ici pour qu'elle ne connaisse pas la période d'examen : situations d'un jeton toutes les 10 min au plus (âge 10 min ou plus, capitalisation 1 000 SOL ou plus, 20 SOL échangés en 5 min), cible : gain net à 60 min, plafonné à +100 %, mêmes réglages d'arbres. Mesures : variation sur 5 min, 1 h, 24 h ; volume sur 5 min, 1 h, 24 h ; capitalisation ; âge ; nombre d'échanges en 5 min ; heure. Je n'ai pas la part d'achats : elle est retirée.
Apprentissage : 10/08 au 10/09. Seuil de refus : les 25 % les plus mal notés du 11/09 au 13/09. Rien après n'est utilisé.

**Examen, une lecture, 14/09 au 04/10.** Deux cas seulement, mêmes signaux et mêmes sorties qu'avant, moins les signaux refusés :
1. Étapes, étape 1 (40 à 80). Référence sans filtre : 23,1 %, -20,5 % par trade.
2. Agressif v1 (40 à 250). Référence sans filtre : 3,5 %, -42,9 % par trade.

**Décision.** Si la réussite monte d'au moins 5 points dans le cas 1, ou de 2 points dans le cas 2, le filtre est essayé en direct sur un compte fictif à part. Sinon, abandon. Aucun autre seuil ne sera essayé sur cette période.
**Limite.** L'idée du filtre vient d'un constat fait par l'Entraîneur sur cette même période : le résultat sera optimiste. Seul le direct, ou une période jamais ouverte, pourra le confirmer.

## Première lecture (01/01/2027)
Étape 1 : 23,1 % sans filtre, 35,4 % avec (-6,2 % par trade), 329 signaux gardés sur 1 487. Agressif : 3,5 % sans, 7,9 % avec (-9,3 % par trade). Les deux conditions sont remplies.

## Défaut trouvé avant la mise en ligne
Le nombre d'échanges, mesure la plus utile du filtre, ne comptait que ceux de 0,01 SOL ou plus. DexScreener les compte tous, et sur 6 jetons relevés en direct la part de 0,01 SOL ou plus va de 0 à 91 %. Ce filtre ne marcherait donc pas en direct comme dans l'examen.
Correction, écrite avant de relire : je retélécharge les échanges, je compte tous les échanges quelle que soit leur taille, et j'ajoute la part d'achats, comme l'Entraîneur. Rien d'autre ne change. C'est une deuxième lecture de la même période, et c'est elle qui décide, même si elle est moins bonne.

## Deuxième lecture, celle qui décide (01/01/2027)
| 14/09 au 04/10 | sans filtre | avec filtre |
|---|---|---|
| Étape 1, 40 à 80 | 23,1 %, -20,5 % par trade | **35,9 %, -4,0 % par trade** |
| Agressif, 40 à 250 | 3,5 %, -42,9 % par trade | **8,2 %, -5,7 % par trade** |
321 signaux gardés sur 1 487, soit environ 15 par jour. Étape 1 selon les jours de départ : 22, 35, 38 et 55 %. Les deux conditions sont remplies : essai en direct. Mais 35,9 % reste sous les 50 % d'un jeu équitable : il revient en moyenne 31 euros sur 40. Le chiffre est optimiste (période déjà vue, deux lectures).

## Robot « Étapes filtré », version 1 (fictif, compte à part), écrit avant sa mise en ligne
- Étape 1 (40 à 80) : règle d'Étapes v1, plus le filtre. Étape 2 (80 à 250) : entrée et sorties d'Agressif v1 (x3, -40 %, 6 h), plus le filtre ; ses chances en partant de 80 n'ont pas été mesurées.
- Un jeton refusé n'est pas réexaminé avant 2 h. Si la mesure ou le filtre manque, pas d'achat.
- Le filtre (filtre.json, sha256 1190e92de3cfcd9a6125b0bdb52b1301fc963c82f1a67e2a5774bac013af9b59) est lu une fois sur ce dépôt public, vérifié, puis gardé par le robot.
- Preuve et abandon : mêmes règles qu'ETAPES.md (37 réussites sur 50 ; abandon à 5 ou moins sur 20). Comparaison avec Étapes v1, qui tourne en même temps : description seulement.

## Fichiers
filtre.js (robot), filtre.json (filtre), test_filtre.mjs et filtre_parite.json, filtre.py et dl_n.py (apprentissage et examen), filtre.patch (à appliquer sur pumpfun/cloudflare/eclaireur_objet.js, commit 38e5b18 de claude/project-thread-s5ru5v ; prendre aussi etapes.js, même comportement). Lecture : /filtre.json. Assemblage contrôlé avec twitter bd373e2 : 34 963 octets, sha256 2b47e11f3eea3af6d0ce3b0d6117a845f4cbb5c8a6dc42d4d8ba7ee87d16b4b4.
