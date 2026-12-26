"""Read lane counts from OpenStreetMap for Brunei's roads (ways tagged lanes=*), in game coordinates, so the game can draw and drive
roads with their real number of lanes. Map data (c) OpenStreetMap contributors, ODbL 1.0. Writes one line per way:
lanes|lanes_forward|lanes_backward|oneway|highway|name|x,y x,y ...  plus a count of all Brunei car roads with and without the tag."""
import json, sys, time, urllib.request, urllib.parse, collections
OUT = sys.argv[1]
EPS = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter', 'https://overpass.private.coffee/api/interpreter']
HW = '^(motorway|trunk|primary|secondary|tertiary|unclassified|residential|motorway_link|trunk_link|primary_link|secondary_link|tertiary_link|living_street|service)$'
def ask(q):
    for n in range(6):
        for ep in EPS:
            try:
                r = urllib.request.urlopen(urllib.request.Request(ep, data=urllib.parse.urlencode({'data': q}).encode(), headers={'User-Agent': 'bejaurr-map-tool'}), timeout=300)
                return json.loads(r.read())
            except Exception as e: print('retry', ep, e, flush=True); time.sleep(10)
    raise SystemExit('overpass failed')
A = 'area["ISO3166-1"="BN"][admin_level=2]->.a;'
tags = ask('[out:json][timeout:200];' + A + 'way(area.a)[highway~"' + HW + '"];out tags;')['elements']
tot, has = collections.Counter(), collections.Counter()
for e in tags:
    h = e['tags'].get('highway'); tot[h] += 1
    if 'lanes' in e['tags']: has[h] += 1
geo = ask('[out:json][timeout:200];' + A + 'way(area.a)[highway~"' + HW + '"][lanes];out tags geom;')['elements']
X = lambda lon: round((lon - 114.3175) * 110960.6); Y = lambda lat: round(-(lat - 4.605) * 110574)
with open(OUT, 'w') as f:
    f.write('# lane counts from OpenStreetMap (c) OpenStreetMap contributors, ODbL 1.0\n')
    for h in sorted(tot, key=lambda k: -tot[k]): f.write('# count %s %d with lanes %d\n' % (h, tot[h], has[h]))
    for e in geo:
        t = e['tags']; g = e.get('geometry') or []
        if len(g) < 2: continue
        f.write('|'.join([t.get('lanes', ''), t.get('lanes:forward', ''), t.get('lanes:backward', ''), t.get('oneway', ''), t.get('highway', ''), t.get('name', '').replace('|', ' '),
                          ' '.join('%d,%d' % (X(p['lon']), Y(p['lat'])) for p in g)]) + '\n')
print('roads', sum(tot.values()), 'with lanes', sum(has.values()), 'written', len(geo))
