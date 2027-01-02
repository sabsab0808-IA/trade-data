# S8 : copier les mêmes traders sur les jetons sous 1 000 SOL de capitalisation (rejeu)
Écrit le 02/01/2027, avant tout calcul, avec l'accord du Quant (essai 63 du registre, 8e essai du Suiveur).
Question : S7 refuse les jetons sous 1 000 SOL (49 des 88 achats vus le 02/01). Ces traders y gagnent-ils davantage ?

- Données : échanges PumpSwap du 10/08 au 04/10/2026 (Slinky21). Le 05/10 au 08/10 reste fermé. Copies ouvertes assez tôt pour que la sortie à 24 h tombe avant le 05/10.
- Wallets : tous ceux des 137 de wallets.csv présents dans ces données avec au moins 15 achats (limite du fichier déjà calculé).
- Règle de S7 : achat du wallet d'au moins 0,05 SOL sans copie ouverte sur ce jeton ; vente quand il a vendu la moitié, ou après 24 h. Prix 2 secondes après lui. 4 € par copie, frais, glissement et impact comme S5. Seule la capitalisation minimale change.
- Deux groupes selon la capitalisation au prix copié : sous 1 000 SOL (S8) et 1 000 SOL ou plus (repère). Un seul test : S8, toutes copies ensemble, même poids par copie.
- Décision : S8 est abandonnée si la moyenne nette est négative ou nulle, ou si elle le devient sans les 3 meilleures copies, ou s'il y a moins de 100 copies. Sinon elle peut devenir un essai en direct. Erreur type par jeton et par jour, la plus grande des deux.
- Biais connu : ces wallets ont été choisis le 01/01/2027 sur leurs gains de décembre, donc après cette période. Ceux qui ont tout perdu entre-temps n'y sont pas : le résultat est trop beau. Un résultat positif ne prouve rien.
- Affichés à titre d'information, sans décision : 1 s et 5 s de retard, sans le wallet le plus copié, moyenne par wallet.

# Résultat (02/01/2027, règle au commit 669ec99, calcul lancé une seule fois)
86 des 137 wallets sont dans les données, 80 ont des copies.

| Groupe | Copies | Jetons | Net par copie | Erreur type | Sans les 3 meilleures | Avant frais | Gagnantes |
|---|---|---|---|---|---|---|---|
| S8, sous 1 000 SOL | 11 388 | 5 570 | **-12,4 %** | 1,75 | -14,9 % | -5,8 % | 22 % |
| Repère, 1 000 SOL et plus (règle de S7) | 6 066 | 1 765 | **-6,3 %** | 0,91 | -6,8 % | 0,0 % | 31 % |

**S8 est abandonnée.** Sans le wallet le plus copié : -13,0 % et -5,3 %. À 1 s et 5 s de retard : S8 -11,3 % et -14,3 % ; repère -2,6 % et -6,8 %.
Le repère dit aussi que la règle de S7 perdait sur août à octobre, avec des wallets pourtant choisis après coup. Ce n'est pas un nouvel essai, et S7 garde son examen du 16/01/2027.
La moyenne par wallet de S8 (+108 %) vient de valeurs extrêmes sur des wallets peu copiés ; elle ne décide rien et n'a pas été creusée.
