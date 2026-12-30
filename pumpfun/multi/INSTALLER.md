# Installer sur Cloudflare
- worker.js : source lisible. worker.min.js : la même, réduite avec esbuild (`--minify --charset=utf8 --format=esm`), 14568 octets, sha256 b331ad4fc80d054b4046c4a3cbcd0cef8e4fece580a63007a236bbc963196d84. Les deux passent test_parite.py.
- Worker à part. Durable Object SQLite : classe `RobotMulti` (new_sqlite_classes), liaison `ROBOT`. Un cron `* * * * *` sert de veilleur et le démarre.
- Région : constante `REGION` ("oc" déjà réglée dans la version réduite). La changer ne change pas les règles, mais à faire avant le premier trade.
- Lecture : `/etat.json` (compte, trades, bilan par règle), `/sante` (jetons autorisés, refus réseau, journal).
- Un seul exemplaire à la fois. Le lancement GitHub est annulé et ne démarre plus tout seul.
- S'arrête seul après 30 jours.
