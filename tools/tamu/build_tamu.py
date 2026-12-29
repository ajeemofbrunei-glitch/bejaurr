"""Build data-tamu-topology.js: the lanes and the arched bridge of Tamu Kianggeh in Bandar Seri Begawan.
usage: python3 tools/tamu/build_tamu.py <folder with segment.parquet of Overture Maps 2026-12-16.0> <repo>      (needs pyarrow and shapely)
The lines come from OpenStreetMap by way of Overture Maps as they are. See README.md for what is known and what is a guess."""
import sys, json
import pyarrow.parquet as pq, shapely.wkb as W
from shapely.affinity import affine_transform
src, repo = sys.argv[1:3]; M = [110960.6, 0, 0, -110574, -114.3175 * 110960.6, 4.605 * 110574]
# points that data-bsb-topology.js has already: the way in from Jalan Sungai Kianggeh and the way out to Jalan Kampong Kianggeh
JOINT = {(69528.8, -31499.4): 2115792569, (69790.6, -31692.2): 2115792616}
WAYS = [('w314217099', '1b'), ('w314217102', '1'), ('w665923782', '1'), ('w665923780', '')]  # way, one way in the order of its points (1), bridge (b)
def b36(n):
    s = '-' if n < 0 else ''; n = abs(n); d = '0123456789abcdefghijklmnopqrstuvwxyz'; o = ''
    while True:
        n, r = divmod(n, 36); o = d[r] + o
        if not n: return s + o
lines = {}
for r in pq.read_table(src + '/segment.parquet', columns=['geometry', 'sources']).to_pylist():
    i = (r['sources'][0]['record_id'] or '').split('@')[0]
    if i in dict(WAYS): lines[i] = [(round(x, 1), round(y, 1)) for x, y, *_ in affine_transform(W.loads(r['geometry']), M).coords]
assert len(lines) == len(WAYS), lines.keys()
ids = {}; nxt = 9100000000001  # own numbers: Overture doesn't give OpenStreetMap's point ids
for w, _ in WAYS:
    for p in lines[w]:
        if p in ids: continue
        j = next((n for q, n in JOINT.items() if abs(q[0] - p[0]) < .15 and abs(q[1] - p[1]) < .15), None)
        if j: ids[p] = j
        else: ids[p] = nxt; nxt += 1
assert set(JOINT.values()) <= set(ids.values())
pts = sorted(ids.items(), key=lambda q: q[1]); ix = {p: k for k, (p, _) in enumerate(pts)}; N = []; O = []; pi = px = py = pw = 0
for (x, y), n in pts: x, y = round(x * 10), round(y * 10); N.append('%s,%s,%s' % (b36(n - pi), b36(x - px), b36(y - py))); pi, px, py = n, x, y
first = 9100000000001
for k, (w, f) in enumerate(WAYS):
    g = []; q = 0
    for p in lines[w]: g.append(b36(ix[p] - q)); q = ix[p]
    n = first + k; O.append('|'.join([b36(n - pw), '7', '0', f, '', '', '1' if 'b' in f else '', '0=service;;1=' + w, ' '.join(g)])); pw = n
# the arched bridge: 0.9 m over the straight line between its two ends. A guess after the photo of the footbridge beside it
a = lines['w314217099']; L = sum(((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** .5 for p, q in zip(a, a[1:])); arch = ' '.join('%d:%d' % (round(L * t * 10), h) for t, h in ((0, 0), (.22, 4), (.36, 45), (.5, 80), (.62, 90), (.74, 80), (.88, 38), (1, 0)))
lic = 'Map data © OpenStreetMap contributors, Open Database License 1.0, https://www.openstreetmap.org/copyright'
head = {'v': 1, 'area': 'tamu', 'name': 'Tamu Kianggeh', 'source': 'OpenStreetMap by way of Overture Maps, release 2026-12-16', 'licence': lic, 'classes': ['motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'living_street'], 'tags': ['highway', 'osm'], 'names': ['Tamu Kianggeh'], 'counts': {'nodes': len(pts), 'ways': len(WAYS), 'rules': 0}}
out = "// Bejaurr: the lanes of Tamu Kianggeh and the arched bridge into it. Built by tools/tamu/build_tamu.py; don't edit by hand.\n// " + lic + '\nwindow.BEJ_TOPO = window.BEJ_TOPO || {};\nwindow.BEJ_TOPO.tamu = Object.assign(%s, {\nnodes: `%s`,\nways: `%s`,\nrules: ``\n});\nwindow.BEJ_HEIGHTS = window.BEJ_HEIGHTS || {};\nwindow.BEJ_HEIGHTS.tamu = {"v":1,"area":"tamu","note":"the arch of the entrance bridge is an estimate","roads":"%d|%s"};\n' % (json.dumps(head, ensure_ascii=False, separators=(',', ':')), '\n'.join(N), '\n'.join(O), first, arch)
open(repo + '/data-tamu-topology.js', 'w', encoding='utf-8', newline='\n').write(out); print(len(pts), 'points', len(WAYS), 'ways', len(out), 'bytes', round(L, 1), 'm bridge way')
