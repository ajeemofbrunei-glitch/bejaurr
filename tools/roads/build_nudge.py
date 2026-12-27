"""Moves the points of roads that lie over each other a little apart (never more than 4 m), so that both halves of a road, or a road and the slip road beside it, have room for their own tarmac.
The map draws many of them closer together than they are wide. Also takes the point out of a few sharp corners. Reads the running game's network (dump_net.mjs) and writes data-nudge.js: "id dx dy" in decimetres.
python3 build_nudge.py <net.json> <data-nudge.js> [<moved net.json for checking>]"""
import json, math, sys, collections, numpy as np
from shapely import STRtree
from shapely.geometry import LineString, Point
g = json.load(open(sys.argv[1])); N = {int(k): [v[0], v[1]] for k, v in g['nodes'].items()}; O = {k: tuple(v) for k, v in N.items()}
W = [w for w in g['ways'] if w['drawn'] or w['in']]; ID = {w['id']: w for w in W}; at = collections.defaultdict(list)
for w in W:
    for k, n in enumerate(w['nodes']): at[n].append((w['id'], k))
rank = {c: i for i, c in enumerate(['motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'living_street'])}
R = lambda w: rank.get(w['cls'].replace('_link', ''), 8) + (4 if w['cls'].endswith('_link') else 0)
ringN = {n for w in W if w['ring'] for n in w['nodes']}; CAP = 4.0
# roads through a border post or a gate stay where they are: the booths stand to the centimetre
posts = [b for b in g['boxes'] if 'post' in str(b[5]) or 'camp' in str(b[5])]; PT = STRtree([Point(b[0], b[1]) for b in posts]); fixed = {n for n in N if len(PT.query(Point(*N[n]).buffer(140)))}
def near_h(w, k): return w['h'][k] if w['h'] else 0
def line(w): return LineString([N[n] for n in w['nodes']])
pairs = set(); LN = [line(w) for w in W]; T = STRtree(LN)
for i, w in enumerate(W):
    if w['ring'] or len(w['nodes']) < 2: continue
    for j in T.query(LN[i].buffer(w['half'] + 6), predicate='intersects'):
        j = int(j); q = W[j]
        if j == i or q['ring'] or len(q['nodes']) < 2 or w['id'] >= q['id']: continue
        # keep the pair only if the two run beside each other for a while
        if LN[j].intersection(LN[i].buffer(w['half'] + q['half'], cap_style='flat')).length > 9 or LN[i].intersection(LN[j].buffer(w['half'] + q['half'], cap_style='flat')).length > 9: pairs.add((i, j))
def on(q, p):
    """the nearest place on road q: distance, foot, direction, height, metres to a joint shared with it"""
    b = None
    for k in range(1, len(q['nodes'])):
        a, c = N[q['nodes'][k - 1]], N[q['nodes'][k]]; dx, dy = c[0] - a[0], c[1] - a[1]; l = dx * dx + dy * dy
        if l < 1e-6: continue
        t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l)); f = (a[0] + dx * t, a[1] + dy * t); d = math.dist(f, p)
        if b is None or d < b[0]: b = (d, f, math.atan2(dy, dx), near_h(q, k - 1) * (1 - t) + near_h(q, k) * t, t, k)
    return b
shared = {}
for i, j in pairs: s = set(W[i]['nodes']) & set(W[j]['nodes']); shared[i, j] = [n for n in s]
touch = collections.Counter(); print('pairs', len(shared))
for it in range(40):
    push = collections.defaultdict(list); worst = 0
    for (i, j), sh in shared.items():
        A, B = W[i], W[j]; need = A['half'] + B['half'] - .1
        for w, q in ((A, B), (B, A)):
            for k, n in enumerate(w['nodes']):
                if n in ringN or n in fixed or n in q['nodes']: continue
                p = N[n]; o = on(q, p)
                if o is None or o[0] >= need or o[0] < .3: continue
                if abs(near_h(w, k) - o[3]) > 1.6: continue
                if (o[4] in (0, 1)) and (o[5] in (1, len(q['nodes']) - 1)) and abs((p[0] - o[1][0]) * math.cos(o[2]) + (p[1] - o[1][1]) * math.sin(o[2])) > 1: continue # past the end of that road
                m = [N[w['nodes'][max(0, k - 1)]], N[w['nodes'][min(len(w['nodes']) - 1, k + 1)]]]; h = math.atan2(m[1][1] - m[0][1], m[1][0] - m[0][0])
                if abs(math.sin(h - o[2])) > .3: continue # a side road, not a road beside it
                away = min([math.dist(N[s], p) for s in sh] or [999]); fade = max(0, min(1, (away - 12) / 45))
                gap = (need * fade if sh else need) - o[0]
                if gap <= .05: continue
                share = .5 if R(w) == R(q) else 1 if R(w) > R(q) else 0 # the smaller road gives way
                if not share: continue
                u = ((p[0] - o[1][0]) / o[0], (p[1] - o[1][1]) / o[0]); push[n].append((u[0] * gap * share, u[1] * gap * share)); worst = max(worst, gap)
    if not push: break
    for n, L in push.items():
        dx = sum(a for a, _ in L) / len(L) * .6; dy = sum(b for _, b in L) / len(L) * .6; x, y = N[n][0] + dx - O[n][0], N[n][1] + dy - O[n][1]; l = math.hypot(x, y); s = min(1, CAP / l) if l else 1; N[n] = [O[n][0] + x * s, O[n][1] + y * s]; touch[n] += 1
# a point between two moved points on the same road goes along with them, so that no road gets a wave
for it in range(3):
    for w in W:
        if w['ring']: continue
        for k in range(1, len(w['nodes']) - 1):
            n = w['nodes'][k]
            if n in ringN or n in fixed or len(at[n]) > 1 and n not in touch: continue
            a, b = w['nodes'][k - 1], w['nodes'][k + 1]; A, B = math.dist(O[n], O[a]), math.dist(O[n], O[b])
            if A > 60 or B > 60: continue
            t = A / (A + B or 1); m = [(N[a][c] - O[a][c]) * (1 - t) + (N[b][c] - O[b][c]) * t for c in (0, 1)]; me = [N[n][c] - O[n][c] for c in (0, 1)]
            if math.hypot(*m) < .05 and math.hypot(*me) < .05: continue
            N[n] = [O[n][c] + .5 * me[c] + .5 * m[c] if n in touch else O[n][c] + m[c] * .7 for c in (0, 1)]
# sharp corners with a short arm on a road that goes on: the point moves towards the line between its neighbours
for w in W:
    if w['ring'] or w['half'] < 2.4: continue
    for k in range(1, len(w['nodes']) - 1):
        n, a, b = w['nodes'][k], N[w['nodes'][k - 1]], N[w['nodes'][k + 1]]; p = N[n]; A, B = math.dist(a, p), math.dist(p, b)
        if A < 1 or B < 1 or min(A, B) > 26 or n in ringN or n in fixed or len(at[n]) > 1: continue
        t = abs(math.degrees(math.atan2((p[0] - a[0]) * (b[1] - p[1]) - (p[1] - a[1]) * (b[0] - p[0]), (p[0] - a[0]) * (b[0] - p[0]) + (p[1] - a[1]) * (b[1] - p[1]))))
        big = w['cls'].replace('_link', '') in ('motorway', 'trunk', 'primary', 'secondary', 'tertiary')
        if t > (55 if big else 130):
            f = A / (A + B); m = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f); l = math.dist(m, p) or 1; s = min(.75 * l, 6) / l; N[n] = [p[0] + (m[0] - p[0]) * s, p[1] + (m[1] - p[1]) * s]
