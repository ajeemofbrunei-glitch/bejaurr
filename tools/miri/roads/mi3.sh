export PYTHONDONTWRITEBYTECODE=1; R=/home/user/bejaurr; cpy(){ for f in topology heights ground land; do cp /home/user/s3/data-miri-$f.js $R/; done; }
rm -f /tmp/w/closed.json; for i in 1 2; do cd /tmp/w; ve/bin/python -W ignore mkmiri.py | grep roads; cd /home/user/s3; python3 tools/build_topology.py miri stage3/source/miri-osm.json.gz | tail -1 | cut -c1-120; cpy; node /tmp/w/comp2.cjs close; done
cd /tmp/w; bash mi2.sh 2>&1 | grep "roads cut\|tests\|FAIL\|largest"; cpy; node comp2.cjs
