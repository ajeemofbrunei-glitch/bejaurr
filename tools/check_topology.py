"""Stage 3, Phase 2: check a road topology file against OpenStreetMap, with its own reader, so a fault in the builder can't hide itself.
usage: python3 tools/check_topology.py <area> <source.json.gz> [--second other.json] [--file file.js] [--json out.json]
Exit code 1 when any test fails. Map data (c) OpenStreetMap contributors, ODbL 1.0."""
import sys, json, gzip, re, os, math, collections, subprocess, tempfile, filecmp
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = sys.argv[1:]
opt = lambda k: A[A.index(k) + 1] if k in A else None
area, source = A[0], A[1]; spec = json.load(open(os.path.join(HERE, 'stage3/areas.json')))[area]; path = opt('--file') or os.path.join(HERE, spec['file'])
src = json.loads(gzip.open(source).read()); js = open(path, encoding='utf-8').read(); res = []
def test(name, bad, n, note=''): res.append({'test': name, 'checked': n, 'wrong': len(bad), 'examples': [str(b) for b in list(bad)[:5]], 'note': note}); print(('PASS' if not bad else 'FAIL'), name, '| checked', n, '| wrong', len(bad), ('| e.g. ' + '; '.join(map(str, list(bad)[:3]))) if bad else '', note)
# its own reader of the file
head = json.loads(re.search(r'Object\.assign\((\{.*?\}), \{\nnodes', js, re.S).group(1)); body = lambda k: re.search(r'^%s: `(.*?)(?<!\\)`' % k, js, re.S | re.M).group(1).replace('\\`', '`').replace('\\${', '${').replace('\\\\', '\\').split('\n')
i36 = lambda s: int(s, 36); FN = {}; order = []; a = x = y = 0
for l in body('nodes'): p = l.split(','); a += i36(p[0]); x += i36(p[1]); y += i36(p[2]); FN[a] = (x / 10, y / 10, p[3] if len(p) > 3 else ''); order.append(a)
FW = {}; a = 0
for l in body('ways'):
    p = l.split('|'); a += i36(p[0]); k = 0; g = []
    for s in p[8].split(' '): k += i36(s); g.append(order[k])
    FW[a] = {'cls': head['classes'][int(p[1])], 'name': head['names'][i36(p[2])] if p[2] else '', 'f': p[3], 'lanes': p[4], 'speed': p[5], 'layer': p[6], 'tags': dict((head['tags'][int(s.split('=', 1)[0])], s.split('=', 1)[1]) for s in p[7].split(';;')) if p[7] else {}, 'nodes': g}
car = set(head['classes']); SW = {w['id']: w for w in src['ways'] if w['tags'].get('highway') in car}; pos = lambda n: src['nodes'][str(n)]
box = spec['boxes']; want = {i for i, w in SW.items() if i in spec['ways'] or any(b[0] <= pos(n)[1] <= b[2] and b[1] <= pos(n)[0] <= b[3] for n in w['nodes'] for b in box)}
KX = 111320 * math.cos(math.radians(4.605)); same = lambda s: str(s).replace('|', '/').strip()
test('Every public road of the area is in the file, with its way ID', sorted(want ^ set(FW)), len(want))
test('Every road has the same points, by node ID, in the same order', [i for i in FW if i in SW and FW[i]['nodes'] != SW[i]['nodes']], len(FW))
test('Every point is where OpenStreetMap has it, within 0.1 m', [n for n, p in FN.items() if math.hypot((pos(n)[0] - 114.3175) * KX - p[0], -(pos(n)[1] - 4.605) * 110574 - p[1]) > .1], len(FN))
def way(t):
    v = t.get('oneway'); return {'yes': 1, 'true': 1, '1': 1, '-1': -1, 'reverse': -1, 'no': 0}.get(v, 1 if t.get('junction') in ('roundabout', 'circular') or t['highway'] == 'motorway' else 0)
test('Every road has the right direction', [i for i, w in FW.items() if (1 if '1' in w['f'] else -1 if '-' in w['f'] else 0) != way(SW[i]['tags'])], len(FW), '| one way: %d' % sum(1 for w in FW.values() if '1' in w['f'] or '-' in w['f']))
for k, tag in (('lanes', 'lanes'), ('speed', 'maxspeed'), ('layer', 'layer'), ('name', 'name')):
    test('%s: same as the map, and blank where the map is blank' % tag, [i for i, w in FW.items() if w[k] != same(SW[i]['tags'].get(tag, ''))], len(FW), '| filled in: %d, blank: %d' % (sum(1 for w in FW.values() if w[k]), sum(1 for w in FW.values() if not w[k])))
test('Bridge and tunnel marks are the same as the map', [i for i, w in FW.items() if ('b' in w['f']) != (SW[i]['tags'].get('bridge', 'no') != 'no') or ('t' in w['f']) != (SW[i]['tags'].get('tunnel', 'no') != 'no')], len(FW))
test('Other kept facts are the same as the map', [i for i, w in FW.items() if w['tags'] != {k: same(SW[i]['tags'][k]) for k in head['tags'] if SW[i]['tags'].get(k)}], len(FW))
out = {n for i, w in SW.items() if i not in want for n in w['nodes']}
test('Points where a road leaves the area are marked, to join the next area by ID', [n for n, p in FN.items() if ('o' in p[2]) != (n in out)], len(FN), '| %d such points' % sum('o' in p[2] for p in FN.values()))
rid = {int(l.split('|')[0]) for l in body('rules')}; wr = {r['id'] for r in src['restrictions'] if any(m[0] == 'w' and m[1] in want and m[2] in ('from', 'via', 'to') for m in r['members'])}
test('Every turn rule that touches the area is in the file', sorted(rid ^ wr), len(wr))
# a second, separate copy of the map (read on another day through another service)
if opt('--second'):
    S = json.load(open(opt('--second'))); SS = {w['id']: w for w in S['ways'] if w['tags'].get('highway') in car}; both = [i for i in SS if i in FW]
    test('Second copy of the map: no road missing from the file', [i for i in SS if i not in FW], len(SS)); test('Second copy: same points in every road', [i for i in both if SS[i]['nodes'] != FW[i]['nodes']], len(both)); test('Second copy: same direction', [i for i in both if way(SS[i]['tags']) != way(SW[i]['tags'])], len(both))
with tempfile.TemporaryDirectory() as d:
    p = [os.path.join(d, 'a.js'), os.path.join(d, 'b.js')]
    for q in p: subprocess.run([sys.executable, os.path.join(HERE, 'tools/build_topology.py'), area, source, q], check=True, capture_output=True)
    test('Building twice gives the same file, byte for byte', [] if filecmp.cmp(p[0], p[1], False) and filecmp.cmp(p[0], path, False) else ['the files differ'], 3)
if opt('--json'): json.dump(res, open(opt('--json'), 'w'), indent=1, ensure_ascii=False)
bad = sum(1 for r in res if r['wrong']); print('%d of %d tests passed' % (len(res) - bad, len(res))); sys.exit(1 if bad else 0)
