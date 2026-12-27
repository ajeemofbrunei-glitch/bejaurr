#!/usr/bin/env python3
"""Jerudong Park's landmarks: makes places/jerudong-park.js, the placement data for the models in places-park.js.

Positions, outlines and sizes: OpenStreetMap by way of Overture Maps, and the heights of Google Open Buildings 2.5D (2023). Pale ground: Sentinel-2.
Every fence, lamp, palm and solid part is kept off the game's roads, footpaths and buildings; roads are only read. Run build_places.py first.
Usage: build_park.py <data folder>"""
import sys, os, json, math, pickle
import numpy as np, shapely, rasterio.features, pyproj
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity
DATA = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
LON0, LAT0 = 114.3175, 4.605; KX = 111320 * math.cos(math.radians(LAT0)); KY = 110574
rect = lambda x, y, w, d, a: affinity.translate(affinity.rotate(box(-w / 2, -d / 2, w / 2, d / 2), a, origin=(0, 0), use_radians=True), x, y)
polys = lambda g: [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > 4]
lines = lambda g: [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'LineString' and p.length > 3]
r1 = lambda c: [round(float(v), 1) for v in c]
txt = open(f'{DATA}/game.txt').read().split(' EVAL ', 1)[1]; G = json.JSONDecoder().raw_decode(txt)[0]
seg = [(LineString([q[:2], q[2:4]]), *q[4:8]) for k in ('jerudong', 'jpmc') for q in G[k]['s'] if math.hypot(q[0] - q[2], q[1] - q[3]) > .05]
tarmac = unary_union([l.buffer(w / 2) for l, w, *_ in seg]); road = unary_union([l.buffer(w / 2 + 2.5) for l, w, *_ in seg])
J = pickle.load(open(f'{DATA}/jp.pkl', 'rb')); rec = lambda r: (r['sources'][0].get('record_id') or '').split('@')[0]; find = lambda t, i: next(g for g, r in J[t] if rec(r) == i)
bld = []
for k in ('jerudong', 'jpmc'):
    t = open(f'{ROOT}/places/{k}.js').read(); D = json.loads(t[t.index('= {"c"') + 2:t.rindex(';')]); X, Y = D['c']; bld += [rect(X + x / 10, Y + y / 10, w / 10, d / 10, a / 1000) for x, y, w, d, a in D['hit']]
    if k == 'jerudong': PAVE = unary_union([Polygon([(X + r[0][i] / 10, Y + r[0][i + 1] / 10) for i in range(0, len(r[0]), 2)]).buffer(0) for r in D['pave']])
bld = unary_union(bld)
store = Point(57300, -36833).buffer(62)

# ---- the models: centre x, y, turn a (radians, along the long side), sizes in metres
def span(p, q): return dict(x=round((p[0] + q[0]) / 2, 1), y=round((p[1] + q[1]) / 2, 1), a=round(math.atan2(q[1] - p[1], q[0] - p[0]), 4), l=round(math.dist(p, q), 1))
entr = [span((57438.5, -36722.5), (57470, -36724)), span((57500.5, -36726.6), (57531, -36728.4))]
c = find('building', 'w732845775'); m = c.minimum_rotated_rectangle; q = list(m.exterior.coords); i = max(range(2), key=lambda i: math.dist(q[i], q[i + 1])); u, v = q[i], q[i + 1]; a = math.atan2(v[1] - u[1], v[0] - u[0]); a = a if math.cos(a) > 0 else a + math.pi
pj = find('building', 'w521684180')
M = dict(
    arch=dict(x=57392.4, y=-36660.4, r=17),
    gates=[span((57377, -36535), (57440, -36616)), span((57456.5, -36473), (57517, -36552))],
    arcade=span((57462, -36596), (57493, -36569)),
    clock=dict(x=57450.5, y=-36544.5, a=-.68),
    fountain=dict(p=[r1(p) for p in list(find('infrastructure', 'w732856631').simplify(.8).exterior.coords)[:-1]], x=57405, y=-36487),
    amphi=dict(x=57231, y=-36270, r=54),
    entrance=(lambda g: dict(p=[r1(p) for p in list(g.exterior.coords)[:-1]], x=round(g.centroid.x, 1), y=round(g.centroid.y, 1), a=round(math.atan2(-36714 - g.centroid.y, 57415 - g.centroid.x), 4)))(find('building', 'w732845750')),
    porch=dict(x=round(m.centroid.x, 1), y=round(m.centroid.y, 1), a=round(a, 4), w=round(math.dist(u, v), 1), d=round(m.area / math.dist(u, v), 1), wings=entr),
    pool=dict(p=[r1(p) for p in list(find('land_use', 'w732807936').simplify(.5).exterior.coords)[:-1]]),
    pjsc=dict(p=[r1(p) for p in list(pj.exterior.coords)[:-1]]))
