#!/usr/bin/env python3
"""Brunei's immigration posts: makes posts/<post>.js from the real buildings round each post (around.py) and the hand-made plan of the checkpoint itself (plans.py).
Usage: build_posts.py <data folder with game.json> <folder around.py wrote> <post> ...
Everything is checked against the game's own roads: nothing solid may stand on a road or within 0.4 m of it. Lengths in metres from the post's centre, x east, y south."""
import sys, os, json, math, re
import shapely
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polylabel
from shapely import affinity
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
from plans import PLANS
DATA, AROUND = sys.argv[1:3]; POSTS = json.load(open(HERE + '/posts.json')); GAME = json.load(open(DATA + '/game.json'))
def rect(x, y, w, d, a=0): return affinity.translate(affinity.rotate(box(-w / 2, -d / 2, w / 2, d / 2), a, origin=(0, 0), use_radians=True), x, y)
def polys(g): return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > 1]
bad = 0
for k in sys.argv[3:]:
    X0, Y0 = POSTS[k]['at']; PL = PLANS[k]; src = open(f'{AROUND}/places/{k}.js').read(); J = json.loads(src[src.index('.' + k + ' = ') + len(k) + 4:].rstrip().rstrip(';'))
    segs = [(LineString([(a - X0, b - Y0), (c - X0, d - Y0)]), w) for a, b, c, d, w, *_ in GAME[k]['s'] if math.hypot(a - c, b - d) > .05]
    tar = unary_union([l.buffer(w / 2) for l, w in segs]) if segs else Polygon(); solid = tar.buffer(.4)
    X = dict(can=[], box=[], booth=[], gate=[], sign=[], flag=[], lamp=[], paint=[], word=[], tree=[], fence=[], cone=[], deck=[], boat=[], sock=[], heli=[]); hits = []; own = []; extra_b = []
    def hit(x, y, w, d, a, what):
        global bad
        g = rect(x, y, w, d, a)
        if g.intersects(solid): bad += 1; print(f'  {k}: {what} at {x:.1f},{y:.1f} stands on a road (over by {solid.intersection(g).area:.1f} m2)'); return False
        hits.append([round(x * 10), round(y * 10), round(w * 10), round(d * 10), round(a * 1000)]); return True
    for it in PL['items']:
        t = it['t']
        if t == 'can':  # an open roof: its columns stand along the long edges, wherever there is no road
            p = Polygon(it['p']) if 'p' in it else rect(*it['r']); p = shapely.geometry.polygon.orient(p); cols = []; ins = p.buffer(-it.get('inset', 1.1), join_style=2); step = it.get('step', 7.5)
            for q in polys(ins):
                c = list(q.exterior.coords)
                for a, b in zip(c, c[1:]):
                    l = math.dist(a, b); n = max(1, round(l / step))
                    for i in range(n): s = i / n; cols.append((a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s))
            blocks = unary_union([solid.buffer(.45)] + [o.buffer(-.1) for o in own]) if own else solid.buffer(.45); w = it.get('col', .5); keep = []
            for c in cols:
                if blocks.contains(Point(c)) or any(math.dist(c, q) < 2.5 for q in keep): continue
                if hit(*c, w, w, 0, 'column'): keep.append(c)
            X['can'].append(dict(p=[round(v, 2) for c in list(p.exterior.coords)[:-1] for v in c], h=it['h'], th=it.get('th', .9), roof=it.get('roof', '#b9bcbd'), fas=it.get('fas', '#f4f1e8'), band=it.get('band'), hip=it.get('hip', 0), box=[round(v, 3) for v in it['r']] if 'r' in it else None, cols=[round(v, 2) for c in keep for v in c], cw=w, ccol=it.get('ccol', '#f2efe6')))
        elif t == 'bld':  # a building of the post, drawn like the others round it
            g = shapely.geometry.polygon.orient(Polygon(it['p']) if 'p' in it else rect(*it['r']))
            if g.intersects(solid): bad += 1; print(f'  {k}: building {it.get("n", "")} touches a road by {solid.intersection(g).area:.1f} m2'); continue
            own.append(g); extra_b.append((g, it))
        elif t == 'booth':
            x, y, a = it['at']; w, d = it.get('size', (2.6, 1.7))
            if hit(x, y, w, d, a, 'booth'): X['booth'].append([x, y, a, w, d, it.get('c', '#f4f1e8'), it.get('r', '#7c2f35')])
        elif t == 'lane':  # a booth, a raised barrier and a stop line at one side of a road: found from the road itself
            P = Point(it['at']); l, w = min(segs, key=lambda s: s[0].distance(P)); s = l.project(P); q = l.interpolate(s); (ax, ay), (bx, by) = l.coords[0], l.coords[-1]; L = l.length; ux, uy = (bx - ax) / L, (by - ay) / L
            side = 1 if (P.x - q.x) * -uy + (P.y - q.y) * ux > 0 else -1; nx, ny = -uy * side, ux * side; a = math.atan2(uy, ux); bw, bd = it.get('size', (3., 1.7)); o = w / 2 + .75 + bd / 2; bx0, by0 = q.x + nx * o, q.y + ny * o
            if hit(bx0, by0, bw, bd, a, 'booth'): X['booth'].append([round(bx0, 2), round(by0, 2), round(a, 3), bw, bd, it.get('c', '#f4f1e8'), it.get('r', '#7c2f35')])
            f = it.get('fwd', 1); gx, gy = q.x + ux * 3.2 * f + nx * (w / 2 + .75), q.y + uy * 3.2 * f + ny * (w / 2 + .75)
            if hit(gx, gy, .45, .45, a, 'barrier'): X['gate'].append([round(gx, 2), round(gy, 2), round(math.atan2(-ny, -nx), 3), round(min(w * .85, 5.5), 1), it.get('up', 1.25)])
            if it.get('stop', 1): c, e = q.x + ux * 1.2 * f, q.y + uy * 1.2 * f; h = w / 2 - .5; X['paint'].append([[round(v, 2) for v in (c + nx * h - ux * .2, e + ny * h - uy * .2, c - nx * h - ux * .2, e - ny * h - uy * .2, c - nx * h + ux * .2, e - ny * h + uy * .2, c + nx * h + ux * .2, e + ny * h + uy * .2)], '#f2f2ec'])
        elif t == 'word':  # letters painted on the road, read by a driver heading along a
            P = Point(it['at']); l, w = min(segs, key=lambda s: s[0].distance(P)); q = l.interpolate(l.project(P)); (ax, ay), (bx, by) = l.coords[0], l.coords[-1]; a = math.atan2(by - ay, bx - ax)
            if it.get('rev'): a += math.pi
            X['word'].append([round(q.x, 2), round(q.y, 2), round(a, 3), it['s'], round(min(w * .62, 6), 1), it.get('len', 4.)])
        elif t == 'sign':
            x, y, a = it['at']; w, h, y0 = it['size'][0], it['size'][1], it['y']; legs = it.get('legs')
            if legs:
                ok = all([hit(x + math.cos(a) * s * w * .42, y + math.sin(a) * s * w * .42, .25, .25, a, 'sign leg') for s in ((-1, 1) if legs == 2 else (0,))])
                if not ok: continue
            X['sign'].append(dict(at=[x, y, round(a, 3)], w=w, h=h, y=y0, s=it['s'], bg=it.get('bg', '#0b5d3b'), fg=it.get('fg', '#ffffff'), legs=legs or 0, two=1 if it.get('two') else 0, back=it.get('back')))
        elif t == 'flag':
            if hit(*it['at'], .2, .2, 0, 'flag pole'): X['flag'].append([*it['at'], it.get('h', 9)])
        elif t == 'lamp':
            if hit(it['at'][0], it['at'][1], .25, .25, 0, 'lamp'): X['lamp'].append(list(it['at']))
        elif t == 'tree':
            for x, y in it['at']:
                if Point(x, y).distance(tar) > 1.6: X['tree'].append([x, y, it.get('k', 1), it.get('s', 1.)])
        elif t == 'cones':
            (x, y), (x2, y2), n = it['a'], it['b'], it['n']; X['cone'] += [[round(x + (x2 - x) * i / max(1, n - 1), 2), round(y + (y2 - y) * i / max(1, n - 1), 2)] for i in range(n)]
        elif t == 'fence':
            for a, b in zip(it['p'], it['p'][1:]): l = math.dist(a, b); hit((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, l, .15, math.atan2(b[1] - a[1], b[0] - a[0]), 'fence')
            X['fence'].append([[v for q in it['p'] for v in q], it.get('h', 2.1), it.get('c', '#8d9297')])
        elif t == 'paint': X['paint'].append([[v for q in it['p'] for v in q], it.get('c', '#f2f2ec')])
        elif t in ('deck', 'boat', 'sock', 'heli'): X[t].append(it['v'])
        else: raise SystemExit(f'unknown item {t}')
    # the post's own buildings join the ones round it; whatever they overlap goes
    KS = dict(plain=0, house=1, shop=2, mall=3, office=4, flats=5, school=6, canopy=8, shed=9); ub = unary_union(own + [Polygon(list(zip(c['p'][::2], c['p'][1::2]))) for c in X['can']]) if own or X['can'] else Polygon()
    B, H = [], []
    for b in J['b']:
        p = Polygon([(b['p'][i] / 10, b['p'][i + 1] / 10) for i in range(0, len(b['p']), 2)])
        if p.buffer(0).intersection(ub).area > .15 * p.area or any(p.distance(Point(q)) < 1 for q in PL.get('drop', [])): continue
        if b['k'] == 2: b['k'] = 4 if k == 'airport_t' or p.area < 700 else 9  # the builder guesses 'shop row' for an unnamed long block; beside a post that is an office or a store
        for q in PL.get('looks', []):
            if p.distance(Point(q['near'])) < .5: b.update({f: v for f, v in q.items() if f != 'near'})
        x0, n = b['x']; b['x'] = [len(H), n]; H += J['hit'][x0:x0 + n]; B.append(b)
    ring = lambda g: [round(v * 10) for c in list(g.exterior.coords)[:-1] for v in c]
    for g, it in extra_b:
        m = g.minimum_rotated_rectangle; c = list(m.exterior.coords); i = max((0, 1), key=lambda i: math.dist(c[i], c[i + 1])); a = math.atan2(c[i + 1][1] - c[i][1], c[i + 1][0] - c[i][0]); L = math.dist(c[i], c[i + 1]); o = m.centroid
        e = dict(p=ring(g), k=KS[it.get('k', 'office')], h=round(it['h'] * 10), f=it.get('f', max(1, round(it['h'] / 3.6))), x=[len(H), 1], w=it.get('wall', '#f1ead8'), r=it.get('roof', '#8a5a52'))
        for f in ('band', 'roofType', 'sign', 'look'):
            if f in it: e[f] = it[f]
        H.append([round(o.x * 10), round(o.y * 10), round(L * 10), round(g.area / L * 10), round(a * 1000)]); B.append(e)
    # paved ground: what the map has, and the checkpoint's own yard; never on a road or in a building
    own_u = unary_union([o.buffer(-.4) for o in own]) if own else Polygon(); yard = [Polygon(q) for q in PL.get('yard', [])] + [rect(*q) for q in PL.get('yardr', [])]
    old = [Polygon([(r[i] / 10, r[i + 1] / 10) for i in range(0, len(r), 2)] , [[(q[i] / 10, q[i + 1] / 10) for i in range(0, len(q), 2)] for q in rs]).buffer(0) for r, *rs in J['pave']]
    pv = unary_union(old + yard).difference(tar.buffer(-.25)).difference(own_u); pv = pv.buffer(-.3).buffer(.3).simplify(.2)
    J['pave'] = [[ring(q)] + [[round(v * 10) for c in list(i.coords)[:-1] for v in c] for i in q.interiors if Polygon(i).area > 3] for q in polys(pv) if q.area > 12]
    block = unary_union([ub.buffer(.3), tar] + [rect(h[0] / 10, h[1] / 10, h[2] / 10, h[3] / 10, h[4] / 1000).buffer(.3) for h in hits]); by = []
    for i in range(0, len(J['bays']), 4):
        l = LineString([(J['bays'][i] / 10, J['bays'][i + 1] / 10), (J['bays'][i + 2] / 10, J['bays'][i + 3] / 10)])
        if not l.intersects(block): by += J['bays'][i:i + 4]
    for x, y, a, n, w in PL.get('bays', []):  # a row of n bays starting at x,y and running along a, each 2.5 m wide and w deep
        for i in range(n + 1): p, q = (x + math.cos(a) * 2.5 * i, y + math.sin(a) * 2.5 * i), (x + math.cos(a) * 2.5 * i - math.sin(a) * w, y + math.sin(a) * 2.5 * i + math.cos(a) * w); by += [round(v * 10) for v in (*p, *q)]
    J.update(b=B, hit=H + hits, bays=by, c=[X0, Y0], r=POSTS[k]['r'], pack=POSTS[k]['pack'])
    X = {f: v for f, v in X.items() if v}; X['name'] = POSTS[k]['name']
    open(f'{ROOT}/posts/{k}.js', 'w').write("// One of Brunei's immigration posts and the buildings round it, made by tools/posts/build_posts.py. Outlines (c) OpenStreetMap contributors, Google Open Buildings and Microsoft ML Buildings by way of Overture Maps, ODbL 1.0.\n// Heights: Google Open Buildings 2.5D Temporal (2023), ODbL 1.0. Roof colours: contains modified Copernicus Sentinel data 2024-2026. Holds no roads.\n"
        + f"(window.BEJ_PLACES = window.BEJ_PLACES || {{}}).post_{k} = " + json.dumps(J, separators=(',', ':'), ensure_ascii=False) + f";\n(window.BEJ_POSTS = window.BEJ_POSTS || {{}}).{k} = " + json.dumps(X, separators=(',', ':'), ensure_ascii=False) + ';\n')
    print(k, 'buildings', len(B), 'boxes', len(H), 'solid extras', len(hits), 'roofs', len(X.get('can', [])), 'signs', len(X.get('sign', [])), 'size', os.path.getsize(f'{ROOT}/posts/{k}.js'))
print('on a road:', bad)
