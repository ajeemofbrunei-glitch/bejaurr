"""Read named landmarks for the Bejaurr map from OpenStreetMap (Overpass API): mosques, schools, petrol stations, hospitals,
police and fire stations, markets, museums, monuments, malls, stadiums and parks. Writes data-poi.js.
Map data (c) OpenStreetMap contributors, ODbL 1.0.

Landmarks are read for the whole of Brunei, and only inside Brunei's national boundary (so nothing from Limbang or elsewhere in Sarawak).
The landmarks already in data-poi.js inside the first area (114.17 to 115.03 E, 4.55 to 5.0 N) are kept as they are: only the ones
outside Brunei's boundary are dropped. New landmarks are added only outside that first area (Temburong, Muara, Serasa, inland
Belait and Tutong), plus the mosques in tools/poi_verified_mosques.csv. A report of what changed is written beside the output."""
import json, math, sys, os, time, socket, urllib.request, urllib.parse, collections, csv, re
_gai = socket.getaddrinfo
socket.getaddrinfo = lambda *a, **k: [r for r in _gai(*a, **k) if r[0] == socket.AF_INET] or _gai(*a, **k)
LON0, LAT0 = 114.3175, 4.605
KX = 111320 * math.cos(math.radians(LAT0)); KY = 110574
OUT = sys.argv[1] if len(sys.argv) > 1 else 'data-poi.js'
BASE = sys.argv[2] if len(sys.argv) > 2 else 'data-poi.js'
def xy(lat, lon): return (round((lon - LON0) * KX), round(-(lat - LAT0) * KY))
def ll(x, y): return (LAT0 - y / KY, x / KX + LON0)
W0, E0, S0, N0 = 114.17, 115.03, 4.55, 5.0  # the first landmark area: what is already in the game there stays
W, E, S, N = 114.07, 115.37, 4.0, 5.1       # the whole country
def in_first(lat, lon): return W0 <= lon <= E0 and S0 <= lat <= N0
EPS = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter', 'https://maps.mail.ru/osm/tools/overpass/api/interpreter']
def q(body):
    data = urllib.parse.urlencode({'data': '[out:json][timeout:170];' + body}).encode()
    for k in range(12):
        url = EPS[k % len(EPS)]
        try:
            req = urllib.request.Request(url, data=data, headers={'User-Agent': 'bejaurr-build/1.0'})
            with urllib.request.urlopen(req, timeout=200) as r: return json.load(r)['elements']
        except Exception as ex: print('overpass failed', url, ex, flush=True); time.sleep(15)
    raise SystemExit('Overpass did not answer')
def kind(t):
    a, sh, to, hi, mm, le = t.get('amenity', ''), t.get('shop', ''), t.get('tourism', ''), t.get('historic', ''), t.get('man_made', ''), t.get('leisure', '')
    if a == 'place_of_worship': return 'mosque' if t.get('religion', 'muslim') == 'muslim' else 'worship'
    if a in ('school', 'college', 'university', 'kindergarten'): return 'school'
    if a == 'fuel': return 'fuel'
    if a in ('hospital', 'clinic'): return 'hospital'
    if a in ('police', 'fire_station', 'townhall', 'courthouse', 'post_office', 'library', 'community_centre'): return 'public'
    if a in ('marketplace',): return 'market'
    if a in ('bus_station',): return 'bus'
    if a in ('bank',): return 'bank'
    if sh in ('mall', 'supermarket', 'department_store'): return 'mall'
    if to in ('museum',) or hi or mm in ('monument',) or to in ('attraction', 'artwork', 'viewpoint'): return 'sight'
    if mm in ('tower', 'water_tower', 'mast'): return 'tower'
    if le in ('stadium', 'sports_centre', 'park'): return 'park'
    if a in ('restaurant', 'fast_food', 'cafe'): return 'food'
    return None

# Brunei's national boundary (OpenStreetMap relation, admin level 2): every edge of its rings, for an even-odd inside test
edges = []
for e in q('rel["ISO3166-1"="BN"]["admin_level"="2"];out geom;'):
    for m in e.get('members', []):
        g = m.get('geometry') or []
        for a, b in zip(g, g[1:]): edges.append((a['lon'], a['lat'], b['lon'], b['lat']))
