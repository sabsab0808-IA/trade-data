cd /root/w/data; for s in e0 e1; do echo "== $s $(date +%T)"; python3 ../src/$s.py || exit 1; done
echo "== f1f2"; (python3 ../src/f2.py > f2.log 2>&1; python3 ../src/g1.py > g1.log 2>&1) & python3 ../src/f1.py; wait; echo TOUTFINI $(date +%T)
