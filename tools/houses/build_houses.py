"""Real mapped houses of the housing areas -> houses/<pack>.bin (10 bytes a box). Run after heights.py, from a folder with data/cand.pkl and data/game.json.
   python3 build_houses.py <repo>
Nothing is invented: every box is an outline from OpenStreetMap, Google Open Buildings or Microsoft, cut clear of the game's roads and of the buildings the game already has."""
import sys, json, pickle, math, os, struct, collections, csv, numpy as np, shapely
from shapely.affinity import rotate
REPO = sys.argv[1]; SET = 2.5  # metres kept free beside every road
R, G, H, PR, AREAS, U = pickle.load(open('data/cand.pkl', 'rb')); gm = json.load(open('data/game.json'))
S = np.array(gm['s']); roads = shapely.linestrings(S[:, :4].reshape(-1, 2, 2)); RT = shapely.STRtree(roads); RW = S[:, 4] / 2 + SET
def box(x, y, w, d, a): c, s = math.cos(a), math.sin(a); return shapely.Polygon([(x + u * w / 2 * c - v * d / 2 * s, y + u * w / 2 * s + v * d / 2 * c) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
old = [box(*b[:5]) for b in gm['b']]; OT = shapely.STRtree(old)
def area(x, y): return 'temburong' if x >= 75800 and y > -35700 else 'kb' if x < -4200 else 'seria' if x < 11000 else 'tutong' if x < 50000 else 'jerudong' if x < 63000 else 'bandar'
def frame(g):
    q = np.array(shapely.minimum_rotated_rectangle(g).exterior.coords); e = q[1] - q[0]; f = q[2] - q[1]
    if np.hypot(*e) < np.hypot(*f): e = f
    return math.atan2(e[1], e[0]) % math.pi
def rects(g):
    """one box for a plain house; an L, T or U shape becomes up to five boxes that fill it"""
    a = frame(g); c = g.centroid; l = rotate(g, -a, origin=c, use_radians=True); x0, y0, x1, y1 = l.bounds; w, d = x1 - x0, y1 - y0; fill = g.area / max(w * d, 1)
    if fill > .84 or min(w, d) < 5: L = [(x0, y0, x1, y1)]
    else:
        st = .5 if max(w, d) < 45 else 1; nx, ny = max(1, round(w / st)), max(1, round(d / st)); X, Y = np.meshgrid(x0 + (np.arange(nx) + .5) * w / nx, y0 + (np.arange(ny) + .5) * d / ny); M = shapely.contains_xy(l, X, Y); L = []; tot = M.sum()
        while len(L) < 5:
            hh = np.zeros(nx, int); best = (0,)
            for j in range(ny):
                hh = np.where(M[j], hh + 1, 0); stk = []
                for i in range(nx + 1):
                    v = hh[i] if i < nx else 0; k = i
                    while stk and stk[-1][1] >= v:
                        k, v2 = stk.pop()
                        if v2 * (i - k) > best[0]: best = (v2 * (i - k), k, i, j - v2 + 1, j + 1)
                    stk.append((k, v))
            n, *q = best
            if n * st * st < 9 or n < .07 * tot: break
            i0, i1, j0, j1 = q; M[j0:j1, i0:i1] = False; bx = (x0 + i0 * w / nx, y0 + j0 * d / ny, x0 + i1 * w / nx, y0 + j1 * d / ny)
            if min(bx[2] - bx[0], bx[3] - bx[1]) >= 2: L.append(bx)
    ca, sa = math.cos(a), math.sin(a); out = []
    for q in L: u, v = (q[0] + q[2]) / 2 - c.x, (q[1] + q[3]) / 2 - c.y; out.append([c.x + u * ca - v * sa, c.y + u * sa + v * ca, q[2] - q[0], q[3] - q[1], a])
    return out
why = collections.Counter(); row = []; done = []; order = sorted(range(len(R)), key=lambda i: (R[i]['sources'][0]['dataset'] != 'OpenStreetMap', -G[i].area)); GT = shapely.STRtree(G); state = np.zeros(len(R), int)
# the game's older plain boxes (drawn round the outline, often a long terrace as one shop block) give way where the real outlines cover them
good = [i for i in order if R[i]['sources'][0]['dataset'] == 'OpenStreetMap' or (G[i].area >= 40 and H[i] >= 2.5)]; GT2 = shapely.STRtree([G[i].buffer(0) for i in good]); gone = set()
for j, o in enumerate(old):
    if gm['b'][j][5]: continue
    q = [GT2.geometries[k] for k in GT2.query(o, predicate='intersects')]
    if q and shapely.union_all(q).intersection(o).area > .5 * o.area: gone.add(j)
print('older boxes that give way', len(gone))
for i in order:
    r, g, h = R[i], G[i], H[i]; osm = r['sources'][0]['dataset'] == 'OpenStreetMap'; g = g if g.is_valid else g.buffer(0); g = max(getattr(g, 'geoms', [g]), key=lambda q: q.area); A0 = g.area; n = None
    if not osm and (A0 < 40 or not h >= 2.5): n = 'machine outline, small or nothing standing there in 2023'
    elif r['class'] in ('carport', 'roof', 'shed') and A0 < 40: n = 'small shelter'
    if not n:
        for j in GT.query(g):
            if state[j] == 1 and G[j].is_valid and G[j].intersection(g).area > .15 * A0: n = 'mapped twice'; break
    if not n:
        o = [old[j] for j in OT.query(g, predicate='intersects') if j not in gone]
        if o and shapely.union_all(o).intersection(g).area > .12 * A0: n = 'already in the game'
        elif o: g = g.difference(shapely.union_all(o).buffer(.3))
    if not n:
        cut = [roads[j].buffer(RW[j], cap_style='flat' if 0 else 'round') for j in RT.query(g.buffer(12)) if roads[j].distance(g) < RW[j]]
        if cut: g = g.difference(shapely.union_all(cut))
        g = max(getattr(g, 'geoms', [g]), key=lambda q: q.area) if not g.is_empty else g
        if g.area < max(18, .5 * A0): n = 'on a road in the game'
    if n: why[n] += 1; continue
    kc = r['class'] or ''; sub = r['subtype'] or ''; kind = 2 if sub == 'education' or kc in ('school', 'kindergarten') else 1 if A0 > 900 or sub in ('commercial', 'civic', 'medical', 'industrial', 'service') or kc == 'apartments' and A0 > 500 else 0
    fl = r['num_floors'] or (1 if not h >= 5.6 else 2 if h < 9.2 else max(3, round((h - .8) / 3.1))); fl = int(min(7, fl)); L = []
    for b in rects(g):
        p = box(*b)
        for _ in range(12):  # a box can stick out of a cut outline: shrink it until it is clear
            if not any(roads[j].distance(p) < RW[j] - .2 for j in RT.query(p.buffer(12))): break
            b = b[:2] + [b[2] * .93, b[3] * .93, b[4]]; p = box(*b)
        else: continue
        if min(b[2], b[3]) >= 2: L.append(b)
    if not L: why['on a road in the game'] += 1; continue
    state[i] = 1; why['kept'] += 1; why['kept, ' + r['sources'][0]['dataset']] += 1; why['floors %d' % fl] += 1; seed = i * 37 % 251
    for q, b in enumerate(L): row.append((b, kind, fl, seed, i))
C = 512  # squares of 512 m; in each: x, y in 1/128 m, sides in 1/4 m, angle in 180/256 degrees, floors and kind, colour, and 1 = 'an older box of the game stands here and gives way'
P = collections.defaultdict(lambda: collections.defaultdict(list))
for b, kind, fl, seed, i in row:
    big = max(b[2], b[3])
    x, y, w, d, a = b
    parts = max(1, math.ceil(w / 63)); parts2 = max(1, math.ceil(d / 63)); c, s = math.cos(a), math.sin(a)
    for m in range(parts):
        for n in range(parts2):
            u, v = (m + .5) * w / parts - w / 2, (n + .5) * d / parts2 - d / 2; X, Y = x + u * c - v * s, y + u * s + v * c; k = (math.floor(X / C), math.floor(Y / C))
            P[area(X, Y)][k].append(struct.pack('<HHBBBBBB', int((X - k[0] * C) * 128) & 65535, int((Y - k[1] * C) * 128) & 65535, max(8, min(255, round(w / parts * 4))), max(8, min(255, round(d / parts2 * 4))), round(a / math.pi * 256) & 255, fl | kind << 4, seed, 0))
for j in gone:
    X, Y = gm['b'][j][:2]; k = (math.floor(X / C), math.floor(Y / C)); P[area(X, Y)][k].append(struct.pack('<HHBBBBBB', int((X - k[0] * C) * 128) & 65535, int((Y - k[1] * C) * 128) & 65535, 0, 0, 0, 0, 0, 1))
os.makedirs(REPO + '/houses', exist_ok=True); tot = 0
for k, cells in P.items():
    head = struct.pack('<4sHH', b'BJH1', len(cells), C); body = b''
    for (i, j), L in sorted(cells.items()): head += struct.pack('<hhHH', i, j, len(L), 0); body += b''.join(L); tot += len(L)
    open(f'{REPO}/houses/{k}.bin', 'wb').write(head + body); print(k, sum(map(len, cells.values())), 'boxes', len(head + body), 'bytes')
print(dict(why)); print('boxes', tot)
pickle.dump((state, row), open('data/built.pkl', 'wb'))
