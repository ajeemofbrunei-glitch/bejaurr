"""The houses missing at RPN Meragang -> houses/meragang.bin (same form as the other files there, 10 bytes a box).
   python3 houses.py <repo> <ov folder> <game.json> <work folder>
<ov folder>: building.parquet and land_use.parquet of Overture Maps 2026-12-16.0 for longitude 114.97 to 115.13, latitude 4.96 to 5.08.
<game.json>: roads and boxes printed out of the running game with ?meragang=off ({"s": [[ax, ay, bx, by, width]...], "b": [[x, y, w, d, angle, ...]...]}).
<work folder>: mg.pkl (outlines and their 2023 heights, from tools/tanah-jambu/heights.py with this area's box) and mg_s2_2026.npz (Sentinel-2, middle value of 16 clear days of 2026).
The older run of tools/houses read the free map only up to latitude 5.02 here, so most of the estate stayed empty. Same rules as there."""
import sys, json, math, struct, pickle, collections, numpy as np, shapely, pyarrow.parquet as pq
from shapely.affinity import rotate
REPO, OV, GAME, W = sys.argv[1:5]; LON0, LAT0 = 114.3175, 4.605; KX = 111320 * math.cos(math.radians(LAT0)); KY = 110574; SET = 2.5
tr = lambda g: shapely.transform(g, lambda a: np.column_stack(((a[:, 0] - LON0) * KX, -(a[:, 1] - LAT0) * KY)))
IDS = ('a16c0f07', '18bb6445', '933da4bc', '3a93afc9')  # the estate's four residential areas on OpenStreetMap: Kampong Meragang and three without a name beside it
AREA = shapely.union_all([tr(shapely.from_wkb(r['geometry'])).buffer(12) for r in pq.read_table(f'{OV}/land_use.parquet').to_pylist() if r['id'][:8] in IDS]); shapely.prepare(AREA)
# not houses, or no longer there: the ground of the new mosque (the outlines are of its building site in 2023) and two round water tanks 40 m wide
NOT = [('mosque ground, outlines older than the building', shapely.Point(79823, -47375).buffer(75)), ('round tank', shapely.Point(78953, -46958).buffer(25)), ('round tank', shapely.Point(78696, -46870).buffer(25))]
R, G, utm, H = pickle.load(open(f'{W}/mg.pkl', 'rb')); src = lambda r: r['sources'][0]['dataset']
z = np.load(f'{W}/mg_s2_2026.npz'); med = z['med']; sx, sy = float(z['x0']), float(z['y0']) + float(z['h']) * 10
def colour(P): v = np.median([med[[2, 1, 0], int((sy - y) // 10), int((x - sx) // 10)] for x, y in P], 0) / 10000; rc = np.clip(v * 1.9, 0, 1) ** (1 / 2.2) * 255; return (int(q) for q in np.clip(np.round(np.clip(rc.mean() + (rc - rc.mean()) * (1.75 if v[0] > v[2] * 1.35 else 1.2), 0, 255) / 17), 0, 15))
def roof(g): a, b, c, d = g.bounds; inn = g.buffer(-1.5); return colour([(x, y) for x in np.arange(math.floor(a / 10) * 10 + 5, c, 10) for y in np.arange(math.floor(b / 10) * 10 + 5, d, 10) if inn.contains(shapely.Point(x, y))] or [(g.centroid.x, g.centroid.y)])
gm = json.load(open(GAME)); S = np.array(gm['s']); roads = shapely.linestrings(S[:, :4].reshape(-1, 2, 2)); RT = shapely.STRtree(roads); RW = S[:, 4] / 2 + SET
def box(x, y, w, d, a): c, s = math.cos(a), math.sin(a); return shapely.Polygon([(x + u * w / 2 * c - v * d / 2 * s, y + u * w / 2 * s + v * d / 2 * c) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
old = [box(*b[:5]) for b in gm['b']]; OT = shapely.STRtree(old)
onroad = lambda p, m=.2: any(roads[j].distance(p) < RW[j] - m for j in RT.query(p.buffer(20)))
def rects(g): # one box for a plain house; an L, T or U shape becomes up to five boxes that fill it (as in tools/houses/build_houses.py)
    q = np.array(shapely.minimum_rotated_rectangle(g).exterior.coords); e = q[1] - q[0]; f = q[2] - q[1]; e = f if np.hypot(*e) < np.hypot(*f) else e; a = math.atan2(e[1], e[0]) % math.pi
    c = g.centroid; l = rotate(g, -a, origin=c, use_radians=True); x0, y0, x1, y1 = l.bounds; w, d = x1 - x0, y1 - y0
    if g.area / max(w * d, 1) > .84 or min(w, d) < 5: L = [(x0, y0, x1, y1)]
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
    ca, sa = math.cos(a), math.sin(a); o = []
    for q in L: u, v = (q[0] + q[2]) / 2 - c.x, (q[1] + q[3]) / 2 - c.y; o.append([c.x + u * ca - v * sa, c.y + u * sa + v * ca, q[2] - q[0], q[3] - q[1], a])
    return o

why = collections.Counter(); cells = collections.defaultdict(list); done = []; put = []; C = 512
def add(L, fl, kind, rgb, i):
    r4, g4, b4 = rgb
    for x, y, w, d, a in L: k = (math.floor(x / C), math.floor(y / C)); cells[k].append(struct.pack('<HHBBBBBB', int((x - k[0] * C) * 128) & 65535, int((y - k[1] * C) * 128) & 65535, max(8, min(255, round(w * 4))), max(8, min(255, round(d * 4))), round(a / math.pi * 256) & 255, fl | kind << 4, r4 << 4 | g4, b4 << 4 | i * 37 % 16)); put.append(box(x, y, w, d, a))
near = lambda g: RT.query_nearest(g.centroid, max_distance=110).size > 0
for i in sorted((i for i in range(len(G)) if AREA.contains(G[i].centroid) and G[i].area >= (18 if src(R[i]) == 'OpenStreetMap' else 40)), key=lambda i: ({'O': 0, 'G': 1, 'M': 2}[src(R[i])[0]], -G[i].area)):
    r, g, h = R[i], G[i].buffer(0), H[i]; g = max(getattr(g, 'geoms', [g]), key=lambda q: q.area); osm = src(r) == 'OpenStreetMap'; A0 = g.area; n = None
    if not osm and not h >= 2.5: n = 'nothing standing there in 2023'
    elif any(p.contains(g.centroid) for _, p in NOT): n = next(t for t, p in NOT if p.contains(g.centroid))
    elif not near(g): n = 'more than 110 m from a road'
    elif r['class'] in ('carport', 'roof', 'shed') and A0 < 40: n = 'small shelter'
    elif any(q.intersects(g) and q.intersection(g).area > .15 * min(A0, q.area) for q in done): n = 'mapped twice'
    if not n:
        o = [q for q in done if q.intersects(g)]
        if o: g = g.difference(shapely.union_all(o).buffer(.5)); g = max(getattr(g, 'geoms', [g]), key=lambda q: q.area)
        o = [old[j] for j in OT.query(g, predicate='intersects')]
        if o and shapely.union_all(o).intersection(g).area > .12 * A0: n = 'already in the game'
        elif o: g = g.difference(shapely.union_all(o).buffer(.3))
    if not n:
        cut = [roads[j].buffer(RW[j]) for j in RT.query(g.buffer(16)) if roads[j].distance(g) < RW[j]]
        if cut: g = g.difference(shapely.union_all(cut))
        g = max(getattr(g, 'geoms', [g]), key=lambda q: q.area) if not g.is_empty else g
        if g.area < max(18, .5 * A0): n = 'on a road in the game'
    if n: why[n] += 1; continue
    L = []
    for b in rects(g):
        p = box(*b)
        for _ in range(12):
            if not onroad(p) and not any(q.intersection(p).area > 3 for q in put): break
            b = b[:2] + [b[2] * .93, b[3] * .93, b[4]]; p = box(*b)
        else: continue
        if min(b[2], b[3]) >= 2: L.append(b)
    if not L: why['on a road in the game'] += 1; continue
    done.append(G[i]); fl = int(r['num_floors'] or (1 if not h >= 5.6 else 2)); add(L, fl, 1 if A0 > 900 else 0, roof(utm[i]), i); why['kept, ' + src(r)] += 1; why[f'storeys {fl}'] += 1
head = struct.pack('<4sHH', b'BJH1', len(cells), C); body = b''
for (i, j), L in sorted(cells.items()): head += struct.pack('<hhHH', i, j, len(L), 0); body += b''.join(L)
open(f'{REPO}/houses/meragang.bin', 'wb').write(head + body); print(sum(map(len, cells.values())), 'boxes', len(head + body), 'bytes'); print(dict(why))
