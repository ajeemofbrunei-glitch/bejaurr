"""Water, woods, parks and buildings round roads that are new to the game: added to data-bn.js, and only where it has nothing yet.
usage: python3 tools/add_land.py <data-bn.js> <folder with water, land, land_use and building .pkl rows of Overture Maps' base and buildings themes> W S E N
Only shapes that come from OpenStreetMap are taken (the same source as the rest of the file). The sea north of the game's coast line is drawn by the game already,
so only the sea that this line can't show (the bay side) becomes a water shape. The game's shapes have no holes: a sea with an island in it is cut in two through the island.
Map data (c) OpenStreetMap contributors, ODbL 1.0. Needs: shapely, numpy."""
import gzip, json, math, os, pickle, re, sys
import numpy as np, shapely
from shapely import wkb
from shapely.geometry import Polygon, LineString, box, Point
from shapely.ops import unary_union
from shapely.strtree import STRtree
FILE, DIR = sys.argv[1:3]; BW, BS, BE, BN = map(float, sys.argv[3:7])
KX = 111320 * math.cos(math.radians(4.605)); KY = 110574
rows = lambda k: [r for r in pickle.load(open(f'{DIR}/base-{k}.pkl', 'rb')) if any(s['dataset'] == 'OpenStreetMap' for s in r['sources'])]
geo = lambda r: shapely.transform(wkb.loads(r['geometry']), lambda a: np.c_[(a[:, 0] - 114.3175) * KX, -(a[:, 1] - 4.605) * KY])
AREA = box((BW - 114.3175) * KX, -(BN - 4.605) * KY, (BE - 114.3175) * KX, -(BS - 4.605) * KY)
s = open(FILE, encoding='utf8').read(); a = s.index('`') + 1; b = s.index('`', a); old = [l.split('|') for l in s[a:b].strip().split('\n')]
pts = lambda t: [tuple(map(float, q.split(','))) for q in t.split()]
shapes = {t: [] for t in 'WFG'}; lines = []; coast = []
for r in old:
    if r[0] == 'C': coast.append(pts(r[1]))
    if r[0] in 'WFG':
        p = pts(r[1])
        if len(p) > 3 and p[0] == p[-1]: shapes[r[0]].append(Polygon(p).buffer(0))
        elif r[0] == 'W' and len(p) > 1: lines.append(LineString(p))
# the game's own coast line, joined from the far east going west, as index.html does it
line = max(coast, key=lambda c: c[0][0]); left = [c for c in coast if c is not line]
while True:
    near = [c for c in left if c[0][0] <= line[-1][0] + 5 and math.dist(c[0], line[-1]) < 600]
    if not near: break
    c = min(near, key=lambda c: min(q[0] for q in c)); left.remove(c); line = line + c[1:]
line = [(line[0][0] + 3000, line[0][1] - 800)] + line
sea = Polygon(line + [(line[-1][0] - 6000, line[-1][1]), (line[-1][0] - 6000, -70000), (line[0][0], -70000)]).buffer(0)
out = []; count = dict.fromkeys(['bay', 'water', 'river', 'wood', 'park'], 0)
def polys(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > 1]
def solid(q):
    if not q.interiors: return [q]
    c = q.interiors[0].centroid; x0, y0, x1, y1 = q.bounds; return [z for h in (box(x0, y0, c.x, y1), box(c.x, y0, x1, y1)) for p in polys(q.intersection(h)) for z in solid(p)]
def put(t, g, kind, tol, least):
    for q in polys(g.simplify(tol).buffer(0)):
        q = Polygon(q.exterior, [i for i in q.interiors if Polygon(i).area > 3000])
        for z in solid(q):
            if z.area < least: continue
            p = [f'{round(x)},{round(y)}' for x, y in z.exterior.coords]; p = [v for i, v in enumerate(p) if not i or v != p[i - 1]]
            if len(p) > 3: out.append(f"{t}|{' '.join(p)}"); count[kind] += 1
