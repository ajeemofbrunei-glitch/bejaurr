# The candidates for the destination search: the game's own landmarks (data-poi.js, OpenStreetMap), and towns and villages (Overture divisions, from OpenStreetMap and geoBoundaries).
# Only what lies inside Brunei's real border. build_search.cjs then keeps those one can drive to.
# usage: python3 tools/search_places.py <game folder> <districts json with borders> <divisions json with points> <out.json>
import json, math, os, sys
from shapely.geometry import shape, Point
from shapely.ops import transform, unary_union
from shapely.prepared import prep
GAME, AREAS, POINTS, OUT = sys.argv[1:5]; KX = 111320 * math.cos(math.radians(4.605))
P = lambda lon, lat: ((lon - 114.3175) * KX, -(lat - 4.605) * 110574)
g = lambda x, y, z=None: ((x - 114.3175) * KX, -(y - 4.605) * 110574)
D = {}
for q in json.load(open(AREAS)):
    if q[1] == 'region' and q[0] in ('Temburong', 'Belait', 'Tutong', 'Brunei-Muara', 'Brunei and Muara', 'Brunei Muara'): D['Brunei-Muara' if q[0].startswith('Brunei') else q[0]] = transform(g, shape(q[2]).buffer(0))
print('districts with a border:', sorted(D)); assert len(D) == 4
pr = {k: prep(v) for k, v in D.items()}
def district(x, y): return next((k for k, v in pr.items() if v.contains(Point(x, y))), None)
out, left = [], {}
for l in open(GAME + '/data-poi.js', encoding='utf8').read().split('`')[1].strip().split('\n'):
    k, name, xy = l.split('|')[:3]; x, y = map(float, xy.split(',')); d = district(x, y)
    if not d: left[k] = left.get(k, 0) + 1; continue
    out.append(dict(k=k, name=name.strip(), x=round(x), y=round(y), d=d, by='OpenStreetMap'))
print('landmarks inside Brunei', len(out), 'outside, left out', left)
n = 0
for name, sub, cls, cc, lon, lat, src in json.load(open(POINTS)):
    if sub in ('region', 'country'): continue
    x, y = P(lon, lat); d = district(x, y)
    if d and name: n += 1; out.append(dict(k='town' if cls in ('town', 'city') else 'village', name=name.split(' بروني')[0], x=round(x), y=round(y), d=d, by=src))
print('towns and villages', n)
for k, name, also, x, y, by in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'stage3', 'search-extra.json')))['places']:
    d = district(x, y) or min(D, key=lambda q: D[q].distance(Point(x, y))); out.append(dict(k=k, name=name, also=also, x=x, y=y, d=d, by=by))
# housing areas: the saved-home search's list (OpenStreetMap outlines; one is written STRKJ there by mistake), with stage3/housing-extra.json for what that lacks
import re
HX = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'stage3', 'housing-extra.json'))); hs = []
for name, kind, code, dist, x, y in json.loads(re.search(r'BEJ_HOMES=(.*?);?\s*$', open(GAME + '/data-homes.js', encoding='utf8').read(), re.S).group(1))['a']:
    if kind == 'k' or name in HX['skip'] or name in [a[0] for a in HX['add']]: continue
    name = name.replace('STRKJ', 'STKRJ'); by = 'OpenStreetMap'
    if name in HX['fix']: x, y, by = HX['fix'][name]
    hs.append((name, x, y, by, HX['also'].get(name, '')))
hs += [(a[0], a[3], a[4], a[5], a[6]) for a in HX['add']]; names = {h[0] for h in hs}
for q in out: q['name'] = q['name'].replace('STRKJ', 'STKRJ')
out = [q for q in out if not (q['k'] == 'village' and q['name'] in names | set(HX['skip']))]
for name, x, y, by, also in hs:
    d = district(x, y)
    if d: out.append(dict(k='village', name=name, also=also, x=x, y=y, d=d, by=by, housing=1))
print('housing areas', len(hs))
# the owner's Stage 4 towns and villages, whose roads were checked one by one
for p in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'stage3', 'places-stage4.json')))['places']:
    x, y = P(p['lon'], p['lat']) if 'lon' in p else (p.get('x'), p.get('y'))
    if x is not None: out.append(dict(k='village', name=p['place'], x=round(x), y=round(y), d=p['district'], by=p['by']))
json.dump(out, open(OUT, 'w'), ensure_ascii=False)
