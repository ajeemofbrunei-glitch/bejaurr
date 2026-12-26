"""Adds the hills east of x = 75840 (Mentiri), where terrain2 stopped in a straight line and left a cliff across the roads.
Every tile already in terrain2 stays byte for byte the same; new tiles go at the end, so assets/sat/ground.* keeps its order.
Same source, grid and smoothing as terrain2.py. Heights fade to 0 towards Jalan Kota Batu and the Temburong Bridge, whose decks are built from flat ground.
Usage: python tools/terrain_mentiri.py data-bn.js terrain2.json terrain2.bin   (run once, on a terrain2 without these tiles)"""
import sys, math, json, io, urllib.request
import numpy as np
from PIL import Image
from scipy import ndimage
from matplotlib.path import Path

DATA, JS, BIN = sys.argv[1:4]
meta = json.load(open(JS)); old = np.fromfile(BIN, '<u2').reshape(-1, 33, 33)
LON0, LAT0 = 114.3175, 4.605
KX = 111320 * math.cos(math.radians(LAT0)); KY = 110574
STEP, T, EDGE = 30, 32, 97            # EDGE: the first tile column that is missing
if any(t[0] >= EDGE for t in meta['tiles']): raise SystemExit('these tiles are already in')
TI0, TI1, TJ1 = 90, 103, 10           # working window in tiles (some old columns too, so the smoothing has neighbours)
X0, Y0 = meta['x0'] + TI0 * T * STEP, meta['y0']
NX, NY = (TI1 - TI0) * T + 1, TJ1 * T + 1
ways = []
for l in open(DATA).read().split('window.SERIA_WAYS = `')[1].split('`')[0].strip().split('\n'):
    r = l.split('|'); ways.append((r[0], [tuple(map(float, p.split(','))) for p in r[1].split()], r[2] if len(r) > 2 else ''))

xs = X0 + np.arange(NX) * STEP; ys = Y0 + np.arange(NY) * STEP
Z = 13; S = (1 << Z) * 256
fx = (LON0 + xs / KX + 180) / 360 * S
fy = (1 - np.arcsinh(np.tan(np.radians(LAT0 - ys / KY))) / math.pi) / 2 * S
tx0, tx1, ty0, ty1 = int(fx.min() // 256), int(fx.max() // 256), int(fy.min() // 256), int(fy.max() // 256)
mos = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256), np.float32)
for tx in range(tx0, tx1 + 1):
    for ty in range(ty0, ty1 + 1):
        with urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{tx}/{ty}.png', timeout=60) as r: im = np.asarray(Image.open(io.BytesIO(r.read())).convert('RGB'), np.float32)
        mos[(ty - ty0) * 256:(ty - ty0 + 1) * 256, (tx - tx0) * 256:(tx - tx0 + 1) * 256] = im[..., 0] * 256 + im[..., 1] + im[..., 2] / 256 - 32768
GX, GY = np.meshgrid(fx - tx0 * 256, fy - ty0 * 256)
Hh = ndimage.gaussian_filter(np.maximum(ndimage.map_coordinates(mos, [GY, GX], order=1), 0), 1.6)

def raster(lines):
    m = np.zeros((NY, NX), bool)
    for pts in lines:
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            n = max(1, int(math.hypot(bx - ax, by - ay) / (STEP / 2))); k = np.arange(n + 1) / n
            i = np.round((ax + (bx - ax) * k - X0) / STEP).astype(int); j = np.round((ay + (by - ay) * k - Y0) / STEP).astype(int)
            ok = (i >= 0) & (i < NX) & (j >= 0) & (j < NY); m[j[ok], i[ok]] = True
    return m
smooth = lambda v: (lambda c: c * c * (3 - 2 * c))(np.clip(v, 0, 1))
dist = lambda m: ndimage.distance_transform_edt(~m) * STEP
dr = dist(raster([p for t, p, _ in ways if t in 'PSTR']))
water = raster([p for t, p, _ in ways if t == 'W']); XX, YY = np.meshgrid(xs, ys); Q = np.c_[XX.ravel(), YY.ravel()]
for t, p, _ in ways:
    if t == 'W' and len(p) > 3 and p[0] == p[-1] and max(q[0] for q in p) > X0 and min(q[1] for q in p) < ys[-1]: water |= Path(p).contains_points(Q).reshape(XX.shape)
w = np.maximum(smooth((dist(water) - 20) / 100), 1 - np.clip((dr - 18) / 20, 0, 1))
Hh = .4 * (1 - w) + Hh * w
coast = np.array(next(p for t, p, _ in ways if t == 'C')); o = np.argsort(coast[:, 0])
Hh = ndimage.gaussian_filter(Hh * smooth((YY - np.interp(xs, coast[o, 0], coast[o, 1])[None, :]) / 250), 1.0) * smooth((2000 - dr) / 700)
# flat by the bridge and the road that climbs onto it
bridge = [p for t, p, n in ways if t in 'PSTR' and (n in ('Jalan Kota Batu', 'Temburong Bridge') or (not n and max(q[1] for q in p) > -37000)) and max(q[0] for q in p) > 75840]
near = smooth((dist(raster(bridge)) - 90) / 500)
e = (EDGE - TI0) * T                  # the grid column of the old edge
real = Hh.copy()
Hh = Hh * np.maximum(near, 1 - smooth((XX - xs[e]) / 600)) * smooth((-33900 - YY) / 700)  # and nothing past the south end of these tiles
# meet the old tiles exactly on the shared edge
oldEdge = np.zeros(NY)
for k, (ti, tj) in enumerate(meta['tiles']):
    if ti == EDGE - 1 and tj < TJ1: oldEdge[tj * T:tj * T + T + 1] = old[k][:, T] * meta['scale']
fix = oldEdge - Hh[:, e]; print('difference on the old edge before joining: max', round(float(abs(fix).max()), 2), 'm at y', int(ys[abs(fix).argmax()]))
if '-v' in sys.argv: print(np.c_[ys, oldEdge, Hh[:, e], real[:, e], dr[:, e]][::8].round().astype(int))
Hh = np.maximum(Hh + fix[:, None] * (1 - smooth((XX - xs[e]) / 450)), 0)
new, blob = [], bytearray()
for tj in range(TJ1):
    for ti in range(EDGE, TI1):
        sub = Hh[tj * T:tj * T + T + 1, (ti - TI0) * T:(ti - TI0) * T + T + 1]
        if sub.max() < .3: continue
        new.append([ti, tj]); blob += np.clip(np.round(sub / meta['scale']), 0, 65535).astype('<u2').tobytes()
print('last column / row left over (should be near 0):', round(float(Hh[:, -1].max()), 2), round(float(Hh[-1, e:].max()), 2))
for t, p, n in ways:
    if n in ('Jalan Kota Batu', 'Temburong Bridge') and max(q[0] for q in p) > 75840:
        v = [(real[int(round((y - Y0) / STEP)), int(round((x - X0) / STEP))], Hh[int(round((y - Y0) / STEP)), int(round((x - X0) / STEP))]) for x, y in p if 75840 < x < xs[-1] and y < ys[-1]]
        if v: print(n, 'real height up to', round(float(max(a for a, _ in v)), 1), 'used up to', round(float(max(b for _, b in v)), 1))
open(BIN, 'ab').write(blob); meta['tiles'] += new; json.dump(meta, open(JS, 'w'), separators=(',', ':'))
print('added', len(new), 'tiles; max', round(float(Hh[:, e:].max()), 1), new)
