"""Miri, step 5: posts/icqs.js, mytoll.js, emartr.js and emartt.js, with tools/posts/build_posts.py (roads kept clear, nothing solid on a lane) and the plans in plans_miri.py.
   python3 build_sites.py <scratch folder>   (needs data/cand.pkl, h.npy, roof.npy and game.json there, from cand_miri.py and houses_miri.py)
A 'st' item is a stop of border-game.js: a booth on the driver's side, a stop line and a barrier that the game moves."""
import sys, os, json, math, pickle, numpy as np, shapely, shapely.affinity
from shapely.ops import unary_union
from shapely.geometry import Point, Polygon, LineString
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [HERE, ROOT + '/tools/posts', ROOT + '/tools/places']
import plans_miri as M; W = os.path.abspath(sys.argv[1]); R, G, _, _ = pickle.load(open(W + '/data/cand.pkl', 'rb')); H = np.load(W + '/data/h.npy'); RF = np.load(W + '/data/roof.npy'); gm = json.load(open(W + '/data/game.json'))
src = open(ROOT + '/tools/places/build_places.py').read(); ns = dict(np=np, shapely=shapely, math=math, affinity=shapely.affinity); exec(src[src.index('def boxes_in'):src.index('def storey_height')], ns)
def fill(g, road): return [[round(x * 10), round(y * 10), round(w * 10), round(d * 10), round(a * 1000)] for x, y, w, d, a in ns['boxes_in'](g.buffer(-.15, join_style=2), 9, road)]  # turned boxes that fill an outline: what stops a car
T = shapely.STRtree(G); os.makedirs(W + '/around/places', exist_ok=True); game = {}
for k, S in M.SITES.items():
    X0, Y0 = S['at']; loc = lambda g: shapely.transform(g, lambda a: a - [X0, Y0]); C = Point(X0, Y0); game[k] = dict(s=[q for q in gm['s'] if LineString([q[:2], q[2:4]]).distance(C) < S['r'] + 40])
    road = unary_union([LineString([(a - X0, b - Y0), (c - X0, d - Y0)]).buffer(w / 2 + 1.2) for a, b, c, d, w in game[k]['s']]); used = set()
    def of(p):
        i = min(T.query(Point(p[0] + X0, p[1] + Y0).buffer(40)), key=lambda i: (G[i].distance(Point(p[0] + X0, p[1] + Y0)), G[i].centroid.distance(Point(p[0] + X0, p[1] + Y0)))); used.add(i); return loc(G[i])
    for it in M.PLANS[k]['items']:
        if 'of' in it:
            g = of(it.pop('of'))
            for q in it.pop('minus', []): g = g.difference(of(q).buffer(.05))
            if it['t'] == 'bld': g = g.difference(road)
            g = max(getattr(g, 'geoms', [g]), key=lambda q: q.area); it['p'] = [(round(a, 2), round(b, 2)) for a, b in list(g.simplify(.1).exterior.coords)[:-1]]
    B, HB, done = [], [], []
    for i in sorted(T.query(C.buffer(S['r'] - 8)), key=lambda i: (R[i]['sources'][0]['dataset'] != 'OpenStreetMap', -G[i].area)):
        r, h = R[i], H[i]; osm = r['sources'][0]['dataset'] == 'OpenStreetMap'
        if i in used or G[i].centroid.distance(C) > S['r'] - 8 or not osm and not h >= 2.5: continue
        g = loc(G[i]).buffer(0); A = g.area; g = g.difference(unary_union([road] + done)); g = max(getattr(g, 'geoms', [g]), key=lambda q: q.area) if not g.is_empty else g
        if g.area < max(16, .5 * A): continue
        done.append(g.buffer(.1)); fl = int(r['num_floors'] or (1 if not h >= 5.6 else 2 if h < 9.2 else round((h - .8) / 3.1))); c = r['class'] or ''; kind = 8 if c == 'roof' else 5 if c in ('apartments',) else 2 if r['subtype'] in ('commercial',) and fl > 1 else 9 if c in ('warehouse', 'industrial') or r['subtype'] == 'industrial' else 1 if A < 420 else 4 if fl > 1 else 0
        bx = fill(g, road); col = RF[i] if np.isfinite(RF[i][0]) else [150, 150, 148]
        B.append(dict(p=[round(v * 10) for p in list(shapely.geometry.polygon.orient(g.simplify(.15)).exterior.coords)[:-1] for v in p], k=kind, h=round((3.6 if kind == 8 else fl * (3.1 if kind == 1 else 3.5) + .3) * 10), f=fl, r='#%02x%02x%02x' % tuple(int(v) for v in col), x=[len(HB), len(bx)])); HB += bx
    open(f'{W}/around/places/{k}.js', 'w').write(f'x.{k} = ' + json.dumps(dict(b=B, hit=HB, pave=[], bays=[])) + ';\n')
