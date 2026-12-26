"""A second opinion on Phase 3: turns, turn rules, roundabout exits, lanes and speed limits, worked out straight from the map by this file's own code in another language, then compared with what the engine answers.
usage: python3 tests/roads3/rules_check.py <area> <source.json.gz> [out.json]"""
import sys, json, gzip, subprocess, os, math
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); area, source = sys.argv[1:3]; spec = json.load(open(R + '/stage3/areas.json'))[area]; src = json.loads(gzip.open(source).read())
js = r"""const fs=require('fs'),D=process.argv[1],E=require(D+'/road-engine.js'),window={};for(const f of ['%s','data-%s-heights.js'])new Function('window',fs.readFileSync(D+'/'+f,'utf8'))(window);
const n=E.load([window.BEJ_TOPO.%s],[window.BEJ_HEIGHTS.%s]),L=n.links;new Function('n','L',process.argv[2]||'')(n,L);const ids=l=>n.points(l).map(p=>p.id),first=b=>[L[b].way,ids(L[b])[1]];
const turns=L.filter(l=>n.open(l)).map(l=>{const p=ids(l);return [l.way,p[p.length-2],l.b,n.moves(l.i).map(m=>first(m.link))]});
const chains=n.chains.map(c=>{const a=ids(L[c.path[0]]),z=c.path[c.path.length-1];return [c.rule,L[c.path[0]].way,a[a.length-2],[L[c.path[0]].b].concat(...c.path.slice(1,-1).map(q=>ids(L[q]).slice(1))),L[z].way,ids(L[z])[1]]});
const exits=[];for(const l of L){if(!n.open(l)||n.ways.get(l.way).ring)continue;const x=n.exits(l.i);if(x&&n.ringAt.has(l.b)){const p=ids(l);exits.push([l.way,p[p.length-2],l.b,x.map(q=>first(q.link).concat(L[q.link].a))])}}
const lanes=L.map(l=>{const p=ids(l),q=n.lanes(l),a=n.arrows(l);return [l.way,l.dir,q.here,q.how,n.speed(l),a&&a.lanes.map(s=>s.join(';'))]});
fs.writeSync(1,JSON.stringify({ways:[...n.ways.keys()],turns,chains,exits,lanes,rules:[...n.rules.keys()],rings:n.rings.map(r=>r.loop.map(q=>L[q].a))}));""" % (spec['file'], area, area, area)
FAULT = os.environ.get('ROADS3_FAULT', ''); e = json.loads(subprocess.run(['node', '-e', js, R, FAULT], capture_output=True, text=True, check=True).stdout); ids = set(e['ways']); W = {w['id']: w for w in src['ways'] if w['id'] in ids}; P = {int(k): (v[0] * math.cos(math.radians(4.605)), v[1]) for k, v in src['nodes'].items()}
def way(t): o = t.get('oneway'); return 1 if o in ('yes', '1', 'true') else -1 if o in ('-1', 'reverse') else 0 if o == 'no' else 1 if t.get('junction') in ('roundabout', 'circular') or t['highway'] == 'motorway' else 0
shut = lambda t: t.get('access') in ('private', 'no') or t.get('motor_vehicle') in ('private', 'no'); ring = lambda t: t.get('junction') in ('roundabout', 'circular')
O, I, cnt, tip = {}, {}, {}, set()  # leaving and arriving steps at each point: (road, next point) and (road, point before)
for w in W.values():
    n = w['nodes']; d = way(w['tags']); tip |= {n[0], n[-1]}
    for a in n: cnt[a] = cnt.get(a, 0) + 1
    for a, b in zip(n, n[1:]):
        for p, q, ok in ((a, b, d >= 0), (b, a, d <= 0)):
            if ok: O.setdefault(p, []).append((w['id'], q)); I.setdefault(q, []).append((w['id'], p))
joint = {n for n in cnt if cnt[n] > 1 or n in tip}
def bend(a, n, b):  # degrees, right is plus
    h = lambda p, q: math.atan2(P[q][0] - P[p][0], P[q][1] - P[p][1]); return (math.degrees(h(n, b) - h(a, n)) + 180) % 360 - 180
def pick(kind, a, n, l):  # the last road carries on both ways past the point: the rule's own word tells which
    if len(l) < 2: return l
    if 'left' in kind: return [x for x in l if bend(a, n, x[1]) < 0]
    if 'right' in kind: return [x for x in l if bend(a, n, x[1]) > 0]
    l = sorted(l, key=lambda x: abs(bend(a, n, x[1]))); return [l[-1] if 'u_turn' in kind else l[0]]