# the garden's iron front fence with its three round pavilions, beside the road to the arch. The pavilions' places are read from a photo of 31 May 2022
# (Commons, Jerudong Park 04: 55 mm lens, the arch and the first gate give the camera's place); one of them also shows in the height data
A_, B_ = np.array((57408.6, -36621.)), np.array((57386., -36597.)); C_ = B_ + np.array((-.46, .888)) * 62
def between(p, q, a, b, n): u = (q - p) / np.linalg.norm(q - p); return [*r1(p + u * a), *r1(q - u * b), n]
M_ = (A_ + B_) / 2; D_ = B_ + (C_ - B_) * 13.2 / 62
M['front'] = dict(domes=[[*r1(p), 3.1] for p in (A_, M_, B_)], runs=[between(A_, M_, 3.3, 3.3, 0), between(M_, B_, 3.3, 3.3, 1), between(B_, D_, 3.3, 0, 1), between(D_, C_, 0, 0, 0)])  # last: 1 = a gate
# parts that stop a car: x, y, width, depth, turn
S = []
def solid(x, y, w, d, a, near=.5):
    q = rect(x, y, w, d, a); assert q.distance(tarmac) > near, ('a model stands on a road', x, y); S.append([*r1((x, y, w, d)), round(a, 3)])
for t in (0, math.pi / 4): solid(M['arch']['x'], M['arch']['y'], 26, 26, t)
for g in M['gates']:
    c_, s_ = math.cos(g['a']), math.sin(g['a']); L = g['l']
    for o in (-1, 1): solid(g['x'] + c_ * o * 5.6, g['y'] + s_ * o * 5.6, 4, 10, g['a']); solid(g['x'] + c_ * o * (L / 4 + 3.7), g['y'] + s_ * o * (L / 4 + 3.7), L / 2 - 7.5, 2.6, g['a'])
