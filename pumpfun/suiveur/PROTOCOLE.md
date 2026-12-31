# Suiveur : copier les bons traders (protocole figé le 31/12/2026, avant tout résultat)

Tout est fictif. Changer un chiffre après lecture d'un résultat = nouvelle règle, comptée comme un essai de plus.

## Données
- Slinky21/Pumpfun_v2_dataset (Hugging Face, CC BY 4.0) : échanges PumpSwap avec le portefeuille de chaque trader, 10/08 au 08/10/2026.
  Trous connus : une partie des 5, 6 et 7 septembre.
- Gardés : échanges contre SOL, jetons dont l'adresse finit par « pump », pool officiel uniquement (adresse recalculée).

## Un « trade » d'un trader
- Ouverture : achat d'au moins 0,05 SOL alors qu'il n'a pas de trade ouvert sur ce jeton.
- Fermeture : dès que ses ventes atteignent 50 % des jetons achetés depuis l'ouverture. Sinon 24 h après l'ouverture.

## La copie
- Achat 20 s après le sien, vente 20 s après sa fermeture (nos robots ont 13 à 28 s de retard). Prix = dernier prix du pool à cet instant.
- S'il revend pendant nos 20 s, on achète quand même puis on revend : c'est compté.
- Mise 0,1325 SOL (environ 8 €). Frais : barème PumpSwap selon la capitalisation + 0,5 % d'outil + 1 % de glissement par sens + impact dans le pool + 0,0005 SOL par ordre.
- Aucun filtre anti-rug : les effondrements sont comptés. Si plus personne n'échange, on vend au dernier prix connu.
- Un jeton à moins de 1 000 SOL de capitalisation à notre achat n'est pas copié.

## Choix des traders (14 jours), copie (les 7 jours suivants)
Six tours : copie des semaines commençant les 24/08, 31/08, 07/09, 14/09, 21/09 et 28/09 (0 h UTC). Le choix n'utilise que des données antérieures :
seuls comptent les trades ouverts au moins 24 h 10 min avant la fin de la fenêtre de choix, donc tous dénoués.
La période du 05/10 au 08/10 reste fermée, pour confirmer.

Éligible : au moins 15 trades copiables sur au moins 5 jours, au plus 50 par jour en moyenne sur ses jours actifs, durée médiane d'au moins 5 minutes.

- **S1, les plus gros gagnants** : gain encaissé en SOL (ventes moins achats, jetons gardés comptés zéro, jetons vendus sans avoir été achetés exclus), encore positif sans ses 3 meilleurs jetons. On prend les 20 premiers.
- **S2, les plus copiables** : même calcul que notre copie, frais et retard compris ; classement par moyenne / erreur type des gains, chaque gain plafonné à +100 %. On prend les 20 premiers.
- **Témoin** : tous les éligibles, sans choix.

## Jugement
- Mesure principale : gain moyen net par trade copié, six semaines ensemble. Marge d'erreur par tirage des jetons (un jeton copié plusieurs fois = un bloc).
- Réussite : moyenne - 2,24 erreurs types > 0 (2 essais), et encore positif sans les 3 meilleurs trades, et au moins 4 semaines positives sur 6, et mieux que le témoin.
- Décrits sans servir à choisir : retard de 5 et 60 s, avant frais, part des trades perdant plus de 50 %, gains propres des traders avant et après leur choix.
- Une réussite ici ouvre un test en direct fictif. Elle n'autorise aucun argent réel.
