"""The houses of Kampong Bebuloh -> houses/bebuloh.bin (same form as the other files there, 10 bytes a box).
   python3 houses.py <repo> <ov folder> <game.json> <work folder>
<ov folder>: building.parquet and division_area.parquet of Overture Maps 2026-12-16.0 for longitude 114.74 to 114.84, latitude 4.70 to 4.80.
<game.json>: roads and boxes printed out of the running game with ?bebuloh=off ({"s": [[ax, ay, bx, by, width]...], "b": [[x, y, w, d, angle, ...]...]}).
Same rules as tools/houses: machine-made outlines (Google, Microsoft) only at 40 m2 or more and where Google's 2023 height data shows 2.5 m or more; cut 2.5 m clear of every road; nothing twice; roads never moved.
Real: place, outline, storeys worked out from the heights. Estimate: roof colour (Sentinel-2, 10 m pixels). Typical, not copied: walls, windows, roof shape."""
import sys, json, math, os, struct, collections, urllib.request, numpy as np, shapely, pyproj, rasterio, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
from rasterio.windows import from_bounds
from shapely.affinity import rotate
REPO, OV, GAME, W = sys.argv[1:5]; LON0, LAT0 = 114.3175, 4.605; KX = 111320 * math.cos(math.radians(LAT0)); KY = 110574; SET = 2.5
tr = lambda g: shapely.transform(g, lambda a: np.column_stack(((a[:, 0] - LON0) * KX, -(a[:, 1] - LAT0) * KY)))
VILLAGE = max((tr(shapely.from_wkb(r['geometry'])) for r in pq.read_table(f'{OV}/division_area.parquet').to_pylist() if r['names']['primary'] == 'Bebuloh'), key=lambda g: g.area).buffer(40)
R = pq.read_table(f'{OV}/building.parquet').to_pylist(); G = [tr(shapely.from_wkb(r['geometry'])) for r in R]; src = lambda r: r['sources'][0]['dataset']
keep = [i for i, g in enumerate(G) if VILLAGE.contains(g.centroid) and g.area >= (18 if src(R[i]) == 'OpenStreetMap' else 40)]; R = [R[i] for i in keep]; G = [G[i] for i in keep]
G = [max(getattr(g.buffer(0), 'geoms', [g.buffer(0)]), key=lambda q: q.area) for g in G]; print(len(G), 'outlines', collections.Counter(map(src, R)))
T = pyproj.Transformer.from_crs(4326, 32650, always_xy=True); utm = [shapely.transform(g, lambda a: np.column_stack(T.transform(a[:, 0] / KX + LON0, -a[:, 1] / KY + LAT0))) for g in G]
# how tall in 2023: Google Open Buildings 2.5D Temporal
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', CURL_CA_BUNDLE=os.path.expanduser('~/.ccr/ca-bundle.crt'), GDAL_HTTP_MAX_RETRY='4', GDAL_HTTP_RETRY_DELAY='1')
hf = f'{W}/bebuloh_h.npy'
if os.path.exists(hf) and len(np.load(hf)) == len(G): H = np.load(hf)
else:
    mf = f'{W}/m32650.json'
    if not os.path.exists(mf): urllib.request.urlretrieve('https://storage.googleapis.com/open-buildings-temporal-data/v1/manifests/33_EPSG_32650_2023_06_30.json', mf)
    m = json.load(open(mf)); pre = m['uriPrefix'].replace('gs://', ''); srcs = [(s['uris'][0], s['affineTransform']) for ts in m['tilesets'] for s in ts['sources']]
    B = shapely.total_bounds(utm); x0, y0 = math.floor(B[0]) - 10, math.floor(B[1]) - 10; w, h = math.ceil(B[2]) + 10 - x0, math.ceil(B[3]) + 10 - y0; Q = np.zeros((h, w), 'float32'); at = [(u, a) for u, a in srcs if a['translateX'] < x0 + w and x0 < a['translateX'] + 12500 and a['translateY'] - 12500 < y0 + h and y0 < a['translateY']]
    def rd(q):
        with rasterio.open('/vsicurl/https://storage.googleapis.com/' + pre + q[0]) as r: b = r.read(2, window=from_bounds(x0, y0, x0 + w, y0 + h, r.transform), boundless=True, fill_value=0, out_shape=(h, w)).astype('float32')
        b[~np.isfinite(b)] = 0; return b
    with ThreadPoolExecutor(4) as ex:
        for b in ex.map(rd, at): Q = np.maximum(Q, b)
    H = np.zeros(len(G))
    for i, g in enumerate(utm):
        q = g.buffer(-1); q = q if q.area > 8 else g; bx = q.bounds; X, Y = np.meshgrid(np.arange(int(bx[0] - x0), int(bx[2] - x0) + 1), np.arange(int(y0 + h - bx[3]), int(y0 + h - bx[1]) + 1)); inn = shapely.contains_xy(q, x0 + X + .5, y0 + h - Y - .5); H[i] = np.percentile(Q[Y[inn], X[inn]], 75) if inn.any() else 0
    np.save(hf, H); print('height tiles', len(at))
