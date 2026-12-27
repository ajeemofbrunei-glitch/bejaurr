cd /home/user/s3; P="/tmp/w/ve/bin/python -W ignore"
$P /tmp/w/mkmiri.py | tail -2 | cut -c1-200; python3 tools/build_topology.py miri stage3/source/miri-osm.json.gz | tail -1 | cut -c1-200; python3 tools/check_topology.py miri stage3/source/miri-osm.json.gz 2>&1 | grep -v ^PASS
python3 - <<'P'
import json,re
A=json.load(open('stage3/areas.json'))['miri'];l="\n    miri: { edge: "+json.dumps(A['edge'],separators=(',',':'))+", keep: [] }"
s=open('roads3-game.js').read();s=re.sub(r"\n    miri: \{.*\}",lambda m:l,s);open('roads3-game.js','w').write(s)
P
$P tools/build_heights.py miri | tail -1
$P tools/add_land.py data-bn.js /tmp/w/miri 113.93 4.31 114.09 4.605 miri sea 2>&1 | tail -1; $P tools/build_ground.py miri 2>&1 | tail -4 | cut -c1-300
cp data-miri-*.js roads3-game.js ../bejaurr/
