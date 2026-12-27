#!/usr/bin/env python3
"""The coast by Jerudong: makes places/jerudong-coast.js, the ground and small things round The Empire, the Polo Club, Jerudong Beach and Bukit Shahbandar.

Golf course, polo fields and courts: OpenStreetMap by way of Overture Maps. Lagoon pool, sand, rocks and woods: read from a cloud-free Sentinel-2 picture (10 m).
Everything is kept off the game's roads and buildings; roads are only read. Run collect/coast.py and build_places.py (empire polo beach bukit) first.
Usage: build_coast.py <data folder>"""
import sys, os, json, math, pickle
DATA = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.argv = sys.argv[:2]; sys.path.insert(0, HERE)
from build_places import Raster, STORE, rect, polys, np, shapely, Polygon, LineString, Point, box, unary_union, affinity, rasterio
from scipy import ndimage
NAMES = ('empire', 'polo', 'beach', 'bukit')
seg = [(LineString([q[:2], q[2:4]]), q[4]) for q in json.loads(open(f'{DATA}/roads.txt').readline().split(' EVAL ', 1)[1])['coast']['s'] if math.hypot(q[0] - q[2], q[1] - q[3]) > .05]
road = unary_union([l.buffer(w / 2 + 2.5) for l, w in seg]); wide = unary_union([l.buffer(w / 2 + 7) for l, w in seg])
bld, pave = [], []
for k in NAMES + ('jpmc',):
    t = open(f'{ROOT}/places/{k}.js').read(); D = json.loads(t[t.index('= {"c"') + 2:t.rindex(';')]); X, Y = D['c']; bld += [rect(X + x / 10, Y + y / 10, w / 20, d / 20, a / 1000) for x, y, w, d, a in D['hit']]
    pave += [Polygon([(X + r[0][i] / 10, Y + r[0][i + 1] / 10) for i in range(0, len(r[0]), 2)]).buffer(0) for r in D['pave']]
bld, pave = unary_union(bld), unary_union(pave); stop = unary_union([road, bld.buffer(.6), pave])
HG = json.loads(open(f'{DATA}/../hg.txt').readline().split(' EVAL ', 1)[1])
def H(x, y):  # the game's own ground height, from a 10 m grid
    for k, q in HG.items():
        X, Y, _ = STORE[k]; n = 2 * q['r'] // 10 + 1; i, j = round((x - X + q['r']) / 10), round((y - Y + q['r']) / 10)
        if 0 <= i < n and 0 <= j < n: return q['a'][j * n + i] / 10
    return None
ring = lambda r: [round(float(v), 1) for p in list(r.coords)[:-1] for v in p]
def out(g, small=12, simp=.4): return [[ring(q.exterior)] + [ring(i) for i in q.interiors if Polygon(i).area > 12] for q in polys(g.simplify(simp)) if q.area > small]
K = {}; C = pickle.load(open(f'{DATA}/coast.pkl', 'rb')); take = lambda *c: unary_union([g.buffer(0) for k, g, s, r in C if k in c])
bunk, grn, haz = take('bunker'), take('green'), take('water_hazard'); fair = take('fairway', 'driving_range').difference(unary_union([bunk, grn, haz])); tee = take('tee').difference(bunk)
K['fairway'], K['green'], K['tee'], K['bunker'], K['hazard'] = [out(g.difference(stop), 12, s) for g, s in ((fair, 1.2), (grn.difference(bunk), .5), (tee, .5), (bunk, .6), (haz, .8))]
K['flags'] = [[round(g.centroid.x, 1), round(g.centroid.y, 1)] for g in polys(grn) if g.area > 150 and not stop.intersects(g.centroid)]
K['court'] = [out(g)[0] for k, g, s, r in C if s == 'tennis']
# polo: a field of the rule book's size, 274 by 146 m with its goals, laid in the middle of each mapped ground
K['polo'] = []; K['turf'] = []
for i in ('w310970825', 'w310970828', 'w310970818'):
    g = next(g for k, g, s, r in C if r.startswith(i)); K['turf'] += out(g.difference(stop), 12, .8); m = g.buffer(-6).minimum_rotated_rectangle; c = list(m.exterior.coords); a, b = [math.hypot(c[j + 1][0] - c[j][0], c[j + 1][1] - c[j][1]) for j in (0, 1)]; j = 0 if a > b else 1; an = math.atan2(c[j + 1][1] - c[j][1], c[j + 1][0] - c[j][0])
    for z in np.arange(1, .5, -.02):
        q = rect(g.centroid.x, g.centroid.y, 137 * z, 73 * z, an)
        if g.buffer(-4).contains(q) and not q.intersects(stop): break
    print('polo field', i, round(max(a, b)), 'x', round(min(a, b)), 'scale', round(z, 2)); K['polo'].append([round(g.centroid.x, 1), round(g.centroid.y, 1), round(274 * z, 1), round(146 * z, 1), round(an, 4)])
