# Installer sur Cloudflare
- worker.js : source lisible. worker.min.js : la même, réduite avec esbuild (`--minify --charset=utf8 --format=esm`), 14096 octets, sha256 dd3b93c30256e48ddd9e1ee6e73696276c8f0cee99a9b85424c331f15e3f1231. Les deux passent test_parite.py.
- Worker à part. Durable Object SQLite : classe `RobotMulti` (new_sqlite_classes), liaison `ROBOT`. Un cron `* * * * *` sert de veilleur et le démarre.
- Région : constante `REGION` (O="weur" dans la version réduite). La changer ne change pas les règles, mais à faire avant le premier trade.
- Lecture : `/etat.json` (compte, trades, bilan par règle), `/sante` (jetons autorisés, refus réseau, journal).
- Un seul exemplaire à la fois. Le lancement GitHub est annulé et ne démarre plus tout seul.
- S'arrête seul après 30 jours.