W = rows('water'); bay = unary_union([geo(r).buffer(0) for r in W if r['subtype'] == 'ocean']).intersection(AREA).difference(sea).difference(unary_union(shapes['W']))
put('W', bay.buffer(-3).buffer(3), 'bay', 3, 2500)
TW = STRtree(shapes['W']); taken = lambda tree, L, g: any(L[i].intersection(g).area > .3 * g.area for i in tree.query(g))
for r in W:
    if r['subtype'] == 'ocean' or r['class'] == 'swimming_pool': continue
    g = geo(r)
    if g.geom_type == 'Polygon':
        if g.centroid.within(AREA) and g.area > 60 and not taken(TW, shapes['W'], g.buffer(0)): put('W', g.buffer(0), 'water', 1, 60)
    elif g.geom_type == 'LineString' and g.length > 60 and g.interpolate(.5, True).within(AREA) and not any(l.distance(g.interpolate(.5, True)) < 15 for l in lines):
        out.append('W|' + ' '.join(f'{round(x)},{round(y)}' for x, y in g.simplify(2).coords)); count['river'] += 1
TF, TG = STRtree(shapes['F']), STRtree(shapes['G'])
for r in rows('land'):
    g = geo(r)
    if r['subtype'] in ('forest', 'shrub') and 'Polygon' in g.geom_type:
        for q in polys(g.buffer(0)):
            if q.centroid.within(AREA) and not taken(TF, shapes['F'], q): put('F', q, 'wood', 4, 400)
for r in rows('land_use'):
    g = geo(r)
    if (r['subtype'] in ('golf', 'managed') or r['class'] in ('park', 'pitch', 'garden', 'recreation_ground', 'playground')) and g.geom_type == 'Polygon' and g.centroid.within(AREA) and not taken(TG, shapes['G'], g.buffer(0)): put('G', g.buffer(0), 'park', 2, 100)
s = s[:b].rstrip('\n') + '\n' + '\n'.join(out) + '\n' + s[b:]
open(FILE, 'w', encoding='utf8', newline='').write(s); print(count)
# buildings go into the Bandar pack: middle, width, depth and turn (hundredths of a radian) of the tightest box, as in the rest of the pack
ROOT = os.path.dirname(os.path.abspath(FILE)); PF = f'{ROOT}/packs/bandar.js'; s = open(PF, encoding='utf8').read(); m = re.search(r'bld: "([^"]*)"', s)
have = STRtree([Point(*map(float, v.split(',')[:2])) for v in m[1].split()]); new = []
for r in pickle.load(open(f'{DIR}/base-building.pkl', 'rb')):
    if not any(q['dataset'] == 'OpenStreetMap' for q in r['sources']): continue
    g = geo(r)
    if not g.centroid.within(AREA) or g.area < 25 or len(have.query(g.centroid.buffer(12), 'intersects')): continue
    c = g.minimum_rotated_rectangle; q = list(c.exterior.coords); w, d = math.dist(q[0], q[1]), math.dist(q[1], q[2]); t = math.atan2(q[1][1] - q[0][1], q[1][0] - q[0][0])
    if g.area < .45 * w * d: continue  # a courtyard or an L shape would come out as one huge block
    new.append(f'{round(c.centroid.x)},{round(c.centroid.y)},{round(w)},{round(d)},{round(t * 100)}')
s = s[:m.end(1)] + ' ' + ' '.join(new) + s[m.end(1):]; open(PF, 'w', encoding='utf8', newline='').write(s)
IX = json.load(open(f'{ROOT}/packs/index.json')); k = IX['bandar']; k.update(bytes=len(s.encode()), gz=len(gzip.compress(s.encode())), v=k['v'] + 1, buildings=k['buildings'] + len(new))
open(f'{ROOT}/packs/index.json', 'w').write(json.dumps(IX, indent=1)); print('buildings', len(new))