print('heights', np.percentile(H, [5, 25, 50, 75, 95]).round(1))
# roof colours: the middle value of the clearest Sentinel-2 pictures of 2024 to 2026 (s2.npz: bands 2, 3, 4, 8 at 10 m)
z = np.load(f'{OV}/s2.npz'); med = z['med']; sx, sy = float(z['x0']), float(z['y0']) + float(z['H']) * 10
def roof(g):
    a, b, c, d = g.bounds; inn = g.buffer(-1.5); P = [(x, y) for x in np.arange(math.floor(a / 10) * 10 + 5, c, 10) for y in np.arange(math.floor(b / 10) * 10 + 5, d, 10) if inn.contains(shapely.Point(x, y))] or [(g.centroid.x, g.centroid.y)]
    v = np.median([med[[2, 1, 0], int((sy - y) // 10), int((x - sx) // 10)] for x, y in P], 0) / 10000; rc = np.clip(v * 1.9, 0, 1) ** (1 / 2.2) * 255; return np.clip(rc.mean() + (rc - rc.mean()) * (1.75 if v[0] > v[2] * 1.35 else 1.2), 0, 255)
gm = json.load(open(GAME)); S = np.array(gm['s']); roads = shapely.linestrings(S[:, :4].reshape(-1, 2, 2)); RT = shapely.STRtree(roads); RW = S[:, 4] / 2 + SET
def box(x, y, w, d, a): c, s = math.cos(a), math.sin(a); return shapely.Polygon([(x + u * w / 2 * c - v * d / 2 * s, y + u * w / 2 * s + v * d / 2 * c) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
old = [box(*b[:5]) for b in gm['b']]; OT = shapely.STRtree(old)
SITES = [shapely.Polygon(p) for p in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sites.json')))['no_houses']]  # the school, the Rumah Kegiatan and the homestay have models of their own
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
why = collections.Counter(); cells = collections.defaultdict(list); done = []; put = []; C = 512; far = 0
for i in sorted(range(len(G)), key=lambda i: ({'O': 0, 'G': 1, 'M': 2}[src(R[i])[0]], -G[i].area)): # a map drawn by hand first, then Google (its outlines sit closer to the roads' map here), then Microsoft
    r, g, h = R[i], G[i], H[i]; osm = src(r) == 'OpenStreetMap'; A0 = g.area; n = None
    if not osm and not h >= 2.5: n = 'nothing standing there in 2023'
    elif any(p.contains(g.centroid) for p in SITES): n = 'has a model of its own'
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
            if not any(roads[j].distance(p) < RW[j] - .2 for j in RT.query(p.buffer(16))) and not any(q.intersection(p).area > 3 for q in put): break
            b = b[:2] + [b[2] * .93, b[3] * .93, b[4]]; p = box(*b)
        else: continue
        if min(b[2], b[3]) >= 2: L.append(b)
    if not L: why['on a road in the game'] += 1; continue
    done.append(G[i]); put += [box(*b) for b in L]; why['kept, ' + src(r)] += 1; kind = 1 if A0 > 900 else 0; fl = int(r['num_floors'] or (1 if not h >= 5.6 else 2)); why[f'storeys {fl}'] += 1; r4, g4, b4 = (int(v) for v in np.clip(np.round(roof(utm[i]) / 17), 0, 15)); far += min(roads[j].distance(g) for j in RT.query(g.buffer(4000))) > 60
    for x, y, w, d, a in L:
        k = (math.floor(x / C), math.floor(y / C)); cells[k].append(struct.pack('<HHBBBBBB', int((x - k[0] * C) * 128) & 65535, int((y - k[1] * C) * 128) & 65535, max(8, min(255, round(w * 4))), max(8, min(255, round(d * 4))), round(a / math.pi * 256) & 255, fl | kind << 4, r4 << 4 | g4, b4 << 4 | i * 37 % 16))
head = struct.pack('<4sHH', b'BJH1', len(cells), C); body = b''
for (i, j), L in sorted(cells.items()): head += struct.pack('<hhHH', i, j, len(L), 0); body += b''.join(L)
open(f'{REPO}/houses/bebuloh.bin', 'wb').write(head + body); print(sum(map(len, cells.values())), 'boxes', len(head + body), 'bytes'); print(dict(why)); print('more than 60 m from a road of the game:', int(far))
