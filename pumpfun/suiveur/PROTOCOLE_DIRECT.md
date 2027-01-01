# Copieur en direct : choix du wallet (figé le 31/12/2026, avant calcul)
Demande de Saber : copier un wallet à la seconde près, s'il a fait ses preuves. Argent fictif.

## Choix (S5), copies à 2 secondes de retard, frais compris, PumpSwap seul, capitalisation >= 1 000 SOL
1. Période A, 09/08 au 20/09/2026 : au moins 50 copies sur au moins 10 jours, au plus 50 par jour actif, au moins 20 jetons différents, durée médiane >= 1 minute.
   Classement par moyenne / erreur type (gain plafonné à +100 %). On garde les 30 premiers.
2. Période B, 21/09 au 04/10/2026, jamais utilisée pour le classement : un wallet a « fait ses preuves » s'il a au moins 20 copies, une moyenne nette positive, et encore positive sans ses 2 meilleurs trades.
3. Le résultat des 30 ensemble en période B dit si la méthode marche ; celui d'un wallet choisi en 2 est flatté par le choix.
4. Période C, 05/10 au 08/10/2026 : ouverte une seule fois, pour les wallets retenus en 2 seulement.
Un wallet retenu doit encore être actif en décembre ; sinon on passe au suivant dans l'ordre du classement A.
Un essai de plus chez le Suiveur (5). Le vrai jugement est le direct : au moins 100 copies et 14 jours, moyenne positive au bas de la marge, positive sans les 3 meilleures.

## Résultat du choix (31/12/2026)
23 124 wallets éligibles, 150 positifs en période A, **aucun ne passe l'épreuve de la période B**. La période C reste fermée.
Les 30 premiers ensemble en B : 240 copies, +0,0 % net (erreur type 4,4), -5,1 % sans les 3 meilleures, +5,8 % avant frais. Tous les éligibles : -21,6 %.
Vitesse, sur ces 30 : +0,7 % à 1 s, 0,0 % à 2 s, -0,3 % à 5 s, +0,3 % à 20 s. Pour ces wallets, qui gardent plusieurs minutes, la vitesse ne change presque rien.

## Copieur en direct (S6), figé avant tout trade
Saber veut un copieur : il tourne en fictif avec les wallets les plus proches de la preuve, pas avec un wallet prouvé.
- Liste, dans cet ordre : d'abord les 4 wallets du classement A avec une moyenne positive et au moins 10 copies en B, du plus grand nombre de copies au plus petit (AYFy…, 7pk7…, 25eS…, GRpP…), puis les autres encore actifs en B dans l'ordre du classement A.
- Titulaires : les 4 premiers de la liste ayant échangé depuis moins de 48 h (rien vu depuis le démarrage = signatures antérieures lues sur la chaîne). Réexaminé toutes les heures. Un seul compte fictif de 40 € pour tous les wallets (31/12 au soir, avant tout trade : Saber veut un seul robot, comparable aux autres).
- Achat dès que le wallet achète pour au moins 0,05 SOL dans le pool officiel d'un jeton « pump » (capitalisation >= 1 000 SOL) sans copie ouverte. Vente de tout dès qu'il a vendu 50 % des jetons achetés depuis l'ouverture, ou après 24 h.
- 8 € par copie, 3 places en tout, plus d'achat sous 28 €. Les copies hors compte sont suivies aussi et comptent dans le jugement.
- Prix : réserves du pool lues sur la chaîne après avoir vu l'ordre. Frais, glissement et coûts réseau comme PROTOCOLE.md. Le retard est noté en slots (0,4 s environ) et en secondes.
- Un ordre vu plus de 20 s après son bloc n'est pas acheté (noté « trop tard »). Une vente est toujours faite.
- Jugement : toutes les copies ensemble, après 100 copies fermées et 14 jours : moyenne positive au bas de la marge (loi de Student par journée), positive sans les 3 meilleures. Un essai de plus (6 chez le Suiveur).

### Jugement de S6, précisé avec le Quant avant tout trade (remplace le seuil écrit plus haut)
- Seuil : 5 % partagés entre les 6 essais du Suiveur, loi de Student par journée : 3,11 erreurs types à 14 jours, 2,83 à 30 jours. Le « bas » affiché par le robot est à 95 % simple : il ne vaut pas verdict.
- Un seul examen, dès 100 copies fermées et 14 jours. Les copies encore ouvertes comptent à leur valeur de revente.
- Seul l'ensemble est jugé : aucun wallet seul ne peut être déclaré gagnant.
- Changer la liste, la mise ou un délai = nouvel essai, compteur à zéro. Le remplacement automatique d'un titulaire inactif n'en est pas un.
- En cas de réussite : confirmation sur 14 nouveaux jours et 100 nouvelles copies, seuil 2,16.

### Lecture de la chaîne (31/12/2026, avant tout trade)
Les deux nœuds Solana publics refusent les appels du robot depuis Cloudflare (403 et 429). Le copieur attend donc une clé Helius gratuite : Helius pousse alors chaque échange dès sa confirmation, sans lecture toutes les 3 s. Aucune règle d'achat ou de vente ne change.
Le plancher de 28 € regarde la valeur du compte (argent libre + positions), pour que les 3 places servent. SOL compté au cours fixe de 59 €. Corrigé avant tout trade.
Coupure du robot de plus de 10 minutes (limite gratuite de Cloudflare, par exemple) : les copies ouvertes avant et fermées après sont exclues du jugement. Écrit avant tout trade, le 31/12/2026.

