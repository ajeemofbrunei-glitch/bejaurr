#!/usr/bin/env python3
"""The ground under an area's new roads, where the game has none. The game's hills (terrain2.bin) were cut out near today's roads only, so a new road could run off the edge of a hill.
Same source and same steps as tools/terrain2.py: AWS Terrain Tiles (Mapzen terrarium, zoom 13), smoothed, 960 m tiles of 33 x 33 heights. Tiles that come out
the same as the game's are left out of the file. Under a new road that crosses water the ground is brought up to the bank, so that the road isn't flooded.
usage: python3 tools/build_ground.py bsb [folder for the downloaded tiles]     writes data-bsb-ground.js
A neighbour that is built already (NEXT below) is worked out together with the area, so that the ground runs on over the edge between them. Only tiles that then differ from the
neighbour's own are written, and the game must load this file after the neighbour's."""
import base64, io, json, math, os, re, subprocess, sys, urllib.request
import numpy as np
from PIL import Image
from scipy import ndimage

AREA = sys.argv[1]; CACHE = sys.argv[2] if len(sys.argv) > 2 else '/tmp/terrarium'; os.makedirs(CACHE, exist_ok=True); NEXT = {'tutong': ['belait'], 'brunei': ['bsb', 'tutong'], 'temburong': ['bsb'], 'tujoh': ['belait']}.get(AREA, [])
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); J = json.load(open(os.path.join(ROOT, 'terrain2.json'))); raw = np.fromfile(os.path.join(ROOT, 'terrain2.bin'), '<u2').reshape(-1, 33, 33) * J['scale']
have = {tuple(t): raw[k] for k, t in enumerate(J['tiles'])}; X0, Y0, STEP, T = J['x0'], J['y0'], J['step'], J['tile']
orig = dict(have); new_have = set()
for a in NEXT:
    t = open(os.path.join(ROOT, f'data-{a}-ground.js'), encoding='utf8').read(); g = json.loads(t[t.index('{"v"'):t.rindex(';')]); q = np.frombuffer(base64.b64decode(g['data']), np.uint8); q = q.reshape(2, -1).T.copy().view('<i2').reshape(-1, 33 * 33)
    for t, d in zip(g['tiles'], q): new_have.add(tuple(t)); have[tuple(t)] = np.cumsum(d.astype(int)).reshape(33, 33) * g.get('scale', J['scale'])
