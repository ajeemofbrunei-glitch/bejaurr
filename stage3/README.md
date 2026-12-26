# Stage 3 road engine

Phases 2 to 4, Bandar. Nothing here is loaded by the live game. DESIGN.md explains Phases 2 and 3; PHASE4-STATUS.md says what Phase 4 has and what is left.

Build and test an area (Bandar is `bsb`):

```
python3 tools/build_topology.py bsb stage3/source/bsb-osm.json.gz
python3 tools/check_topology.py bsb stage3/source/bsb-osm.json.gz
node tests/roads3/graph.test.js bsb stage3/source/bsb-osm.json.gz stage3/results/graph-tests.json
python3 tests/roads3/network_check.py bsb stage3/source/bsb-osm.json.gz
node tools/diagnose_topology.js bsb stage3/source/bsb-osm.json.gz

python3 tools/build_heights.py bsb        # needs numpy and scipy
node tests/roads3/levels.test.js bsb stage3/source/bsb-osm.json.gz
python3 tests/roads3/rules_check.py bsb stage3/source/bsb-osm.json.gz
node tools/report_levels.js bsb
```

Put the switch into a copy of the game: `python3 tools/apply_switch.py index.html` (or `patch -p1 < stage3/switch.patch` on main at 7d332bb). Then open it with `?roads3=bsb`. `tests/roads3/switch.test.mjs` loads the whole game that way, with the switch off, on, and with a file missing. Change `VERSION` in sw.js when road-engine.js, a road file or a heights file changes, so phones fetch the new one.

Road data © OpenStreetMap contributors, Open Database License 1.0. The road files are derived from it and are shared under the same licence.