ban, only, chains, used, skipped, notban = {}, {}, set(), 0, 0, 0; here = [r for r in src['restrictions'] if any(m[0] == 'w' and m[1] in ids for m in r['members'])]
for r in here:
    k = r['tags'].get('restriction') or r['tags'].get('restriction:motorcar') or ''; F = [m[1] for m in r['members'] if m[2] == 'from']; T = [m[1] for m in r['members'] if m[2] == 'to']; V = [m for m in r['members'] if m[2] == 'via']
    if k[:3] not in ('no_', 'onl'): notban += 1; continue
    if any(m[0] == 'w' and m[1] not in ids for m in r['members']): skipped += 1; continue
    used += 1; f, t = F[0], T[0]
    if V[0][0] == 'n':
        n = V[0][1]
        for a in [x for x in I.get(n, []) if x[0] == f]:
            out = [(t, a[1])] if f == t else pick(k, a[1], n, [x for x in O.get(n, []) if x[0] == t and not (x[0] == a[0] and x[1] == a[1])])
            (ban if k[:3] == 'no_' else only).setdefault((f, a[1], n), set()).update(out)
        continue
    v = [m[1] for m in V]; paths = [((f, p), [n]) for n in set(W[v[0]]['nodes']) for (w, p) in I.get(n, []) if w == f]
    if len(v) > 1 and not set(W[v[0]]['nodes']) & set(W[f]['nodes']): v.reverse()
    for i, w in enumerate(v):
        goal = set(W[v[i + 1] if i + 1 < len(v) else t]['nodes']); new = []
        for a, p in paths:
            for s in [x for x in O.get(p[-1], []) if x[0] == w]:
                q = p + [s[1]]
                while q[-1] not in goal:
                    s2 = [x for x in O.get(q[-1], []) if x[0] == w and x[1] != q[-2]]
                    if not s2 or len(q) > 300: q = None; break
                    q = q + [s2[0][1]]
                if q: new.append((a, q))
        paths = new
    for a, p in paths:
        for z in pick(k, p[-2], p[-1], [x for x in O.get(p[-1], []) if x[0] == t and x[1] != p[-2]]): chains.add((r['id'], f, a[1], tuple(p), t, z[1]))
res = []
def test(name, n, bad, note=''): res.append({'test': name, 'checked': n, 'wrong': len(bad), 'examples': [str(b) for b in bad[:5]], 'note': note}); print('PASS' if not bad else 'FAIL', name, '| checked', n, '| wrong', len(bad), note, bad[:3] if bad else '')
bad = []; offered = 0; stopped = 0; mine = set()
for n in joint:
    for a in I.get(n, []):
        if shut(W[a[0]]['tags']): continue
        key = (a[0], a[1], n); mine.add(key)
        go = {x for x in O.get(n, []) if not shut(W[x[0]]['tags']) and not (x[0] == a[0] and x[1] == a[1])}; b = ban.get(key, set()); keep = {x for x in go - b if key not in only or x in only[key]}; stopped += len(go) - len(keep)
        if not keep and (a[0], a[1]) in O.get(n, []) and a not in b and (key not in only or a in only[key]): keep = {a}
        ban[key] = keep; offered += len(keep)
seen = set()
for w, p, n, m in e['turns']:
    seen.add((w, p, n)); g = {tuple(x) for x in m}
    if g != ban.get((w, p, n)): bad.append((w, p, n, sorted(g ^ (ban.get((w, p, n)) or set()))))
bad += [('missing', x) for x in mine - seen]
test('At every joint the engine offers exactly the turns the map allows', len(mine), bad, f'| turns offered: {offered}, turns stopped by a rule at one point: {stopped}')
c = {(r, f, p, tuple(v), t, z) for r, f, p, v, t, z in e['chains']}; test('Rules that run over a road in between: same drives stopped', len(chains), sorted(c ^ chains))
test('Every turn rule is accounted for', len(here), [] if used + skipped + notban == len(here) == len(e['rules']) else ['count'], f'| in use: {used}, waiting for a road of the next area: {skipped}, not a ban (U-turn allowed): {notban}')
# roundabouts: walk the ring point by point, exit by exit
nxt = {}
for w in W.values():
    if ring(w['tags']):
        for a, b in zip(w['nodes'], w['nodes'][1:]): nxt[a] = b
bad = []; tot = 0
for w, p, n, x in e['exits']:
    want = []; k = nxt[n]
    while True:
        want.append({(o[0], o[1], k) for o in O.get(k, []) if not ring(W[o[0]]['tags']) and not shut(W[o[0]]['tags'])}); k2 = k; k = nxt[k]
        if k2 == n: break
    got = [tuple(q) for q in x]; i = 0; tot += len(got)
    for s in want:
        if set(got[i:i + len(s)]) != s: bad.append((w, n)); break
        i += len(s)
    if i != len(got) and (w, n) not in bad: bad.append((w, n))
