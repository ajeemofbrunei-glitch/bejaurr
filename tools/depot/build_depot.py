"""Build data-depot-topology.js and places/bandtree.js: the yard at Bandtree in Jerudong, where the delivery truck loads.
usage: python3 tools/depot/build_depot.py <folder with ov_segment.parquet and ov_building.parquet> <repo>      (needs pyarrow and shapely)
Roads and outlines come from Overture Maps release 2026-12-16.0 as they are; nothing is drawn by hand but the paved yard. See README.md for what is known and what is a guess."""
import sys, json, math
import pyarrow.parquet as pq, shapely.wkb as W
from shapely.affinity import affine_transform
from shapely.geometry import Polygon, LineString
from shapely.geometry.polygon import orient
src, repo = sys.argv[1:3]; M = [110960.6, 0, 0, -110574, -114.3175 * 110960.6, 4.605 * 110574]; game = lambda b: affine_transform(W.loads(b), M)
JOINT = 463427949  # the point on Jalan Jerudong where the gap in the middle strip is: already in data-brunei-topology.js
WAYS = ['w1353698451', 'w1234786220']; C = (58030, -38320); R = 130; SIGN = 1.0

# ---- the two service roads
def b36(n):
    s = '-' if n < 0 else ''; n = abs(n); d = '0123456789abcdefghijklmnopqrstuvwxyz'; o = ''
    while True:
        n, r = divmod(n, 36); o = d[r] + o
        if not n: return s + o
lines = {}
for r in pq.read_table(src + '/ov_segment.parquet', columns=['geometry', 'sources']).to_pylist():
    i = (r['sources'][0]['record_id'] or '').split('@')[0]
    if i in WAYS: lines[i] = [(round(x, 1), round(y, 1)) for x, y in game(r['geometry']).coords]
assert set(lines) == set(WAYS)
main, side = lines[WAYS[0]], lines[WAYS[1]]; ids = {main[0]: JOINT}; nxt = 9000000000001  # own numbers: Overture doesn't give OpenStreetMap's point ids
for p in main + side:
    if p not in ids: ids[p] = nxt; nxt += 1
pts = sorted(ids.items(), key=lambda q: q[1]); ix = {p: k for k, (p, _) in enumerate(pts)}; N = []; O = []; pi = px = py = pw = 0
for (x, y), n in pts: x, y = round(x * 10), round(y * 10); N.append('%s,%s,%s' % (b36(n - pi), b36(x - px), b36(y - py))); pi, px, py = n, x, y
for k, i in enumerate(WAYS):
    g = []; q = 0
    for p in lines[i]: g.append(b36(ix[p] - q)); q = ix[p]
    n = 9000000000001 + k; O.append('|'.join([b36(n - pw), '7', '0', '', '', '', '', '0=service;;1=' + i, ' '.join(g)])); pw = n
lic = 'Map data © OpenStreetMap contributors, Open Database License 1.0, https://www.openstreetmap.org/copyright'
head = {'v': 1, 'area': 'depot', 'name': 'Simpang 751, Jalan Jerudong', 'source': 'OpenStreetMap by way of Overture Maps, release 2026-12-16', 'licence': lic, 'classes': ['motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'living_street'], 'tags': ['highway', 'osm'], 'names': ['Simpang 751'], 'counts': {'nodes': len(pts), 'ways': 2, 'rules': 0}}
out = '// Bejaurr: the two service roads at Bandtree in Jerudong, for the truck deliveries. Built by tools/depot/build_depot.py; don\'t edit by hand.\n// ' + lic + '\nwindow.BEJ_TOPO = window.BEJ_TOPO || {};\nwindow.BEJ_TOPO.depot = Object.assign(%s, {\nnodes: `%s`,\nways: `%s`,\nrules: ``\n});\nwindow.BEJ_HEIGHTS = window.BEJ_HEIGHTS || {};\nwindow.BEJ_HEIGHTS.depot = {"v":1,"area":"depot","note":"no bridges among them","roads":""};\n' % (json.dumps(head, ensure_ascii=False, separators=(',', ':')), '\n'.join(N), '\n'.join(O))
open(repo + '/data-depot-topology.js', 'w', encoding='utf-8', newline='\n').write(out)

# ---- the buildings of the compound that front these roads
road = LineString(main).union(LineString(side)).buffer(4.5); jal = LineString([(58146, -38190), (58146, -38335), (58133, -38417), (58112, -38480)]).buffer(14)
B = []; H = []; rel = lambda x, y: (round((x - C[0]) * 10), round((y - C[1]) * 10))
got = []
for r in pq.read_table(src + '/ov_building.parquet', columns=['geometry']).to_pylist():
    p = game(r['geometry']); p = p if p.geom_type == 'Polygon' else max(p.geoms, key=lambda q: q.area); c = p.centroid
    if math.dist((c.x, c.y), C) < R - 12 and c.x < 58100 and c.y < -38225 and p.area > 60: got.append(Polygon(p.exterior))
got.sort(key=lambda p: -p.area); kept = []
for p in got:
    if p.intersects(jal) or any(p.intersection(q).area > 2 for q in kept): continue
    p = p.difference(road); p = p if p.geom_type == 'Polygon' else max(p.geoms, key=lambda q: q.area)
    p = orient(p, SIGN)  # the way round that places-game.js expects: the walls and signs then face outwards
    if p.area < 60: continue
    kept.append(p)
WH = kept[0]
for p in kept:
    big = p is WH; a = p.area; box = list(p.minimum_rotated_rectangle.exterior.coords); w, d = math.dist(box[0], box[1]), math.dist(box[1], box[2]); an = math.atan2(box[1][1] - box[0][1], box[1][0] - box[0][0]); m = p.minimum_rotated_rectangle.centroid
    b = {'p': [v for x, y in list(p.exterior.coords)[:-1] for v in rel(x, y)], 'k': 9, 'h': 90 if big else 70 if a > 500 else 45, 'f': 1, 'w': '#e3e5e6' if big else '#d9d7d0', 'r': '#b9bec3' if big else '#a7adb2', 'x': [len(H), 1]}
    if big: b['sign'] = [{'t': 'BANDTREE', 'at': [round(58064.6 - C[0], 1), round(-38300 - C[1], 1)], 'w': 16.0, 'h': 2.0, 'y': 6.2, 'bg': '#ffffff', 'fg': '#1f3f6b'}]
    B.append(b); H.append([*rel(m.x, m.y), round(w * 10), round(d * 10), round(an * 1000)])
yard = Polygon([(58045.5, -38285.3), (58083.7, -38314.6), (58098, -38309.5), (58047, -38266), (58022, -38296), (58031, -38303)]).difference(WH.buffer(.3)); yard = yard if yard.geom_type == 'Polygon' else max(yard.geoms, key=lambda q: q.area)
J = {'c': list(C), 'r': R, 'pack': 'jerudong', 'b': B, 'hit': H, 'pave': [[[v for x, y in list(yard.exterior.coords)[:-1] for v in rel(x, y)]]], 'bays': []}
open(repo + '/places/bandtree.js', 'w', encoding='utf-8', newline='\n').write("// Bandtree's yard in Jerudong, made by tools/depot/build_depot.py. Outlines (c) OpenStreetMap contributors, Google Open Buildings and Microsoft ML Buildings by way of Overture Maps, ODbL 1.0. Heights, colours and which building is the warehouse are guesses.\n(window.BEJ_PLACES = window.BEJ_PLACES || {}).bandtree = " + json.dumps(J, separators=(',', ':')) + ';\n')
print(len(pts), 'points', len(B), 'buildings, the warehouse', round(WH.area), 'm2')
