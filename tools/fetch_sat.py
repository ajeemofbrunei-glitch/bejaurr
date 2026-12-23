"""Ground colours for Bejaurr from the Sentinel-2 cloudless 2016 mosaic by EOX IT Services GmbH (https://s2maps.eu), CC BY 4.0,
contains modified Copernicus Sentinel data 2016. For every terrain tile (terrain2.json) the colour under each of its 33 x 33 points
is averaged over a 30 m cell and stored in one PNG, a tile to a 33 x 33 block, in the order of terrain2.json's tile list."""
import json, math, io, os, sys, time, urllib.request
from PIL import Image
LON0, LAT0 = 114.3175, 4.605
KX = 111320 * math.cos(math.radians(LAT0)); KY = 110574
m = json.load(open('terrain2.json')); T = m['tile']; N = T + 1; ST = m['step']; SPAN = T * ST
Z = 14
LAYERS = ['s2cloudless_3857', 's2cloudless-2016_3857']
cache = {}
def tile(x, y):
    k = (x, y)
    if k in cache: return cache[k]
    im = None
    for lay in LAYERS:
        url = f'https://tiles.maps.eox.at/wmts/1.0.0/{lay}/default/g/{Z}/{y}/{x}.jpg'
        for a in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'bejaurr-build/1.0'}), timeout=60) as r: im = Image.open(io.BytesIO(r.read())).convert('RGB'); break
            except Exception as e: err = e; time.sleep(2)
        if im is not None: break
    if im is None: print('tile failed', x, y, err); im = Image.new('RGB', (256, 256), (0, 0, 0))
    cache[k] = im; return im
def px(lon, lat):
    n = 2 ** Z; fx = (lon + 180) / 360 * n; fy = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
    return fx, fy
COLS = 32; rows = (len(m['tiles']) + COLS - 1) // COLS
out = Image.new('RGB', (COLS * N, rows * N), (0, 0, 0)); P = out.load()
for k, (ti, tj) in enumerate(m['tiles']):
    bx, by = m['x0'] + ti * SPAN, m['y0'] + tj * SPAN
    for j in range(N):
        for i in range(N):
            x, y = bx + i * ST, by + j * ST; acc = [0, 0, 0]; c = 0
            for dx in (-10, 0, 10):
                for dy in (-10, 0, 10):
                    lon, lat = LON0 + (x + dx) / KX, LAT0 - (y + dy) / KY; fx, fy = px(lon, lat); tx, ty = int(fx), int(fy)
                    p = tile(tx, ty).getpixel((min(255, int((fx - tx) * 256)), min(255, int((fy - ty) * 256))))
                    acc[0] += p[0]; acc[1] += p[1]; acc[2] += p[2]; c += 1
            P[(k % COLS) * N + i, (k // COLS) * N + j] = tuple(v // c for v in acc)
    if k % 50 == 0: print('tile', k, 'of', len(m['tiles']), 'cached', len(cache), flush=True)
os.makedirs('assets/sat', exist_ok=True)
out.save('assets/sat/ground.png', optimize=True)
json.dump({'cols': COLS, 'n': N, 'tiles': len(m['tiles']), 'source': 'Sentinel-2 cloudless 2016 by EOX IT Services GmbH (s2maps.eu), CC BY 4.0, contains modified Copernicus Sentinel data 2016'}, open('assets/sat/ground.json', 'w'))
print('done', out.size, os.path.getsize('assets/sat/ground.png'))