# from the satellite picture
sand, rock, wood, pool = [], [], [], None; Z = 4
for k in NAMES:
    s = np.load(f'{DATA}/s2_{k}.npz'); big = ndimage.zoom(s['med'].astype('float32'), (1, Z, Z), order=1); S = Raster(big, float(s['e']), float(s['n']), float(s['R']), int(s['z'])); r, g, b = big; X, Y, _ = STORE[k]
    shp = lambda M, n: S.fro(unary_union([shapely.geometry.shape(q) for q, v in rasterio.features.shapes(rasterio.features.sieve(M.astype('uint8'), n), mask=None) if v])) if M.any() else Polygon()
    circ = Point(X, Y).buffer(470 if k == 'empire' else 420)
    if k == 'empire': pool = max(polys(shp((g > r * 1.22) & (b > 1700) & (g > 1700), 40).intersection(Point(59335, -40180).buffer(170)).buffer(3).buffer(-4).simplify(1.5)), key=lambda q: q.area)
    if k != 'bukit':
        sea = (b > r * .92) & (b > g * .8) & (r < 1300); shore = ndimage.binary_dilation(rasterio.features.sieve(sea.astype('uint8'), 4000) > 0, iterations=int(75 / S.px)); land = ~sea
        sand.append(shp((r > b * 1.28) & (r > 1350) & (r >= g * .98) & shore, 60).intersection(circ)); rock.append(shp(land & shore & ~((r > b * 1.28) & (r > 1350)), 60).intersection(circ))
    dark = shp((g < 760) & (g > r * 1.12) & (g > b * 1.12), 60).intersection(Point(X, Y).buffer(700)); wood.append(dark)
pool = pool.difference(bld.buffer(1.5)); pool = max(polys(pool), key=lambda q: q.area); hs = [H(x, y) for x, y in pool.exterior.coords]; print('lagoon pool m2', round(pool.area), 'ground', min(hs), max(hs))
# the game's ground falls 14 m across the pool, the real one is level: three basins like steps, each a flat sheet of water
K['pool'] = []; gx, gy = np.meshgrid(np.arange(59280, 59431, 2.), np.arange(-40336, -40105, 2.)); q = HG['empire']; n = 2 * q['r'] // 10 + 1; A = np.array(q['a']).reshape(n, n) / 10; GH = ndimage.map_coordinates(A, [(gy + 39980 + q['r']) / 10, (gx - 59430 + q['r']) / 10], order=1)
for lo, hi in ((-1, 3.1), (3.1, 7.2), (7.2, 11.6)):
    M = ((GH > lo) & (GH <= hi)).astype('uint8'); z = unary_union([shapely.geometry.shape(g) for g, v in rasterio.features.shapes(M, mask=M > 0, transform=rasterio.Affine(2, 0, 59279, 0, 2, -40337))]); z = z.intersection(pool).buffer(-2.5).buffer(2.4).simplify(1.2)
    K['pool'] += [[hi - .05, *ring(g.exterior)] for g in polys(z) if g.area > 350]