for x, y, r in M['front']['domes']: solid(x, y, 4.6, 4.6, 0, 2)
for x0, y0, x1, y1, n in M['front']['runs']: solid((x0 + x1) / 2, (y0 + y1) / 2, math.dist((x0, y0), (x1, y1)), .5, math.atan2(y1 - y0, x1 - x0), 2)
g = M['arcade']; solid(g['x'], g['y'], g['l'], 2.4, g['a']); solid(M['clock']['x'], M['clock']['y'], 8, 8, M['clock']['a'])
F = Polygon(M['fountain']['p']); b = F.minimum_rotated_rectangle; q = list(b.exterior.coords); a = math.atan2(q[1][1] - q[0][1], q[1][0] - q[0][0]); solid(b.centroid.x, b.centroid.y, math.dist(q[0], q[1]) * .9, math.dist(q[1], q[2]) * .8, a)
for i in range(16): t = (i + .5) / 16 * math.tau; solid(M['amphi']['x'] + 48 * math.cos(t), M['amphi']['y'] + 48 * math.sin(t), 1.6, 1.6, t)
E_ = M['porch']; solid(E_['x'], E_['y'], E_['w'], E_['d'], E_['a'])
for s_ in (-1, 1): solid(M['entrance']['x'] - math.sin(M['entrance']['a']) * 9 * s_, M['entrance']['y'] + math.cos(M['entrance']['a']) * 9 * s_, 6, 5, M['entrance']['a'])  # the ticket counters
for w in entr: solid(w['x'], w['y'], w['l'], 3.4, w['a'], .2)
P = Polygon(M['pool']['p']); solid(57508, -37056, 30, 34, -.2); solid(57518, -37018, 26, 30, .1)
# the specialist centre in three boxes: the thick south-west part and the two long wings
p = [np.array(v) for v in M['pjsc']['p']]
for A in ([p[1], p[2], p[2] + (p[3] - p[2]) * .5, p[1] + (p[3] - p[2]) * .5], [p[0], p[1], p[1] + (p[6] - p[7]) * 0 + (p[6] - p[7]) * -1 * 0 + (p[2] - p[1]) / np.linalg.norm(p[2] - p[1]) * 27, p[7]], [p[3], p[4], p[5], p[2] + (p[5] - p[4]) * 0 + (p[3] - p[2]) * .4]):
    b = Polygon(A).minimum_rotated_rectangle; q = list(b.exterior.coords); a = math.atan2(q[1][1] - q[0][1], q[1][0] - q[0][0]); solid(b.centroid.x, b.centroid.y, math.dist(q[0], q[1]), math.dist(q[1], q[2]), a)
mine = unary_union([rect(*s) for s in S])

# ---- ground: footpaths of the park and garden, and the pale open ground the satellite shows in the garden and before the amphitheatre
area = unary_union([find('land_use', 'r10365289').buffer(12), Polygon([(57160, -36180), (57300, -36180), (57520, -36470), (57530, -36565), (57445, -36640), (57340, -36520), (57160, -36330)])])
foot = [g for g, r in J['segment'] if r['class'] in ('footway', 'pedestrian', 'steps', 'path') and g.geom_type == 'LineString' and g.intersects(area)]
walk = unary_union([g.buffer(1.7) for g in foot] + [Polygon(M['entrance']['p']).buffer(4), LineString([(57421, -36730), (57412, -36698)]).buffer(6)]).intersection(area).difference(tarmac.buffer(.3)).difference(bld).difference(PAVE)
z = np.load(f'{DATA}/s2_jerudong.npz'); m = z['med'].astype('float32'); e, n, R = float(z['e']), float(z['n']), float(z['R']); px = 2 * R / m.shape[-1]; back = pyproj.Transformer.from_crs(32600 + int(z['z']), 4326, always_xy=True)
pale = rasterio.features.sieve(((m.mean(0) > 1450) & (m[0] > m[2] * 1.12)).astype('uint8'), 12)
def fro(a): lon, lat = back.transform(a[:, 0] * px + e - R, n + R - a[:, 1] * px); return np.column_stack(((np.asarray(lon) - LON0) * KX, -(np.asarray(lat) - LAT0) * KY))
sand = unary_union([shapely.transform(shapely.geometry.shape(q), fro) for q, v in rasterio.features.shapes(pale, mask=pale > 0) if v]).intersection(Polygon([(57150, -36150), (57330, -36150), (57530, -36420), (57560, -36570), (57450, -36660), (57300, -36480), (57150, -36340)]))
sand = sand.buffer(6).buffer(-12).buffer(6).difference(road).difference(F.buffer(.3)).simplify(1.2)
walk = walk.buffer(-.2).buffer(.2).simplify(.3)
ring = lambda p: [[v for q in list(r.coords)[:-1] for v in r1(q)] for r in [p.exterior, *p.interiors] if Polygon(r).area > 3]

