---
title: Étude 19 — Orderflow (pré-enregistrement)
subtitle: Le delta, la CVD, l'absorption et le profil de volume prévoient-ils le prix ? Publié avant tout calcul — 08/11/2026
num: 26
date: 2026-11-08
---

## Pourquoi cette étude

Saber demande de tester l'**orderflow** (lecture du flux d'ordres : qui frappe le marché, à l'achat ou à la vente, et où le volume se concentre). C'est la seule famille de méthodes « pro » qu'on n'a pas encore testée. Problème : nos données CME (Databento ohlcv-1m) ne disent pas **qui** a frappé (acheteur ou vendeur agressif). Solution : deux terrains.

- **Partie A — vrai orderflow** : contrats perpétuels Binance BTCUSDT et ETHUSDT, bougies 1 minute avec le **volume acheteur agressif réel** (`taker_buy_volume`). Delta = 2 × volume acheteur − volume total. C'est le même chiffre que celui d'un footprint, agrégé à la minute.
- **Partie B — orderflow de volume sur les futures CME** : NQ et ES 2010–2026, volume réel par minute (profil de volume, POC, zone de valeur, VWAP, pics de volume). Pas de delta réel : un delta « estimé » (position de la clôture dans la bougie × volume) est testé une seule fois, en sachant que la recherche (Andersen & Bondarenko) juge ces estimations peu fiables.

## Découpage

- Partie A : apprentissage **2021–2023**, test **2024 → 10/2026**. Toutes heures, et sous-ensemble séance de New York (09:30–16:00 ET).
- Partie B : apprentissage **2010–2019**, test **2020 → 10/2026**. Séance 09:30–16:00 ET, jours sans FOMC/CPI/NFP (2021+), MNQ/MES.
- Les seuils sont fixés ici et ne bougent pas.

## Coûts

- Crypto : 0,05 % par côté (taker Binance de base) + 0,01 % de glissement → **0,12 % aller-retour**. Variante « entrée passive » : 0,02 % par côté → 0,04 %.
- CME : règles du projet, 1 $ par micro + 1 tick par ordre au marché ; stop et cible dans la même bougie = perte.

## Hypothèses (règles figées)

**A0 · Diagnostic.** Corrélation de rang entre le delta (1, 5, 15 min) et le rendement **futur** (1, 5, 15, 60 min), à côté de la corrélation **simultanée**. Prévision : forte corrélation simultanée, quasi nulle dans le futur.

**A1 · Continuation du delta.** Ratio de delta sur 5 min (delta / volume) dans les 5 % les plus extrêmes (seuil appris sur 2021–2023) et prix dans le même sens → on suit. Sortie à 15 min et à 60 min (deux variantes).

**A2 · Absorption.** Ratio de delta 5 min extrême (5 %) mais prix qui ne bouge pas dans ce sens (≤ 0,1 × l'amplitude moyenne 5 min) → on joue **contre** le delta (le gros acheteur passif gagne). Sorties 15 et 60 min.

**A3 · Divergence de CVD.** Le prix clôture au plus haut des 60 dernières minutes alors que le delta cumulé des 60 minutes est négatif → vente (symétrique à l'achat). Sorties 30 et 60 min.

**A4 · Climax de volume.** Volume 1 min ≥ 5 × la moyenne des 60 minutes et ratio de delta ≥ 0,3 en valeur absolue → contre-tendance (épuisement). Sorties 15 et 60 min.

**B1 · Règle des 80 % (profil de volume).** Zone de valeur 70 % de la séance de la veille. Ouverture hors de la zone, puis deux clôtures de 30 min consécutives dedans → trade vers l'autre bord de la zone. Stop au-delà de l'extrême de la séance avant l'entrée ; sortie 15:58 sinon.

**B2 · Absorption à l'extrême du jour.** Après 10:00, une bougie 1 min fait un nouveau plus haut (bas) du jour avec un volume ≥ 4 × la moyenne des 20 minutes et clôture dans la moitié opposée de la bougie → vente (achat). Stop 1 tick au-delà de la bougie, cible 2 R, sortie à 60 min sinon.

**B3 · Divergence du delta estimé.** Nouveau plus haut (bas) du jour après 10:30 avec un delta estimé des 30 minutes négatif (positif) → contre-tendance. Stop 1 × ATR 30 min, sortie à 30 min.

**B4 · Bandes de VWAP.** Clôture au-delà de VWAP ± 2 σ (σ = écart-type pondéré par le volume depuis l'ouverture) après 10:30 : (a) retour à la VWAP si le volume de la bougie est sous sa moyenne 20 min ; (b) cassure suivie si le volume est ≥ 2 × la moyenne. Stop 1 σ, sortie à la VWAP ou à 60 min.

**C · Grille de conditions (« conditions encore plus »).** Pour chaque signal A1–A4 et B2–B4, on croise des filtres : tranche horaire (4), tendance du jour (2), volatilité (terciles, 3), force du signal (2) → 48 combinaisons par signal, environ 350 en tout. On garde la meilleure sur l'apprentissage (≥ 100 trades) et on regarde **seulement ensuite** son résultat en test. Le but est de mesurer si l'ajout de conditions améliore vraiment le résultat ou fabrique du surapprentissage.

## Critère de réussite (par variante)

1. Espérance nette > 0 en test, **t ≥ 2**, au moins 100 trades en test.
2. Positive sur au moins 60 % des années du test.
3. Meilleure qu'une référence au hasard (mêmes heures d'entrée et de sortie, sens tiré au hasard, 200 tirages) : au-dessus du 97,5e centile.
4. Avec environ 20 variantes principales, un t de 2 arrive par hasard : une variante n'est **retenue pour du papier** que si t ≥ 2,9 (Bonferroni à 5 %).

## Simulation demandée par Saber

Ensuite, simulation **du 01/09/2026 au 06/11/2026** sur un compte fictif de **50 000 $** (règles Topstep du projet), jour par jour, avec les stratégies déjà en place (S1 noise area, S2 lundi acheteur) et toute variante de l'étude 19 qui passe le critère. Les variantes qui échouent sont montrées à part, à titre indicatif.
