"""Split the map's buildings into downloadable areas: Seria stays in the game itself, every other area becomes a pack
(packs/<id>.js) that a player downloads once. Writes data-bn.js and data-tags.js with Seria only, the packs and packs/index.json.
Map data (c) OpenStreetMap contributors, ODbL 1.0."""
import re, sys, json, os, gzip
BN, TAGS, OUT = sys.argv[1:4]
def area(x, y):
    if x >= 75800 and y > -35700: return 'temburong'
    if x < -4200: return 'kb'
    if x < 11000: return 'seria'
    if x < 50000: return 'tutong'
    if x < 63000: return 'jerudong'
    return 'bandar'
NAMES = {'kb': 'Kuala Belait', 'tutong': 'Lumut and Tutong', 'jerudong': 'Jerudong', 'bandar': 'Bandar', 'temburong': 'Temburong'}
s = open(BN).read(); t = open(TAGS).read()
bld = re.search(r'SERIA_BLD = "(.*?)"', s).group(1).split(); btag = re.search(r'BEJ_BTAG = "(.*?)"', t).group(1).split()
keep_b, keep_t, pk = [], [], {k: {'bld': [], 'btag': []} for k in NAMES}
for e in bld:
    x, y = map(float, e.split(',')[:2]); a = area(x, y); (keep_b if a == 'seria' else pk[a]['bld']).append(e)
for e in btag:
    x, y = map(float, e.split(',')[:2]); a = area(x, y); (keep_t if a == 'seria' else pk[a]['btag']).append(e)
os.makedirs(os.path.join(OUT, 'packs'), exist_ok=True)
s = re.sub(r'SERIA_BLD = ".*?"', lambda m: 'SERIA_BLD = "' + ' '.join(keep_b) + '"', s)
t = re.sub(r'BEJ_BTAG = ".*?"', lambda m: 'BEJ_BTAG = "' + ' '.join(keep_t) + '"', t)
open(os.path.join(OUT, 'data-bn.js'), 'w').write(s); open(os.path.join(OUT, 'data-tags.js'), 'w').write(t)
idx = {}
for k, v in pk.items():
    body = ('// ' + NAMES[k] + ' for Bejaurr: buildings and their kinds. Map data (c) OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright\n'
            '(window.BEJ_PACK = window.BEJ_PACK || {})[' + json.dumps(k) + '] = { bld: "' + ' '.join(v['bld']) + '", btag: "' + ' '.join(v['btag']) + '" };\n')
    open(os.path.join(OUT, 'packs', k + '.js'), 'w').write(body)
    idx[k] = {'name': NAMES[k], 'bytes': len(body.encode()), 'gz': len(gzip.compress(body.encode())), 'v': 1, 'buildings': len(v['bld'])}
open(os.path.join(OUT, 'packs', 'index.json'), 'w').write(json.dumps(idx, indent=1))
print(json.dumps(idx)); print('base data-bn.js', os.path.getsize(os.path.join(OUT, 'data-bn.js')), 'data-tags.js', os.path.getsize(os.path.join(OUT, 'data-tags.js')))
