#!/usr/bin/env python3
"""Buildings around the seven McDonald's: makes places/<store>.js and tools/places/inventory/<store>.csv.

Reads (made by the helpers beside this file, see places/README.md): outlines, names and kinds from Overture Maps, heights from Google Open
Buildings 2.5D (2023), roof colours from a cloud-free middle value of Sentinel-2 pictures, and the game's own roads and stores as they stand.
Nothing here changes a road or a store: an outline that reaches a road, a footpath, a store, its car park or its drive-thru lane is cut back.
Hand-made notes for single buildings (wall colour, sign, look, source) are in tools/places/looks/<store>.json, by OpenStreetMap number.
Usage: build_places.py <data folder> <store> [<store> ...]"""
import sys, os, json, math, csv, pickle, base64
import numpy as np, shapely
from shapely import affinity
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely.ops import unary_union
import rasterio.features, pyproj

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
DATA = sys.argv[1]
LON0, LAT0 = 114.3175, 4.605
KX = 111320 * math.cos(math.radians(LAT0)); KY = 110574
RAD = {'jerudong': 680, 'jpmc': 430, 'empire': 460, 'polo': 330, 'beach': 270, 'bukit': 230, 'bandar': 620, 'tutong': 620, 'bangar': 500, 'muara': 620, 'sengkurong': 480, 'mulaut': 450, 'limau': 400, 'lamunin': 400, 'pekan': 230, 'post_muara': 150, 'kiulap': 440, 'menglait': 400, 'regent': 270, 'matamata': 380, 'gadongw': 330, 'kumbang': 270, 'gadong': 350, 'ripas': 500, 'mabohai': 420, 'beribi': 480, 'beribiw': 380, 'thewalk': 340, 'telanai': 450, 'jangsak': 450, 'jangsakw': 420, 'warisan': 420, 'estet': 450, 'penghubung': 330, 'serusop': 400, 'anggerek': 420, 'manggis': 460, 'lambind': 480, 'abraco': 340, 'salamind': 460, 'salam': 420, 'mabohaimall': 270, 'onecity': 200}  # metres round each store; Jerudong reaches over the whole park, jpmc is the two hospitals by the sea and BRIDEX; empire, polo, beach and bukit are the coast north of it (no store there); bandar, tutong, bangar and muara are town centres, the last four villages
NOT_IN = {'mabohaimall': ['mabohai'], 'ripas': ['bandar', 'kumbang'], 'mabohai': ['ripas', 'kumbang', 'kiulap'], 'beribiw': ['beribi'], 'thewalk': ['beribi', 'beribiw'], 'jangsakw': ['jangsak'], 'warisan': ['beribiw'], 'estet': ['matamata', 'gadongw'], 'penghubung': ['menglait'], 'serusop': ['airport'], 'anggerek': ['airport', 'serusop'], 'abraco': ['lambind'], 'kiulap': ['gadong'], 'menglait': ['gadong', 'kiulap'], 'regent': ['gadong', 'kiulap', 'menglait'], 'matamata': ['gadong'], 'gadongw': ['gadong', 'matamata'], 'kumbang': ['kiulap', 'menglait'], 'polo': ['jpmc'], 'pekan': ['muara', 'post_muara']}  # circles that overlap: a building in both belongs to the one named here (pekan is Muara's old town square by the port, just outside muara's circle; post_muara is made by tools/posts)
STORE = {'kb': (-9919, 1741, 'kb'), 'seria': (864, -1097, 'seria'), 'jerudong': (57291.3, -36840.2, 'jerudong'), 'gadong': (66450, -33367, 'bandar'),
         'airport': (69010, -37066, 'bandar'), 'lambak': (70350.2, -39812.6, 'bandar'), 'tilong': (73009.1, -39493.2, 'bandar'), 'jpmc': (57190, -38110, 'jerudong'),
         'empire': (59430, -39980, 'jerudong'), 'polo': (56850, -37690, 'jerudong'), 'beach': (57975, -38740, 'jerudong'), 'bukit': (58985, -38960, 'jerudong'), 'bandar': (69230, -31500, 'bandar'),
         'tutong': (37750, -22250, 'tutong'), 'bangar': (83700, -11430, 'temburong'), 'muara': (82850, -46720, 'bandar'), 'sengkurong': (58080, -31130, 'jerudong'), 'mulaut': (58650, -28800, 'jerudong'), 'limau': (55250, -18180, 'jerudong'), 'lamunin': (44250, -8600, 'tutong'), 'pekan': (83520, -46580, 'bandar'), 'post_muara': (83775.3, -46695.4, 'bandar'),
         'kiulap': (67640, -32850, 'bandar'), 'menglait': (67230, -33560, 'bandar'), 'regent': (66960, -33040, 'bandar'), 'matamata': (66160, -34440, 'bandar'), 'gadongw': (66450, -33850, 'bandar'), 'kumbang': (68010, -33170, 'bandar'),
         'ripas': (68520, -32080, 'bandar'), 'mabohai': (68780, -32860, 'bandar'), 'beribi': (65180, -31880, 'bandar'), 'beribiw': (64600, -32000, 'bandar'), 'thewalk': (64420, -31330, 'bandar'), 'telanai': (63650, -30560, 'bandar'), 'jangsak': (61950, -30420, 'bandar'), 'jangsakw': (61150, -30330, 'bandar'), 'warisan': (64780, -32800, 'bandar'), 'estet': (65600, -33800, 'bandar'), 'penghubung': (67300, -34150, 'bandar'), 'serusop': (69800, -37480, 'bandar'), 'anggerek': (69500, -36560, 'bandar'), 'manggis': (71800, -37950, 'bandar'), 'lambind': (70880, -41650, 'bandar'), 'abraco': (70400, -40980, 'bandar'), 'salamind': (74080, -42300, 'bandar'), 'salam': (73850, -41150, 'bandar'), 'mabohaimall': (69320, -33560, 'bandar'), 'onecity': (74500, -39780, 'bandar')}  # from kiulap on: the streets of Bandar's districts (tools/streets/README.md)
