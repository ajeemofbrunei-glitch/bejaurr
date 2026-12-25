"""Read OpenStreetMap for Temburong: from Mentiri over the Temburong Bridge (Sultan Haji Omar Ali Saifuddien Bridge) across Brunei Bay to Labu and Bangar, in small tiles near that line.

Map data (c) OpenStreetMap contributors, ODbL 1.0. Read from the OSM API.
Writes the same line format as data-kb.js (before clipping): metres from lon 114.3175, lat 4.605.
"""
import math, sys, time, socket, urllib.request, re
import xml.etree.ElementTree as ET
_gai = socket.getaddrinfo
socket.getaddrinfo = lambda *a, **k: [r for r in _gai(*a, **k) if r[0] == socket.AF_INET] or _gai(*a, **k)

LON0, LAT0 = 114.3175, 4.605
KX = 111320 * math.cos(math.radians(LAT0)); KY = 110574
OUT = sys.argv[1] if len(sys.argv) > 1 else 'data-tem.raw.js'
# rough line (lon, lat): Mentiri, along the bridge (its middle is at 4.8857 N 115.0818 E), Labu, down to Bangar town
# the bridge lands at Labu near 4.7587 N 115.1705 E, and Jalan Labu runs west from there to Bangar
PATH = [(115.00, 4.97), (115.04, 4.935), (115.0818, 4.8857), (115.12, 4.83), (115.1705, 4.7587), (115.16, 4.745), (115.12, 4.725), (115.08, 4.71), (115.065, 4.705)]
STEP, NEAR = 0.02, 0.045
BANGAR = (115.04, 4.685, 115.10, 4.74)
def dseg(px, py, a, b):
    (ax, ay), (bx, by) = a, b; dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L2)); return math.hypot(px - ax - dx * t, py - ay - dy * t)
tiles = []
lon = 114.98
while lon < 115.22:
    lat = 4.66
    while lat < 5.0:
        c = (lon + STEP / 2, lat + STEP / 2)
        if (BANGAR[0] <= c[0] <= BANGAR[2] and BANGAR[1] <= c[1] <= BANGAR[3]) or min(dseg(c[0], c[1], PATH[i], PATH[i + 1]) for i in range(len(PATH) - 1)) < NEAR: tiles.append((lon, lat))
        lat += STEP
    lon += STEP
print('tiles', len(tiles))

nodes, wys, wrels = {}, {}, set()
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
    for rl in root.iter('relation'):
        t = {x.get('k'): x.get('v') for x in rl.iter('tag')}
        if t.get('type') == 'multipolygon' and (t.get('natural') == 'water' or t.get('waterway') == 'riverbank' or t.get('water') == 'river'): wrels.add(rl.get('id'))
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
    br = 'b' if t.get('bridge') and c in 'PSTR' and len(pts) >= 2 and sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)) > 150 else ''
    ways.append(f"{c}|{s}|{nm}|{trunk}|{br}" if br else (f"{c}|{s}|{nm}|{trunk}" if c in 'PSTR' and (nm or trunk) else f"{c}|{s}"))
# big water areas mapped as multipolygons (the Brunei River through Bandar): read each whole, join its outer ways into rings, cut to the map's box
BOX = (xy(5.0, 114.98)[0], xy(5.0, 114.98)[1], xy(4.66, 115.22)[0], xy(4.66, 115.22)[1])  # x0, y0 (north), x1, y1 (south)
def clip(poly):
    def cut(pts, inside, inter):
        out = []
        for i in range(len(pts)):
            a, b = pts[i - 1], pts[i]
            if inside(b):
                if not inside(a): out.append(inter(a, b))
                out.append(b)
            elif inside(a): out.append(inter(a, b))
        return out
    def ix(a, b, X): t = (X - a[0]) / (b[0] - a[0]); return (X, a[1] + (b[1] - a[1]) * t)
    def iy(a, b, Y): t = (Y - a[1]) / (b[1] - a[1]); return (a[0] + (b[0] - a[0]) * t, Y)
    x0, y0, x1, y1 = BOX
    for inside, inter in ((lambda p: p[0] >= x0, lambda a, b: ix(a, b, x0)), (lambda p: p[0] <= x1, lambda a, b: ix(a, b, x1)), (lambda p: p[1] >= y0, lambda a, b: iy(a, b, y0)), (lambda p: p[1] <= y1, lambda a, b: iy(a, b, y1))):
        if not poly: break
        poly = cut(poly, inside, inter)
    return poly
nring = 0
for rid in sorted(wrels):
    try:
        req = urllib.request.Request(f'https://api.openstreetmap.org/api/0.6/relation/{rid}/full', headers={'User-Agent': 'bejaurr-build/1.0'})
        with urllib.request.urlopen(req, timeout=300) as r: root = ET.parse(r).getroot()
    except Exception as ex: print('relation failed', rid, ex); continue
    nd = {n.get('id'): (float(n.get('lat')), float(n.get('lon'))) for n in root.iter('node')}
    wd = {w.get('id'): [x.get('ref') for x in w.iter('nd')] for w in root.iter('way')}
    rel = next((x for x in root.iter('relation') if x.get('id') == rid), None)
    if rel is None: print('relation missing', rid); continue
    parts = [[xy(*nd[r]) for r in wd[m.get('ref')] if r in nd] for m in rel.iter('member') if m.get('type') == 'way' and m.get('role') in ('outer', '') and m.get('ref') in wd]
    parts = [p for p in parts if len(p) >= 2]
    rings, opened = [], []
    while parts:
        cur = parts.pop(0)
        while cur[0] != cur[-1]:
            for i, p in enumerate(parts):
                if p[0] == cur[-1]: cur += p[1:]
                elif p[-1] == cur[-1]: cur += p[::-1][1:]
                elif p[-1] == cur[0]: cur = p + cur[1:]
                elif p[0] == cur[0]: cur = p[::-1] + cur[1:]
                else: continue
                parts.pop(i); break
            else: break
        if cur[0] == cur[-1] and len(cur) > 3: rings.append(cur)
        else: opened.append((len(cur), round(math.dist(cur[0], cur[-1]))))
    print('relation', rid, {x.get('k'): x.get('v') for x in rel.iter('tag')}.get('name', ''), 'members', len(list(rel.iter('member'))), 'ways got', len(wd), 'rings', len(rings), 'left open', opened[:6], flush=True)
    for r in rings:
        c = clip(r[:-1])
        print('  ring', len(r), 'clipped', len(c))
        if len(c) < 3: continue
        h = len(c) // 2; c = rdp(c[:h + 1], 4)[:-1] + rdp(c[h:] + [c[0]], 4)  # each half on its own, or a closed ring shrinks to one point
        if len(c) < 4: continue
        if c[0] != c[-1]: c.append(c[0])
        ways.append('W|' + ' '.join(f"{round(x)},{round(y)}" for x, y in c)); nring += 1
    time.sleep(1.5)
print('water relations', len(wrels), 'rings', nring)
with open(OUT, 'w') as f:
    f.write('// Temburong, Brunei: the bridge and Bangar. Map data (c) OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright\n')
    f.write('window.SERIA_WAYS = `' + '\n'.join(ways) + '`;\n')
    f.write('window.SERIA_BLD = "' + ' '.join(blds) + '";\n')
import collections
print('ways', len(ways), collections.Counter(l[0] for l in ways), 'buildings', len(blds))
