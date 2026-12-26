"""Read Bandar's car roads from OpenStreetMap with their node IDs, the road tags the game keeps, and turn restrictions, for the
road accuracy check and the new road graph (test branch only; nothing here is loaded by the game). Map data (c) OpenStreetMap contributors, ODbL 1.0.
Writes JSON: {nodes: {id: [x, y]}, ways: [{id, nodes, tags}], restrictions: [{id, type, from, via, to}]} in game coordinates."""
import json, sys, time, urllib.request, urllib.parse
OUT = sys.argv[1]
BBOX = (4.849, 114.885, 4.985, 115.001)  # south, west, north, east: the game's Bandar area
HW = '^(motorway|trunk|primary|secondary|tertiary|unclassified|residential|living_street|motorway_link|trunk_link|primary_link|secondary_link|tertiary_link|service)$'
KEEP = ['highway', 'name', 'lanes', 'lanes:forward', 'lanes:backward', 'width', 'maxspeed', 'surface', 'oneway', 'junction', 'layer', 'bridge', 'tunnel', 'access', 'motor_vehicle', 'lit', 'sidewalk', 'turn:lanes', 'turn:lanes:forward', 'turn:lanes:backward', 'service']
EPS = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter', 'https://overpass.private.coffee/api/interpreter']
def ask(q):
    for n in range(6):
        for ep in EPS:
            try:
                r = urllib.request.urlopen(urllib.request.Request(ep, data=urllib.parse.urlencode({'data': q}).encode(), headers={'User-Agent': 'bejaurr-map-tool'}), timeout=300)
                return json.loads(r.read())
            except Exception as e: print('retry', ep, e, flush=True); time.sleep(10)
    raise SystemExit('overpass failed')
b = '(%f,%f,%f,%f)' % BBOX
j = ask('[out:json][timeout:240];(way' + b + '[highway~"' + HW + '"];)->.w;(.w;node(w);)->.all;rel(bw.w)[type=restriction]->.r;.all out body;.r out body;')
X = lambda lon: round((lon - 114.3175) * 110960.6, 1); Y = lambda lat: round(-(lat - 4.605) * 110574, 1)
nodes, ways, rest = {}, [], []
for e in j['elements']:
    if e['type'] == 'node': nodes[e['id']] = [X(e['lon']), Y(e['lat'])]
for e in j['elements']:
    if e['type'] == 'way': ways.append({'id': e['id'], 'nodes': e['nodes'], 'tags': {k: v for k, v in e.get('tags', {}).items() if k in KEEP}})
    elif e['type'] == 'relation':
        t = e.get('tags', {}); m = {'from': [], 'via': [], 'to': []}
        for mm in e.get('members', []):
            if mm.get('role') in m: m[mm['role']].append([mm['type'][0], mm['ref']])
        rest.append({'id': e['id'], 'type': t.get('restriction') or t.get('restriction:motorcar') or '', **m})
json.dump({'note': 'Map data (c) OpenStreetMap contributors, ODbL 1.0', 'nodes': nodes, 'ways': ways, 'restrictions': rest}, open(OUT, 'w'), separators=(',', ':'))
print('ways', len(ways), 'nodes', len(nodes), 'restrictions', len(rest))