RAD.update(bunut=330, rimba=345); NOT_IN.update(rimba=['matamata']); STORE.update(bunut=(59870, -31480, 'bandar'), rimba=(66150, -35160, 'bandar'))  # the shops round Hua Ho Tanjong Bunut, and Rimba's two shop complexes (tools/places/AROUND.md)
UTM = pyproj.Transformer.from_crs(4326, 32650, always_xy=True)
def lonlat(x, y): return x / KX + LON0, -y / KY + LAT0
def polys(g): return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > .5]
def rect(x, y, hw, hd, a): return affinity.translate(affinity.rotate(box(-hw, -hd, hw, hd), a, origin=(0, 0), use_radians=True), x, y)
def hexc(c): return '#%02x%02x%02x' % tuple(int(max(0, min(255, v))) for v in c)

class Raster:
    """a small picture round a store, in UTM metres"""
    def __init__(s, A, e, n, R, zone=50): s.A, s.e, s.n, s.R = A, e, n, R; s.px = 2 * R / A.shape[-1]; s.t = UTM if zone == 50 else pyproj.Transformer.from_crs(4326, 32600 + zone, always_xy=True); s.back = pyproj.Transformer.from_crs(32600 + zone, 4326, always_xy=True)
    def to(s, g):  # game metres to pixels
        def f(a): e, n = s.t.transform(*lonlat(a[:, 0], a[:, 1])); return np.column_stack(((e - s.e + s.R) / s.px, (s.n + s.R - n) / s.px))
        return shapely.transform(g, f)
    def fro(s, g):
        def f(a): lon, lat = s.back.transform(a[:, 0] * s.px + s.e - s.R, s.n + s.R - a[:, 1] * s.px); return np.column_stack(((np.asarray(lon) - LON0) * KX, -(np.asarray(lat) - LAT0) * KY))
        return shapely.transform(g, f)
    def values(s, g, inset=0):
        q = g.buffer(-inset); q = q if q.area > 40 else g; p = s.to(q); x0, y0, x1, y1 = p.bounds; h, w = s.A.shape[-2:]
        xs = np.arange(max(0, int(x0)), min(w, int(x1) + 1)); ys = np.arange(max(0, int(y0)), min(h, int(y1) + 1))
        if not len(xs) or not len(ys): return s.A[..., :0, 0]
        X, Y = np.meshgrid(xs, ys); m = shapely.contains_xy(p, X + .5, Y + .5)
        if not m.any(): c = p.centroid; m = (np.abs(X + .5 - c.x) < 1) & (np.abs(Y + .5 - c.y) < 1)
        return s.A[..., Y[m], X[m]]

