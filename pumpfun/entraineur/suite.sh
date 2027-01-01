cd /root/w/data; until grep -q '^FIN' dl.log; do sleep 3; done
ls c | wc -l; for s in p1 e0 e1; do echo "== $s $(date +%T)"; python3 ../src/$s.py || exit 1; done
echo "== f2"; python3 ../src/f2.py & echo "== f1"; python3 ../src/f1.py; wait; echo TOUTFINI $(date +%T)
