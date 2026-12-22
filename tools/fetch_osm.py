"""Build data-kb.js: roads, buildings, coast, water and green areas from Seria west to Kuala Belait.

Map data (c) OpenStreetMap contributors, ODbL 1.0. Read through the Overpass API.
Same format as data.js: metres from lon 114.3175, lat 4.605, x = east, y = south.
"""
import json, math, sys, time, socket, urllib.request, urllib.parse
import xml.etree.ElementTree as ET
_gai = socket.getaddrinfo
socket.getaddrinfo = lambda *a, **k: [r for r in _gai(*a, **k) if r[0] == socket.AF_INET] or _gai(*a, **k)  # the runner has no IPv6 route

S, W, N, E = 4.560, 114.165, 4.625, 114.345   # south, west, north, east
LON0, LAT0 = 114.3175, 4.605
KX = 111320 * math.cos(math.radians(LAT0)); KY = 110574
OUT = sys.argv[1] if len(sys.argv) > 1 else 'data-kb.js'

Q = f"""[out:json][timeout:300];
(
  way["highway"~"^(motorway|trunk|primary|secondary|tertiary|residential|unclassified|living_street)(_link)?$"]({S},{W},{N},{E});
  way["building"]({S},{W},{N},{E});
  way["natural"="coastline"]({S},{W},{N},{E});
  way["waterway"~"^(river|canal|stream)$"]({S},{W},{N},{E});
  way["natural"="water"]({S},{W},{N},{E});
  way["natural"="wood"]({S},{W},{N},{E});
  way["landuse"="forest"]({S},{W},{N},{E});
  way["leisure"~"^(park|pitch)$"]({S},{W},{N},{E});
  way["landuse"~"^(grass|recreation_ground)$"]({S},{W},{N},{E});
);
out tags geom;"""

def fetch():
    for url in ('https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter', 'https://overpass.private.coffee/api/interpreter'):
        for attempt in range(3):
            try:
                req = urllib.request.Request(url, data=urllib.parse.urlencode({'data': Q}).encode(), headers={'User-Agent': 'bejaurr-build/1.0'})
                with urllib.request.urlopen(req, timeout=400) as r:
                    return json.load(r)
            except Exception as e:
                print('overpass failed', url, attempt, e); time.sleep(20)
    raise SystemExit('no overpass server answered')

def xy(p):
    return ((p['lon'] - LON0) * KX, -(p['lat'] - LAT0) * KY)

def rdp(pts, eps):
    if len(pts) < 3: return pts
    (ax, ay), (bx, by) = pts[0], pts[-1]
    dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy) or 1e-9
    dm, im = 0, 0
    for i in range(1, len(pts) - 1):
        d = abs((pts[i][0] - ax) * dy - (pts[i][1] - ay) * dx) / L
        if d > dm: dm, im = d, i
    if dm <= eps: return [pts[0], pts[-1]]
    return rdp(pts[:im + 1], eps)[:-1] + rdp(pts[im:], eps)

def hull(pts):
    pts = sorted(set(pts))
    if len(pts) < 3: return pts
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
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
    if h:
        h = h.replace('_link', '')
        return {'motorway': 'P', 'trunk': 'P', 'primary': 'P', 'secondary': 'S', 'tertiary': 'T'}.get(h, 'R')
    if t.get('natural') == 'coastline': return 'C'
    if 'waterway' in t or t.get('natural') == 'water': return 'W'
    if t.get('natural') == 'wood' or t.get('landuse') == 'forest': return 'F'
    return 'G'