# ---- the white balustrade along the park's edge, where a road runs beside it (seen in the owner's and Mapillary photos beside McDonald's)
paths = unary_union([g.buffer(2.6) for g in foot] + [g.buffer(4.5) for g, r in J['segment'] if r['class'] == 'service'])
beside = unary_union([l.buffer(w / 2 + 26) for l, w, t, nm, tr in seg]); fence = []
for p in polys(find('land_use', 'r10365289')):
    for q in polys(p.buffer(-2.5)): fence += lines(q.exterior.simplify(.4).intersection(beside).difference(unary_union([road.buffer(.4), paths, bld.buffer(1.2), mine.buffer(1), PAVE])))
fence = [f for f in fence if f.length > 8]
# ---- double lamps and palms by turns along the park's own roads
keep = unary_union([road, bld.buffer(1.5), mine.buffer(2), paths, PAVE.buffer(.5), store, F.buffer(2)]); lamps, palms, put = [], [], []
zone = Polygon([(57240, -36950), (57440, -36960), (57830, -36860), (57830, -36640), (57600, -36180), (57300, -36080), (57260, -36300), (57380, -36560), (57330, -36700)])
for l, w, t, nm, tr in sorted(seg, key=lambda s: -s[0].length):
    if tr or not l.intersects(zone): continue
    (x0, y0), (x1, y1) = l.coords; ux, uy = (x1 - x0) / l.length, (y1 - y0) / l.length
    for j in range(max(1, int(l.length // 13))):
        s = (j + .5) * l.length / max(1, int(l.length // 13))
        for sd in (1, -1):
            o = w / 2 + (4.7 if t == 'R' else 3.1); x, y = x0 + ux * s - uy * o * sd, y0 + uy * s + ux * o * sd; q = Point(x, y)
            if keep.contains(q) or not zone.contains(q) or any(math.hypot(x - a, y - b) < 11.5 for a, b in put): continue
            put.append((x, y)); (lamps if len(put) % 2 else palms).append([round(x, 1), round(y, 1), round(math.atan2(uy, ux), 2)])
# palms in the garden, along its paths
for g in foot:
    if g.centroid.distance(Point(57425, -36500)) > 150: continue
    for s in np.arange(5, g.length - 3, 13):
        a, b = g.interpolate(s), g.interpolate(s + 1); dx, dy = b.x - a.x, b.y - a.y
        for sd in (1, -1):
            q = Point(a.x - dy * 4.6 * sd, a.y + dx * 4.6 * sd)
            if not unary_union([keep, walk]).contains(q) and q.distance(mine) > 3 and all(math.hypot(q.x - a2, q.y - b2) > 9 for a2, b2 in put): put.append((q.x, q.y)); palms.append([*r1((q.x, q.y)), 0])
O = dict(**M, solid=S, sand=[ring(p) for p in polys(sand)], walk=[ring(p) for p in polys(walk)], fence=[[v for c in f.coords for v in r1(c)] for f in fence], lamps=lamps, palms=palms)
# checks: nothing on a road, nothing through a building
assert all(rect(*s).distance(tarmac) > .1 for s in S) and all(f.distance(tarmac) > 2 for f in fence) and all(Point(p[:2]).distance(tarmac) > 2 for p in lamps + palms)
hit = [s for s in S if rect(*s).intersection(bld).area > 1]
with open(f'{ROOT}/places/jerudong-park.js', 'w') as f:
    f.write("// Placement of Jerudong Park's landmarks, made by tools/places/build_park.py; the models are in places-park.js. Metres in the game's own grid.\n// (c) OpenStreetMap contributors and Google Open Buildings by way of Overture Maps, ODbL 1.0; pale ground: contains modified Copernicus Sentinel data 2024-2026.\n")
    f.write('window.BEJ_PARK = ' + json.dumps(O, separators=(',', ':')) + ';\n')
print('solids', len(S), 'touching a building', hit, 'fence m', round(sum(f.length for f in fence)), 'lamps', len(lamps), 'palms', len(palms), 'sand m2', round(sand.area), 'walk m2', round(walk.area), 'bytes', os.path.getsize(f'{ROOT}/places/jerudong-park.js'))
