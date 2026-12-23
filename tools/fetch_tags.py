"""Read extra OpenStreetMap tags for the Bejaurr map from the Overpass API: what kind each building is, which roads are bridges,
and which areas are housing, shops or industry. Writes data-tags.js. Map data (c) OpenStreetMap contributors, ODbL 1.0."""
import json, math, sys, time, socket, urllib.request, urllib.parse, collections
_gai = socket.getaddrinfo
socket.getaddrinfo = lambda *a, **k: [r for r in _gai(*a, **k) if r[0] == socket.AF_INET] or _gai(*a, **k)
LON0, LAT0 = 114.3175, 4.605
KX = 111320 * math.cos(math.radians(LAT0)); KY = 110574
OUT = sys.argv[1] if len(sys.argv) > 1 else 'data-tags.js'
def xy(lat, lon): return (round((lon - LON0) * KX), round(-(lat - LAT0) * KY))
# the map runs from Kuala Belait (west) to Bandar Seri Begawan and Sungai Tilong (east)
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
KIND = {}
for k in 'house detached residential terrace bungalow semidetached_house semi hut cabin farm static_caravan'.split(): KIND[k] = 'h'
for k in 'apartments dormitory hotel flats'.split(): KIND[k] = 'a'
for k in 'commercial retail office shop supermarket kiosk mall'.split(): KIND[k] = 'c'
for k in 'industrial warehouse factory manufacture shed storage_tank hangar service transformer_tower garages garage'.split(): KIND[k] = 'i'
for k in 'school university college kindergarten'.split(): KIND[k] = 's'
for k in 'mosque religious church temple chapel'.split(): KIND[k] = 'm'
for k in 'public government civic hospital clinic fire_station police'.split(): KIND[k] = 'g'
for k in 'roof carport canopy'.split(): KIND[k] = 'r'
blds, cnt = [], collections.Counter()
lons = [W + (E - W) * i / 9 for i in range(10)]
for a, b in zip(lons, lons[1:]):
    els = q(f'way["building"]({S},{a},{N},{b});out center tags;')
    for e in els:
        c = e.get('center'); t = e.get('tags', {})
        if not c: continue
        bt = t.get('building', 'yes'); k = KIND.get(bt, 'y')
        if k == 'y':
            am = t.get('amenity', '') + t.get('shop', '') + t.get('office', '')
            if t.get('amenity') == 'place_of_worship': k = 'm'
            elif t.get('amenity') in ('school', 'college', 'university', 'kindergarten'): k = 's'
            elif t.get('amenity') == 'fuel': k = 'r'
            elif am: k = 'c'
        lv = t.get('building:levels', '')
        try: lv = str(max(1, min(30, int(float(lv.split(';')[0]))))) if lv else ''
        except ValueError: lv = ''
        x, y = xy(c['lat'], c['lon']); blds.append(f'{x},{y},{k}{lv}'); cnt[k] += 1
    print('buildings', len(blds), flush=True); time.sleep(3)
print(cnt)
roads = []
els = q(f'way["highway"~"^(motorway|trunk|primary|secondary|tertiary|residential|unclassified|living_street|service)(_link)?$"]["bridge"]({S},{W},{N},{E});out geom tags;')
els += q(f'way["highway"~"^(motorway|trunk|primary|secondary|tertiary|residential|unclassified|living_street)(_link)?$"]["tunnel"]({S},{W},{N},{E});out geom tags;')
for e in els:
    t = e.get('tags', {}); g = e.get('geometry') or []
    if len(g) < 2: continue
    kind = 'b' if t.get('bridge', 'no') != 'no' else 't'
    if kind == 't' and t.get('tunnel', 'no') in ('no', 'culvert'): continue
    try: lay = int(t.get('layer', '1' if kind == 'b' else '-1'))
    except ValueError: lay = 1
    roads.append(kind + str(lay) + '|' + t.get('highway', '') + '|' + ' '.join('%d,%d' % xy(p['lat'], p['lon']) for p in g))
print('bridges and tunnels', len(roads))
areas = []
els = q(f'(way["landuse"~"^(residential|commercial|retail|industrial)$"]({S},{W},{N},{E}););out geom tags;')
for e in els:
    g = e.get('geometry') or []
    if len(g) < 4: continue
    k = {'residential': 'h', 'commercial': 'c', 'retail': 'c', 'industrial': 'i'}[e['tags']['landuse']]
    pts = [xy(p['lat'], p['lon']) for p in g]
    areas.append(k + '|' + ' '.join('%d,%d' % p for p in pts))
# farmland and orchards (f), sand and beaches (s): to colour the ground under them
els = q(f'(way["landuse"~"^(farmland|farmyard|orchard|plantation|meadow)$"]({S},{W},{N},{E});way["natural"~"^(sand|beach)$"]({S},{W},{N},{E}););out geom tags;')
for e in els:
    g = e.get('geometry') or []
    if len(g) < 4: continue
    k = 's' if e['tags'].get('natural') in ('sand', 'beach') else 'f'
    areas.append(k + '|' + ' '.join('%d,%d' % xy(p['lat'], p['lon']) for p in g))
print('areas', len(areas), collections.Counter(a[0] for a in areas))
# roundabouts and other closed road loops: the main map lost them when its lines were simplified
rings = []
els = q(f'way["highway"~"^(motorway|trunk|primary|secondary|tertiary|residential|unclassified|living_street)(_link)?$"]["junction"~"^(roundabout|circular)$"]({S},{W},{N},{E});out geom tags;')
for e in els:
    g = e.get('geometry') or []
    if len(g) < 3: continue
    h = e['tags'].get('highway', '').replace('_link', '')
    c = {'motorway': 'P', 'trunk': 'P', 'primary': 'P', 'secondary': 'S', 'tertiary': 'T'}.get(h, 'R')
    rings.append(c + '|' + ' '.join('%d,%d' % xy(p['lat'], p['lon']) for p in g))
print('rings', len(rings))
# traffic lights: each signal node, and where it stops traffic (the road it stands on)
sigs = []
for a, b in zip(lons, lons[1:]):
    for e in q(f'node["highway"="traffic_signals"]({S},{a},{N},{b});out;'):
        x, y = xy(e['lat'], e['lon']); sigs.append(f'{x},{y}')
    time.sleep(2)
print('traffic signals', len(sigs))
with open(OUT, 'w') as f:
    f.write('// Extra OpenStreetMap tags for Bejaurr: building kinds and levels, road bridges and tunnels, housing, shop and industry areas, traffic lights.\n// Map data (c) OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright\n')
    f.write('window.BEJ_BTAG = "' + ' '.join(blds) + '";\n')
    f.write('window.BEJ_BRIDGE = `' + '\n'.join(roads) + '`;\n')
    f.write('window.BEJ_AREA = `' + '\n'.join(areas) + '`;\n')
    f.write('window.BEJ_RING = `' + '\n'.join(rings) + '`;\n')
    f.write('window.BEJ_SIG = "' + ' '.join(sigs) + '";\n')