def fetch_api():
    """OSM API /map in tiles, turned into the same shape as Overpass 'out geom'."""
    nodes, wys = {}, {}
    nx, ny = 6, 2
    for i in range(nx):
        for j in range(ny):
            w = W + (E - W) * i / nx; e = W + (E - W) * (i + 1) / nx; s_ = S + (N - S) * j / ny; n = S + (N - S) * (j + 1) / ny
            url = f'https://api.openstreetmap.org/api/0.6/map?bbox={w:.5f},{s_:.5f},{e:.5f},{n:.5f}'
            for attempt in range(4):
                try:
                    req = urllib.request.Request(url, headers={'User-Agent': 'bejaurr-build/1.0'})
                    with urllib.request.urlopen(req, timeout=300) as r: root = ET.parse(r).getroot()
                    break
                except Exception as ex:
                    print('osm api failed', url, attempt, ex); time.sleep(15)
            else: raise SystemExit('OSM API did not answer')
            for nd in root.iter('node'): nodes[nd.get('id')] = (float(nd.get('lat')), float(nd.get('lon')))
            for wy in root.iter('way'): wys[wy.get('id')] = ([x.get('ref') for x in wy.iter('nd')], {t.get('k'): t.get('v') for t in wy.iter('tag')})
            print('tile', i, j, len(nodes), len(wys)); time.sleep(2)
    els = []
    for wid, (refs, tags) in wys.items():
        if not any(k in tags for k in ('highway', 'building', 'natural', 'waterway', 'landuse', 'leisure')): continue
        g = [{'lat': nodes[r][0], 'lon': nodes[r][1]} for r in refs if r in nodes]
        els.append({'type': 'way', 'tags': tags, 'geometry': g})
    return {'elements': els}

import re
HW = re.compile(r'^(motorway|trunk|primary|secondary|tertiary|residential|unclassified|living_street)(_link)?$')
def wanted(t):
    return bool(HW.match(t.get('highway', ''))) or 'building' in t or t.get('natural') in ('coastline', 'water', 'wood') or t.get('waterway') in ('river', 'canal', 'stream') or t.get('landuse') in ('forest', 'grass', 'recreation_ground') or t.get('leisure') in ('park', 'pitch')

try: d = fetch_api()
except SystemExit as ex: print(ex); d = fetch()
ways, blds = [], []
for el in d.get('elements', []):
    if el.get('type') != 'way' or 'geometry' not in el: continue
    t = el.get('tags', {})
    if not wanted(t): continue
    pts = [xy(p) for p in el['geometry']]
    if 'building' in t and 'highway' not in t:
        if len(pts) < 3: continue
        _, cx, cy, w, dd, a = obb(pts)
        if w < 3 or dd < 3 or w > 250 or dd > 250: continue
        blds.append(f"{round(cx)},{round(cy)},{round(w)},{round(dd)},{round(a * 100)}")
        continue
    c = code(t); eps = 1.5 if c in 'PSTR' else 4
    pts = rdp(pts, eps)
    s = ' '.join(f"{round(x)},{round(y)}" for x, y in pts)
    if len(pts) >= 2:
        nm = (t.get('name:en') or t.get('name') or '').replace('|', ' ').replace('`', "'").strip()
        trunk = '1' if t.get('highway', '').replace('_link', '') in ('motorway', 'trunk') else ''
        ways.append(f"{c}|{s}|{nm}|{trunk}" if c in 'PSTR' and (nm or trunk) else f"{c}|{s}")
order = 'PSTRCWFG'; ways.sort(key=lambda l: order.index(l[0]))
with open(OUT, 'w') as f:
    f.write('// Seria to Kuala Belait, Brunei. Map data (c) OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright\n')
    f.write(f'// Read through the Overpass API on {time.strftime("%d %b %Y")}, bbox {W},{S},{E},{N}.\n')
    f.write('// Coordinates are metres from lon 114.3175, lat 4.605: x = east, y = south.\n')
    f.write('// Line codes: P trunk/primary, S secondary, T tertiary, R residential/unclassified,\n// C coastline, W water or river, F wood, G park/pitch/grass.\n')
    f.write('window.SERIA_WAYS = `' + '\n'.join(ways) + '`;\n')
    f.write('window.SERIA_BLD = "' + ' '.join(blds) + '";\n')
import collections
print('ways', len(ways), collections.Counter(l[0] for l in ways), 'buildings', len(blds))
