"""Build data-beaches.js and data-beach-topology.js: Brunei's public beaches with their mapped car parks, access roads, shelters and stalls.
usage: python3 build_beaches.py <osm_roads.json.gz> <folder with ov_building.parquet and ov_infrastructure.parquet> <game.json: roads and coast from the running game> <repo>
What goes where is in plan.py; what each thing is based on, and what is a guess, is in BEACHES.md."""
import sys, json, gzip, math, os, re, numpy as np, shapely, pyarrow.parquet as pq
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, box
from shapely.ops import unary_union
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from plan import P
osm, ov, game, repo = sys.argv[1:5]
O = {w['id']: w for w in json.load(gzip.open(osm))}; G = json.load(open(game))
KX = 111320 * math.cos(math.radians(4.605)); KY = 110574
def table(t):
    T = pq.read_table(f'{ov}/ov_{t}.parquet'); b = T['bbox'].combine_chunks(); v = lambda k: b.field(k).to_numpy()
    return T, (v('xmin') - 114.3175) * KX, -(v('ymax') - 4.605) * KY, (v('xmax') - 114.3175) * KX, -(v('ymin') - 4.605) * KY
def near(tab, q):
    T, x0, y0, x1, y1 = tab; o = []
    for r in T.take(np.nonzero((x1 > q[0]) & (x0 < q[2]) & (y1 > q[1]) & (y0 < q[3]))[0]).to_pylist():
        r['g'] = shapely.transform(shapely.from_wkb(r['geometry']), lambda a: np.column_stack(((a[:, 0] - 114.3175) * KX, -(a[:, 1] - 4.605) * KY))); o.append(r)
    return o
BLD, INF = table('building'), table('infrastructure')
def obb(g): # middle, length, depth and heading of the smallest box round an outline
    c = list(g.minimum_rotated_rectangle.exterior.coords); a, b = math.dist(c[0], c[1]), math.dist(c[1], c[2]); p, q = (c[0], c[1]) if a >= b else (c[1], c[2])
    m = g.minimum_rotated_rectangle.centroid; return m.x, m.y, max(a, b), min(a, b), math.atan2(q[1] - p[1], q[0] - p[0])
def rects_of(p): # an L, T or U shape as a few boxes along its own axes, on a 1 m chequer
    x, y, l, d, a = obb(p); g = shapely.affinity.translate(shapely.affinity.rotate(p, -a, origin=(x, y), use_radians=True), -x, -y); nx, ny = max(1, round(l)), max(1, round(d)); fx, fy = l / nx, d / ny; o = []
    M = np.array([[g.contains(Point(-l / 2 + (i + .5) * fx, -d / 2 + (j + .5) * fy)) for i in range(nx)] for j in range(ny)])
    while M.sum() > .04 * M.size and len(o) < 8:
        best = (0,)
        for j0 in range(ny):
            run = np.ones(nx, bool)
            for j1 in range(j0, ny):
                run &= M[j1]; i = 0
                while i < nx:
                    if not run[i]: i += 1; continue
                    e = i
                    while e < nx and run[e]: e += 1
                    if (e - i) * (j1 - j0 + 1) > best[0]: best = ((e - i) * (j1 - j0 + 1), i, e, j0, j1 + 1)
                    i = e
        if not best[0]: break
        _, i0, i1, j0, j1 = best; M[j0:j1, i0:i1] = False; u, v = -l / 2 + (i0 + i1) / 2 * fx, -d / 2 + (j0 + j1) / 2 * fy; o.append((x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a), (i1 - i0) * fx, (j1 - j0) * fy, a))
    return o
def outlines(q): # the outlines whose middle is inside the box, from west to east
    return sorted((r for r in near(BLD, q) if q[0] < r['g'].centroid.x < q[2] and q[1] < r['g'].centroid.y < q[3]), key=lambda r: (r['g'].centroid.x, r['g'].centroid.y))
