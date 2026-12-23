"""Read OpenStreetMap east of Jerudong to Bandar Seri Begawan (Gadong, the airport, Berakas, Lambak, Sungai Tilong), in small tiles near the roads there.

Map data (c) OpenStreetMap contributors, ODbL 1.0. Read from the OSM API.
Writes the same line format as data-kb.js (before clipping): metres from lon 114.3175, lat 4.605.
"""
import math, sys, time, socket, urllib.request, re
import xml.etree.ElementTree as ET
_gai = socket.getaddrinfo
socket.getaddrinfo = lambda *a, **k: [r for r in _gai(*a, **k) if r[0] == socket.AF_INET] or _gai(*a, **k)

LON0, LAT0 = 114.3175, 4.605
KX = 111320 * math.cos(math.radians(LAT0)); KY = 110574
OUT = sys.argv[1] if len(sys.argv) > 1 else 'data-bsb.raw.js'
# rough line of the route (lon, lat): Seria, Lumut, Sungai Liang, Tutong, Kiudang turn, Jerudong
ROUTE = [(114.84, 4.95), (114.88, 4.925), (114.916, 4.907), (114.94, 4.94), (114.952, 4.965), (114.976, 4.962)]
# and the Muara–Tutong Highway along the coast, from where the old map stops to Gadong
HWY = [(114.85, 4.962), (114.887, 4.977), (114.92, 4.983), (114.955, 4.986), (114.976, 4.962)]
STEP, NEAR = 0.02, 0.03

def dseg(px, py, a, b):
    (ax, ay), (bx, by) = a, b; dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L2)); return math.hypot(px - ax - dx * t, py - ay - dy * t)

tiles = []
lon = 114.82
while lon < 115.0:
    lat = 4.87
    while lat < 4.99:
        c = (lon + STEP / 2, lat + STEP / 2)
        if min(dseg(c[0], c[1], ROUTE[i], ROUTE[i + 1]) for i in range(len(ROUTE) - 1)) < NEAR or min(dseg(c[0], c[1], HWY[i], HWY[i + 1]) for i in range(len(HWY) - 1)) < .016: tiles.append((lon, lat))
        lat += STEP
    lon += STEP
print('tiles', len(tiles))

nodes, wys = {}, {}
for k, (w, s) in enumerate(tiles):
    url = f'https://api.openstreetmap.org/api/0.6/map?bbox={w:.4f},{s:.4f},{w + STEP:.4f},{s + STEP:.4f}'
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'bejaurr-build/1.0'})
            with urllib.request.urlopen(req, timeout=300) as r: root = ET.parse(r).getroot()
            break
        except Exception as ex:
            print('osm api failed', url, attempt, ex); time.sleep(20)
    else: raise SystemExit('OSM API did not answer')
    for nd in root.iter('node'): nodes[nd.get('id')] = (float(nd.get('lat')), float(nd.get('lon')))
    for wy in root.iter('way'): wys[wy.get('id')] = ([x.get('ref') for x in wy.iter('nd')], {t.get('k'): t.get('v') for t in wy.iter('tag')})
    print('tile', k, len(nodes), len(wys), flush=True); time.sleep(1.5)

HW = re.compile(r'^(motorway|trunk|primary|secondary|tertiary|residential|unclassified|living_street)(_link)?$')
def wanted(t):
    return bool(HW.match(t.get('highway', ''))) or 'building' in t or t.get('natural') in ('coastline', 'water', 'wood') or t.get('waterway') in ('river', 'canal', 'stream') or t.get('landuse') in ('forest', 'grass', 'recreation_ground') or t.get('leisure') in ('park', 'pitch')
def xy(lat, lon): return ((lon - LON0) * KX, -(lat - LAT0) * KY)

def rdp(pts, eps):
    if len(pts) < 3: return pts
    (ax, ay), (bx, by) = pts[0], pts[-1]; dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy) or 1e-9
    dm, im = 0, 0
    for i in range(1, len(pts) - 1):
        d = abs((pts[i][0] - ax) * dy - (pts[i][1] - ay) * dx) / L
        if d > dm: dm, im = d, i
    if dm <= eps: return [pts[0], pts[-1]]
    return rdp(pts[:im + 1], eps)[:-1] + rdp(pts[im:], eps)

def hull(pts):
    pts = sorted(set(pts))
    if len(pts) < 3: return pts
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]

def obb(pts):
    h = hull(pts); best = None
    for i in range(len(h)):
        ax, ay = h[i]; bx, by = h[(i + 1) % len(h)]
        a = math.atan2(by - ay, bx - ax); c, s = math.cos(a), math.sin(a)
        us = [x * c + y * s for x, y in h]; vs = [-x * s + y * c for x, y in h]
        area = (max(us) - min(us)) * (max(vs) - min(vs))
        if best is None or area < best[0]:
            u0, v0 = (max(us) + min(us)) / 2, (max(vs) + min(vs)) / 2
            best = (area, u0 * c - v0 * s, u0 * s + v0 * c, max(us) - min(us), max(vs) - min(vs), a)
    return best

def code(t):
    h = t.get('highway', '')
    if h: return {'motorway': 'P', 'trunk': 'P', 'primary': 'P', 'secondary': 'S', 'tertiary': 'T'}.get(h.replace('_link', ''), 'R')
    if t.get('natural') == 'coastline': return 'C'
    if 'waterway' in t or t.get('natural') == 'water': return 'W'
    if t.get('natural') == 'wood' or t.get('landuse') == 'forest': return 'F'
    return 'G'

ways, blds = [], []
for wid, (refs, t) in wys.items():
    if not wanted(t): continue
    pts = [xy(*nodes[r]) for r in refs if r in nodes]
    if len(pts) < 2: continue
    if 'building' in t and 'highway' not in t:
        if len(pts) < 3: continue
        _, cx, cy, w, dd, a = obb(pts)
        if 3 <= w <= 250 and 3 <= dd <= 250: blds.append(f"{round(cx)},{round(cy)},{round(w)},{round(dd)},{round(a * 100)}")
        continue
    c = code(t); e = 1.5 if c in 'PSTR' else 4
    if len(pts) > 3 and pts[0] == pts[-1]:
        # a closed ring (a roundabout): simplify each half, or the whole ring shrinks to one point
        h = len(pts) // 2; pts = rdp(pts[:h + 1], e)[:-1] + rdp(pts[h:], e)
    else: pts = rdp(pts, e)
    s = ' '.join(f"{round(x)},{round(y)}" for x, y in pts)
    nm = (t.get('name:en') or t.get('name') or '').replace('|', ' ').replace('`', "'").strip()
    trunk = '1' if t.get('highway', '').replace('_link', '') in ('motorway', 'trunk') else ''
    ways.append(f"{c}|{s}|{nm}|{trunk}" if c in 'PSTR' and (nm or trunk) else f"{c}|{s}")
with open(OUT, 'w') as f:
    f.write('// Jerudong to Bandar Seri Begawan, Brunei. Map data (c) OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright\n')
    f.write('window.SERIA_WAYS = `' + '\n'.join(ways) + '`;\n')
    f.write('window.SERIA_BLD = "' + ' '.join(blds) + '";\n')
import collections
print('ways', len(ways), collections.Counter(l[0] for l in ways), 'buildings', len(blds))
