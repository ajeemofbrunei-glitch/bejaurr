"""Build data-links-topology.js: the short mapped access roads that join the cut-off streets and ramps to the network (see ROAD_CORRECTIONS.csv).
usage: python3 build_links.py <osm_roads.json.gz> <audit out/road_links.json> <repo>
The shapes and point ids are OpenStreetMap's own; nothing is drawn by hand. OpenStreetMap calls them highway=service, which the game's road engine has no class for,
so they are written as its slowest class (living_street) and keep their real class as a tag.
Only the stretch between the two joints is taken when the road goes on beyond them. Tracks, private and unlinked roads are left out."""
import sys, json, gzip, math
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
src, links, repo = sys.argv[1:4]
O = {w['id']: w for w in json.load(gzip.open(src))}; L = json.load(open(links))['links']
ids = sorted({i for l in L if l['link'] and l['link_kind'] == 'service' for i in l['link']['ways']})
CL = ['motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'living_street']; TAGS = ['surface', 'service', 'highway']
def b36(n):
    s = '-' if n < 0 else ''; n = abs(n); d = '0123456789abcdefghijklmnopqrstuvwxyz'; o = ''
    while True:
        n, r = divmod(n, 36); o = d[r] + o
        if not n: return s + o
ways = [O[i] for i in ids]
for w in ways: assert not any(w['t'].get(k) in ('private', 'no') for k in ('access', 'motor_vehicle', 'motorcar')), w
pos = {n: p for w in ways for n, p in zip(w['n'], w['p'])}; nid = sorted(pos); ix = {n: k for k, n in enumerate(nid)}
names = sorted({w['t']['name'] for w in ways if w['t'].get('name')}); N = []; W = []; pi = px = py = pw = 0
for n in nid:
    x, y = (round(v * 10) for v in pos[n]); N.append('%s,%s,%s' % (b36(n - pi), b36(x - px), b36(y - py))); pi, px, py = n, x, y
for w in ways:
    t = w['t']; ring = t.get('junction') == 'roundabout'; f = ('1' if t.get('oneway') == 'yes' or ring else '') + ('r' if ring else ''); g = []; p = 0
    for n in w['n']: g.append(b36(ix[n] - p)); p = ix[n]
    more = ';;'.join('%d=%s' % (k, t[q]) for k, q in enumerate(TAGS) if t.get(q)); W.append('|'.join([b36(w['id'] - pw), '7', b36(names.index(t['name'])) if t.get('name') else '', f, t.get('lanes', ''), t.get('maxspeed', ''), t.get('layer', ''), more, ' '.join(g)])); pw = w['id']
lic = 'Map data © OpenStreetMap contributors, Open Database License 1.0, https://www.openstreetmap.org/copyright'
head = {'v': 1, 'area': 'links', 'name': 'Short access roads that join cut-off streets', 'source': 'OpenStreetMap by way of Overture Maps / the planet file read on 26 and 27 December 2026', 'licence': lic, 'classes': CL, 'tags': TAGS, 'names': names, 'counts': {'nodes': len(nid), 'ways': len(ways), 'rules': 0}}
out = "// Bejaurr: %d short access roads that join streets and ramps which were cut off from the road network. Built by tools/build_links.py from OpenStreetMap; don't edit by hand.\n// %s\n// OpenStreetMap's class for all of them is highway=service; here they are the engine's slowest class, so routes use them only to reach what lies behind them.\n" % (len(ways), lic)
out += 'window.BEJ_TOPO = window.BEJ_TOPO || {};\nwindow.BEJ_TOPO.links = Object.assign(%s, {\nnodes: `%s`,\nways: `%s`,\nrules: ``\n});\nwindow.BEJ_HEIGHTS = window.BEJ_HEIGHTS || {};\nwindow.BEJ_HEIGHTS.links = {"v":1,"area":"links","note":"no bridges among them","roads":""};\n' % (json.dumps(head, ensure_ascii=False, separators=(',', ':')), '\n'.join(N), '\n'.join(W))
open(repo + '/data-links-topology.js', 'w', encoding='utf-8', newline='\n').write(out); print(len(ways), 'roads', len(nid), 'points', len(out), 'bytes', round(sum(math.dist(a, b) for w in ways for a, b in zip(w['p'], w['p'][1:]))), 'm')
