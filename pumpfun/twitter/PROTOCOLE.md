# Éclaireur Twitter : protocole écrit avant tout résultat (30/12/2026)
Argent fictif. Aucun portefeuille, aucune clé de portefeuille, aucun ordre.

## Ce que le robot voit de Twitter
- Gratuit, actif : le lien X (tweet ou compte) attaché à chaque jeton et publié par DexScreener. L'heure exacte d'un tweet se lit dans son numéro. Limite : on voit quel tweet a fait naître un jeton, ni ses vues, ni ses likes, ni le reste de Twitter.
- Officiel et payant, éteint : nombre de tweets citant l'adresse du jeton (API X, counts/recent). Ne s'allume que si X_BEARER_TOKEN existe, 100 appels par jour au plus.

## Filtre commun (anti-rug)
Pool PumpSwap coté en SOL, adresse finissant par « pump », côté SOL >= 80 SOL, capitalisation / SOL du pool <= 30, pool d'au moins 3 min. Réduit le risque, ne le supprime pas.
## Le marché confirme
Sur 5 min : volume >= 30 SOL, au moins 100 trades, achats >= 1,3 x ventes, hausse entre 0 et +60 %.
## Quatre règles, jugées séparément
- T « Tweet chaud » : jeton lié à un tweet de moins de 2 h.
- M « Meute » : au moins 3 jetons différents liés au même tweet ou au même compte, vus en moins de 6 h.
- X « Mentions » : au moins 10 tweets citant l'adresse en 10 min, et 3 fois plus que les 10 min d'avant (éteinte sans clé).
- H « Témoin » : même filtre, même confirmation, pool de moins de 24 h, mais ni T, ni M, ni X. Si T, M ou X ne battent pas H, Twitter n'apporte rien.
## Sorties, les deux suivies sur CHAQUE achat
- R15 : quand la revente rapporterait net 1,5 fois la mise, vendre juste de quoi récupérer la mise. R20 : pareil à 2 fois.
- Le reste : vendu à 30 % sous son plus haut depuis l'achat.
- Avant récupération : stop à -25 % sur le prix. Tout est vendu au bout de 30 min. Pool sous 5 SOL : ce que le pool rend encore.
## Coûts et retard
Frais 1,25 % par côté sous 420 SOL de capitalisation, 1,20 % au-delà ; service 0,5 % ; glissement 1 % ; réseau 0,0005 SOL ; impact du pool. 3 s entre décision et prix d'exécution, à l'achat comme à la vente. Sorties regardées toutes les 5 s.
Mise 4 €, 3 positions au plus, plus d'achat sous 28 €. Deux comptes fictifs séparés de 40 €, R15 et R20 (règles T, M, X). Tous les signaux sont notés, même hors compte. Pause de 2 h par jeton et par règle.
## Décision, fixée d'avance
- R15 ou R20 : différence moyenne par achat après 100 achats T+M+X fermés sur au moins 5 jours. Si l'intervalle à 95 % de la différence ne contient pas 0, le meilleur gagne. Sinon R15, qui récupère la mise plus souvent.
- Une règle est retenue seulement avec 100 achats fermés, 5 jours, gain net moyen positif au bas de l'intervalle à 95 %, positif sans ses 3 meilleurs, et meilleure que H.
- Changer un seuil = nouvelle version, compteur remis à zéro.