def boxes_in(g, most=7, road=None):
    """turned boxes that fill an outline without leaving it: the game stops cars and people with boxes"""
    m = g.minimum_rotated_rectangle; c = list(m.exterior.coords); e = max(((math.hypot(c[i + 1][0] - c[i][0], c[i + 1][1] - c[i][1]), i) for i in range(4))); i = e[1]
    a = math.atan2(c[i + 1][1] - c[i][1], c[i + 1][0] - c[i][0]); o = m.centroid
    if g.area > .93 * m.area and (road is None or not m.intersects(road)): L = e[0]; return [(o.x, o.y, L, m.area / L, a)]
    q = affinity.rotate(affinity.translate(g, -o.x, -o.y), -a, origin=(0, 0), use_radians=True).buffer(.25); x0, y0, x1, y1 = q.bounds; st = 1. if g.area > 150 else .5
    nx, ny = max(1, int((x1 - x0) / st)), max(1, int((y1 - y0) / st)); X, Y = np.meshgrid(x0 + (np.arange(nx) + .5) * st, y0 + (np.arange(ny) + .5) * st); M = shapely.contains_xy(q, X, Y); tot = M.sum(); out = []
    while len(out) < most and M.sum() > .05 * tot:
        best = (0,); H = np.zeros(nx, int)
        for j in range(ny):
            H = np.where(M[j], H + 1, 0); stack = []
            for k in range(nx + 1):
                h = H[k] if k < nx else 0; s = k
                while stack and stack[-1][1] >= h:
                    s, hh = stack.pop(); ar = hh * (k - s)
                    if ar > best[0]: best = (ar, s, k, j - hh + 1, j + 1)
                stack.append((s, h))
        ar, i0, i1, j0, j1 = best
        if ar * st * st < 6: break
        M[j0:j1, i0:i1] = False; w, d = (i1 - i0) * st, (j1 - j0) * st; u, v = x0 + (i0 + i1) / 2 * st, y0 + (j0 + j1) / 2 * st
        out.append((o.x + u * math.cos(a) - v * math.sin(a), o.y + u * math.sin(a) + v * math.cos(a), w, d, a))
    return out

def storey_height(b, h, kind):
    """wall height in metres and how we know it. The 2.5D data reads low houses about 3 m too tall (checked against known floors), so those are trimmed"""
    p50 = h[0] if h else 0
    if kind == 'house': f = b['fl'] or (2 if p50 >= 5.6 else 1); return f * 3.1 + .3, f, ('floors from OpenStreetMap' if b['fl'] else 'floors read from 2.5D height')
    if p50 < 2.5: return (b['fl'] or 1) * 3.3 + .3, b['fl'] or 1, 'guess: no height data'
    v = p50 - (2.2 if p50 < 6 else 1.2 if p50 < 8 else 0); f = b['fl'] or max(1, round(v / 3.5)); return max(3.2, v), f, '2.5D height' + (', floors from OpenStreetMap' if b['fl'] else ', floors estimated')