hyp = math.hypot; one = lambda w: w['t'].get('oneway') == 'yes'; half = lambda w: 2.5 if one(w) else 3
CAR = [i for q in P.values() for i in q.get('ways', [])]
# ---- the access roads, in the road engine's form (the same as tools/build_links.py). OpenStreetMap calls them highway=service (two are sand tracks); here they are the engine's slowest class
CL = ['motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'living_street']; TAGS = ['surface', 'service', 'highway']
def way(i):
    if not isinstance(i, tuple): return dict(O[i])
    w = dict(O[i[0]]); k = [n in set(O[i[2]]['n']) for n in w['n']].index(True); keep = slice(k, None) # the stretch from the joint with the other road on
    w['n'], w['p'] = w['n'][keep], w['p'][keep]; return w
ways = sorted((way(i) for i in CAR), key=lambda w: w['id']); W1 = {w['id']: w for w in ways}
for w in ways: assert not any(w['t'].get(k) in ('private', 'no') for k in ('access', 'motor_vehicle', 'motorcar')), w
def b36(n):
    s = '-' if n < 0 else ''; n = abs(n); d = '0123456789abcdefghijklmnopqrstuvwxyz'; o = ''
    while True:
        n, r = divmod(n, 36); o = d[r] + o
        if not n: return s + o
pos = {n: p for w in ways for n, p in zip(w['n'], w['p'])}; nid = sorted(pos); ix = {n: k for k, n in enumerate(nid)}; names = sorted({w['t']['name'] for w in ways if w['t'].get('name')}); N = []; R = []; pi = px = py = pw = 0
for n in nid: x, y = (round(v * 10) for v in pos[n]); N.append('%s,%s,%s' % (b36(n - pi), b36(x - px), b36(y - py))); pi, px, py = n, x, y
for w in ways:
    t = w['t']; g = []; p = 0
    for n in w['n']: g.append(b36(ix[n] - p)); p = ix[n]
    more = ';;'.join('%d=%s' % (k, t[q]) for k, q in enumerate(TAGS) if t.get(q)); R.append('|'.join([b36(w['id'] - pw), '7', b36(names.index(t['name'])) if t.get('name') else '', '1' if one(w) else '', t.get('lanes', ''), t.get('maxspeed', ''), t.get('layer', ''), more, ' '.join(g)])); pw = w['id']
lic = 'Map data © OpenStreetMap contributors, Open Database License 1.0, https://www.openstreetmap.org/copyright'
head = {'v': 1, 'area': 'beach', 'name': 'Car park and access roads at the beaches', 'source': 'OpenStreetMap, read on 26 and 27 December 2026', 'licence': lic, 'classes': CL, 'tags': TAGS, 'names': names, 'counts': {'nodes': len(nid), 'ways': len(ways), 'rules': 0}}
out = "// Bejaurr: %d car park and access roads at Brunei's beaches. Built by tools/beaches/build_beaches.py from OpenStreetMap; don't edit by hand.\n// %s\n// Loaded only when BEACHES_ON in index.html is on, or with ?beach=on.\n" % (len(ways), lic)
out += 'window.BEJ_TOPO = window.BEJ_TOPO || {};\nwindow.BEJ_TOPO.beach = Object.assign(%s, {\nnodes: `%s`,\nways: `%s`,\nrules: ``\n});\nwindow.BEJ_HEIGHTS = window.BEJ_HEIGHTS || {};\nwindow.BEJ_HEIGHTS.beach = {"v":1,"area":"beach","note":"no bridges among them","roads":""};\n' % (json.dumps(head, ensure_ascii=False, separators=(',', ':')), '\n'.join(N), '\n'.join(R))
open(repo + '/data-beach-topology.js', 'w', encoding='utf-8', newline='\n').write(out); print(len(ways), 'roads', len(nid), 'points', round(sum(math.dist(a, b) for w in ways for a, b in zip(w['p'], w['p'][1:]))), 'm')

# ---- car parks and what stands round them
groads = [(LineString(w['p']), w['rw'] or {'P': 9, 'S': 9, 'T': 8, 'R': 6}.get(w['t'], 6), w.get('n')) for w in G['roads'] if len(w['p']) > 1]; gtree = shapely.STRtree([g for g, _, _ in groads])
def built(k): # what the game already has there: paved ground and solid boxes of places/*.js
    pav, hit = [], []
    for f in os.listdir(repo + '/places'):
        s = open(f'{repo}/places/{f}').read(); m = re.search(r'BEJ_PLACES = window.BEJ_PLACES \|\| \{\}\)\S+ = (\{.*\})', s, re.S)
        if not m: continue
        J = json.loads(m.group(1)); cx, cy = J['c']; q = P[k]
        if hyp(cx - q['c'][0], cy - q['c'][1]) > J['r'] + q['r']: continue
        for r in J['pave']: pav.append(Polygon([(cx + a / 10, cy + b / 10) for a, b in zip(r[0][::2], r[0][1::2])], [[(cx + a / 10, cy + b / 10) for a, b in zip(h[::2], h[1::2])] for h in r[1:]]).buffer(0))
        for x, y, w, d, a in J['hit']: hit.append(shapely.affinity.translate(shapely.affinity.rotate(box(-w / 20, -d / 20, w / 20, d / 20), a / 1000, origin=(0, 0), use_radians=True), cx + x / 10, cy + y / 10))
    return unary_union(pav), unary_union(hit)
import shapely.affinity
polys = lambda g: [p for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon' and p.area > 4]
OUT = {}; REPORT = []
for k, q in P.items():
    cx, cy = q['c']; rad = q['r']; W = [way(i) for i in q.get('ways', [])]; area = (cx - rad - 30, cy - rad - 30, cx + rad + 30, cy + rad + 30)
    # the roads round here: the game's own and the new ones, as [line, half width]
    RD = [(groads[i][0], groads[i][1] / 2, groads[i][2]) for i in gtree.query(box(*area))] + [(LineString(w['p']), half(w), None) for w in W]
    road = unary_union([l.buffer(h, cap_style='flat') for l, h, _ in RD]); was, there = built(k); inf = near(INF, area)
    def shape(p):
        if p[0] == 'osm': return next(r['g'] for r in inf if (r['sources'][0]['record_id'] or '').startswith(f'w{p[1]}@')).buffer(0)
        if p[0] == 'trace': return Polygon(p[1])
        if p[0] == 'beside': w = dict(O[p[1]]); w['p'] = w['p'][:p[3] if len(p) > 3 else None]; g = LineString(w['p']).buffer(p[2], cap_style='flat', join_style='mitre'); return unary_union([g, Polygon(w['p']).buffer(0)]) if math.dist(w['p'][0], w['p'][-1]) > 25 and len(w['p']) > 5 else g
        if p[0] == 'path': return LineString(p[1]).buffer(p[2] / 2, cap_style='flat')
        if p[0] == 'loop': ls = [LineString(O[i]['p']) for i in p[1]]; g = unary_union([l.buffer(p[2]) for l in ls]); return unary_union([Polygon(r) for r in [x.exterior for x in polys(g)]])
        if p[0] == 'side': # a strip beside a road, from one point to another; 1 = on its south side, -1 = on its north side
            a, b = Point(p[2]), Point(p[3]); L = min((l for l, _, n in RD if p[1] is None or n == p[1]), key=lambda l: l.distance(a) + l.distance(b)); s, e = L.project(a), L.project(b); g = shapely.ops.substring(L, min(s, e), max(s, e)); o = []
            for sg in (1, -1): f = g.buffer(sg * p[6], single_sided=True).difference(g.buffer(p[5] - .4, cap_style='flat')); o.append((f.centroid.y * p[4], f))
            return max(o, key=lambda t: t[0])[1]
    pave = unary_union([shape(p) for p in q.get('pave', [])]) if q.get('pave') else Polygon(); pale = unary_union([shape(p) for p in q.get('pale', [])]) if q.get('pale') else Polygon()
    if not was.is_empty: pave = pave.difference(was.buffer(.05)); pale = pale.difference(was.buffer(.05))
    def join(g): # a gap of a few metres between the ground and its road is filled, so that a car drives straight on
        near2 = road.intersection(g.buffer(12)); return unary_union([g, unary_union([g, near2]).buffer(2.4).buffer(-2.4).difference(road).intersection(g.buffer(4))]) if not g.is_empty else g
    pave = join(pave).buffer(.01); pale = join(pale).difference(pave)
    items, blds, hit, bad = [], [], [], []; boxes = q['boxes']; many = len(boxes) > 1; taken = []
    def face(x, y, a): # which way a stall looks: across its length, towards the nearest paved ground or road
        t = min([g for g in (pave, pale) if not g.is_empty] + [l for l, _, _ in RD], key=lambda g: g.distance(Point(x, y)) + (0 if g.geom_type != 'LineString' else 4)); n = shapely.ops.nearest_points(Point(x, y), t)[1]; dx, dy = n.x - x, n.y - y
        if hyp(dx, dy) < .5: c = t.centroid; dx, dy = c.x - x, c.y - y
        return a if dx * -math.sin(a) + dy * math.cos(a) >= 0 else a + math.pi
    for bi, bx in enumerate(boxes):
        U = outlines(bx); sel = {}
        for kind in ('hut', 'hut8', 'stall', 'gay', 'long', 'court', 'row', 'booth', 'play', 'bld'):
            v = q.get(kind)
            if v is None: continue
            if many: v = v[bi]
            for i in v: assert i not in sel, (k, i); sel[i] = (kind, v[i] if kind == 'bld' else None)
        todo = [] # a building whose roofs differ on the satellite picture is two buildings, cut along a line of equal y
        for i, (kind, o) in sorted(sel.items(), key=lambda t: (t[1][0] != 'bld', t[0])):
            g = U[i]['g'].buffer(0); c = (o or {}).get('split'); todo += [(i, kind, o, g)] if not c else [(i, kind, o, g.intersection(box(-1e6, -1e6, 1e6, c[0]))), (i, kind, {**{t: v for t, v in o.items() if t != 'sign'}, **c[1]}, g.intersection(box(-1e6, c[0], 1e6, 1e6)))]
        for i, kind, o, g in todo:
            r = U[i]; g = max(polys(g), key=lambda p: p.area); x, y, l, d, a = obb(g); src = (r['sources'][0]['record_id'] or r['id']); cut = g.intersection(road)
            gap = .4 if kind in ('row', 'court', 'long') else 1.2; near_road = [(ln, h) for ln, h, _ in RD if ln.distance(g) < h + gap]; why = None
            if there.intersects(g) and there.intersection(g).area > .3 * g.area: why = 'the game has it already'
            elif any(g.intersection(t).area > .25 * min(g.area, t.area) for t in taken): why = 'lies over another outline'
            elif kind == 'bld' and near_road:
                g2 = g.difference(unary_union([ln.buffer(h + 1) for ln, h in near_road])); g2 = max(polys(g2), key=lambda p: p.area, default=None)
                if g2 is None or g2.area < .5 * g.area: why = 'on a road'
                else: g = max(polys(g2.buffer(-.8).buffer(.8, join_style='mitre')), key=lambda p: p.area)
            elif near_road: # a hut that the drawn road just touches moves off it by as little as it takes, at most 4 m
                ln, h = min(near_road, key=lambda t: t[0].distance(g)); n = shapely.ops.nearest_points(ln, Point(x, y))[0]; L0 = hyp(x - n.x, y - n.y) or 1; ok = False
                for s in np.arange(.25, 4.01, .25):
                    m = shapely.affinity.translate(g, (x - n.x) / L0 * s, (y - n.y) / L0 * s)
                    if all(ln2.distance(m) >= h2 + gap for ln2, h2, _ in RD): g = m; x, y, l, d, a = obb(g); ok = True; break
                if not ok: why = 'on a road'
            if why: bad.append((i, kind, why)); continue
            taken.append(g)
            if kind == 'bld':
                p = shapely.geometry.polygon.orient(g if g.geom_type == 'Polygon' else max(g.geoms, key=lambda t: t.area), 1); p = p.simplify(.15); ring = [round(v * 10) for c in list(p.exterior.coords)[:-1] for v in (c[0] - cx, c[1] - cy)]; b = dict(p=ring, k=o['k'], h=o['h'], f=o.get('f', 1))
                for t in ('w', 'r', 'roofType'):
                    if o.get(t): b[t] = o[t]
                if o.get('r') == '#8a4a36' or o.get('r') == '#a63d2c': b['roofType'] = 'hip'
                free = lambda t: not any(ln.distance(shapely.affinity.translate(shapely.affinity.rotate(box(-t[2] / 2, -t[3] / 2, t[2] / 2, t[3] / 2), t[4], origin=(0, 0), use_radians=True), t[0], t[1])) < h + .05 for ln, h, _ in RD)
                rects = [obb(p)] if p.area > .96 * p.minimum_rotated_rectangle.area else rects_of(p)
                if not all(map(free, rects)): rects = [t for t in rects_of(p) if free(t)]
                assert rects, (k, i)
                b['x'] = [len(hit), len(rects)]; hit += [[round((X - cx) * 10), round((Y - cy) * 10), round(L * 10), round(D * 10), round(A * 1000)] for X, Y, L, D, A in rects]
                if o.get('sign'):
                    t = min([g3 for g3 in (pave, pale) if not g3.is_empty] + [ln for ln, _, _ in RD], key=lambda s: s.distance(p)); n = shapely.ops.nearest_points(t, p)[0]; w = min(max(2.4, len(o['sign']) * .62), 16); b['sign'] = [dict(t=o['sign'], at=[round(n.x - cx, 1), round(n.y - cy, 1)], w=round(w, 1), h=.8 if w < 6 else 1.1, y=round(min(o['h'] / 10 - .75, 6), 1), bg='#2c4f7c' if o['sign'] == 'TANDAS' else '#f4f2ea', fg='#ffffff' if o['sign'] == 'TANDAS' else '#1f3a5c')]
                blds.append(b)
            else:
                a = face(x, y, a)
                if kind in ('hut8',): l = d = min(math.sqrt(l * d), 10.5)
                items.append([kind, round(x - cx, 1), round(y - cy, 1), round(l, 1), round(d, 1), round(a, 3)]); hit.append([round((x - cx) * 10), round((y - cy) * 10), round(l * 10), round(d * 10), round(a * 1000)])
    # the sand by the water where the game had grass: a band along the game's own water edge, as deep as the satellite picture shows it
    sea = unary_union([Polygon(w).buffer(0) for w in G['water'] if len(w) > 3 and Polygon(w).intersects(box(*area))]); sand = unary_union([sea.buffer(b[-1]).difference(sea.buffer(-3 if len(b) == 5 else -2)).intersection(box(*b[:4]) if len(b) == 5 else Polygon(b[0])) for b in q.get('sand', [])]) if q.get('sand') else Polygon(); sand = sand.difference(unary_union([road.buffer(.5), pave, pale]))
    wet = sea.intersection(sea.boundary.buffer(48)).intersection(box(*q['wet'])).difference(sand).buffer(-.05) if q.get('wet') else Polygon() # water laid again close to the shore, where corners of the game's own ground stand out of it
    rock = [] # a wall of boulders along the game's own water edge, where a photo shows one
    for c in q.get('rock', []):
        ln = shapely.line_merge(sea.buffer(.9).boundary.intersection(Polygon(c)))
        for g in (ln.geoms if hasattr(ln, 'geoms') else [ln]):
            p = list(g.simplify(.3).coords); rock.append([round(v * 10) for c2 in p for v in (c2[0] - cx, c2[1] - cy)])
            for a, b in zip(p, p[1:]): hit.append([round(((a[0] + b[0]) / 2 - cx) * 10), round(((a[1] + b[1]) / 2 - cy) * 10), round(math.dist(a, b) * 10), 22, round(math.atan2(b[1] - a[1], b[0] - a[0]) * 1000)])
    for t in q.get('put', []): # single things a photo places beside a mapped outline: [kind, x, y, along, across, heading]
        kind, x, y, l, d, a = t; assert not any(ln.distance(Point(x, y)) < h + 1.2 for ln, h, _ in RD), t; items.append([kind, round(x - cx, 1), round(y - cy, 1), l, d, round(a, 3)])
        for u in ((-l / 2 + .35, l / 2 - .35) if kind == 'arch' else (0,)): hit.append([round((x + u * math.cos(a) - cx) * 10), round((y + u * math.sin(a) - cy) * 10), 7 if kind == 'arch' else 3, 7 if kind == 'arch' else 3, round(a * 1000)])
    solid = unary_union(taken) if taken else Polygon(); keepout = unary_union([solid.buffer(.4), road])
    # painted bays, 2.6 m by 5 m, square to each car park road, only where a whole bay fits on the paved ground and touches no other road or building
    bays = []; used = []
    lanes = [(LineString(w['p']), half(w)) for w in W if pave.buffer(1).contains(Point(LineString(w['p']).interpolate(.5, normalized=True))) or LineString(w['p']).intersection(pave).length > 12]
    for ln, h in lanes:
        P2 = list(ln.coords)
        for a, b in zip(P2, P2[1:]):
            L = math.dist(a, b); n = int((L - 5) // 2.6)
            if n < 2: continue
            ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; s0 = (L - n * 2.6) / 2
            for sd in (1, -1):
                nx, ny = -uy * sd, ux * sd; f = lambda s, t: (a[0] + ux * s + nx * t, a[1] + uy * s + ny * t); prev = None
                for i in range(n):
                    s = s0 + i * 2.6; q4 = Polygon([f(s, h + .1), f(s + 2.6, h + .1), f(s + 2.6, h + 5), f(s, h + 5)])
                    if not pave.buffer(.35).contains(q4) or q4.buffer(-.15).intersects(keepout) or any(q4.buffer(-.15).intersects(u) for u in used[-400:]): prev = None; continue
                    used.append(q4)
                    if prev is None: bays.append((*f(s, h + .1), *f(s, h + 5)))
                    bays.append((*f(s + 2.6, h + .1), *f(s + 2.6, h + 5))); prev = i
    rings = lambda g: [[[round(v * 10) for c in list(r.coords)[:-1] for v in (c[0] - cx, c[1] - cy)] for r in [p.exterior, *p.interiors]] for p in polys(g.simplify(.12))]
    far = max([hyp(Point(c).x - cx, Point(c).y - cy) for g in (pave, pale, sand) for p in polys(g) for c in p.exterior.coords] + [hyp(i[1], i[2]) + 8 for i in items] + [hyp(h[0], h[1]) / 10 + 8 for h in hit] + [0]); assert far < rad, (k, far, rad)
    # where the name goes: on the green beside a road, clear of parking, other roads and buildings, near the way in. The game stands its board 2.2 m from the road's edge on that side
    main = max((p for p in polys(pave) + polys(pale)), key=lambda p: p.area); ways_in = [Point(w['p'][0]) for w in W[:1]] or [main.centroid]; best = None; busy = unary_union([pave.buffer(1.5), pale.buffer(1.5), solid.buffer(2.5)])
    for ln, h, _ in RD:
        for s in np.arange(4, ln.length - 4, 4):
            a0, b0 = ln.interpolate(s - .5), ln.interpolate(s + .5); ux, uy = b0.x - a0.x, b0.y - a0.y; L0 = hyp(ux, uy) or 1; m = ln.interpolate(s)
            for sd in (1, -1):
                pt = Point(m.x - uy / L0 * sd * (h + 2.2), m.y + ux / L0 * sd * (h + 2.2)); e = pt.distance(main) + .5 * min(pt.distance(t) for t in ways_in)
                if (best is None or e < best[0]) and pt.distance(main) < 60 and not busy.contains(pt) and all(l2.distance(pt) > h2 + 1.9 for l2, h2, _ in RD): best = (e, pt, h)
    at = [round(best[1].x), round(best[1].y)] if best else [round(main.centroid.x), round(main.centroid.y)]
    # trees where the satellite picture shows them: dark green on a 9 m grid, moved about a little; the kind of tree is not known
    tr = []; f = f'{ov}/s2_{q["sat"]}.npz' if q.get('sat') else None
    if f and os.path.exists(f):
        import pyproj; z = np.load(f); m2 = z['med']; T2 = pyproj.Transformer.from_crs(4326, 32600 + int(z['z']), always_xy=True); px2 = 2 * float(z['R']) / m2.shape[-1]; rng = np.random.default_rng(7); span, most = q.get('green', (260, 140)); no = unary_union([sea.buffer(4) if 'green' in q else Polygon(), sand, pave.buffer(2.5), pale.buffer(2.5), solid.buffer(3), road.buffer(3.5)]); shapely.prepare(no); cand = []
        for X in np.arange(cx - min(rad, span), cx + min(rad, span), 9):
            for Y in np.arange(cy - min(rad, span), cy + min(rad, span), 9):
                x, y = X + rng.uniform(-3.5, 3.5), Y + rng.uniform(-3.5, 3.5); e, n = T2.transform(x / KX + 114.3175, -y / KY + 4.605); i, j = int((float(z['n']) + float(z['R']) - n) / px2), int((e - float(z['e']) + float(z['R'])) / px2)
                if not (0 <= i < m2.shape[1] and 0 <= j < m2.shape[2]): continue
                r0, g0, b0 = m2[:, i, j]
                if g0 > r0 * 1.12 and g0 > b0 * 1.12 and 180 < g0 < 760 and not no.contains(Point(x, y)): cand.append((min(Point(x, y).distance(t) for t in (pave, pale) if not t.is_empty), x, y))
        tr = [round((v - c0) * 10) for _, x, y in sorted(cand)[:most] for v, c0 in ((x, cx), (y, cy))]
    OUT[k] = dict(at=at, trees=tr, name=q['name'], pack=q['pack'], c=[cx, cy], r=rad, b=blds, hit=hit, pave=rings(pave), pale=rings(pale), sand=rings(sand), bays=[round((v - (cx if j % 2 == 0 else cy)) * 10) for t in bays for j, v in enumerate(t)], items=items, **({'rock': rock} if rock else {}), **({'wet': rings(wet)} if q.get('wet') else {}), **({'tile': q['tile']} if q.get('tile') else {}), **({'mown': q['mown']} if q.get('mown') else {}))
    REPORT.append((k, 'roads', len(W), 'paved m2', round(pave.area), 'pale m2', round(pale.area), 'sand m2', round(sand.area), 'bays', len(used), 'trees', len(tr) // 2, 'board', at, 'things', len(items), 'buildings', len(blds), 'left out', bad)); print(*REPORT[-1])
s = "// Brunei's public beaches: car parks, shelters, stalls and buildings. Built by tools/beaches/build_beaches.py; don't edit by hand. Sources, and what is a guess: tools/beaches/BEACHES.md.\n// Outlines: OpenStreetMap contributors (ODbL), Google Open Buildings and Microsoft (by way of Overture Maps). Bare ground: Copernicus Sentinel-2.\nwindow.BEJ_BEACHES = " + json.dumps(OUT, ensure_ascii=False, separators=(',', ':')) + ';\n'
open(repo + '/data-beaches.js', 'w', encoding='utf-8', newline='\n').write(s); print(len(s), 'bytes')
