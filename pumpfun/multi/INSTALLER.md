# Installer sur Cloudflare
- worker.js : source lisible. worker.min.js : la même, réduite avec esbuild (`--minify --charset=utf8 --format=esm`), 14766 octets, sha256 cc6012c8ba262cf88ddcc4e9fb338beae4eef5daff125b0e7ab555bf7347ff02. Les deux passent test_parite.py.
- Worker à part. Durable Object SQLite : classe `RobotMulti` (new_sqlite_classes), liaison `ROBOT`. Un cron `* * * * *` sert de veilleur et le démarre.
- Région : constante `REGION` ("oc" déjà réglée dans la version réduite). La changer ne change pas les règles, mais à faire avant le premier trade.
- Lecture : `/etat.json` (compte, trades, bilan par règle), `/sante` (jetons autorisés, refus réseau, journal).
- Un seul exemplaire à la fois. Le lancement GitHub est annulé et ne démarre plus tout seul.
- S'arrête seul après 30 jours.

Au 31/12/2026, le code en ligne est la version b331ad4f corrigée directement par l'Exécuteur (empreinte 3e19bf49, pumpfun/cloudflare/minuterie.py) : minuteur réseau arrêté après chaque lecture, pour ne pas épuiser la limite gratuite. La même correction est reportée dans worker.js ici. Rien à réinstaller : les règles sont identiques.
