"""Stage 3, Phase 3: work out how high each road is above the ground, for one area. usage: python3 tools/build_heights.py <area> [out.js]   (needs numpy and scipy)
OpenStreetMap says which road is on top, but not how high. So a road is lifted (or, for a tunnel, lowered) only as much as it must be to pass over the other one, and it climbs there along its own real length.
Every point has one height, whatever the number of roads that share it, so roads can only change level by driving up or down a road. Every height is an estimate unless the file says otherwise."""
import sys, os, json, math, collections, heapq
import numpy as np
from scipy.sparse import coo_matrix
from scipy.optimize import linprog
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from topo_read import read, level
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); AREA = sys.argv[1]; spec = json.load(open(R + '/stage3/areas.json'))[AREA]; ST = json.load(open(R + f'/stage3/{AREA}-structures.json')); head, N, W = read(R + '/' + spec['file'])
GAP, LEAST, DECK, STEP = ST['gap']['m'], ST['least']['m'], ST['deck']['m'], 12
WIDTH = {'motorway': 11, 'trunk': 11, 'primary': 11, 'secondary': 9, 'tertiary': 8, 'unclassified': 6, 'residential': 6, 'living_street': 6}
wide = lambda w: 6.5 if w['cls'].endswith('_link') else WIDTH[w['cls']]
SLOPE = lambda w: .05 if w['cls'] in ('motorway', 'trunk', 'primary') else .06 if w['cls'] in ('secondary', 'tertiary') else .07  # the steepest a raised road should be
ROUND = lambda w: 900 if w['cls'] in ('motorway', 'trunk', 'primary') else 300  # how gently a slope changes (radius, m)
# points: every map point once, plus points in between so that a climb can be smooth
P = []; PN = {}; line = {}
def pt(x, y): P.append((x, y)); return len(P) - 1
for i, w in W.items():
    o = []; s = 0
    for k, n in enumerate(w['nodes']):
        if k:
            a, b = N[w['nodes'][k - 1]], N[n]; L = math.dist(a, b); m = max(1, math.ceil(L / STEP))
            for j in range(1, m): o.append((pt(a[0] + (b[0] - a[0]) * j / m, a[1] + (b[1] - a[1]) * j / m), s + L * j / m))
            s += L
        if n not in PN: PN[n] = pt(*N[n])
        o.append((PN[n], s))
    line[i] = o
P = np.array(P); E = collections.defaultdict(dict)
for i, o in line.items():
    for (a, s), (b, t) in zip(o, o[1:]):
        if a != b: E[a][b] = (t - s, i); E[b][a] = (t - s, i)
onp = collections.defaultdict(list)
for i, o in line.items():
    for k, (a, s) in enumerate(o): onp[a].append((i, k))
