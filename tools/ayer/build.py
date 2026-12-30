"""Kampong Ayer's walkways and jetties, from the free map to the game's own file.

Reads three files of Overture Maps (segment, infrastructure, building; release 2026-12-16.0, cut to 114.90,4.855,114.985,4.905) and writes data-ayer.js.
    python3 tools/ayer/build.py <folder with the .parquet files> data-ayer.js
Map data (c) OpenStreetMap contributors, by way of Overture Maps, ODbL 1.0. Needs pyarrow and shapely.
Numbers in the file are tenths of a metre east and south of (69230, -31500) in game metres.
"""
import sys, math, json
import pyarrow.parquet as pq
from shapely import wkb
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, linemerge, transform

D, OUT = sys.argv[1].rstrip('/') + '/', sys.argv[2]
KX, KY, CX, CY = 111320 * math.cos(math.radians(4.605)), 110574, 69230, -31500
rows = lambda n: pq.read_table(D + n + '.parquet').to_pylist()
game = lambda g: transform(lambda x, y, z=None: ((x - 114.3175) * KX, -(y - 4.605) * KY), g)
name = lambda r: (r['names'] or {}).get('primary') or ''

# the water village: the island in the river, Sungai Kedayan's side, Burong Pingai, Sungai Kebun and Setia; and the landing at Sungai Lampai. Not in it: the promenade along Jalan Residency and the path on the RIPAS bridge
AREA = unary_union([Polygon([(67900, -30200), (68500, -31100), (68560, -31300), (68700, -31300), (68790, -31130), (69300, -31010), (69990, -31010), (70120, -30700), (70120, -30090), (69960, -30076), (69850, -30078), (69850, -30020), (70010, -29990), (70010, -28760), (70420, -28280), (70380, -28210), (69960, -28700), (69740, -28740), (69640, -29900), (69700, -30240), (69400, -30200), (69150, -30150), (68300, -29560), (68000, -29700)]), box(69845, -30095, 69912, -30000), box(70395, -29895, 70685, -29610), box(70850, -29560, 70910, -29400)])

walks = []
for r in rows('segment'):
    if r['class'] not in ('footway', 'path', 'pedestrian', 'steps'): continue
    g = game(wkb.loads(r['geometry']))
    if g.distance(Point(70158, -30039)) < 3: continue  # the path on the RIPAS bridge
    g = g.intersection(AREA)
    n = name(r)
    # 0 an older walkway of planks or concrete, 1 one of the newer estate's ("Titian ..."), 2 a named footbridge ("Jambatan ..."), 3 steps
    k = 3 if r['class'] == 'steps' else 2 if n.startswith('Jambatan') else 1 if n.startswith('Titan') else 0
    for q in getattr(g, 'geoms', [g]):
        if q.geom_type == 'LineString' and q.length > 1.5: walks.append((k, n, q.simplify(.25)))

piers = []
for r in rows('infrastructure') + [b for b in rows('building') if 'jeti' in name(b).lower()]:
    if r.get('class') not in ('pier', 'ferry_terminal', 'roof', 'house', None) : continue
    g = game(wkb.loads(r['geometry']))
    if not g.intersects(AREA) or g.geom_type == 'Point': continue
    if g.geom_type == 'LineString':
        if not any(w.distance(g) < .1 and w.buffer(1).contains(g) for _, _, w in walks): walks.append((0, 'pier', g.simplify(.25)))
        continue
    if any(p[2].distance(g) < 2 for p in piers): continue
    piers.append((name(r), r.get('class'), g))

L = unary_union([w for _, _, w in walks]); J = []
for n, c, g in piers:
    m = list(g.minimum_rotated_rectangle.exterior.coords); a, b = math.dist(m[0], m[1]), math.dist(m[1], m[2])
    e = (m[0], m[1]) if a >= b else (m[1], m[2]); ang = math.atan2(e[1][1] - e[0][1], e[1][0] - e[0][0]); x, y = g.centroid.x, g.centroid.y
    print(f'{n or "-":8} {c} {x:.0f} {y:.0f} {max(a, b):.1f} x {min(a, b):.1f}  walkway {L.distance(g):.1f} m away'); J.append((n, x, y, ang, max(a, b), min(a, b)))
num = lambda n: ''.join(ch for ch in n if ch.isdigit())
i = lambda v: round(v * 10)
w = ';'.join(str(k) + ',' + ','.join(f'{i(x - CX)},{i(y - CY)}' for x, y in q.coords) for k, _, q in sorted(walks, key=lambda t: (t[0], t[2].bounds)))
j = ';'.join(','.join([num(n) or '0', str(i(x - CX)), str(i(y - CY)), str(round(a * 100)), str(i(l)), str(i(d))]) for n, x, y, a, l, d in sorted(J, key=lambda t: t[1:3]))
open(OUT, 'w').write('// Kampong Ayer: walkways and jetties, tenths of a metre from (69230, -31500). Made by tools/ayer/build.py. (c) OpenStreetMap contributors, by way of Overture Maps, ODbL 1.0\nwindow.BEJ_AYER = ' + json.dumps({'w': w, 'j': j}) + ';\n')
from collections import Counter
tot = Counter()
for k, _, q in walks: tot[k] += q.length
print(len(walks), 'walkways', {k: round(v) for k, v in tot.items()}, 'm', len(J), 'jetties')
