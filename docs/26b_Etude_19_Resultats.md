---
title: Étude 19 — Orderflow (résultats)
subtitle: Vrai delta sur BTC/ETH (2021–2026), profil de volume et VWAP sur NQ/ES (2010–2026), grille de 350 conditions, simulation sept → nov 2026 — 08/11/2026
num: 26b
date: 2026-11-08
---

## En une phrase

**L'orderflow décrit le prix au moment où il bouge, il ne le prévoit pas.** Avec le vrai delta acheteur/vendeur (BTC, ETH), la corrélation avec le mouvement **simultané** est de 0,65 ; avec le mouvement **suivant**, elle est de −0,01 à −0,05. Aucune des 16 variantes crypto ni des 10 variantes NQ/ES ne passe le critère. Ajouter des conditions n'aide pas : la meilleure case de la grille sur l'apprentissage ne tient pas en test.

## Ce qu'est l'orderflow (résumé de la recherche)

- **Delta** : volume des acheteurs agressifs (ordres au marché à l'achat) moins celui des vendeurs agressifs, par bougie. **CVD** : delta cumulé. **Footprint** : le même delta, prix par prix dans la bougie. **Absorption** : beaucoup d'agression d'un côté mais le prix ne bouge pas (un gros ordre passif encaisse). **Imbalance** : à un prix, l'agression d'un côté dépasse l'autre de 3 ou 4 fois.
- **Cont, Kukanov & Stoikov (2014)** : sur de courts intervalles, les variations de prix sont **expliquées** par le déséquilibre du flux d'ordres. C'est une relation **simultanée**, pas une prévision.
- **Kolm, Turiel & Westray (2023)** : le flux d'ordres prévoit le prix, mais le pouvoir de prévision culmine **au bout d'environ deux changements de prix** puis décroît : c'est du terrain de haute fréquence (millisecondes à secondes).
- **E-mini S&P (arXiv 2508.06788)** : à la seconde, les chocs de prix et de flux **se dissipent presque entièrement en moins d'une seconde**.
- **Andersen & Bondarenko** : le VPIN (indicateur de « toxicité » du flux) n'apporte **rien** une fois le volume et la volatilité pris en compte, et les deltas estimés à partir des bougies (bulk volume classification) sont moins fiables que la simple règle du tick.
- **Albers et al. (2025, Binance)** : les stratégies de market making « classiques » sont très perdantes ; seule une approche contrarienne au déséquilibre du carnet s'en sort.
- **Test public BTC (2024)** : suivre le déséquilibre du flux à la minute, sur 3 jours : −36 %, et perdant avant même les frais.

## Partie A — vrai delta (BTCUSDT, ETHUSDT perpétuels Binance, 1 minute)

**A0 · Diagnostic** (corrélation de rang, échantillon toutes les 5 min) :

| | BTC train | BTC test | ETH train | ETH test |
|---|---|---|---|---|
| Delta 5 min ↔ mouvement des mêmes 5 min | 0,70 | 0,65 | 0,67 | 0,65 |
| Delta 5 min → 5 min suivantes | −0,053 | −0,026 | −0,043 | −0,025 |
| Delta 5 min → 60 min suivantes | −0,024 | −0,017 | −0,021 | −0,013 |

Le delta « est » le mouvement. Ce qui suit est un très léger retour en arrière, bien trop petit pour payer les frais.

**Signaux (test 2024 → 10/2026, frais 0,12 % aller-retour)** : tous négatifs, t entre −6,5 et −118.

| Signal | Brut moyen par trade | Net (frais taker) | Net (entrée passive 0,04 %) |
|---|---|---|---|
| A1 continuation du delta | −0,013 à +0,013 % | −0,11 à −0,13 % | −0,03 à −0,05 % |
| A2 absorption | 0,00 à +0,015 % | −0,11 % | −0,03 % |
| A3 divergence de CVD | −0,001 à +0,01 % | −0,11 % | −0,03 % |
| A4 climax de volume | −0,013 à +0,016 % | −0,10 à −0,13 % | −0,02 à −0,05 % |

Le meilleur **brut** est +0,016 % par trade, alors que les frais minimaux sont de 0,04 %. Même en séance de New York seule, même en entrée passive : tout est négatif, chaque année (2024, 2025, 2026).

## Partie B — volume sur NQ / ES (2010 → 10/2026, séance NY, jours sans news)

| Signal | NQ test 2020–26 | ES test 2020–26 | NQ train 2010–19 |
|---|---|---|---|
| B1 règle des 80 % (zone de valeur) | +0,02 R, t = 0,6 (310) | −0,01 R, t = −0,1 | −0,04 R |
| B2 absorption à l'extrême du jour | −0,10 R, t = −0,8 | −0,16 R, t = −1,8 | −0,40 R |
| B3 divergence du delta estimé | −0,03 R, t = −1,2 | −0,10 R, t = −4,7 | −0,10 R |
| B4a retour à la VWAP (volume faible) | −0,10 R, t = −4,3 | −0,18 R, t = −7,5 | −0,17 R |
| **B4b cassure de bande VWAP (volume fort)** | **+0,06 R, t = 1,7 (1 638)** | +0,02 R, t = 0,6 | **−0,12 R, t = −5,0** |

B4b est le seul résultat positif notable, mais il est **négatif chaque année de 2010 à 2019**, positif de 2020 à 2023, négatif en 2024–2025, positif en 2026 : c'est le même effet de période que le lundi acheteur (marché haussier et volatil), pas un edge. Il ne passe ni t ≥ 2, ni le critère strict (t ≥ 2,9).

## Partie C — grille de conditions (≈ 350 combinaisons)

Pour chaque signal, la meilleure case sur l'apprentissage (tranche horaire × tendance × volatilité × force du signal, au moins 100 trades) a été regardée en test :

- Crypto : sur 15 « meilleures cases », 12 restent négatives en test ; les 3 positives (toutes A4 climax de volume, 12–18 h UTC) font +0,03 à +0,08 % par trade, t ≤ 1,2, sur 84 à 113 trades.
- NQ/ES : les meilleures cases passent de −0,15 à +0,07 R en apprentissage à −0,14 à +0,07 R en test ; aucune n'atteint t = 1.

**Ajouter des conditions trouve toujours une case qui « marche » dans le passé ; elle ne tient pas ensuite.** C'est la définition du surapprentissage.

## Verdict

| Critère | Résultat |
|---|---|
| Une variante avec espérance > 0 et t ≥ 2 en test | Aucune |
| Une variante retenue pour le papier (t ≥ 2,9) | Aucune |
| L'orderflow est-il rentable pour un trader manuel à la minute ? | **Non**, ni en crypto avec le vrai delta, ni en futures avec le volume |

Ce qui reste vrai et utile : le delta et le volume **décrivent** bien qui pousse le marché maintenant (lecture de contexte). Ils ne donnent pas d'avantage statistique une fois le clic, le délai et les frais comptés. Les gagnants de l'orderflow sont des machines qui réagissent en microsecondes, ou des teneurs de marché qui encaissent l'écart.

## Simulation du 01/09/2026 au 06/11/2026 (compte fictif 50 000 $, règles Topstep)

Données : Databento NQ jusqu'au 30/10, Yahoo NQ=F du 02/11 au 06/11 (écart moyen avec Databento sur le recouvrement : 0,2 point). Contrôle : sur 02/11 → 06/11, la simulation retrouve le journal réel de l'agent papier (−657 $ contre −706 $ le 02/11 à cause de l'ATR du lundi calculé sur une autre source ; identique à 2 $ près les autres jours).

| Version | Trades | Gagnants | P&L | Plus bas du solde | Statut au 06/11 |
|---|---|---|---|---|---|
| **Agent (S1 noise area + S2 lundi)** | 22 | 7 | **+2 277 $** | 49 960 $ | En cours (objectif 3 000 $ pas atteint) |
| S1 seule | 14 | 3 | +861 $ | 49 511 $ | En cours |
| S2 seule | 8 | 4 | +1 416 $ | 50 000 $ | En cours |
| B4b orderflow seule (non retenue) | 40 | 15 | +1 637 $ | 49 470 $ | En cours |
| Agent + B4b (non retenue) | 53 | 17 | +3 473 $ | 49 872 $ | Objectif atteint au jour 33 (16/10) |

**À mettre en perspective** : sur les 282 fenêtres de 48 séances depuis 2021, l'agent fait une médiane de +521 $, de −1 584 $ (5 % pire) à +2 712 $ (5 % meilleur). **Septembre–novembre 2026 se classe dans les 10 % meilleures fenêtres** : 3 lundis très haussiers (+522, +1 144, +520 $) et la chute du 05/11 (+1 568 $ en vente) font l'essentiel. Agent + B4b : objectif atteint dans 15 % des fenêtres, mais perte max touchée dans 44 %.

## Fichiers

`trade/code/study19_crypto.py`, `trade/code/study19_cme.py`, `trade/code/sim_sept_nov_2026.py`, `trade/code/sim_fenetres.py` ; résultats dans `trade/study19/` et `trade/sim/sept_nov_2026/`.

## Sources

- Cont, Kukanov, Stoikov — *The Price Impact of Order Book Events* : https://arxiv.org/abs/1011.6402
- Kolm, Turiel, Westray — *Deep Order Flow Imbalance* (résumé Quantpedia) : https://quantpedia.com/?p=15337
- *Returns and order flow imbalances in the E-mini S&P 500* : https://arxiv.org/abs/2508.06788v4
- Andersen & Bondarenko — *VPIN and the Flash Crash* : https://repec.econ.au.dk/repec/creates/rp/13/rp13_43.pdf
- Albers, Cucuringu, Howison, Shestopaloff — *The Market Maker's Dilemma* : https://arxiv.org/abs/2502.18625v2
- Test public OFI sur BTC : https://vankyle00.github.io/trading-models/docs/models/03-order-flow-imbalance-btc.html
- Données : Binance (data.binance.vision, klines UM 1 min avec `taker_buy_volume`), Databento GLBX.MDP3, Yahoo Finance.
