# Installer sur Cloudflare
- worker.js : source lisible. worker.min.js : la même, réduite avec esbuild (`--minify --charset=utf8 --format=esm`), 13 398 octets, sha256 19bb75cb52404e027a5572043213eb3008affd2bd2661f27356a925a4c97641b. Les deux passent test_parite.py.
- Worker à part. Durable Object SQLite : classe `RobotMulti` (new_sqlite_classes), liaison `ROBOT`. Un cron `* * * * *` sert de veilleur et le démarre.
- Région : constante `REGION` (O="weur" dans la version réduite). La changer ne change pas les règles, mais à faire avant le premier trade.
- Lecture : `/etat.json` (compte, trades, bilan par règle), `/sante` (jetons autorisés, refus réseau, journal).
- Un seul exemplaire à la fois. Le lancement GitHub du 30/12 a été annulé ; un push de robot_multi.py ou du workflow le relancerait.
- S'arrête seul après 30 jours.