out = []
for n in sorted(N):
    dx, dy = round((N[n][0] - O[n][0]) * 10), round((N[n][1] - O[n][1]) * 10)
    if abs(dx) + abs(dy) > 1: out.append((n, dx, dy))
T36 = lambda v: ('-' if v < 0 else '') + (np.base_repr(abs(v), 36).lower())
FIX = {1012974330: ['Jalan Perusahaan'], 1009619564: ['Lorong Tengah'], 442043076: ['Jalan Tanjong Maya'], 442043077: ['Jalan Layong'], 494204775: ['Jalan Bukit Bilid'], 494204778: ['Jalan Bukit Bilid'], 494204780: ['Jalan Bukit Bilid'], 514615933: ['Jalan Tanjong Maya'], 544295565: ['Jalan Lamunin'], 1583913477: ['Jalan Jerudong'], 318734196: ['Jalan Gadong', 'primary']}
last = 0; txt = []
for n, dx, dy in out: txt.append(f'{T36(n - last)},{dx},{dy}'); last = n
open(sys.argv[2], 'w').write('// Small moves (in decimetres) of road points where two roads lay over each other, and at a few sharp corners. Built by tools/roads/build_nudge.py; NUDGE_ON in index.html leaves it out.\nwindow.BEJ_NUDGE = `' + ' '.join(txt) + '`;\n// short pieces without a name inside a named road, and a piece of Jalan Gadong marked as a small street in the map\nwindow.BEJ_ROADFIX = ' + json.dumps(FIX, ensure_ascii=False, separators=(',', ':')) + ';\n')
mv = [math.hypot(a, b) / 10 for _, a, b in out]; print('moved', len(out), 'points; mean', round(float(np.mean(mv)), 2), 'm, most', max(mv), 'm; rounds', it)
if len(sys.argv) > 3:
    for k in g['nodes']: g['nodes'][k][0], g['nodes'][k][1] = round(N[int(k)][0], 2), round(N[int(k)][1], 2)
    json.dump(g, open(sys.argv[3], 'w'))