def tiers(g, H):
    """parts of a big building that stand higher than the rest, from the height picture: [(outline, height)], the lowest first"""
    v = H.values(g, 2)
    if g.area < 1300 or v.size < 200: return None
    lo, hi = np.percentile(v, [12, 96])
    if hi - lo < 6: return None
    p = H.to(g); x0, y0, x1, y1 = [int(q) for q in p.bounds]; h, w = H.A.shape[-2:]; x0, y0, x1, y1 = max(0, x0 - 2), max(0, y0 - 2), min(w, x1 + 3), min(h, y1 + 3); Z = H.A[y0:y1, x0:x1].astype('float32')
    inside = rasterio.features.rasterize([(p, 1)], out_shape=Z.shape, transform=rasterio.Affine(1, 0, x0, 0, 1, y0)) > 0
    # one-dimensional k-means: the few levels the roof stands on
    k = 2 if hi - lo < 12 else 3 if hi - lo < 25 else 4; c = np.linspace(lo, hi, k); vv = Z[inside]
    for _ in range(30): l = np.abs(vv[:, None] - c[None]).argmin(1); c = np.array([vv[l == i].mean() if (l == i).any() else c[i] for i in range(k)])
    c = np.sort(c); out = [(g, float(c[0]))]
    for i in range(1, k):
        if c[i] - c[i - 1] < 2.5: continue
        M = (inside & (Z > (c[i] + c[i - 1]) / 2)).astype('uint8'); M = rasterio.features.sieve(M, 240); shp = [shapely.geometry.shape(s) for s, q in rasterio.features.shapes(M, mask=M > 0, transform=rasterio.Affine(1, 0, x0, 0, 1, y0)) if q]
        q = H.fro(unary_union(shp)) if shp else None
        if q is None: continue
        q = q.buffer(1.6, join_style=2).buffer(-3.2, join_style=2).buffer(1.6, join_style=2).simplify(2.2).intersection(g)
        # a level that covers nearly the whole outline simply is the outline
        for r in polys(q):
            if r.area < 70: continue
            r = Polygon(r.exterior, [i2 for i2 in r.interiors if Polygon(i2).area > 60])
            near = r.boundary.length; out.append((r, float(c[i])))
    return out if len(out) > 1 else None