## Copieur élargi (S7), écrit le 01/01/2027 avant tout trade
Saber (01/01, 2h41) : suivre beaucoup de traders, trouvés sur des sites de suivi pour leurs gros gains, et faire beaucoup de copies. S7 remplace S6, qui s'arrête sans aucune copie (aucun résultat vu). 7e essai du Suiveur.
- Liste (137 wallets, wallets.csv), lue le 01/01/2027 vers 2h45 :
  - GMGN, classements 30 jours (Tous et Smart Money) : gain positif sur 30 jours ET sur 7 jours, au moins 20 achats et au plus 4 500 échanges en 30 jours (au-delà : robots, et trop de messages pour l'offre gratuite) : 79 ;
  - Kolscan : gain positif sur le mois ET la semaine, entre 20 et 1 500 positions sur le mois : 47, dont 4 déjà chez GMGN ;
  - les 15 wallets de S5.
- Ces gains affichés sont passés et choisis après coup : ils ne prouvent rien (S1 : -42,7 % avec ce genre de choix). Seules les copies d'après la mise en ligne comptent.
- Suivis : tous les wallets de la liste ayant échangé depuis moins de 48 h.
- Mêmes règles d'achat et de vente que S6 (PumpSwap seul, capitalisation >= 1 000 SOL, il vend 50 % ou 24 h, trop tard après 20 s).
- Compte unique de 40 € : 4 € par copie, 10 places, plancher 28 € (aller-retour type : -6,4 % à 4 €, -5,8 % à 8 €, -7,8 % à 2 €). Au plus une copie par jeton dans le compte. Toutes les copies hors compte sont suivies, à 4 € aussi, et comptent dans le jugement.
- Quota Helius (1 million par mois) : un wallet qui envoie plus de 1 000 messages dans la journée UTC est retiré ; si le total du jour dépasse 25 000, les 10 plus bavards le sont aussi. Retrait décidé sur le nombre de messages, jamais sur le résultat ; ses copies ouvertes vont jusqu'à leur sortie et restent comptées.
- Jugement : comme S6 (un seul examen, >= 100 copies fermées et >= 14 jours, seul l'ensemble est jugé, positif sans les 3 meilleures, coupures exclues), seuil 5 % partagés entre 7 essais : 3,19 erreurs types à 14 jours, 2,89 à 30 jours. Confirmation : 14 nouveaux jours et 100 nouvelles copies, seuil 2,16.
- Les gains par wallet affichés servent d'idées pour le Quant, jamais de preuve.

### Quota revu (01/01/2027 vers 3h10, sans avoir regardé les résultats des copies)
La première version, en ligne à 2h54, a reçu environ 37 000 messages en 4 minutes : 13 adresses connues reçoivent énormément de transactions qui ne sont pas leurs échanges. L'Exécuteur l'a coupée à 2h59.
- Ces 13 wallets ne sont plus suivis : il en reste 124. Un wallet à plus de 400 messages dans la journée est retiré dès la réception, et Helius est mis à jour dans la foulée (au plus toutes les 20 s).
- Au-delà de 15 000 messages dans la journée, le webhook est supprimé jusqu'au lendemain 0h UTC. Aucun wallet calme n'est plus retiré.
- Les copies ouvertes au début d'une telle pause sont exclues du jugement, comme pour une coupure. Les copies ouvertes sur un wallet retiré sont suivies par lecture de la chaîne jusqu'à leur sortie.
- Ce choix ne dépend que du nombre de messages. S7 garde son compte et son numéro d'essai ; le jugement ne compte que les copies ouvertes après la mise en ligne de cette version.
- Seul un échange signé par le wallet est copié : un achat fait par un autre et envoyé à son adresse ne compte pas (ajouté avant toute copie).

### Reprise de S7 après la panne du 01/01/2027 à 3h15 (écrit le 01/01, aucune copie faite jusque-là)
Les messages du copieur ont épuisé la limite Cloudflare commune : tous les robots se sont arrêtés jusqu'au 2 janvier à 1h (Paris). Remplace « Quota revu ».
- Le débit de chaque wallet est mesuré sur la chaîne avant de le suivre : au-delà de 300 transactions par jour, il n'est pas suivi.
- Les autres entrent par groupes de 15, dans l'ordre de la liste, toutes les 30 minutes, si la dernière demi-heure projetée sur un jour reste sous 8 000 messages et 2 400 appels à l'objet.
- Retrait au-delà de 200 messages dans la journée, envois de jetons compris. Arrêt jusqu'à 0h UTC au-delà de 10 000 messages ou de 3 000 appels à l'objet.
- Les messages sans échange signé sur PumpSwap sont comptés dans le Worker et n'appellent pas l'objet un par un.
- Retirés d'office : les 13 wallets déjà nommés et 2T5NgD…
- S7 commence à la première copie faite par cette version. Compte, règles d'achat et de vente, jugement : inchangés.
