"""Hills for the whole map, from AWS Terrain Tiles (Mapzen terrarium, zoom 13).
Heights are kept only within about 2 km of the roads, in 960 m tiles, so the file stays small.
Writes terrain2.json and terrain2.bin (33 x 33 heights per tile, uint16, 5 cm units, edges shared)."""
import sys, math, json, io, os, time, urllib.request, socket, struct
import numpy as np
from PIL import Image
from scipy import ndimage
_gai = socket.getaddrinfo
socket.getaddrinfo = lambda *a, **k: [r for r in _gai(*a, **k) if r[0] == socket.AF_INET] or _gai(*a, **k)

DATA, OUT = sys.argv[1], sys.argv[2]
LON0, LAT0 = 114.3175, 4.605
KX = 111320 * math.cos(math.radians(LAT0)); KY = 110574
STEP, T = 30, 32
X0, Y0 = -17280, -43200
NX, NY = 98 * T, 52 * T          # 3136 x 1664 cells: Kuala Belait to Bandar and Sungai Tilong
Z = 13

src = open(DATA).read()
ways = []
for l in src.split('window.SERIA_WAYS = `')[1].split('`')[0].strip().split('\n'):
    r = l.split('|'); ways.append((r[0], [tuple(map(float, p.split(','))) for p in r[1].split()]))

# --- fetch tiles and sample heights on the grid ---
xs = X0 + np.arange(NX) * STEP; ys = Y0 + np.arange(NY) * STEP
lon = LON0 + xs / KX; lat = LAT0 - ys / KY
fx = (lon + 180) / 360 * (1 << Z) * 256
fy = (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * (1 << Z) * 256
tx0, tx1 = int(fx.min() // 256), int(fx.max() // 256); ty0, ty1 = int(fy.min() // 256), int(fy.max() // 256)
mos = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256), np.float32)
for tx in range(tx0, tx1 + 1):
    for ty in range(ty0, ty1 + 1):
        url = f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{tx}/{ty}.png'
        for k in range(5):
            try:
                with urllib.request.urlopen(url, timeout=60) as r: im = np.asarray(Image.open(io.BytesIO(r.read())).convert('RGB'), np.float32)
                break
            except Exception as e: print('retry', url, e); time.sleep(5)
        else: raise SystemExit('no tile ' + url)
        mos[(ty - ty0) * 256:(ty - ty0 + 1) * 256, (tx - tx0) * 256:(tx - tx0 + 1) * 256] = im[..., 0] * 256 + im[..., 1] + im[..., 2] / 256 - 32768
print('tiles', (tx1 - tx0 + 1) * (ty1 - ty0 + 1))
gx = fx - tx0 * 256; gy = fy - ty0 * 256
GX, GY = np.meshgrid(gx, gy)
Hh = ndimage.map_coordinates(mos, [GY.ravel(), GX.ravel()], order=1).reshape(NY, NX)
Hh = np.maximum(Hh, 0)
Hh = ndimage.gaussian_filter(Hh, 1.6)

def raster(lines, width=1):
    m = np.zeros((NY, NX), bool)
    for pts in lines:
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            n = max(1, int(math.hypot(bx - ax, by - ay) / (STEP / 2)))
            for k in range(n + 1):
                i = int(round((ax + (bx - ax) * k / n - X0) / STEP)); j = int(round((ay + (by - ay) * k / n - Y0) / STEP))
                if 0 <= i < NX and 0 <= j < NY: m[j, i] = True
    return m
roadm = raster([p for t, p in ways if t in 'PSTR'])
dr = ndimage.distance_transform_edt(~roadm) * STEP
# water: rivers and ponds sink to 0.4 m, but not right under a road (bridges keep the road level)
closed = lambda p: len(p) > 3 and p[0] == p[-1]
waterm = raster([p for t, p in ways if t == 'W'])
for t, p in ways:
    if t == 'W' and closed(p):
        from matplotlib.path import Path
        pp = Path(np.array(p)); x0, y0 = min(q[0] for q in p), min(q[1] for q in p); x1, y1 = max(q[0] for q in p), max(q[1] for q in p)
        i0, i1 = max(0, int((x0 - X0) / STEP)), min(NX - 1, int((x1 - X0) / STEP) + 1); j0, j1 = max(0, int((y0 - Y0) / STEP)), min(NY - 1, int((y1 - Y0) / STEP) + 1)
        if i1 <= i0 or j1 <= j0: continue
        XX, YY = np.meshgrid(X0 + np.arange(i0, i1 + 1) * STEP, Y0 + np.arange(j0, j1 + 1) * STEP)
        inside = pp.contains_points(np.c_[XX.ravel(), YY.ravel()]).reshape(XX.shape)
        waterm[j0:j1 + 1, i0:i1 + 1] |= inside
dw = ndimage.distance_transform_edt(~waterm) * STEP
w = np.clip((dw - 20) / 100, 0, 1); w = w * w * (3 - 2 * w)
keepRoad = np.clip((dr - 18) / 20, 0, 1)            # 0 at the road, 1 from about 38 m away
w = np.maximum(w, 1 - keepRoad)
Hh = 0.4 * (1 - w) + Hh * w
# the coast: fade to sea level within 250 m of the shore line
coast = next(p for t, p in ways if t == 'C'); cx = np.array([q[0] for q in coast]); cy = np.array([q[1] for q in coast])
o = np.argsort(cx); cyx = np.interp(xs, cx[o], cy[o])
d = ys[:, None] - cyx[None, :]; f = np.clip(d / 250, 0, 1); f = f * f * (3 - 2 * f)
Hh = Hh * f
Hh = ndimage.gaussian_filter(Hh, 1.0)
# only near the roads: full height within 1.3 km, down to 0 at 2 km
m = np.clip((2000 - dr) / 700, 0, 1); m = m * m * (3 - 2 * m)
Hh = Hh * m
# tiles that hold any height
tiles = []
blob = bytearray()
for tj in range(NY // T):
    for ti in range(NX // T):
        sub = Hh[tj * T:min(NY, tj * T + T + 1), ti * T:min(NX, ti * T + T + 1)]
        if sub.shape != (T + 1, T + 1) or sub.max() < .3: continue
        tiles.append([ti, tj]); blob += np.clip(np.round(sub * 20), 0, 65535).astype('<u2').tobytes()
open(OUT, 'wb').write(blob)
json.dump({'x0': X0, 'y0': Y0, 'step': STEP, 'tile': T, 'scale': 0.05, 'tiles': tiles, 'source': 'AWS Terrain Tiles (Mapzen terrarium), zoom 13, smoothed, near roads only'}, open(OUT.replace('.bin', '.json'), 'w'), separators=(',', ':'))
print('tiles kept', len(tiles), 'bytes', len(blob), 'max height', round(float(Hh.max()), 1))
for name, (x, y) in {'Seria': (144, -771), 'Tutong': (37000, -22200), 'Jerudong': (58000, -34500), 'Lumut': (14700, -6745), 'hill near Seria': (1700, -1300)}.items():
    i, j = int((x - X0) / STEP), int((y - Y0) / STEP); print(name, round(float(Hh[j, i]), 1))
