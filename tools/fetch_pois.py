"""Read named landmarks for the Bejaurr map from OpenStreetMap (Overpass API): mosques, schools, petrol stations, hospitals,
police and fire stations, markets, museums, monuments, malls, stadiums and parks. Writes data-poi.js.
Map data (c) OpenStreetMap contributors, ODbL 1.0."""
import json, math, sys, time, socket, urllib.request, urllib.parse, collections
_gai = socket.getaddrinfo
socket.getaddrinfo = lambda *a, **k: [r for r in _gai(*a, **k) if r[0] == socket.AF_INET] or _gai(*a, **k)
LON0, LAT0 = 114.3175, 4.605
KX = 111320 * math.cos(math.radians(LAT0)); KY = 110574
OUT = sys.argv[1] if len(sys.argv) > 1 else 'data-poi.js'
def xy(lat, lon): return (round((lon - LON0) * KX), round(-(lat - LAT0) * KY))
W, E, S, N = 114.17, 115.03, 4.55, 5.0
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
pois, cnt = [], collections.Counter()
lons = [W + (E - W) * i / 6 for i in range(7)]
sel = '[name]["amenity"~"^(place_of_worship|school|college|university|kindergarten|fuel|hospital|clinic|police|fire_station|townhall|courthouse|post_office|library|community_centre|marketplace|bus_station|bank)$"]'
for a, b in zip(lons, lons[1:]):
    bb = f'({S},{a},{N},{b})'
    body = (f'(node{sel}{bb};way{sel}{bb};'
            f'nwr[name]["shop"~"^(mall|supermarket|department_store)$"]{bb};'
            f'nwr[name]["tourism"~"^(museum|attraction|artwork|viewpoint)$"]{bb};nwr[name]["historic"]{bb};'
            f'nwr[name]["man_made"~"^(monument|tower|water_tower)$"]{bb};nwr[name]["leisure"~"^(stadium|sports_centre|park)$"]{bb};);out center tags;')
    for e in q(body):
        t = e.get('tags', {}); k = kind(t)
        if not k: continue
        lat, lon = (e['lat'], e['lon']) if 'lat' in e else (e.get('center', {}).get('lat'), e.get('center', {}).get('lon'))
        if lat is None: continue
        nm = (t.get('name:en') or t.get('name') or '').replace('|', ' ').replace('`', "'").replace('\n', ' ').strip()
        if not nm: continue
        x, y = xy(lat, lon); pois.append(f'{k}|{nm}|{x},{y}'); cnt[k] += 1
    print('pois', len(pois), flush=True); time.sleep(3)
print(cnt)
with open(OUT, 'w') as f:
    f.write('// Named landmarks for Bejaurr. Map data (c) OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright\n')
    f.write('window.BEJ_POI = `' + '\n'.join(sorted(set(pois))) + '`;\n')