if len(edges) < 100: raise SystemExit('Brunei boundary not read')
print('boundary edges', len(edges), flush=True)
def in_brunei(lat, lon):
    c = False
    for x1, y1, x2, y2 in edges:
        if (y1 > lat) != (y2 > lat) and lon < x1 + (lat - y1) * (x2 - x1) / (y2 - y1): c = not c
    return c

# what the game has now
base = []
if os.path.exists(BASE):
    m = re.search(r'`([\s\S]*)`', open(BASE, encoding='utf-8').read())
    base = [l for l in (m.group(1) if m else '').split('\n') if l.strip()]
keep, dropped = [], []
for l in base:
    k, nm, p = l.split('|'); x, y = map(int, p.split(',')); lat, lon = ll(x, y)
    (keep if in_brunei(lat, lon) else dropped).append(l)

# landmarks in Brunei outside the first area
new, cnt = [], collections.Counter()
lons = [W + (E - W) * i / 8 for i in range(9)]
sel = '[name]["amenity"~"^(place_of_worship|school|college|university|kindergarten|fuel|hospital|clinic|police|fire_station|townhall|courthouse|post_office|library|community_centre|marketplace|bus_station|bank)$"]'
for a, b in zip(lons, lons[1:]):
    bb = f'(area.bn)({S},{a},{N},{b})'
    body = ('area["ISO3166-1"="BN"]["admin_level"="2"]->.bn;'
            f'(node{sel}{bb};way{sel}{bb};'
            f'nwr[name]["shop"~"^(mall|supermarket|department_store)$"]{bb};'
            f'nwr[name]["tourism"~"^(museum|attraction|artwork|viewpoint)$"]{bb};nwr[name]["historic"]{bb};'
            f'nwr[name]["man_made"~"^(monument|tower|water_tower)$"]{bb};nwr[name]["leisure"~"^(stadium|sports_centre|park)$"]{bb};);out center tags;')
    for e in q(body):
        t = e.get('tags', {}); k = kind(t)
        if not k: continue
        lat, lon = (e['lat'], e['lon']) if 'lat' in e else (e.get('center', {}).get('lat'), e.get('center', {}).get('lon'))
        if lat is None or in_first(lat, lon) or not in_brunei(lat, lon): continue
        nm = (t.get('name:en') or t.get('name') or '').replace('|', ' ').replace('`', "'").replace('\n', ' ').strip()
        if not nm: continue
        x, y = xy(lat, lon); new.append(f'{k}|{nm}|{x},{y}'); cnt[k] += 1
    print('new landmarks', len(new), flush=True); time.sleep(3)

# mosques confirmed by two sources, where OpenStreetMap has no name on them or they are missing
here = os.path.dirname(os.path.abspath(__file__)); extra = []
for r in csv.reader(l for l in open(os.path.join(here, 'poi_verified_mosques.csv'), encoding='utf-8') if not l.startswith('#')):
    if r[0] == 'kind': continue
    k, nm, x, y = r[0], r[1], int(r[2]), int(r[3])
    near = [l for l in keep + new if l.startswith(k + '|') and math.hypot(int(l.split('|')[2].split(',')[0]) - x, int(l.split('|')[2].split(',')[1]) - y) < 150]
    if not near: extra.append(f'{k}|{nm}|{x},{y}')

out = sorted(set(keep + new + extra))
print('kept', len(keep), 'dropped outside Brunei', len(dropped), 'added', len(set(new + extra) - set(keep)), dict(cnt), flush=True)
with open(OUT, 'w', encoding='utf-8') as f:
    f.write('// Named landmarks for Bejaurr. Map data (c) OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright\n')
    f.write('window.BEJ_POI = `' + '\n'.join(out) + '`;\n')
with open(os.path.splitext(OUT)[0] + '-report.txt', 'w', encoding='utf-8') as f:
    added = sorted(set(new + extra) - set(keep))
    f.write(f'Kept {len(keep)} landmarks already in the game, dropped {len(dropped)} outside Brunei, added {len(added)} new ({len(extra)} of them confirmed mosques that OpenStreetMap has no name on).\n\nDropped (outside Brunei):\n')
    f.write('\n'.join(sorted(dropped)) + '\n\nAdded:\n' + '\n'.join(added) + '\n')
