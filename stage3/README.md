# Stage 3 road engine

Phase 2, Bandar. Nothing here is loaded by the live game. DESIGN.md explains how it works.

Build and test an area (Bandar is `bsb`):

```
python3 tools/build_topology.py bsb stage3/source/bsb-osm.json.gz
python3 tools/check_topology.py bsb stage3/source/bsb-osm.json.gz
node tests/roads3/graph.test.js bsb stage3/source/bsb-osm.json.gz stage3/results/graph-tests.json
python3 tests/roads3/network_check.py bsb stage3/source/bsb-osm.json.gz
node tools/diagnose_topology.js bsb stage3/source/bsb-osm.json.gz
```

Put the switch into a copy of the game: `patch -p1 < stage3/switch.patch`. Then open it with `?roads3=bsb`. Change `VERSION` in sw.js when road-engine.js or a road file changes, so phones fetch the new one.

Road data © OpenStreetMap contributors, Open Database License 1.0. The road files are derived from it and are shared under the same licence.