ent = {(a[0], a[1], n) for n in nxt for a in I.get(n, []) if not ring(W[a[0]]['tags']) and not shut(W[a[0]]['tags'])}; bad += list(ent - {(w, p, n) for w, p, n, _ in e['exits']})
test('Roundabout exits: every entrance counts the same exits in the same order', len(ent), bad, f'| exit numbers compared: {tot}')
bad = []
for r in e['rings']:
    A = sum(P[a][0] * P[b][1] - P[b][0] * P[a][1] for a, b in zip(r, r[1:] + r[:1]))
    if len(r) > 2 and A > 0: bad.append(r[:3])
test('Every roundabout runs clockwise on the map (traffic keeps left)', len(e['rings']), bad)
num = lambda s: int(s) if s and s.lstrip('-').isdigit() else None
bad = []; blank = given = shared = 0; sp = []; gs = bs = 0; ar = []; na = 0
for w, d, here, how, v, arrows in e['lanes']:
    t = W[w]['tags']; o = way(t); fw, bw = num(t.get('lanes:forward')), num(t.get('lanes:backward')); al = num(t.get('lanes')); m = fw if d > 0 else bw; other = bw if d > 0 else fw
    want = (al, 'map') if o and al is not None else (None, None) if o else (m, 'map') if m is not None else (None, None) if al is None else (al - other, 'map') if other is not None and al > other else (1, 'map') if al == 1 else (None, None) if al % 2 else (al // 2, 'derived')
    if (here, how) != want: bad.append((w, d, here, how, want))
    blank += here is None; given += how == 'map'; shared += how == 'derived'
    s = num(t.get('maxspeed:forward' if d > 0 else 'maxspeed:backward')); s = s if s is not None else num(t.get('maxspeed'))
    if v != s: sp.append((w, d, v, s))
    gs += v is not None; bs += v is None
    q = t.get('turn:lanes') if o else t.get('turn:lanes:forward' if d > 0 else 'turn:lanes:backward')
    if o and q is None: q = t.get('turn:lanes:forward' if o > 0 else 'turn:lanes:backward')
    q = None if q is None else [';'.join(z for z in x.split(';') if z and z != 'none') for x in q.split('|')]
    if q != arrows: ar.append((w, d, arrows, q))
    na += q is not None
test('Lanes are the map\'s own count, and blank where the map is blank', len(e['lanes']), bad, f'| from the map: {given}, a two-way total shared equally: {shared}, left blank: {blank}')
test('Speed limits are the map\'s own, and blank where the map is blank', len(e['lanes']), sp, f'| given: {gs}, left blank: {bs}')
test('Painted arrows are the map\'s own, lane by lane', len(e['lanes']), ar, f'| stretches with arrows: {na}')
if not FAULT:  # the same check on an engine with a fault put in must fail, every time
    faults = {'a rule left out': "for(const [a,s] of n.ban)if([...s].some(b=>n.open(L[b])&&b!==n.back(L[a])&&!n.only.has(a))&&n.open(L[a])){n.ban.delete(a);break}", 'a drive over a road in between let through': "n.chains[5].path=n.chains[5].path.slice(0,-1).concat(n.back(L[n.chains[5].path[0]])??0)", 'a turn taken away': "for(const l of L)if(n.open(l)&&n.nodes.get(l.b).out.length>2){n.nodes.get(l.b).out.pop();break}",
        'two exits swapped': "const x=n.exits.bind(n);n.exits=i=>{const r=x(i);if(r&&r.length>2)[r[0],r[1]]=[r[1],r[0]];return r}", 'an invented lane count': "[...n.ways.values()].find(w=>w.lanes===null).lanes=2", 'an invented speed limit': "[...n.ways.values()].find(w=>w.speed===null).speed=50", 'arrows moved a lane': "{const W=[...n.ways.values()],q=W.filter(w=>w.tags['turn:lanes']),r=q[3]||q[0]||W.find(w=>w.tags['turn:lanes:forward']);r.tags[r.tags['turn:lanes']?'turn:lanes':'turn:lanes:forward']='left/through/through/right/right'}"}
    if len(e.get('chains') or []) < 6: print('NOT TRIED here:', k0 := 'a drive over a road in between let through', '(this area has too few such rules)'); del faults[k0]
    if not e.get('rings'): print('NOT TRIED here:', k1 := 'two exits swapped', '(this area has no roundabout)'); del faults[k1]
    if not used: print('NOT TRIED here:', k2 := 'a rule left out', '(this area has no turn rule of its own)'); del faults[k2]
    run = {k: subprocess.Popen([sys.executable, '-I', os.path.abspath(__file__), area, source], env={**os.environ, 'ROADS3_FAULT': v}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for k, v in faults.items()}; miss = []
    for k, p in run.items():
        t = p.communicate()[0]
        if 'FAIL' not in t: miss.append(k + ': ' + t[-200:])
    test('Faults put in on purpose are all noticed', len(faults), miss)
if len(sys.argv) > 3: json.dump(res, open(sys.argv[3], 'w'), indent=1)
sys.exit(any(r['wrong'] for r in res))