# where one road passes over another
cell = collections.defaultdict(list); C = []
for i, o in line.items():
    for k in range(1, len(o)): a, b = P[o[k - 1][0]], P[o[k][0]]; [cell[x, y].append((i, k)) for x in range(int(min(a[0], b[0]) // 30), int(max(a[0], b[0]) // 30) + 1) for y in range(int(min(a[1], b[1]) // 30), int(max(a[1], b[1]) // 30) + 1)]
det = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]); seen = set()
for l in cell.values():
    for u in range(len(l)):
        for v in range(u + 1, len(l)):
            (i, k), (j, m) = l[u], l[v]
            if i == j or (i, k, j, m) in seen: continue
            seen.add((i, k, j, m)); a, b, c, d = (line[i][k - 1][0], line[i][k][0], line[j][m - 1][0], line[j][m][0])
            if len({a, b, c, d}) < 4: continue
            A, B, G, H = P[a], P[b], P[c], P[d]
            if det(A, B, G) * det(A, B, H) < 0 and det(G, H, A) * det(G, H, B) < 0:
                t = det(G, H, A) / (det(G, H, A) - det(G, H, B)); r = det(A, B, G) / (det(A, B, G) - det(A, B, H)); up = level(W[i]) > level(W[j]); X = (i, a, b, t, line[i][k - 1][1] + t * (line[i][k][1] - line[i][k - 1][1])); Y = (j, c, d, r, line[j][m - 1][1] + r * (line[j][m][1] - line[j][m - 1][1]))
                C.append((X, Y) if up else (Y, X)); assert level(W[i]) != level(W[j]), (i, j)
C.sort(key=lambda c: (c[0][0], c[1][0], c[0][4]))
def sign(w):
    v = [float(w['tags'][k]) for k in ('maxheight:physical', 'maxheight') if w['tags'].get(k, '').replace('.', '', 1).isdigit()]; return v[0] if v else None
# heights that are given
fix = {}; least = {}; smooth = lambda k: (lambda k: k * k * (3 - 2 * k))(max(0, min(1, k)))
for f in ST['fixed']:
    for i in f['ways']:
        o = line[i]; L = o[-1][1]
        for a, s in o:
            if 'base' in f: v = f['base'] * smooth(min(s, L - s) / f['climb']); fix[a] = max(fix.get(a, 0), v)
            elif 'at' in f:
                g = smooth((math.dist(P[a], f['at']) - f['flat']) / f['run'])
                if f.get('ground'): fix[a] = max(fix.get(a, 0), f['top'] * (1 - g))
                elif g < 1: fix[a] = max(fix.get(a, 0), f['top'] - (f['top'] - 12) * g)
            elif 'middle' in f and abs(s - L / 2) <= f['middle']: least[a] = f['least']
# the roads around them that may rise or fall: up to REACH metres of road from a crossing, a tunnel or a given height
REACH = 700; start = set(least) | set(fix)
for X, Y in C: start |= {X[1], X[2], Y[1], Y[2]}
for i, w in W.items():
    if level(w) < 0: start |= {a for a, _ in line[i]}
dist = {a: 0 for a in start}; h = [(0, a) for a in start]; heapq.heapify(h)
while h:
    d, a = heapq.heappop(h)
    if d > dist[a]: continue
    for b, (l, _) in E[a].items():
        if d + l < min(REACH, dist.get(b, 1e9)): dist[b] = d + l; heapq.heappush(h, (d + l, b))
low = {}; h = [(0, a) for i, w in W.items() if level(w) < 0 for a, _ in line[i]]; heapq.heapify(h); low = {a: 0 for _, a in h}  # near a tunnel a road may also go down
while h:
    d, a = heapq.heappop(h)
    if d > low[a]: continue
    for b, (l, _) in E[a].items():
        if d + l < min(350, low.get(b, 1e9)): low[b] = d + l; heapq.heappush(h, (d + l, b))
V = sorted(dist); ix = {a: k for k, a in enumerate(V)}; n = len(V); edge = {a for a in V if any(b not in ix for b in E[a])}
flat_top = set(); ground = set()
for X, Y in C:
    if level(W[X[0]]) > 0 and level(W[Y[0]]) == 0: ground |= {Y[1], Y[2]}  # a road under a bridge is not dug out for it
    if level(W[X[0]]) == 0: flat_top |= {a for a, _ in line[X[0]]}  # the top road is an ordinary road on the ground, so the lower one goes down
lo = np.zeros(n); hi = np.full(n, 45.); cu = np.ones(n); cd = np.ones(n)
for a in V:
    k = ix[a]; ws = [W[i] for i, _ in onp[a]]
    if any(w['bridge'] for w in ws): cu[k] = .15
    if any(level(w) < 0 for w in ws): cd[k] = .15; hi[k] = 0
    if a in low: lo[k] = -9
    if any(w['bridge'] for w in ws): lo[k] = 0
    if len(E[a]) == 1 and all(level(w) == 0 for w in ws): hi[k] = lo[k] = 0  # a road that ends, ends on the ground
    if a in ground: lo[k] = max(lo[k], 0)
    if a in flat_top or a in edge: lo[k] = hi[k] = 0
    if a in least: lo[k] = max(lo[k], least[a])
    if a in fix: lo[k] = hi[k] = fix[a]
# unknowns: up, down (h = up - down), and how much a rule has to give when the real road is too short for it
rows, cols, vals, rhs = [], [], [], []; r = 0; soft = []
def rule(t, b, cost=None):  # sum(t) <= b, or <= b + slack at a cost
    global r
    for a, v in t: rows.extend((r, r)); cols.extend((ix[a], n + ix[a])); vals.extend((v, -v))
    if cost: soft.append((r, cost))
    rhs.append(b); r += 1
need = []
for X, Y in C:
    if X[1] not in ix or Y[1] not in ix: raise SystemExit('a crossing is out of reach')
    s = sign(W[Y[0]]); g = max(LEAST, s + DECK if s else 0); need.append(g); t = [(Y[1], 1 - Y[3]), (Y[2], Y[3]), (X[1], -(1 - X[3])), (X[2], -X[3])]; rule(t, -g); rule(t, -max(g, GAP), 40)  # never less than the least gap, and the usual gap where the road is long enough
T = []
for u in ST['underServiceRoads']:
    o = line[u['tunnel']]; mid = min(o, key=lambda q: abs(q[1] - o[-1][1] / 2)); T.append((u, mid)); rule([(mid[0], 1)], -u['down'])
steps = []
for a in V:
    for b, (l, i) in E[a].items():
        if a < b and b in ix and not (a in fix and b in fix): g = SLOPE(W[i]) * l; rule([(a, 1), (b, -1)], g, 1500 / l); rule([(b, 1), (a, -1)], g, 1500 / l); steps.append((a, b))
for a in V:  # a slope changes gently, also where one road runs on into the next
    if a in fix: continue
    q = [(b, l, i) for b, (l, i) in E[a].items() if b in ix]
    for u in range(len(q)):
        for v in range(u + 1, len(q)):
            (b, l, i), (c, m, j) = q[u], q[v]; p1, p2 = P[b] - P[a], P[c] - P[a]
            if l < .5 or m < .5 or np.dot(p1, p2) / np.linalg.norm(p1) / np.linalg.norm(p2) > -.88: continue
            k = (l + m) / 2 / min(ROUND(W[i]), ROUND(W[j])); t = [(b, 1 / l), (c, 1 / m), (a, -1 / l - 1 / m)]; rule(t, k, 40); rule([(z, -f) for z, f in t], k, 40)
for i, w in W.items():  # a roundabout is level all the way round; its ramps do the climbing
    if w['ring']:
        for (a, _), (b, _) in zip(line[i], line[i][1:]):
            if a in ix and b in ix and a != b: rule([(a, 1), (b, -1)], 0, 400); rule([(b, 1), (a, -1)], 0, 400)
side = 0
for a in V:  # where two joined roads still overlap (a ramp leaving a deck), they stay at the same height
    D = {a: 0}; h = [(0, a)]; wa = [W[i] for i, _ in onp[a]]
    while h:
        d, u = heapq.heappop(h)
        for b, (l, i) in E[u].items():
            if b in ix and d + l < min(130, D.get(b, 1e9)): D[b] = d + l; heapq.heappush(h, (d + l, b))
    ia = {i for i, _ in onp[a]}
    for b, d in D.items():
        if b <= a or d < 1 or ia & {i for i, _ in onp[b]}: continue
        e = math.dist(P[a], P[b]); lim = (max(map(wide, wa)) + max(wide(W[i]) for i, _ in onp[b])) / 2
        if e < lim and d > 1.05 * e: side += 1; rule([(a, 1), (b, -1)], .03 * e + .03, 30); rule([(b, 1), (a, -1)], .03 * e + .03, 30)
m = len(soft); cost = np.concatenate([cu, cd, [c for _, c in soft]])
for k, (q, _) in enumerate(soft): rows.append(q); cols.append(2 * n + k); vals.append(-1)
A = coo_matrix((vals, (rows, cols)), shape=(r, 2 * n + m)).tocsr(); bounds = [(max(0, l), max(0, u)) for l, u in zip(lo, hi)] + [(max(0, -u), max(0, -l)) for l, u in zip(lo, hi)] + [(0, None)] * m
print('points', n, 'rules', r, 'side by side', side, 'crossings', len(C), flush=True)
import types
z = linprog(cost, A_ub=A, b_ub=np.array(rhs), bounds=bounds, method='highs-ds', options={'time_limit': 100}) if len(cost) else types.SimpleNamespace(x=np.zeros(0), fun=0, message='nothing is raised here', status=0); print(z.message[:80], round(z.fun or 0, 1), flush=True)
hh = {a: float(z.x[k] - z.x[n + k]) for a, k in ix.items()}; give = z.x[2 * n:]; print('rules that had to give:', int((give > .01).sum()), 'largest', round(float(give.max(initial=0)), 2))
# write: for each road that leaves the ground, its height at distances along it (points that a straight line already gives are left out)
def thin(p, tol=.04):
    keep = [0, len(p) - 1]; st = [(0, len(p) - 1)]
    while st:
        a, b = st.pop(); e, w = 0, None
        for k in range(a + 1, b): q = p[a][1] + (p[b][1] - p[a][1]) * (p[k][0] - p[a][0]) / ((p[b][0] - p[a][0]) or 1); d = abs(q - p[k][1]); e, w = (d, k) if d > e else (e, w)
        if e > tol: keep.append(w); st += [(a, w), (w, b)]
    return [p[k] for k in sorted(set(keep))]
out = []
for i in sorted(line):
    p = [(s, hh.get(a, 0)) for a, s in line[i]]
    if max(abs(round(v * 100)) for _, v in p) == 0: continue
    cut = [0] + [k for k, (a, s) in enumerate(line[i]) if 0 < k < len(p) - 1 and len({q for q, _ in onp[a]}) > 1] + [len(p) - 1]; t = []
    for a, b in zip(cut, cut[1:]): t += thin(p[a:b + 1])[(1 if t else 0):]
    out.append(f"{i}|" + ' '.join(f"{round(s * 10)}:{round(v * 100)}" for s, v in t))
cr = [f"{X[0]}|{round(X[4] * 10)}|{Y[0]}|{round(Y[4] * 10)}|{round(g * 100)}|{sign(W[Y[0]]) or ''}" for (X, Y), g in zip(C, need)]
hd = {'v': 1, 'area': AREA, 'note': 'Road surface above the ground, in centimetres, at tenths of a metre along each road. OpenStreetMap has no deck heights: every height here is an estimate, except where "given" says otherwise.', 'gap': ST['gap'], 'least': ST['least'], 'deck': ST['deck'], 'given': [{k: f[k] for k in ('ways', 'what', 'from', 'why')} for f in ST['fixed']], 'underServiceRoads': ST['underServiceRoads'], 'licence': head['licence']}
js = f"// Bejaurr Stage 3 road heights: {spec['name']}. Built by tools/build_heights.py; don't edit by hand. Estimates, see the note.\nwindow.BEJ_HEIGHTS = window.BEJ_HEIGHTS || {{}};\nwindow.BEJ_HEIGHTS.{AREA} = Object.assign({json.dumps(hd, ensure_ascii=False, separators=(',', ':'))}, {{\nroads: `" + '\n'.join(out) + "`,\ncrossings: `" + '\n'.join(cr) + "`\n});\n"
path = sys.argv[2] if len(sys.argv) > 2 else R + f'/data-{AREA}-heights.js'; open(path, 'w', encoding='utf-8', newline='\n').write(js); print(os.path.basename(path), len(out), 'roads off the ground,', round(len(js) / 1e3), 'kB')
