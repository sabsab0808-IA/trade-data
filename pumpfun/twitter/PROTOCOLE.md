# Éclaireur Twitter : protocole version 2, écrite avant tout résultat (30/12/2026)
Argent fictif. Aucun portefeuille, aucune clé de portefeuille, aucun ordre.

## Ce que le robot voit de Twitter
- Gratuit, actif : le lien X (tweet ou compte) attaché à chaque jeton et publié par DexScreener. L'heure exacte d'un tweet se lit dans son numéro. Limite : on voit quel tweet a fait naître un jeton, ni ses vues, ni ses likes, ni le reste de Twitter.
- Officiel et payant, éteint : nombre de tweets citant l'adresse du jeton (API X, counts/recent). Ne s'allume que si X_BEARER_TOKEN existe, 100 appels par jour au plus.

## Filtre commun
Pool PumpSwap coté en SOL, adresse finissant par « pump », côté SOL >= 80 SOL, capitalisation / SOL du pool <= 30, pool d'au moins 3 min. Ce doit être le pool officiel, celui que le programme Pump.fun crée lui-même à la migration ; son adresse se calcule. Sinon le signal est noté comme refus, sans achat. Réduit le risque, ne le supprime pas.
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
Frais 1,25 % par côté sous 420 SOL de capitalisation, 1,20 % au-delà ; service 0,5 % ; glissement 1 % ; réseau 0,0005 SOL ; impact du pool. À l'achat comme à la vente, le prix d'exécution doit avoir été relevé au moins 3 s après la décision : DexScreener garde ses réponses jusqu'à 30 s, donc le retard réel est de 3 à 45 s et il est noté. Sorties regardées toutes les 10 s.
Mise 4 €, 3 positions au plus, plus d'achat sous 28 €. Deux comptes fictifs séparés de 40 €, R15 et R20 (règles T, M, X). Tous les signaux sont notés, même hors compte. Pause de 2 h par jeton et par règle.
## Décision, fixée d'avance
Marge d'erreur calculée par journée (les achats d'un même jour se ressemblent), loi de Student à 14 jours, seuil de 3,11 (2,64 avant le 31/12, trop indulgent avec si peu de journées), parce que trois règles et deux sorties font six essais. Un jeton acheté par T et M au même moment compte une fois dans la comparaison des sorties.
- R15 ou R20 : différence moyenne par achat après 100 achats T+M+X fermés sur au moins 14 jours. Si l'intervalle ne contient pas 0, le meilleur gagne. Sinon R15, qui récupère la mise plus souvent.
- Une règle est retenue seulement avec 100 achats fermés, 14 jours, gain net moyen positif au bas de l'intervalle, positif sans ses 3 meilleurs, et meilleure que H.
- Un pool vidé ou un jeton disparu compte comme il finit, donc souvent -100 %.
- Changer un seuil = nouvelle version, compteur remis à zéro.
## Risque connu
Ces jetons sont jeunes. Mesure du Quant sur le 15/10 : 16 des 81 jetons de moins de 7 jours et bien capitalisés ont perdu au moins 50 % en 12 h, presque toujours en moins de 15 s. Un stop ne protège pas de cela ; reprendre sa mise tôt, en partie.
Le plafond de 30 entre capitalisation et SOL du pool limite la taille (environ 15 000 SOL de capitalisation), ce n'est pas un anti-rug.
## Historique
- v1, 18h10 : premier essai de 11 min, 3 signaux témoins, aucun achat fermé. Non compté.
- v2, 18h30, avant tout achat fermé : exécution sur prix frais seulement, contrôle du pool officiel, moins d'appels (DexScreener refusait), marge par journée, z = 2,64, 14 jours. Seuils des règles et des sorties inchangés. Relecture par le Quant.
- v2, 18h45 : même critère de pool officiel, mais calculé au lieu d'être demandé à GeckoTerminal, qui refusait 8 appels sur 11 et faisait manquer des signaux. Aucun seuil changé.
- 31/12, 3h : moins d'appels à DexScreener, qui refusait par vagues. Un jeton encore sur la courbe est relu toutes les 2 min et un pool sous 20 SOL toutes les 5 min, au lieu de 30 s. Aucun seuil changé ; un pool presque vide qui remonterait peut être vu jusqu'à 5 min plus tard.
- 31/12, 3h : marge de décision par la loi de Student, plus sévère. Correction du Quant.
- 31/12, 3h05 : pendant une recherche, un lot de prix refusé ne fait plus perdre les autres. Rien ne change pour les ordres.
- 31/12, 19h30 : robots arrêtés d'environ 19h à 1h (limite gratuite de Cloudflare). Les positions ouvertes pendant un arrêt, sans surveillance, sont écartées des bilans, gagnantes ou perdantes. Écrit avant de connaître leur sortie.