json.dump(game, open(W + '/around/game.json', 'w'))
s = open(ROOT + '/tools/posts/build_posts.py').read()
ST = """        elif t == 'emart': X.setdefault('emart', []).append(it['v'])
        elif t == 'st':
            P = Point(it['at']); l, w = min(segs, key=lambda s: s[0].distance(P)); q = l.interpolate(l.project(P)); (ax, ay), (bx, by) = l.coords[0], l.coords[-1]; L = l.length; ux, uy = (bx - ax) / L, (by - ay) / L; nx, ny = -uy, ux; a = math.atan2(uy, ux); bw, bd = it['size']; o = w / 2 + it.get('gap', .7) + bd / 2; X.setdefault('st', [])
            if hit(q.x + nx * o, q.y + ny * o, bw, bd, a, 'booth'): X['booth'].append([round(q.x + nx * o, 2), round(q.y + ny * o, 2), round(a, 3), bw, bd, '#f4f1e8', '#1c4f8f'])
            f, h = 2.7, w / 2 - .4; c, e = q.x + ux * f, q.y + uy * f; X['paint'].append([[round(v, 2) for v in (c + nx * h - ux * .2, e + ny * h - uy * .2, c - nx * h - ux * .2, e - ny * h - uy * .2, c - nx * h + ux * .2, e - ny * h + uy * .2, c + nx * h + ux * .2, e + ny * h + uy * .2)], '#f2f2ec'])
            gx, gy = q.x + ux * 4.2 + nx * (w / 2 + max(.7, it.get('gap', 0) + .1)), q.y + uy * 4.2 + ny * (w / 2 + max(.7, it.get('gap', 0) + .1)); hit(gx, gy, .4, .4, a, 'barrier'); X['st'].append([it['id'], it['what'], round(c, 2), round(e, 2), round(a, 3), w, [[round(gx, 2), round(gy, 2), round(math.atan2(-ny, -nx), 3), round(w * .93, 1)]]])
"""
for a, b in (("hip=it.get('hip', 0),", "hip=it.get('hip', 0), dark=it.get('dark', 0),"), ("from plans import PLANS", "from plans_miri import PLANS, SITES"), ("json.load(open(HERE + '/posts.json'))", "SITES"), ("        elif t == 'word':", ST + "        elif t == 'word':"), ("X['flag'].append([*it['at'], it.get('h', 9)])", "X['flag'].append([*it['at'], it.get('h', 9), it.get('kind', '')])"),
             ("        if b['k'] == 2: b['k'] =", "        if 0: b['k'] ="), ("One of Brunei's immigration posts and the buildings round it, made by tools/posts/build_posts.py.", "A place in Miri and the buildings round it, made by tools/miri/build_sites.py.")): assert a in s, a; s = s.replace(a, b)
a, b = s.index("        m = g.minimum_rotated_rectangle; c = list"), s.index("        e = dict(p=ring(g)"); s = s[:a] + "        bx = FILL(g, tar.buffer(.5))\n" + s[b:]
a, b = s.index("        H.append([round(o.x * 10)"), s.index("B.append(e)"); s = s[:a] + "        H += bx; " + s[b:]; s = s.replace("x=[len(H), 1], w=it.get('wall'", "x=[len(H), len(bx)], w=it.get('wall'")
sys.argv = ['build_posts.py', W + '/around', W + '/around', *M.SITES]; exec(compile(s, 'build_posts', 'exec'), {'FILL': fill, '__name__': '__main__', '__file__': ROOT + '/tools/posts/build_posts.py'})
