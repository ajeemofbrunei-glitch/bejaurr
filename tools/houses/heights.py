"""Step 2: how tall. Google Open Buildings 2.5D Temporal, 2023 (4 m real detail), read at 1 m. Needs data/m32650.json (its list of files). Writes data/h.npy"""
import json, os, pickle, time, collections, math, numpy as np, shapely, pyproj, rasterio
from concurrent.futures import ThreadPoolExecutor
from rasterio.windows import from_bounds
LON0, LAT0 = 114.3175, 4.605; KX = 111320 * math.cos(math.radians(LAT0)); KY = 110574
G = pickle.load(open('data/cand.pkl', 'rb'))[1]; m = json.load(open('data/m32650.json')); T = pyproj.Transformer.from_crs(4326, 32650, always_xy=True)
g2 = shapely.transform(G, lambda a: np.column_stack(T.transform(a[:, 0] / KX + LON0, -a[:, 1] / KY + LAT0))); cu = shapely.centroid(g2)
srcs = [(s['uris'][0], s['affineTransform']) for ts in m['tilesets'] for s in ts['sources']]; C = collections.defaultdict(list)
for i, p in enumerate(cu): C[int(p.x // 800), int(p.y // 800)].append(i)
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', CURL_CA_BUNDLE=os.path.expanduser('~/.ccr/ca-bundle.crt'), GDAL_HTTP_MAX_RETRY='4', GDAL_HTTP_RETRY_DELAY='1')
pre = m['uriPrefix'].replace('gs://', ''); H = np.full(len(G), np.nan)
def go(k):
    x0, y0 = k[0] * 800 - 40, k[1] * 800 - 40; W = 880; Q = None
    for u, a in srcs:
        X, Y = a['translateX'], a['translateY']
        if X < x0 + W and x0 < X + 12500 and Y - 12500 < y0 + W and y0 < Y:
            try:
                with rasterio.open('/vsicurl/https://storage.googleapis.com/' + pre + u) as r: b = r.read(2, window=from_bounds(x0, y0, x0 + W, y0 + W, r.transform), boundless=True, fill_value=0, out_shape=(W, W)).astype('float32')
                b[~np.isfinite(b)] = 0; Q = b if Q is None else np.maximum(Q, b)
            except Exception as e: print(k, u, e)
    if Q is None: return 0
    for i in C[k]:
        g = g2[i]; q = g.buffer(-1); q = q if q.area > 8 else g; bx = q.bounds
        xs = np.arange(int(bx[0] - x0), int(bx[2] - x0) + 1); ys = np.arange(int(y0 + W - bx[3]), int(y0 + W - bx[1]) + 1); xs = xs[(xs >= 0) & (xs < W)]; ys = ys[(ys >= 0) & (ys < W)]
        if len(xs) and len(ys):
            XX, YY = np.meshgrid(xs, ys); inn = shapely.contains_xy(q, x0 + XX + .5, y0 + W - YY - .5)
            if inn.any(): H[i] = np.percentile(Q[YY[inn], XX[inn]], 75)
    return 1
t0 = time.time()
with ThreadPoolExecutor(8) as p: print(len(C), 'squares', sum(p.map(go, C)), 'read', round(time.time() - t0), 's')
np.save('data/h.npy', H); print('known', np.isfinite(H).sum(), 'of', len(H), np.nanpercentile(H, [5, 25, 50, 75, 95]))
