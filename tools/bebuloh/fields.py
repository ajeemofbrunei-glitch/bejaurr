"""The padi fields, farm tracks and homestay of Kampong Bebuloh -> data-bebuloh.js (drawn by bebuloh.js).
   python3 fields.py <repo> <ov folder> <game.json> [picture.png]
<ov folder>: segment, land_use and building.parquet of Overture Maps 2026-12-16.0 for longitude 114.74 to 114.84, latitude 4.70 to 4.80, and s2.npz (Sentinel-2, 2024 to 2026: how much the green of each 10 m square changes over the year).
A field: ground whose green comes and goes with the crop, that lies in or beside the farmland drawn on OpenStreetMap or around the homestay. Woods and grass stay green all year, houses stay grey.
Real: where the padi lies, the farm tracks. Estimates: how each field is divided into plots, and the stage of the crop in each."""
import sys, json, math, random, numpy as np, shapely, pyproj, pyarrow.parquet as pq
from shapely.affinity import rotate
from rasterio import features
from affine import Affine
REPO, OV, GAME = sys.argv[1:4]; KX = 111320 * math.cos(math.radians(4.605)); KY = 110574; rnd = random.Random(5)
tr = lambda g: shapely.transform(g, lambda a: np.column_stack(((a[:, 0] - 114.3175) * KX, -(a[:, 1] - 4.605) * KY))); rd = lambda f: [(r, tr(shapely.from_wkb(r['geometry']))) for r in pq.read_table(f'{OV}/{f}.parquet').to_pylist()]
z = np.load(f'{OV}/s2.npz'); back = pyproj.Transformer.from_crs(32650, 4326, always_xy=True); x0, y1 = float(z['x0']), float(z['y0']) + float(z['H']) * 10
from scipy.ndimage import gaussian_filter, zoom
s = gaussian_filter(np.nan_to_num(z['ndstd'].astype('float32')), .5); s4 = zoom(s, 4, order=1, grid_mode=True, mode='nearest'); mask = s4 > .125; A = Affine(2.5, 0, x0, 0, -2.5, y1)
P = [shapely.Polygon(g['coordinates'][0], g['coordinates'][1:]) for g, v in features.shapes(mask.astype('uint8'), mask=mask, transform=A)]
def game(p): return shapely.transform(p, lambda a: (lambda q: np.column_stack(((np.array(q[0]) - 114.3175) * KX, -(np.array(q[1]) - 4.605) * KY)))(back.transform(a[:, 0], a[:, 1])))
P = [game(p).buffer(0) for p in P if p.area > 3000]
farm = [g for r, g in rd('land_use') if r['class'] in ('farmland', 'farm') and 52700 < g.centroid.x < 53700 and -17100 < g.centroid.y < -15800]; print('mapped farmland', len(farm), [round(g.area) for g in farm])
SEE = shapely.union_all([g.buffer(150) for g in farm] + [shapely.box(52760, -15460, 53230, -15000), shapely.box(53200, -16180, 53560, -15640)]) # the last two: seen on the satellite pictures, round the homestay and east of the big field
seen = shapely.union_all(P).buffer(6).buffer(-8).buffer(3); U = shapely.union_all([seen.intersection(SEE)] + [g.buffer(-2) for g in farm if 0]) # what is mapped as farmland but keeps its green all year is not padi
gm = json.load(open(GAME)); S = np.array(gm['s']); roads = shapely.union_all([shapely.LineString([q[:2], q[2:4]]).buffer(q[4] / 2 + 3.2) for q in S if 52300 < q[0] < 54400 and -17700 < q[1] < -14200])
SEG = [(r, g) for r, g in rd('segment') if r['subtype'] == 'road' and r['sources'][0]['dataset'] == 'OpenStreetMap']
TR = [g for r, g in SEG if r['class'] == 'track' and 52400 < g.centroid.x < 54150 and -17450 < g.centroid.y < -14200] + [g for r, g in SEG if r['class'] == 'service' and g.distance(shapely.Point(52865, -15207)) < 15]
TR = [t.simplify(1.5) for t in TR]; print('tracks', len(TR), round(sum(t.length for t in TR)), 'm')
def box(x, y, w, d, a): c, s = math.cos(a), math.sin(a); return shapely.Polygon([(x + u * w / 2 * c - v * d / 2 * s, y + u * w / 2 * s + v * d / 2 * c) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
hs = [g.buffer(5, join_style='mitre') for r, g in rd('building') if 52400 < g.centroid.x < 54400 and -17600 < g.centroid.y < -14200] + [box(*b[:5]).buffer(5) for b in gm['b']]
HOME = shapely.Polygon([(52944, -15196), (53040, -15196), (53026, -15282), (52960, -15280)])
U = U.difference(shapely.union_all([roads, HOME] + [t.buffer(3.6) for t in TR] + hs)).buffer(-1.5).buffer(1.5); F = [f.simplify(1.6) for f in getattr(U, 'geoms', [U]) if f.area > 5000]; print('fields', len(F), round(sum(f.area for f in F) / 1e4, 1), 'ha')
# plots: strips straight across from the road, about 30 m wide and up to 110 m long
def along(p): # the way that the nearest road or track runs
    best = min(((shapely.LineString([q[:2], q[2:4]]).distance(p), math.atan2(q[3] - q[1], q[2] - q[0])) for q in S if abs(q[0] - p.x) < 900 and abs(q[1] - p.y) < 900 and math.dist(q[:2], q[2:4]) > 8), default=(0, 0)); return best[1]
plots = []; r1 = lambda v: round(v * 10)
for f in F:
    c = f.centroid; m = np.array(shapely.minimum_rotated_rectangle(f).exterior.coords); e = m[1] - m[0]; a0 = math.atan2(e[1], e[0])
    big = f.area > 1.2e5; a = along(c) if big else a0; a = -math.pi / 2 + .1 if f.contains(shapely.Point(52960, -15950)) or f.contains(shapely.Point(52780, -16000)) else math.radians(-73) if c.y < -16700 else a
    l = rotate(f, -a, origin=c, use_radians=True); X0, Y0, X1, Y1 = l.bounds; n = max(1, round((X1 - X0) / 31)); k = max(1, round((Y1 - Y0) / 105))
    for i in range(n):
        for j in range(k):
            b = shapely.box(X0 + (X1 - X0) * i / n + .45, Y0 + (Y1 - Y0) * j / k + .45, X0 + (X1 - X0) * (i + 1) / n - .45, Y0 + (Y1 - Y0) * (j + 1) / k - .45).intersection(l)
            for q in getattr(b, 'geoms', [b]):
                if q.geom_type != 'Polygon' or q.area < 160: continue
                q = shapely.Polygon(rotate(q, a, origin=c, use_radians=True).exterior).simplify(.7); q = shapely.geometry.polygon.orient(q); g = q.centroid; v = math.sin(g.x / 170 + 1) + math.sin(g.y / 210 + g.x / 400) + rnd.uniform(-1.1, 1.1); st = v
                plots.append([st, round(math.degrees(a)) % 180, [r1(v) for p in list(q.exterior.coords)[:-1] for v in (p[0] - 53000, p[1] + 16000)]])
# the stage of each lot is an estimate, as a mix of green and brown lots side by side: 0 young, 1 full green, 2 ripe and golden brown, 3 just planted, in water, 4 cut, with stubble, 5 ploughed earth
mix = random.Random(5); V = [p[0] * .7 + mix.uniform(-1, 1) for p in plots]; o = sorted(range(len(V)), key=V.__getitem__); shares = [(3, .06), (5, .12), (4, .16), (2, .22), (1, .22), (0, .22)]
for n, k in enumerate(o):
    c = 0
    for st, w in shares:
        c += w
        if n < c * len(o) + 1e-6 or st == 0: plots[k][0] = st; break
print('plots', len(plots), round(sum(shapely.Polygon(np.array(p[2]).reshape(-1, 2) / 10).area for p in plots) / 1e4, 1), 'ha', 'points', sum(len(p[2]) // 2 for p in plots))
D = dict(c=[53000, -16000], plots=plots, tracks=[[r1(v) for p in t.coords for v in (p[0] - 53000, p[1] + 16000)] for t in TR])
open(f'{REPO}/data-bebuloh.js', 'w', newline='\n').write('// Padi fields and farm tracks of Kampong Bebuloh. Made by tools/bebuloh/fields.py: do not edit by hand.\n// Tracks and farmland (c) OpenStreetMap contributors, ODbL 1.0, by way of Overture Maps 2026-12-16.0. Which ground is padi: contains modified Copernicus Sentinel data 2024-2026. How it is divided into plots and the stage of each crop are estimates.\nwindow.BEJ_BEBULOH = ' + json.dumps(D, separators=(',', ':')) + ';\n')
if len(sys.argv) > 4:
    from PIL import Image, ImageDraw
    I = Image.new('RGB', (900, 1500), (40, 80, 40)); d = ImageDraw.Draw(I); Q = lambda x, y: ((x - 52400) * .47, (y + 17500) * .47)
    for st, _, p in plots: d.polygon([Q(p[i] / 10 + 53000, p[i + 1] / 10 - 16000) for i in range(0, len(p), 2)], fill=[(130, 200, 60), (70, 160, 40), (215, 190, 70), (120, 150, 140), (170, 140, 90), (100, 75, 50)][st])
    for t in TR: d.line([Q(*p) for p in t.coords], fill=(230, 210, 170), width=2)
    for q in S: d.line([Q(*q[:2]), Q(*q[2:4])], fill=(255, 255, 255), width=3)
    for b in gm['b']: d.polygon([Q(*p) for p in box(*b[:5]).exterior.coords], fill=(200, 60, 60))
    I.save(sys.argv[4])