LON0, LAT0, Z = 114.3175, 4.605, 13; KX = 111320 * math.cos(math.radians(LAT0)); KY = 110574
# the roads: today's outside the area, the new ones inside it, as the game will have them
roads = json.loads(subprocess.run(['node', '-e', '''
const fs = require('fs'), path = require('path'), root = process.argv[1], areas = process.argv[2].split(','), area = areas[0]; global.window = {}; const at = f => path.join(root, f), R = require(at('road-engine.js')), G = require(at('roads3-game.js')); for (const a of areas) { require(at(`data-${a}-topology.js`)); require(at(`data-${a}-heights.js`)); }
new Function('window', fs.readFileSync(at('data-bn.js'), 'utf8'))(window); for (const a of areas) if (fs.existsSync(at(`data-${a}-land.js`))) new Function('window', fs.readFileSync(at(`data-${a}-land.js`), 'utf8'))(window); const W = window.SERIA_WAYS.trim().split('\\n').map(l => { const r = l.split('|'); return { t: r[0], p: r[1].trim().split(' ').map(s => s.split(',').map(Number)), name: r[2] || '', trunk: r[3] === '1', bridge: /b/.test(r[4] || '') }; });
const old = W.filter(w => 'PSTR'.includes(w.t)).map(w => w.p); const water = W.filter(w => w.t === 'W').map(w => w.p), coast = W.filter(w => w.t === 'C').map(w => w.p); const n = R.load(areas.map(a => window.BEJ_TOPO[a]), areas.map(a => window.BEJ_HEIGHTS[a])); G.start(n, areas).swap(W); const mine = new Set(R.load([window.BEJ_TOPO[area]], [window.BEJ_HEIGHTS[area]]).ways.keys()); // only this area's own roads count as fresh: the neighbours have their ground already
console.log(JSON.stringify({ old, now: W.filter(w => 'PSTR'.includes(w.t)).map(w => w.p), fresh: W.filter(w => w.r3 && (area === 'tutong' || mine.has(w.r3.way))).map(w => w.p), keep: G.AREAS[area].keep, water, coast }));''', ROOT, ','.join([AREA, *NEXT])], capture_output=True, text=True, check=True, env=dict(os.environ, NODE_OPTIONS='--max-old-space-size=2000')).stdout)
P = np.array([q for p in roads['fresh'] for q in p]); i0, j0 = [int((v - o) // 960) - 4 for v, o in zip(P.min(0), (X0, Y0))]; i1, j1 = [int((v - o) // 960) + 5 for v, o in zip(P.max(0), (X0, Y0))]
NX, NY = (i1 - i0) * T + 1, (j1 - j0) * T + 1; GX0, GY0 = X0 + i0 * 960, Y0 + j0 * 960; xs = GX0 + np.arange(NX) * STEP; ys = GY0 + np.arange(NY) * STEP
lon = LON0 + xs / KX; lat = LAT0 - ys / KY; fx = (lon + 180) / 360 * (1 << Z) * 256; fy = (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * (1 << Z) * 256
tx0, tx1, ty0, ty1 = int(fx.min() // 256), int(fx.max() // 256), int(fy.min() // 256), int(fy.max() // 256); mos = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256), np.float32)
for tx in range(tx0, tx1 + 1):
    for ty in range(ty0, ty1 + 1):
        f = os.path.join(CACHE, f'{Z}-{tx}-{ty}.png')
        if not os.path.exists(f): open(f, 'wb').write(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{tx}/{ty}.png', timeout=60).read())
        im = np.asarray(Image.open(f).convert('RGB'), np.float32); mos[(ty - ty0) * 256:(ty - ty0 + 1) * 256, (tx - tx0) * 256:(tx - tx0 + 1) * 256] = im[..., 0] * 256 + im[..., 1] + im[..., 2] / 256 - 32768
GX, GY = np.meshgrid(fx - tx0 * 256, fy - ty0 * 256); BASE = ndimage.gaussian_filter(np.maximum(ndimage.map_coordinates(mos, [GY.ravel(), GX.ravel()], order=1).reshape(NY, NX), 0), 1.6)

def raster(lines):
    m = np.zeros((NY, NX), bool)
    for p in lines:
        for (ax, ay), (bx, by) in zip(p, p[1:]):
            if max(ax, bx) < xs[0] - 50 or min(ax, bx) > xs[-1] + 50 or max(ay, by) < ys[0] - 50 or min(ay, by) > ys[-1] + 50: continue
            n = max(1, int(math.hypot(bx - ax, by - ay) / (STEP / 2)))
            for k in range(n + 1):
                i = int(round((ax + (bx - ax) * k / n - GX0) / STEP)); j = int(round((ay + (by - ay) * k / n - GY0) / STEP))
                if 0 <= i < NX and 0 <= j < NY: m[j, i] = True
    return m
from matplotlib.path import Path
water = raster(roads['water']); XX, YY = np.meshgrid(xs, ys); pts = np.c_[XX.ravel(), YY.ravel()]
for p in roads['water']:
    if len(p) > 3 and p[0] == p[-1]:
        q = np.array(p)
        if q[:, 0].max() < xs[0] or q[:, 0].min() > xs[-1] or q[:, 1].max() < ys[0] or q[:, 1].min() > ys[-1]: continue
        water |= Path(q).contains_points(pts).reshape(NY, NX)
dw = ndimage.distance_transform_edt(~water) * STEP; 
# the sea's edge: the game's first coast line as before, and east of it the whole line, joined from the far east going west as index.html does it
c = np.array(roads['coast'][0]); o = np.argsort(c[:, 0]); d = ys[:, None] - np.interp(xs, c[o, 0], c[o, 1])[None, :]
line = max(roads['coast'], key=lambda q: q[0][0]); left = [q for q in roads['coast'] if q is not line]
while True:
    near = [q for q in left if q[0][0] <= line[-1][0] + 5 and math.dist(q[0], line[-1]) < 600]
    if not near: break
    q = min(near, key=lambda q: min(v[0] for v in q)); left.remove(q); line = line + q[1:]
sea = np.array([[line[0][0] + 3000, line[0][1] - 800]] + line + [[line[-1][0], -70000], [line[0][0] + 3000, -70000]]); sea = Path(sea).contains_points(pts).reshape(NY, NX)
d = np.where(xs[None, :] > c[:, 0].max(), ndimage.distance_transform_edt(~sea) * STEP, d); shore = np.clip(d / 250, 0, 1); shore = shore * shore * (3 - 2 * shore)
# hills reach 2 km from a road, as in the game's own ground. In Tutong's empty south (Labi, Ukong and the forest roads) they reach 1 km, to keep the download small
REACH = np.full((NY, NX), 2000.0)
if AREA == 'tutong': REACH = 2000 - 1000 * np.clip((YY - 6200) / 2000, 0, 1)
SCALE = {'tutong': .1}.get(AREA, .05)  # metres per step in the file
def ground(lines):
    dr = ndimage.distance_transform_edt(~raster(lines)) * STEP; w = np.clip((dw - 20) / 100, 0, 1); w = w * w * (3 - 2 * w); w = np.maximum(w, 1 - np.clip((dr - 18) / 20, 0, 1)); h = ndimage.gaussian_filter((.4 * (1 - w) + BASE * w) * shore, 1.0); m = np.clip((REACH - dr) / np.where(REACH < 2000, 450, 700), 0, 1); return h * m * m * (3 - 2 * m), dr
cell = lambda H, t: H[(t[1] - j0) * T:(t[1] - j0 + 1) * T + 1, (t[0] - i0) * T:(t[0] - i0 + 1) * T + 1]; inside = [t for t in have if i0 <= t[0] < i1 and j0 <= t[1] < j1]
was, _ = ground(roads['old']); e = np.concatenate([(cell(was, t) - orig[t]).ravel() for t in inside if t in orig] or [np.zeros(1)]); # the game's first ground has no tiles in Temburong
print(f'same recipe as the game: {len(inside)} tiles compared, middle half within {np.percentile(abs(e), 50):.2f} m, 95% within {np.percentile(abs(e), 95):.2f} m, largest {abs(e).max():.2f} m')
full, dr = ground(roads['now'])
# over water, the ground right under a new road is as high as the banks, never lower than 1 m
fresh = ndimage.distance_transform_edt(~raster(roads['fresh'])) * STEP; low = (fresh < 45) & (dw < 120); out = np.where(low, np.maximum(full, full + (np.maximum(full, 1.0) - full) * np.clip((45 - fresh) / 15, 0, 1)), full)
# round the places where the game's own roads stay (the Temburong Bridge's join) the ground stays as flat as the game has it now
for x, y, r in roads['keep']: q = np.clip((np.hypot(XX - x, YY - y) - r) / 500, 0, 1); out = out * q * q * (3 - 2 * q)
def grade(H):
    f = lambda x, y: ndimage.map_coordinates(H, [(y - GY0) / STEP, (x - GX0) / STEP], order=1, mode='nearest'); A = []
    for p in roads['fresh']:
        q = np.array(p); d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
        if d[-1] > 20: s = np.arange(0, d[-1] - 20, 10); x, y, x2, y2 = (np.interp(v, d, q[:, k]) for v in (s, s + 20) for k in (0, 1)); A.append(np.c_[(x + x2) / 2, (y + y2) / 2, abs(f(x2, y2) - f(x, y)) / 20])
    return np.concatenate(A)
# roads that come out steeper than 14% on these coarse heights: the ground round them is smoothed a little more, a few times over
g = grade(out); print(f'steeper than 15% before smoothing: {100 * (g[:, 2] > .15).mean():.2f}% of the new roads, steepest {100 * g[:, 2].max():.0f}%')
for n in range(40):
    b = g[g[:, 2] > .14]
    if not len(b): break
    m = np.zeros((NY, NX)); m[np.round((b[:, 1] - GY0) / STEP).astype(int), np.round((b[:, 0] - GX0) / STEP).astype(int)] = 1; m = np.clip(ndimage.gaussian_filter(ndimage.maximum_filter(m, 5), 1.5) * 1.6, 0, 1); out = out * (1 - m) + ndimage.gaussian_filter(out, 2.2) * m; g = grade(out)
print(f'after: {100 * (g[:, 2] > .15).mean():.2f}%, steepest {100 * g[:, 2].max():.0f}%')
# next to an area that has its ground already, that ground stays: away from this area's own roads it goes over into the neighbour's within 300 m
if AREA != 'tutong' and NEXT:
    theirs = np.full((NY, NX), np.nan)
    for t in inside: 
        if t in new_have: cell(theirs, t)[:] = have[t]
    k = np.clip((fresh - 60) / 300, 0, 1); k = np.where(np.isnan(theirs), 0, k * k * (3 - 2 * k)); out = out * (1 - k) + np.nan_to_num(theirs) * k
# along the west and south sides this ground runs into the game's own: the difference fades away over 600 m
edge = np.zeros((NY, NX), bool); diff = np.zeros((NY, NX))
for tj in range(j0, j1):
    if (i0 - 1, tj) in have: r = slice((tj - j0) * T, (tj - j0 + 1) * T + 1); edge[r, 0] = True; diff[r, 0] = have[(i0 - 1, tj)][:, -1] - out[r, 0]
for ti in range(i0, i1):
    if (ti, j1) in have: r = slice((ti - i0) * T, (ti - i0 + 1) * T + 1); edge[-1, r] = True; diff[-1, r] = have[(ti, j1)][0] - out[-1, r]
dist, (ji, ii) = ndimage.distance_transform_edt(~edge, return_indices=True); k = np.clip(1 - dist * STEP / 600, 0, 1); out = np.maximum(out + diff[ji, ii] * k * k * (3 - 2 * k), 0)
seam = [abs(cell(out, t)[:, 0] - have[(t[0] - 1, t[1])][:, -1]).max() for t in [(i0, tj) for tj in range(j0, j1)] if (t[0] - 1, t[1]) in have] + [abs(cell(out, (ti, j1 - 1))[-1] - have[(ti, j1)][0]).max() for ti in range(i0, i1) if (ti, j1) in have]; print('largest step where this ground meets the rest of the game\'s:', round(float(max(seam or [0])), 2), 'm')
tiles, blob = [], []
for tj in range(j0, j1):
    for ti in range(i0, i1):
        s = np.clip(np.round(cell(out, (ti, tj)) / SCALE), 0, 65535).astype(int)
        if (ti, tj) in have:
            if abs(s * SCALE - have[(ti, tj)]).max() < .25: continue
        elif s.max() * SCALE < .3: continue
        tiles.append([ti, tj]); f = s.ravel(); blob.append(np.diff(np.r_[0, f]).astype('<i2'))
b = np.concatenate(blob); by = b.view(np.uint8).reshape(-1, 2); data = base64.b64encode(np.r_[by[:, 0], by[:, 1]].tobytes()).decode()
open(os.path.join(ROOT, f'data-{AREA}-ground.js'), 'w').write(f'''// Bejaurr Stage 3 ground: heights under new roads where the game has none. Built by tools/build_ground.py; don't edit by hand.
window.BEJ_GROUND = window.BEJ_GROUND || {{}};
window.BEJ_GROUND.{AREA} = {{"v":1,"area":"{AREA}","source":"AWS Terrain Tiles (Mapzen terrarium), zoom 13, smoothed: the same as terrain2.bin","step":{STEP},"tile":{T},"scale":{SCALE},"tiles":{json.dumps(tiles, separators=(',', ':'))},"data":"{data}"}};
''')
new = [t for t in tiles if tuple(t) not in have]; print(len(tiles), 'tiles:', len(new), 'new,', len(tiles) - len(new), 'the game has already but different;', os.path.getsize(os.path.join(ROOT, f'data-{AREA}-ground.js')) // 1000, 'kB; highest', round(float(out.max()), 1), 'm')
