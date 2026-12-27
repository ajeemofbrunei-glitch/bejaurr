"""The buildings that people drew on OpenStreetMap and the game still lacks -> houses/<pack>-more.bin (same form as houses/<pack>.bin, 10 bytes a box).
   python3 build_more_houses.py <repo> <building.parquet from Overture> <game.json from dump.mjs, houses on> <camps.geojson> <brunei districts.geojson> [report.csv]
Real: position and outline (one to nine boxes), floors where the map has them. Estimates: other floors (by size and kind), roof colours (drawn from the colours of the houses already in the game).
Left out: outside Brunei, army camps, police, prison and palace grounds, water-only shelters, anything the game already draws, anything more than half on a road. Roads are never moved.
Machine-made outlines (Google, Microsoft) are not used here, because nobody checked them by eye."""
import sys, json, math, struct, collections, csv, re, os, random, numpy as np, shapely, pyarrow.parquet as pq
from shapely.affinity import rotate
from shapely.geometry import shape
REPO, OV, GAME, CAMPS, DIST = sys.argv[1:6]; REP = sys.argv[6] if len(sys.argv) > 6 else None; SET = 2.5; KX = 111320 * math.cos(math.radians(4.605)); KY = 110574; rnd = random.Random(7)
tr = lambda g: shapely.transform(g, lambda a: np.column_stack(((a[:, 0] - 114.3175) * KX, -(a[:, 1] - 4.605) * KY)))
geo = lambda f: [shapely.make_valid(tr(shape(q['geometry']))) for q in json.load(open(f))['features']]
BN = shapely.unary_union(geo(DIST)); shapely.prepare(BN); CG = [g for g in geo(CAMPS) if g.geom_type != 'Point']; CA = shapely.unary_union([g.buffer(60) for g in CG]); C1 = shapely.unary_union([g.buffer(4) for g in CG]); shapely.prepare(CA); shapely.prepare(C1)  # beside a camp only a building with a public name of its own
NOT = re.compile(r'\b(istana|penjara|prison|tentera|army|navy|garrison|garison|camp|kem|kemp|gurkha|polis|police|rejimen|askar)\b', re.I)
gm = json.load(open(GAME)); S = np.array(gm['s']); roads = shapely.linestrings(S[:, :4].reshape(-1, 2, 2)); RT = shapely.STRtree(roads); RW = S[:, 4] / 2 + SET
def box(x, y, w, d, a): c, s = math.cos(a), math.sin(a); return shapely.Polygon([(x + u * w / 2 * c - v * d / 2 * s, y + u * w / 2 * s + v * d / 2 * c) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
old = [box(*b[:5]) for b in gm['b']]; OT = shapely.STRtree(old)
def area(x, y): return 'temburong' if x >= 75800 and y > -35700 else 'kb' if x < -4200 else 'seria' if x < 11000 else 'tutong' if x < 50000 else 'jerudong' if x < 63000 else 'bandar'
def rects(g, most):
    q = np.array(shapely.minimum_rotated_rectangle(g).exterior.coords); e = q[1] - q[0]; f = q[2] - q[1]; e = f if np.hypot(*e) < np.hypot(*f) else e; a = math.atan2(e[1], e[0]) % math.pi
    c = g.centroid; l = rotate(g, -a, origin=c, use_radians=True); x0, y0, x1, y1 = l.bounds; w, d = x1 - x0, y1 - y0; L = []
    if g.area / max(w * d, 1) > .84 or min(w, d) < 5: L = [(x0, y0, x1, y1)]
    else:
        st = .5 if max(w, d) < 45 else 1 if max(w, d) < 120 else 2; nx, ny = max(1, round(w / st)), max(1, round(d / st)); X, Y = np.meshgrid(x0 + (np.arange(nx) + .5) * w / nx, y0 + (np.arange(ny) + .5) * d / ny); M = shapely.contains_xy(l, X, Y); tot = M.sum()
        while len(L) < most:
            hh = np.zeros(nx, int); best = (0,)
            for j in range(ny):
                hh = np.where(M[j], hh + 1, 0); stk = []
                for i in range(nx + 1):
                    v = hh[i] if i < nx else 0; k = i
                    while stk and stk[-1][1] >= v:
                        k, v2 = stk.pop()
                        if v2 * (i - k) > best[0]: best = (v2 * (i - k), k, i, j - v2 + 1, j + 1)
                    stk.append((k, v))
            n, *r = best
            if n * st * st < 9 or n < (.07 if most < 6 else .03) * tot: break
            i0, i1, j0, j1 = r; M[j0:j1, i0:i1] = False; bx = (x0 + i0 * w / nx, y0 + j0 * d / ny, x0 + i1 * w / nx, y0 + j1 * d / ny)
            if min(bx[2] - bx[0], bx[3] - bx[1]) >= 2: L.append(bx)
    ca, sa = math.cos(a), math.sin(a); o = []
    for q in L: u, v = (q[0] + q[2]) / 2 - c.x, (q[1] + q[3]) / 2 - c.y; o.append([c.x + u * ca - v * sa, c.y + u * sa + v * ca, q[2] - q[0], q[3] - q[1], a])
    return o
# roof colours seen on the houses that the game already has, by area
RC = collections.defaultdict(list)
for k in ('seria', 'kb', 'tutong', 'jerudong', 'bandar', 'temburong'):
    b = open(f'{REPO}/houses/{k}.bin', 'rb').read(); n = struct.unpack('<H', b[4:6])[0]; o = 8 + n * 8
    while o < len(b): q = b[o:o + 10]; o += 10; q[4] and not q[7] >> 4 and RC[k].append((q[8], q[9] >> 4))
t = pq.read_table(OV, columns=['id', 'names', 'sources', 'num_floors', 'subtype', 'class', 'geometry', 'is_underground']); R = t.select([c for c in t.column_names if c != 'geometry']).to_pylist(); G = tr(shapely.from_wkb(t['geometry'].to_numpy(zero_copy_only=False))); ar = shapely.area(G); c = shapely.centroid(G); C0 = np.nonzero(shapely.contains(BN, c) & (ar >= 30))[0]
d = np.full(len(c), 1e9); i, dd = RT.query_nearest(c, max_distance=150, return_distance=True, all_matches=False); d[i[0]] = dd
why = collections.Counter(); row = []; rep = []; seen = []; order = sorted((i for i in C0 if R[i]['sources'][0]['dataset'] == 'OpenStreetMap'), key=lambda i: -ar[i]); GT = shapely.STRtree(G); state = np.zeros(len(R), bool)
for i in order:
    r, g = R[i], G[i]; nm = (r['names'] or {}).get('primary') or '' if r['names'] else ''; g = g if g.is_valid else g.buffer(0); g = max(getattr(g, 'geoms', [g]), key=lambda q: q.area); A0 = g.area; n = None; kc = r['class'] or ''
    if r['is_underground']: n = 'underground'
    elif NOT.search(nm) or (C1 if nm else CA).intersects(g): n = 'camp, police, prison or palace'
    elif d[i] > 150 and A0 < 1500: n = 'more than 150 m from a road'
    elif kc in ('stadium', 'grandstand'): n = 'a stadium: plain blocks would not look like one'
    elif kc in ('carport', 'roof', 'shed', 'parking') and (A0 < 40 or kc == 'roof'): n = 'open shelter'
    if not n and any(state[j] and G[j].is_valid and G[j].intersection(g).area > .15 * A0 for j in GT.query(g)): n = 'mapped twice'
    if not n:
        o = [old[j] for j in OT.query(g, predicate='intersects')]
        if o:
            u = shapely.union_all(o)
            if u.intersection(g).area > .12 * A0: n = 'already in the game'
            else: g = g.difference(u.buffer(.3))
    if not n:
        cut = [roads[j].buffer(RW[j]) for j in RT.query(g.buffer(16)) if roads[j].distance(g) < RW[j]]
        if cut: g = g.difference(shapely.union_all(cut))
        g = max(getattr(g, 'geoms', [g]), key=lambda q: q.area) if not g.is_empty else g
        if g.area < max(18, .5 * A0): n = 'on a road in the game'
    if n: why[n] += 1; A0 > 1500 and rep.append((nm, kc, round(c[i].x), round(c[i].y), round(A0), n)); continue
    sub = r['subtype'] or ''; kind = 2 if sub == 'education' or kc in ('school', 'kindergarten') else 1 if A0 > 900 or sub in ('commercial', 'civic', 'medical', 'industrial', 'service') or kc == 'apartments' and A0 > 500 else 0
    if kind and A0 > 2500: kind = 3  # big: a flat roof, so that the pieces read as one building
    fl = int(min(7, r['num_floors'] or (1 if A0 < 110 or kc in ('garage', 'shed', 'industrial', 'warehouse', 'farm_auxiliary') else 2))); L = []
    for b in rects(g, 9 if A0 > 1500 else 5):
        p = box(*b)
        for _ in range(12):
            if not any(roads[j].distance(p) < RW[j] - .2 for j in RT.query(p.buffer(16))): break
            b = b[:2] + [b[2] * .93, b[3] * .93, b[4]]; p = box(*b)
        else: continue
        if min(b[2], b[3]) >= 2: L.append(b)
    if not L: why['on a road in the game'] += 1; continue
    state[i] = True; why['kept'] += 1; why['kept, floors from the map'] += bool(r['num_floors']); q = rnd.choice(RC[area(c[i].x, c[i].y)]); seed = (q[0], q[1] << 4 | int(i) * 37 % 16); A0 > 1500 and rep.append((nm, kc, round(c[i].x), round(c[i].y), round(A0), f'added, {len(L)} boxes'))
    if kind == 3: seed = (rnd.choice((0xbb, 0xcc, 0xaa)), 0xb0 | seed[1] & 15)
    for b in L: row.append((b, kind, fl, seed))
C = 512; P = collections.defaultdict(lambda: collections.defaultdict(list))
for (x, y, w, dp, a), kind, fl, seed in row:
    pa, pb = max(1, math.ceil(w / 63)), max(1, math.ceil(dp / 63)); cc, s = math.cos(a), math.sin(a)
    for m in range(pa):
        for n in range(pb): u, v = (m + .5) * w / pa - w / 2, (n + .5) * dp / pb - dp / 2; X, Y = x + u * cc - v * s, y + u * s + v * cc; k = (math.floor(X / C), math.floor(Y / C)); P[area(X, Y)][k].append(struct.pack('<HHBBBBBB', int((X - k[0] * C) * 128) & 65535, int((Y - k[1] * C) * 128) & 65535, max(8, min(255, round(w / pa * 4))), max(8, min(255, round(dp / pb * 4))), round(a / math.pi * 256) & 255, fl | kind << 4, *seed))
tot = 0
for k, cells in P.items():
    head = struct.pack('<4sHH', b'BJH1', len(cells), C); body = b''
    for (i, j), L in sorted(cells.items()): head += struct.pack('<hhHH', i, j, len(L), 0); body += b''.join(L); tot += len(L)
    open(f'{REPO}/houses/{k}-more.bin', 'wb').write(head + body); print(k, sum(map(len, cells.values())), 'boxes', len(head + body), 'bytes')
print(dict(why), 'boxes', tot)
if REP: w = csv.writer(open(REP, 'w', encoding='utf-8', newline='')); w.writerow(['name', 'class on the map', 'x', 'y', 'outline m2', 'result']); w.writerows(sorted(rep, key=lambda r: -r[4]))
