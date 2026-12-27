"""Step 3: roof colours, from Sentinel-2 (10 m pixels, middle value of the clearest pictures of 2024 to 2026; same method as tools/homes/s2_housing.py). Writes data/roof.npy
Contains modified Copernicus Sentinel data 2024-2026."""
import urllib.request, re, json, os, math, pickle, time, collections, numpy as np, pyproj, rasterio, shapely
from rasterio.windows import from_bounds
from concurrent.futures import ThreadPoolExecutor
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', CURL_CA_BUNDLE=os.path.expanduser('~/.ccr/ca-bundle.crt'), GDAL_HTTP_MAX_RETRY='3')
B = 'https://sentinel-cogs.s3.us-west-2.amazonaws.com/'; LON0, LAT0 = 114.3175, 4.605; KX = 111320 * math.cos(math.radians(LAT0)); KY = 110574; t0 = time.time()
def ls(p):
    for k in range(3):
        try: return re.findall(r'<Prefix>([^<]+)</Prefix>', urllib.request.urlopen(f'{B}?list-type=2&prefix={p}&delimiter=/&max-keys=1000', timeout=20).read().decode())[1:]
        except Exception: pass
    return []
def meta(p):
    n = p.strip('/').split('/')[-1]
    try: return json.load(urllib.request.urlopen(B + p + n + '.json', timeout=20))['properties']['eo:cloud_cover'], p, n
    except Exception: return 999, p, n
G = pickle.load(open('data/cand.pkl', 'rb'))[1]; c = shapely.centroid(G); lon = shapely.get_x(c) / KX + LON0; out = np.full((len(G), 3), np.nan)
for z, sq, pick in ((49, 'HF', lon < 114.30), (50, 'KL', lon >= 114.30)):
    ids = np.nonzero(pick)[0]
    if not len(ids): continue
    with ThreadPoolExecutor(16) as ex: M = sorted(ex.map(meta, sum(ex.map(ls, [f'sentinel-s2-l2a-cogs/{z}/N/{sq}/{y}/{m}/' for y in (2024, 2025, 2026) for m in range(1, 13)]), [])))[:12]
    T = pyproj.Transformer.from_crs(4326, 32600 + z, always_xy=True); g = shapely.transform(G[ids], lambda a: np.column_stack(T.transform(a[:, 0] / KX + LON0, -a[:, 1] / KY + LAT0))); q = shapely.centroid(g); BL = collections.defaultdict(list)
    for k, p in enumerate(q): BL[int(p.x // 5000), int(p.y // 5000)].append(k)
    def rd(a):
        (i, j), p, b = a
        try:
            with rasterio.open('/vsicurl/' + B + p + b + '.tif') as r: return r.read(1, window=from_bounds(i * 5000 - 100, j * 5000 - 100, i * 5000 + 5100, j * 5000 + 5100, r.transform), out_shape=(520, 520), boundless=True, fill_value=0)
        except Exception: return None
    jobs = [(k, p, b) for k in BL for _, p, _ in M for b in ('B04', 'B03', 'B02')]
    with ThreadPoolExecutor(24) as ex: R = list(ex.map(rd, jobs))
    n = 0
    for k, L in BL.items():
        st = [];
        for _ in M:
            q3 = R[n:n + 3]; n += 3
            if all(v is not None for v in q3) and min(int((v > 0).mean() * 100) for v in q3) > 95: st.append(np.stack(q3))
        if not st: print('no picture', z, k); continue
        med = np.median(np.stack(st), 0)
        for a in L:
            s = g[a]; inn = s.buffer(-1.5); x0, y0, x1, y1 = s.bounds; X = np.arange(math.floor(x0 / 10) * 10 + 5, x1, 10); Y = np.arange(math.floor(y0 / 10) * 10 + 5, y1, 10); P = [(x, y) for x in X for y in Y if inn.contains(shapely.Point(x, y))] or [(q[a].x, q[a].y)]
            v = np.median([med[:, min(519, int((k[1] * 5000 + 5100 - y) // 10)), min(519, int((x - k[0] * 5000 + 100) // 10))] for x, y in P], 0) / 10000
            rc = np.clip(v * 1.9, 0, 1) ** (1 / 2.2) * 255; out[ids[a]] = np.clip(rc.mean() + (rc - rc.mean()) * (1.75 if v[0] > v[2] * 1.35 else 1.2), 0, 255)
    print(z, sq, len(BL), 'blocks', [(round(a, 1), n) for a, _, n in M][:3], round(time.time() - t0), 's', flush=True)
np.save('data/roof.npy', out); print('coloured', np.isfinite(out[:, 0]).sum(), 'of', len(out))
