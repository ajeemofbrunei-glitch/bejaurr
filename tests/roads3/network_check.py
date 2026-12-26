"""A second opinion on the road graph: the same groups worked out from the map by a different method in another language (Kosaraju, on every point, not only joints).
usage: python3 tests/roads3/network_check.py <area> <source.json.gz> [out.json]"""
import sys, json, gzip, subprocess, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); area, source = sys.argv[1:3]; spec = json.load(open(R + '/stage3/areas.json'))[area]; src = json.loads(gzip.open(source).read())
js = "const fs=require('fs'),E=require(process.argv[1]+'/road-engine.js'),window={};new Function('window',fs.readFileSync(process.argv[1]+'/%s','utf8'))(window);const n=E.load([window.BEJ_TOPO.%s]);console.log(JSON.stringify({ways:[...n.ways.keys()],joints:[...n.nodes.values()].filter(q=>q.joint).map(q=>q.id),reach:n.reach(),pieces:n.pieces()}))" % (spec['file'], area)
e = json.loads(subprocess.run(['node', '-e', js, R], capture_output=True, text=True, check=True).stdout); ids = set(e['ways']); F, B = {}, {}; par = {}
def top(a):
    while par.setdefault(a, a) != a: par[a] = par[par[a]]; a = par[a]
    return a
for w in src['ways']:
    if w['id'] not in ids: continue
    t = w['tags']; o = t.get('oneway'); d = 1 if o in ('yes', '1', 'true') else -1 if o in ('-1', 'reverse') else 0 if o == 'no' else 1 if t.get('junction') in ('roundabout', 'circular') or t['highway'] == 'motorway' else 0
    shut = t.get('access') in ('private', 'no') or t.get('motor_vehicle') in ('private', 'no')
    for n in w['nodes']: par[top(('w', w['id']))] = top(n)
    for a, b in zip(w['nodes'], w['nodes'][1:]):
        for p, q, ok in ((a, b, d >= 0), (b, a, d <= 0)):
            F.setdefault(p, []); B.setdefault(q, []); F.setdefault(q, []); B.setdefault(p, [])
            if ok and not shut: F[p].append(q); B[q].append(p)
seen, order = set(), []
for s in F:
    if s in seen: continue
    seen.add(s); st = [(s, iter(F[s]))]
    while st:
        v, it = st[-1]; u = next((u for u in it if u not in seen), None)
        if u is None: order.append(v); st.pop()
        else: seen.add(u); st.append((u, iter(F[u])))
grp = {}
for s in reversed(order):
    if s in grp: continue
    st = [s]; grp[s] = s
    while st:
        for u in B[st.pop()]:
            if u not in grp: grp[u] = s; st.append(u)
J = set(e['joints']); mine = {}
for n in J: mine.setdefault(grp[n], set()).add(n)
A = {frozenset(g) for g in e['reach']}; Q = {frozenset(g) for g in mine.values()}; pc = {}
for i in ids: pc.setdefault(top(('w', i)), set()).add(i)
P = {frozenset(g) for g in e['pieces']}; P2 = {frozenset(g) for g in pc.values()}
res = [{'test': 'Which places can reach each other: same groups by a second method', 'checked': len(J), 'wrong': len(A ^ Q)}, {'test': 'Which roads hang together: same pieces by a second method', 'checked': len(ids), 'wrong': len(P ^ P2)}]
for r in res: print('PASS' if not r['wrong'] else 'FAIL', r['test'], '| checked', r['checked'], '| wrong', r['wrong'])
if len(sys.argv) > 3: json.dump(res, open(sys.argv[3], 'w'), indent=1)
sys.exit(any(r['wrong'] for r in res))
