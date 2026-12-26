"""What the audit of 26 December 2026 found on one area's roads: the "before" side of the diagnostic report.
usage: python3 tools/faults_from_audit.py <area> <folder reports/stage3-audit from the handover pack>    writes stage3/results/<area>-faults-in-live-game.json"""
import csv, glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from topo_read import read
import math
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); AREA, AUD = sys.argv[1:3]
head, N, W = read(f'{R}/data-{AREA}-topology.js')[:3]; mine = {str(i) for i in W}
rows = lambda f: list(csv.DictReader(open(glob.glob(f'{AUD}/*/{f}.csv')[0], encoding='utf-8-sig'))); at = lambda r: {'lat': float(r['lat']), 'lon': float(r['lon'])}
ids = lambda s: [int(i) for i in dict.fromkeys(s.split())]
out = {'note': "What the audit of 26 Dec 2026 found in the live game (commit 5679694) on this area's roads"}
out['notJoined'] = [{'node': int(r['osm_node']), 'ways': ids(r['osm_ways']), **at(r), 'roads': r['road_names'], 'sure': r['checked_twice'] == 'confirmed', 'kind': r['kind']} for r in rows('junctions_not_joined') if sum(i in mine for i in dict.fromkeys(r['osm_ways'].split())) > 1 and int(r['osm_node']) in N]
out['wrongJoins'] = [{'a': int(r['way_a']), 'b': int(r['way_b']), **at(r), 'kind': r['kind'], 'roads': f"{r['name_a'] or 'no name'} / {r['name_b'] or 'no name'}"} for r in rows('wrong_joins') if r['way_a'] in mine and r['way_b'] in mine]
out['oneWay'] = [{'way': int(r['osm_way']), 'note': r['note'], 'metres': float(r['metres']), 'name': r['name'], **at(r)} for r in rows('one_way_problems') if r['osm_way'] in mine]
F = rows('flyover_crossings'); K = list(F[0]); up, lo, lv = (next(k for k in K if t(k)) for t in (lambda k: 'upper' in k and 'way' in k, lambda k: 'lower' in k and 'way' in k, lambda k: 'live' in k or 'game' in k and k not in ('game_x', 'game_y')))
out['flyovers'] = [{'upper': int(r[up]), 'lower': int(r[lo]), **at(r), 'live': r[lv]} for r in F if r[up] in mine and r[lo] in mine]
out['missing'] = [{'way': int(r['osm_way']), 'cls': r['class'], 'name': r['name'], 'metres': float(r['metres']), **at(r)} for r in rows('live_missing_roads') if r['osm_way'] in mine and r['private'] == '']
out['roundabouts'] = [{'ways': ids(r['osm_ways']), 'oneWay': r['one_way_in_game'], 'inGame': r['in_game'], **at(r)} for r in rows('roundabouts') if any(i in mine for i in r['osm_ways'].split())]
gone = {m['way']: m['metres'] for m in out['missing']}; cov = {}
for i, w in W.items():
    if w.get('priv') or 'p' in str(w.get('flags', '')): continue
    p = [N[n] for n in w['nodes']]; km = sum(math.dist(a, b) for a, b in zip(p, p[1:])) / 1000; c = cov.setdefault(w['cls'], {'km': 0, 'kmInGame': 0, 'roads': 0, 'missing': 0}); c['km'] += km; c['kmInGame'] += max(0, km - gone.get(i, 0) / 1000); c['roads'] += 1; c['missing'] += i in gone
out['coverage'] = {k: {a: round(v, 2) for a, v in c.items()} for k, c in sorted(cov.items())}
out['newerThanAudit'] = []
json.dump(out, open(f'{R}/stage3/results/{AREA}-faults-in-live-game.json', 'w'), ensure_ascii=False, separators=(',', ':')); print({k: len(v) for k, v in out.items()})
