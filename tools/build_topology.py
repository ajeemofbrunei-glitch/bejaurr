"""Stage 3, Phase 2: build one area's road topology file from OpenStreetMap, on its own, without touching data-bn.js.
usage: python3 tools/build_topology.py <area> <source.json.gz> [out.js]
The source is JSON {source, nodes:{id:[lon,lat]}, node_tags:{id:{}}, ways:[{id,nodes,tags}], restrictions:[{id,tags,members:[[n|w,id,role]]}]}.
Nothing is guessed here: a value that OpenStreetMap doesn't have is left blank. The same source always gives the same file, byte for byte.
Map data (c) OpenStreetMap contributors, ODbL 1.0."""
import sys, json, gzip, math, os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLASSES = ['motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'living_street', 'motorway_link', 'trunk_link', 'primary_link', 'secondary_link', 'tertiary_link']
# the tag list from the owner's Stage 1 patch, plus the ones Brunei's flyovers need (maxheight = the sign on the road below)
KEEP = ['lanes:forward', 'lanes:backward', 'turn:lanes', 'turn:lanes:forward', 'turn:lanes:backward', 'maxspeed:forward', 'maxspeed:backward', 'width', 'surface', 'lit', 'sidewalk', 'maxheight', 'maxheight:physical', 'incline', 'motorroad', 'placement', 'ref', 'destination', 'destination:ref', 'access', 'motor_vehicle', 'motorcar', 'covered', 'construction', 'lane_markings']
MARKS = {('highway', 'traffic_signals'): 's', ('highway', 'mini_roundabout'): 'm', ('highway', 'stop'): 'p', ('highway', 'give_way'): 'g', ('highway', 'crossing'): 'x', ('highway', 'motorway_junction'): 'e', ('highway', 'turning_circle'): 'c', ('highway', 'turning_loop'): 'c'}
LON0, LAT0 = 114.3175, 4.605; KX, KY = 111320 * math.cos(math.radians(LAT0)), 110574  # the game's own metres: x east, y south
def b36(n):
    s = '-' if n < 0 else ''; n = abs(n); d = '0123456789abcdefghijklmnopqrstuvwxyz'; o = ''
    while True:
        n, r = divmod(n, 36); o = d[r] + o
        if not n: return s + o
esc = lambda s: s.replace('\\', '\\\\').replace('`', '\\`').replace('${', '\\${')
clean = lambda s: str(s).replace('|', '/').replace('\n', ' ').replace(';;', ';').strip()
def direction(t):
    """1 = only the way it is drawn, -1 = only the other way, 0 = both. OpenStreetMap's own defaults: a roundabout and a motorway are one way."""
    v = t.get('oneway')
    if v in ('yes', 'true', '1'): return 1
    if v in ('-1', 'reverse'): return -1
    if v == 'no': return 0
    return 1 if t.get('junction') in ('roundabout', 'circular') or t.get('highway') == 'motorway' else 0
def build(area, src, spec):
    nodes = src['nodes']; box = spec['boxes']; extra = set(spec['ways'])
    inside = lambda p: any(b[0] <= p[1] <= b[2] and b[1] <= p[0] <= b[3] for b in box)
    roads = {w['id']: w for w in src['ways'] if w['tags'].get('highway') in CLASSES}
    mine = sorted(i for i, w in roads.items() if i in extra or any(inside(nodes[str(n)]) for n in w['nodes']))
    ms = set(mine); left = [i for i in extra if i not in roads]
    if left: raise SystemExit('listed roads are not in the source: %s' % left)
    nid = sorted({n for i in mine for n in roads[i]['nodes']}); ix = {n: k for k, n in enumerate(nid)}
    outside = {n for i, w in roads.items() if i not in ms for n in w['nodes']}
    names = sorted({clean(roads[i]['tags']['name']) for i in mine if roads[i]['tags'].get('name')}); ni = {n: k for k, n in enumerate(names)}
    N = []; pi = px = py = 0
    for n in nid:
        lon, lat = nodes[str(n)]; x = round((lon - LON0) * KX * 10); y = round(-(lat - LAT0) * KY * 10)
        t = src['node_tags'].get(str(n), {}); m = ''.join(sorted({c for (k, v), c in MARKS.items() if t.get(k) == v}))
        if n in outside: m += 'o'  # the road goes on in another area: joined there by this same id
        N.append('%s,%s,%s%s' % (b36(n - pi), b36(x - px), b36(y - py), ',' + m if m else '')); pi, px, py = n, x, y
    W = []; pw = 0
    for i in mine:
        w = roads[i]; t = w['tags']; d = direction(t); f = {1: '1', -1: '-', 0: ''}[d]
        if t.get('junction') in ('roundabout', 'circular'): f += 'r'
        if t.get('bridge', 'no') != 'no': f += 'b'
        if t.get('tunnel', 'no') != 'no': f += 't'
        if t.get('access') in ('private', 'no') or t.get('motor_vehicle') in ('private', 'no'): f += 'p'
        g = []; p = 0
        for n in w['nodes']: g.append(b36(ix[n] - p)); p = ix[n]
        more = ';;'.join('%d=%s' % (KEEP.index(k), clean(t[k])) for k in KEEP if t.get(k))
        W.append('|'.join([b36(i - pw), str(CLASSES.index(t['highway'])), b36(ni[clean(t['name'])]) if t.get('name') else '', f, clean(t.get('lanes', '')), clean(t.get('maxspeed', '')), clean(t.get('layer', '')), more, ' '.join(g)])); pw = i
    R = []; lost = 0
    for r in sorted(src['restrictions'], key=lambda r: r['id']):
        t = r['tags']; k = t.get('restriction') or t.get('restriction:motorcar') or ''; M = {'from': [], 'via': [], 'to': []}
        for ty, ref, role in r['members']:
            if role in M: M[role].append((ty, ref))
        ref = [i for ro in ('from', 'via', 'to') for ty, i in M[ro] if ty == 'w']
        if not any(i in ms for i in ref): continue
        if any(i not in ms for i in ref): lost += 1
        R.append('|'.join([str(r['id']), k, ' '.join(str(i) for _, i in M['from']), ' '.join(ty + str(i) for ty, i in M['via']), ' '.join(str(i) for _, i in M['to']), clean(t.get('except', '')), clean(t.get('restriction:conditional', ''))]))
    head = {'v': 1, 'area': area, 'name': spec['name'], 'source': src['source'], 'licence': 'Map data © OpenStreetMap contributors, Open Database License 1.0, https://www.openstreetmap.org/copyright', 'origin': [LON0, LAT0, round(KX, 3), KY], 'classes': CLASSES, 'tags': KEEP, 'names': names, 'counts': {'nodes': len(nid), 'ways': len(mine), 'rules': len(R), 'rulesReachingOutside': lost}}
    out = '// Bejaurr Stage 3 road topology: %s. Built by tools/build_topology.py; don\'t edit by hand. Kept apart from data-bn.js.\n// %s\n' % (spec['name'], head['licence'])
    out += 'window.BEJ_TOPO = window.BEJ_TOPO || {};\nwindow.BEJ_TOPO.%s = Object.assign(%s, {\nnodes: `%s`,\nways: `%s`,\nrules: `%s`\n});\n' % (area, json.dumps(head, ensure_ascii=False, separators=(',', ':')), '\n'.join(N), esc('\n'.join(W)), esc('\n'.join(R)))
    return out, head['counts']
if __name__ == '__main__':
    area, source = sys.argv[1:3]; spec = json.load(open(os.path.join(HERE, 'stage3/areas.json')))[area]
    src = json.loads(gzip.open(source).read()); out, c = build(area, src, spec)
    path = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, spec['file'])
    open(path, 'w', encoding='utf-8', newline='\n').write(out); z = len(gzip.compress(out.encode(), 9, mtime=0))
    print('%s: %s, %.2f MB, %.2f MB zipped' % (os.path.basename(path), c, len(out.encode()) / 1e6, z / 1e6))
