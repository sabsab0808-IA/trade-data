# Entraîneur : apprendre à juger un memecoin (figé le 01/01/2027, avant tout résultat)

Demande de Saber : « entraine leur jugements [...] a partir d'un nombre enorme de data et de beaucoup de copiying ». Tout est fictif.
Un seul essai est compté pour le modèle retenu (essai 60), les 9 réglages de mise au point sont déclarés ici.

## Données
Slinky21/Pumpfun_v2_dataset (Hugging Face, CC BY 4.0), 10/08 au 04/10/2026 : tous les échanges PumpSwap contre SOL avec portefeuilles, pools officiels, plus créations, diplômes et courbes de lancement. 05/10 au 08/10 : pas ouvert.
Limite : cette période a déjà servi à d'autres rejeux du projet, mais jamais à un modèle.

## Situations jugées
Un pool officiel d'au moins 10 min, capitalisation >= 1 000 SOL, >= 20 SOL échangés en 5 min. Première minute qui remplit cela dans chaque tranche de 10 min. Le modèle ne voit que ce qui est antérieur.

Une situation est écartée si les données ont un trou général (une minute sans aucun échange sur tout le marché) entre 1 h avant et 2 h 20 après.

## Ce que le modèle regarde
- Prix, volumes, achats contre ventes, agitation, chute depuis le sommet, taille, âge, heure, humeur générale du marché.
- Acheteurs : combien, concentration, robots, plus gros vendeur.
- Copie : chaque portefeuille reçoit une note calculée chaque jour à 0 h UTC sur ses seuls trades déjà dénoués (gain d'un copieur 20 s derrière lui, frais compris, ramené vers zéro quand il a peu de trades ; aucune note sous 15 trades dénoués). Le modèle voit si les bons ou les mauvais portefeuilles achètent ou vendent.
- Créateur : jetons déjà lancés, diplômés ; déroulé de la courbe de lancement.

## Ce qu'il apprend
Le gain net d'un achat 20 s après la décision, frais du robot compris (barème + 0,5 % + 1 % de glissement par sens + impact + 0,0005 SOL par ordre, mise 0,1325 SOL), plafonné à +100 % pour l'apprentissage seulement. Sortie 20 s après le signal de sortie. LightGBM en régression, réglages fixes, graine fixe.
Trois sorties : H15 (15 min), H60 (60 min), B (+50 % ou -25 %, 2 h au plus).
Trois exigences : acheter les 1 %, 0,3 % ou 0,1 % de situations les mieux notées.

## Déroulé
Chaque semaine : apprentissage sur tout le passé (depuis le 13/08) jusqu'à 3 jours avant ; seuil calé sur ces 3 jours ; puis décision sur les 7 jours suivants. Trous de 3 h entre les morceaux. Pas de second achat du même jeton pendant une position.
1. Mise au point, semaines du 24/08, 31/08 et 07/09 : choix d'un couple sortie x exigence parmi 9, le plus haut (moyenne - 1 erreur type par journée) avec au moins 100 trades.
2. Examen, semaines du 14/09, 21/09 et 28/09 : une seule fois, pour ce seul couple.

## Réussite
Au moins 100 trades, moyenne nette - 2,85 erreurs types par journée > 0, positive sans les 3 meilleurs trades, au moins 2 semaines sur 3 positives, mieux que le témoin (toutes les situations).
Si réussite : proposer au Quant la confirmation du 05/10 au 08/10. Sinon : pas d'achat par ce modèle.
Décrits sans servir à choisir : le même modèle sans les notes de portefeuilles, résultat avant frais, part de pertes de plus de 50 %, qualité du tri par tranche de note (rugs compris).

## Mise au point (écrit avant l'examen)
Premier passage annulé : les notes de portefeuilles étaient toutes vides (débordement d'entiers dans f1.py). Corrigé, puis relancé, rien d'autre changé. Donc 18 réglages lus en tout.
Choix selon la règle prévue : **sortie H15, 0,3 % des situations les mieux notées** (340 trades, -0,3 % net, erreur type 1,9). Il ne gagne déjà pas en mise au point.
L'examen porte sur le 14/09 au 04/10, période déjà lue par d'autres règles du projet.