sand = unary_union(sand).difference(stop); K['sand'] = out(sand.buffer(1.5).buffer(-1.5), 60, 1.6)
# rocks: land in the picture where the game has sea (breakwaters and islets), as stones on a 7 m chequer
rng = np.random.default_rng(5); rk = unary_union(rock).difference(sand).difference(stop); K['rocks'] = []; x0, y0, x1, y1 = rk.bounds; shapely.prepare(rk)
for x in np.arange(x0, x1, 7):
    for y in np.arange(y0, y1, 7):
        u, v = x + rng.uniform(-2, 2), y + rng.uniform(-2, 2); h = H(u, v)
        if h is not None and h < .3 and rk.contains(Point(u, v)): K['rocks'].append([round(u), round(v), round(rng.uniform(2.6, 5), 1)])
# woods: where the picture is dark green, thinned, near a road or the golf course
W = unary_union(wood).difference(unary_union([wide.buffer(3), bld.buffer(4), pave.buffer(2), take('fairway', 'green', 'tee', 'bunker', 'water_hazard', 'driving_range', 'pitch').buffer(4), pool.buffer(5), sand])); shapely.prepare(W); near = unary_union([road.buffer(110), fair.buffer(26), Point(59050, -38900).buffer(170)]); shapely.prepare(near); K['trees'] = []
x0, y0, x1, y1 = W.bounds
for x in np.arange(x0, x1, 15):
    for y in np.arange(y0, y1, 15):
        u, v = x + rng.uniform(-6, 6), y + rng.uniform(-6, 6); p = Point(u, v); h = H(u, v)
        if W.contains(p) and near.contains(p) and (h is None or h > 1.5): K['trees'].append([round(u), round(v)])
if len(K['trees']) > 900: K['trees'] = [K['trees'][i] for i in sorted(rng.choice(len(K['trees']), 900, replace=False))]
# red hip roofs on the highest parts of The Empire's hotel buildings (photos): the largest turned boxes that fit on each part, [x, y, length, width, turn, number of the building, height over it]
from build_places import boxes_in
t = open(f'{ROOT}/places/empire.js').read(); D = json.loads(t[t.index('= {"c"') + 2:t.rindex(';')]); X, Y = D['c']; K['roofs'] = []
for i, b in enumerate(D['b']):
    if b['k'] != 4: continue
    T = [(Polygon([(X + q[j] / 10, Y + q[j + 1] / 10) for j in range(0, len(q), 2)]).buffer(0), h / 10) for q, h in b.get('t', [])]
    for g, h in T:
        for r in polys(g.difference(unary_union([o.buffer(1.5) for o, h2 in T if h2 > h])).buffer(-2.2, join_style=2)):
            if r.area < 90: continue
            for x, y, l, w, a in boxes_in(r, 2):
                if min(l, w) > 5.5 and Point(x, y).distance(Point(59466, -40174)) > 34 and Point(x, y).distance(Point(59548, -40175)) > 27: K['roofs'].append([round(x, 1), round(y, 1), round(min(l, 34), 1), round(min(w, 16), 1), round(a, 3), i, h])
K['porch'] = [[59398.2, -39880, 1.571, 36], [59420.6, -39921.8, .785, 13]]  # the theatre building's low porch roofs on its car park side (photo)
assert not any(rect(x, y, l / 2, 4, a).intersects(road.buffer(-2.4)) for x, y, a, l in K['porch'])
solid = unary_union([shapely.box(p[0] - .5, p[1] - .5, p[0] + .5, p[1] + .5) for p in K['trees']]); assert not solid.intersects(road)
for f in ('fairway', 'green', 'tee', 'bunker', 'hazard', 'turf', 'sand'): assert unary_union([Polygon(list(zip(r[0][::2], r[0][1::2]))).buffer(0) for r in K[f]]).intersection(unary_union([l.buffer(w / 2) for l, w in seg])).area < 25, f
p = f'{ROOT}/places/jerudong-coast.js'
open(p, 'w').write('// The coast by Jerudong: golf course, polo fields, lagoon pool, sand and woods, made by tools/places/build_coast.py. Outlines (c) OpenStreetMap contributors, ODbL 1.0.\n// Pool, sand, rocks and woods: contains modified Copernicus Sentinel data 2024-2026. Metres in the game\'s own axes. Nothing here is a road.\nwindow.BEJ_COAST = ' + json.dumps(K, separators=(',', ':')) + ';\n')
print({k: len(v) for k, v in K.items()}, os.path.getsize(p), 'bytes')