def build(k):
    R = RAD.get(k, 350); X0, Y0, pack = STORE[k]; C = Point(X0, Y0); P = pickle.load(open(f'{DATA}/prep.pkl', 'rb'))[k]; svc = pickle.load(open(f'{DATA}/svc.pkl', 'rb'))[k]; G = json.loads(open(f'{DATA}/game.txt').readline().split(' EVAL ', 1)[1])[k]
    z = np.load(f'{DATA}/h_{k}.npz'); H = Raster(z['A'][1].astype('float32'), float(z['e']), float(z['n']), float(z['R'])); s = np.load(f'{DATA}/s2_{k}.npz'); S2 = Raster(s['med'], float(s['e']), float(s['n']), float(s['R']), int(s['z']))
    lp = f'{ROOT}/tools/places/looks/{k}.json'; LOOK = json.load(open(lp)) if os.path.exists(lp) else {}; looks = LOOK.get('buildings', {})
    # what must stay clear: roads with their footpath, the store, its paved forecourt and its drive-thru lane
    seg = [(LineString([(a, b), (c, d)]), w, t, tr) for a, b, c, d, w, t, nm, tr in G['s'] if math.hypot(a - c, b - d) > .05]
    road = unary_union([l.buffer(w / 2 + (2.45 if t != 'R' and not tr else 1.4), cap_style=1) for l, w, t, tr in seg]); tarmac = unary_union([l.buffer(w / 2 - .25) for l, w, t, tr in seg])
    st = next((b for b in G['b'] if b[5]), None); store = rect(*st[:5]) if st else Polygon(); pave = [store.buffer(.35, join_style=2)] if st else []
    for l in G['lots']: q = [(l['x'] + l['ux'] * a + l['uy'] * b, l['y'] + l['uy'] * a - l['ux'] * b) for a, b in ((l['s0'], -l['t']), (l['s1'], -l['t']), (l['s1'], l['t']), (l['s0'], l['t']))]; pave.append(Polygon(q).buffer(.6, join_style=2))
    keep = unary_union(pave); clear = unary_union([road, keep]); big = [b for b in G['b'] if b[6]]
    out, rows, used, own = [], [], [], []
    order = sorted(P, key=lambda b: (b['src'] != 'OpenStreetMap', -b['area']))
    for b in order:
        b['rec'] = b['rec'] or 'Overture ' + b['id']
        g = b['g'].buffer(0); osm = b['src'] == 'OpenStreetMap'; ref = ('OSM ' + b['rec'].split('@')[0].replace('w', 'way ').replace('r', 'relation ')) if osm else ('Google Open Buildings ' if 'Google' in b['src'] else 'Microsoft ML Buildings ') + b['rec']
        L = looks.get(b['rec'].split('@')[0], {}); row = dict(ref=ref, name=L.get('name') or b['name'] or '', c=g.centroid, osm=osm, b=b, L=L)
        def drop(why): row.update(used='no', why=why); rows.append(row)
        if L.get('skip'): drop(L['skip']); continue
        if b['g'].centroid.distance(C) > R or any(b['g'].centroid.distance(Point(STORE[q][:2])) < RAD.get(q, 350) + (25 if k == 'polo' else 0) for q in NOT_IN.get(k, [])): continue
        if L.get('own'): used.append(g); own.append(g) if isinstance(L['own'], str) else None; row.update(used='yes', kind=L.get('style', 'plain'), guess=False, h=L.get('h', b['h'][0] if b['h'] else 0), fl=L.get('floors', 1), how='2.5D height', cut=0, roof=L.get('roof'), roofs='Sentinel-2', wall=L.get('wall')); rows.append(row); continue  # drawn by its own model in places-park.js, or, where own is the model's name, in places-town.js (then its stopping boxes come from the outline, here)
        if b['name'] and 'McDonald' in b['name'] or st and g.intersection(store).area > .6 * g.area: drop("the McDonald's itself: kept as it is in the game"); continue
        if any(g.distance(Point(q[0], q[1])) < 4 or g.intersects(rect(q[0], q[1], q[2], q[3], q[4])) for q in big): drop('already has its own model in the game'); continue
        if not osm and (g.area < 40 or (b['pr'] or 0) < .5 or not b['h'] or b['h'][0] < 2.5): drop('machine-made outline that the 2023 height data does not confirm, or under 40 m2'); continue
        if used and any(u.intersects(g) and u.intersection(g).area > .25 * g.area for u in used): drop('overlaps a building already placed'); continue
        full = g.area; g = g.difference(clear); g = g.difference(unary_union([u for u in used if u.intersects(g)]).buffer(.05)) if any(u.intersects(g) for u in used) else g
        if 'cut' in L: a0, b0, a1, b1 = L['cut']; g = g.difference(Polygon([(X0 + a0, Y0 + b0), (X0 + a1, Y0 + b0), (X0 + a1, Y0 + b1), (X0 + a0, Y0 + b1)]))  # a part taken out by hand, metres from the store
        g = g.buffer(-.9, join_style=2).buffer(.9, join_style=2) if g.geom_type != 'Polygon' or g.area < full * .995 else g
        ps = [q for q in polys(g) if q.area > max(14, .06 * full)]
        if not ps or sum(q.area for q in ps) < (.3 if osm else .7) * full: drop('stands on a road, footpath or store site in the game'); continue
        cut = 1 - sum(q.area for q in ps) / full
        area = full; ho = b['h']; hh = ho[0] if ho else 0
        kind = L.get('style') or ('house' if b['cls'] in ('house', 'hut') or b['sub'] == 'residential' and area < 700 else 'school' if b['cls'] == 'school' else 'flats' if b['cls'] in ('apartments', 'residential', 'terrace') else 'mosque' if b['cls'] == 'mosque' or 'Surau' in (b['name'] or '') else 'canopy' if b['cls'] in ('roof', 'carport', 'shelter') else 'shop' if b['cls'] in ('commercial', 'retail') else None)
        guess = kind is None
        if guess: kind = 'house' if area < 420 and hh < 9 else 'shop' if hh >= 7.5 and area < 3500 else 'plain'
        wh, fl, how = storey_height(b, ho, kind); wh = L.get('h', wh); fl = L.get('floors', fl)
        if 'h' in L: how = L.get('hs', 'set by hand, see the note')
        if kind == 'canopy' and 'h' not in L: wh = min(wh, 5.6 if area > 250 and b['cls'] == 'roof' else 3.2)
        rc = None; ra = area >= 170
        if ra: v = S2.values(b['g'], 4); v = np.median(v, axis=1) / 10000; rc = np.clip(v * 1.9, 0, 1) ** (1 / 2.2) * 255; rc = rc.mean() + (rc - rc.mean()) * (1.75 if v[0] > v[2] * 1.35 else 1.2)
        roofc = L.get('roof') or (hexc(rc) if rc is not None else None); wall = L.get('wall')
        for q in ps: used.append(q)
        out.append(dict(nm=b['name'], ps=ps, k=kind, h=wh, f=fl, wall=wall, roof=roofc, tiers=None if kind in ('house', 'canopy', 'mosque', 'school') or L.get('flat') else [t for q in ps for t in (tiers(q, H) or [(q, None)])], L=L, area=area))
        row.update(used='yes', kind=kind, guess=guess, h=wh, fl=fl, how=how, cut=cut, roof=roofc, roofs='set by hand' if L.get('roof') else 'Sentinel-2' if rc is not None else 'typical for the area, not checked', wall=wall); rows.append(row)
    bl = unary_union(used) if used else Polygon()
    # the name on the building, in plain letters, on the side that looks at the nearest road (names from OpenStreetMap; where it hangs is a guess unless a photo shows it)
    street = [l for l, w, t, tr in seg]
    for o in out:
        nm = o['L'].get('signText') or o['nm']
        if 'sign' in o['L'] or not nm or o['L'].get('signText') == '' or o['area'] < 260 or o['k'] in ('house', 'canopy', 'mosque'): continue
        q = max(o['ps'], key=lambda g: g.area); best = None; c = list(q.exterior.coords); lg = max(math.hypot(a[0] - b2[0], a[1] - b2[1]) for a, b2 in zip(c, c[1:]))
        for a, b2 in zip(c, c[1:]):
            l = math.hypot(a[0] - b2[0], a[1] - b2[1])
            if l < min(12, lg * .5): continue
            m = Point((a[0] + b2[0]) / 2, (a[1] + b2[1]) / 2); v = min(street, key=lambda g: g.distance(m)); dd = v.distance(m); hid = LineString([m, v.interpolate(v.project(m))]).intersection(bl).length
            if best is None or dd + hid * 3 - l * .12 < best[0]: best = (dd + hid * 3 - l * .12, m, l)
        if o['tiers'] and 'h' not in o['L'] and any(t[1] is not None for t in o['tiers']) and len(o['tiers']) > 1: o['sh'] = max(3.5, min(t[1] for t in o['tiers'] if t[1] is not None))  # the sign hangs on the lowest part's wall
        hh_ = o.get('sh', o['h']); hs = 1.7 if hh_ > 7 else 1.; w = min(best[2] * .8, len(nm) * hs * .62 + 1); o['L'] = dict(o['L'], sign=[dict(t=nm, at=[round(best[1].x - X0, 1), round(best[1].y - Y0, 1)], w=round(w, 1), h=hs, y=round(hh_ - (1.05 if hh_ > 7 else .75), 1), bg='#f2f0ea', fg='#1f2a44')])
    # ---- paved ground: service roads, car parks and the yards round shops, where the satellite does not see green
    m = S2.A.astype('float32'); green = (m[1] > m[0] * 1.02) & (m[1] < 1250); M = (~green).astype('uint8'); dry = unary_union([S2.fro(shapely.geometry.shape(q)) for q, v in rasterio.features.shapes(M, mask=M > 0) if v]).buffer(5)
    lines = [(c2, g) for c1, c2, n, g in svc if c1 == 'service' and g.geom_type == 'LineString']; sv = unary_union([g.buffer(3.1 if c2 != 'driveway' else 2.2, cap_style=2, join_style=1) for c2, g in lines]) if lines else Polygon()
    shops = unary_union([q for o in out if o['k'] in ('shop', 'mall', 'office', 'hotel') for q in o['ps']] or [Polygon()]); lots = pickle.load(open(f'{DATA}/park.pkl', 'rb'))[k]; lotg = unary_union([Polygon(g.exterior) if g.geom_type == 'Polygon' else g for g in lots] or [Polygon()])
    pv = unary_union([sv, lotg, shops.buffer(9, join_style=2).intersection(dry)]).intersection(C.buffer(R)); pv = unary_union([pv.buffer(2.5, join_style=2).buffer(-2.5, join_style=2), unary_union([pv, tarmac.intersection(pv.buffer(14)), bl]).buffer(5.5, join_style=2).buffer(-5.5, join_style=2).intersection(pv.buffer(11)).intersection(dry)]).difference(tarmac).difference(keep).difference(bl.buffer(-.4)); pv = pv.buffer(-.7).buffer(.7).simplify(.35); PV = [q for q in polys(pv) if q.area > 25]; pvu = unary_union(PV) if PV else Polygon()
    # bays along car-park lanes: 2.5 x 5 m, only on paved ground clear of walls, roads and lanes
    bays, free = [], pvu.difference(unary_union([sv.buffer(-.1), road, bl.buffer(.8), keep])) if PV else Polygon(); shapely.prepare(free); taken = []
    for c2, g in lines:
        if c2 not in ('parking_aisle', 'alley', None): continue
        n = int(g.length // 2.5)
        for sd in (1, -1):
            for i in range(n):
                p, p2 = g.interpolate(i * 2.5), g.interpolate((i + 1) * 2.5); dx, dy = p2.x - p.x, p2.y - p.y; l = math.hypot(dx, dy)
                if l < 2.4: continue
                nx, ny = -dy / l * sd, dx / l * sd; A = [(p.x + nx * 3.1, p.y + ny * 3.1), (p2.x + nx * 3.1, p2.y + ny * 3.1), (p2.x + nx * 7.9, p2.y + ny * 7.9), (p.x + nx * 7.9, p.y + ny * 7.9)]; q = Polygon(A)
                if not free.contains(q.buffer(-.15)) or any(abs(t.centroid.x - q.centroid.x) < 6 and abs(t.centroid.y - q.centroid.y) < 6 and t.intersection(q).area > .3 for t in taken): continue
                taken.append(q); bays.append((A[0], A[3])); bays.append((A[1], A[2]))
    seen, by = set(), []
    for a, b2 in bays:
        key = (round(a[0]), round(a[1]), round(b2[0]), round(b2[1]))
        if key in seen: continue
        seen.add(key); by.append((a, b2))
    # ---- write the game file: decimetres from the store
    d = lambda x, y: [round((x - X0) * 10), round((y - Y0) * 10)]
    ring = lambda c: [v for p in list(c)[:-1] for v in d(*p)]
    KS = dict(plain=0, house=1, shop=2, mall=3, office=4, hotel=4, flats=5, school=6, mosque=7, canopy=8, shed=9); B = []; hit = []
    for o in out:
        for q in o['ps']:
            q = shapely.geometry.polygon.orient(q.simplify(.25)); parts = []
            if o['tiers']:
                mine = [t for t in o['tiers'] if q.buffer(.5).contains(t[0].representative_point()) and t[1] is not None and not any(X0 + b[0] < t[0].centroid.x < X0 + b[2] and Y0 + b[1] < t[0].centroid.y < Y0 + b[3] and t[1] > b[4] for b in o['L'].get('low', []))]  # low: [x0, y0, x1, y1, metres], a higher part that has its own model
                if len(mine) > 1: base = min(t[1] for t in mine); parts = [[ring(shapely.geometry.polygon.orient(t[0].simplify(.3)).exterior.coords), round(t[1] * 10)] for t in mine if t[1] > base + 1]; o['h'] = max(3.5, base) if 'h' not in o['L'] else o['h']
            e = dict(p=ring(q.exterior.coords), k=KS[o['k']], h=round(o['h'] * 10), f=int(o['f']))
            if q.interiors: e['i'] = [ring(shapely.simplify(r, .25).coords) for r in q.interiors if Polygon(r).area > 12]
            if o['wall']: e['w'] = o['wall']
            if o['roof']: e['r'] = o['roof']
            if parts: e['t'] = parts
            for f in ('sign', 'band', 'look', 'dome', 'roofType', 'glass'):
                if f in o['L']: e[f] = o['L'][f]
            bx = boxes_in(q, road=tarmac.buffer(.3)); e['x'] = [len(hit), len(bx)]; B.append(e); hit += [[*d(x, y), round(w * 10), round(dd * 10), round(a * 1000)] for x, y, w, dd, a in bx]
    for g in own: hit += [[*d(x, y), round(w * 10), round(dd * 10), round(a * 1000)] for q in polys(g) for x, y, w, dd, a in boxes_in(q)]
    pav = [[ring(shapely.geometry.polygon.orient(q).exterior.coords)] + [ring(r.coords) for r in q.interiors if Polygon(r).area > 6] for q in PV]
    J = dict(c=[X0, Y0], r=R, pack=pack, b=B, hit=hit, pave=pav, bays=[v for a, b2 in by for v in d(*a) + d(*b2)]); J.update({f: LOOK[f] for f in ('extra',) if f in LOOK})
    os.makedirs(f'{ROOT}/tools/places/inventory', exist_ok=True)
    with open(f'{ROOT}/places/{k}.js', 'w') as f:
        f.write("// Buildings round one McDonald's, made by tools/places/build_places.py. Outlines (c) OpenStreetMap contributors, Google Open Buildings and Microsoft ML Buildings by way of Overture Maps, ODbL 1.0.\n// Heights: Google Open Buildings 2.5D Temporal (2023), ODbL 1.0. Roof colours: contains modified Copernicus Sentinel data 2024-2026.\n")
        f.write(f"(window.BEJ_PLACES = window.BEJ_PLACES || {{}}).{k} = " + json.dumps(J, separators=(',', ':'), ensure_ascii=False) + ';\n')
    rows.sort(key=lambda r: C.distance(r['c'])); KN = dict(house='house', shop='shops or offices', plain='building, use not known', school='school', flats='flats or terrace', mosque='mosque or surau', canopy='open roof', mall='shopping centre', office='offices', hotel='hotel', shed='shed or factory')
    with open(f'{ROOT}/tools/places/inventory/{k}.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['no', 'name', 'kind', 'kind is', 'latitude', 'longitude', 'game x', 'game y', 'metres from store', 'outline m2', 'wall height m', 'floors', 'height source', 'outline source', 'position accuracy', 'roof colour', 'roof colour source', 'wall colour', 'reference', 'in the game', 'outline trimmed %', 'note'])
        for i, r in enumerate(rows, 1):
            lon, lat = lonlat(r['c'].x, r['c'].y); u = r['used'] == 'yes'; L = r['L']
            w.writerow([i, r['name'], KN[r['kind']] if u else '', ('guessed from size and height' if r['guess'] else 'from the map') if u else '', f'{lat:.6f}', f'{lon:.6f}', round(r['c'].x, 1), round(r['c'].y, 1), round(C.distance(r['c'])), round(r['b']['area']), round(r['h'], 1) if u else '', r['fl'] if u else '', r['how'] if u else '', r['ref'],
                        ('drawn by hand on OpenStreetMap: a few metres' if r['osm'] else 'found by machine in satellite pictures: a few metres, shape rough'), r['roof'] or '' if u else '', r['roofs'] if u else '', (r['wall'] or 'not known: a plain light colour') if u else '', L.get('source', ''), r['used'], round(r['cut'] * 100) if u else '', L.get('note', '') if u else r['why']])
    n = sum(r['used'] == 'yes' for r in rows); print(k, 'found', len(rows), 'used', n, 'trimmed >5%:', sum(1 for r in rows if r['used'] == 'yes' and r['cut'] > .05), 'boxes', len(hit), 'tiered', sum('t' in b for b in B), 'paved m2', round(pvu.area), 'bays', len(by) // 2, 'file', os.path.getsize(f'{ROOT}/places/{k}.js'))

for k in sys.argv[2:]: build(k)
