"""Add Temburong (data-tem.raw.js) onto data-bn.js: the Temburong Bridge across Brunei Bay, the roads from Mentiri to it,
and from Labu to Pekan Bangar, with the side streets and buildings of Bangar. Coastlines are left out (the game chains its one
coast from the west), and a band of water is laid under the bridge so it crosses the bay.
Map data (c) OpenStreetMap contributors, ODbL 1.0."""
import re, math, sys
BN, TEM = sys.argv[1:3]
def load(f):
    s = open(f).read()
    return s, re.search(r'SERIA_WAYS = `(.*?)`', s, re.S).group(1).strip().split('\n'), re.search(r'SERIA_BLD = "(.*?)"', s).group(1).split()
s0, w0, b0 = load(BN); _, w1, b1 = load(TEM)
P = lambda l: [tuple(map(float, p.split(','))) for p in l.split('|')[1].split()]
NEW = lambda x, y: x > 75800 and y > -42000          # east of the old map's Bandar edge and south of Muara
BANGAR = (80500, -12600, 86500, -6500)                # Pekan Bangar, for side streets and buildings
inBangar = lambda x, y: BANGAR[0] <= x <= BANGAR[2] and BANGAR[1] <= y <= BANGAR[3]
# old lines near the new area, to drop new lines that only repeat one
ocells = {}
def addcells(cl, l):
    q = P(l)
    for (ax, ay), (bx, by) in zip(q, q[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / 3))
        for k in range(n + 1):
            x, y = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
            ocells.setdefault((l[0], int(x // 20), int(y // 20)), []).append((x, y))
def covered(l, r=3, share=.9):
    q = P(l); n = c = 0
    for (ax, ay), (bx, by) in zip(q, q[1:]):
        m = max(1, int(math.hypot(bx - ax, by - ay) / 5))
        for k in range(m + 1):
            x, y = ax + (bx - ax) * k / m, ay + (by - ay) * k / m; n += 1; i, j = int(x // 20), int(y // 20)
            if any((px - x) ** 2 + (py - y) ** 2 < r * r for a in range(i - 1, i + 2) for b in range(j - 1, j + 2) for px, py in ocells.get((l[0], a, b), ())): c += 1
    return c >= n * share
for l in w0:
    if l[0] != 'C' and any(x > 73000 for x, _ in P(l)): addcells(ocells, l)
seen = set(w0); add = []
for l in w1:
    c = l[0]
    if c in 'CG' or l in seen: continue
    q = P(l)
    if not any(NEW(x, y) for x, y in q): continue
    if covered(l): continue
    mx, my = q[len(q) // 2]
    if c in 'PS' or c == 'T' or l.split('|')[3:4] == ['1'] or l.endswith('|b') or c in 'WF' or (c == 'R' and inBangar(mx, my)):
        add.append(l); seen.add(l)
# short crossover pieces out on the long bridge (turning places for the bridge crews) would sit at sea level under the deck:
# leave them out, they're not for driving
longb = [P(l) for l in add if l.endswith('|b') and len(P(l)) > 20]
def onDeck(q):
    if not longb: return False
    for B in longb:
        L = sum(math.dist(B[i - 1], B[i]) for i in range(1, len(B)))
        if all(min(math.dist(pt, b) for b in B) < 400 and min(math.dist(pt, B[0]), math.dist(pt, B[-1])) > 900 for pt in (q[0], q[-1])): return True
    return False
drop = [l for l in add if l.endswith('|b') and len(P(l)) <= 20 and sum(math.dist(P(l)[i - 1], P(l)[i]) for i in range(1, len(P(l)))) < 600 and onDeck(P(l))]
for l in drop: add.remove(l)
print('crossovers on the bridge left out', len(drop))
# the game drives every trunk line as one carriageway of a dual road, one way. Temburong's trunk roads are mostly single
# roads both ways (Jalan Labu, Jalan Bangar-Puni-Ujong): keep a line trunk only where an opposite carriageway runs beside it
def fields(l): return l.split('|')
tr = [l for l in add if fields(l)[3:4] == ['1']]
def heading(q, i): a, b = q[max(0, i - 1)], q[min(len(q) - 1, i + 1)]; return math.atan2(b[1] - a[1], b[0] - a[0])
def paired(l):
    q = P(l); i = len(q) // 2; m = q[i]; h = heading(q, i)
    ends = (q[0], q[-1])
    for o in tr:
        if o is l: continue
        qo = P(o)
        if any(math.dist(a, b) < 3 for a in ends for b in (qo[0], qo[-1])): continue  # a road that only meets it at an end is the next piece, not the other carriageway
        for k, pt in enumerate(qo):
            if math.dist(pt, m) < (400 if l.endswith('|b') else 60) and math.cos(heading(qo, k) - h) < -.7: return True
    return False
lone = [l for l in tr if not paired(l)]
for l in lone:
    f = fields(l); f[3] = '0'; add[add.index(l)] = '|'.join(f)
print('single roads made two-way', len(lone))
# main-road ends that stop short of the road they meet (the link pieces are missing from the map there): join each to the
# nearest road within 80 m with a short piece, so cars and the route finder can get on and off the bridge
allpts = [(l, P(l)) for l in w0 + add if l[0] in 'PST']
def segd(a, b, q):
    dx, dy = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dy * dy or 1; t = max(0, min(1, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dy) / L2)); return math.dist((a[0] + dx * t, a[1] + dy * t), q), (a[0] + dx * t, a[1] + dy * t)
links = 0
for l in list(add):
    f = fields(l)
    if l[0] != 'P' or not (f[3:4] == ['1'] or l.endswith('|b') or l in lone or '|'.join(f[:3]) + '|0' in [ '|'.join(fields(x)[:4]) for x in [l]]): continue
    q = P(l)
    for e in (q[0], q[-1]):
        if any(o is not l and any(math.dist(e, pt) < 2.5 for pt in qo) for o, qo in allpts if abs(qo[0][0] - e[0]) < 30000): continue
        best = None
        for o, qo in allpts:
            if o is l or min(abs(pt[0] - e[0]) for pt in qo[:1] + qo[-1:]) > 20000: continue
            for i in range(1, len(qo)):
                d, pt = segd(qo[i - 1], qo[i], e)
                if d < 80 and (not best or d < best[0]): best = (d, pt)
        if best and best[0] > 2.5: add.append(f"P|{round(e[0])},{round(e[1])} {round(best[1][0])},{round(best[1][1])}||0"); links += 1
print('road ends joined', links)
# water under the long bridge: a band 1.6 km wide along its middle, stopping 700 m short of each landing
br = max((l for l in add if l.endswith('|b')), key=lambda l: len(P(l)), default=None)
if br:
    q = P(br); L = [0]
    for i in range(1, len(q)): L.append(L[-1] + math.dist(q[i - 1], q[i]))
    def at(s):
        for i in range(1, len(q)):
            if L[i] >= s: t = (s - L[i - 1]) / ((L[i] - L[i - 1]) or 1); return (q[i - 1][0] + (q[i][0] - q[i - 1][0]) * t, q[i - 1][1] + (q[i][1] - q[i - 1][1]) * t)
        return q[-1]
    s0_, s1_ = 700, L[-1] - 700; left, right = [], []
    for k in range(41):
        s = s0_ + (s1_ - s0_) * k / 40; a, b = at(max(0, s - 30)), at(min(L[-1], s + 30)); dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1; nx, ny = -dy / d, dx / d; p = at(s)
        left.append((p[0] + nx * 800, p[1] + ny * 800)); right.append((p[0] - nx * 800, p[1] - ny * 800))
    ring = left + right[::-1] + [left[0]]
    add.append('W|' + ' '.join(f"{round(x)},{round(y)}" for x, y in ring))
    print('bridge', round(L[-1]), 'm; water band added')
addb = []
for b in b1:
    x, y = map(float, b.split(',')[:2])
    if NEW(x, y) and inBangar(x, y): addb.append(b)
import collections
print('ways added', len(add), collections.Counter(l[0] for l in add), 'buildings added', len(addb), 'of', len(b1))
ways = w0 + add; blds = b0 + addb
s0 = re.sub(r'SERIA_WAYS = `.*?`', lambda m: 'SERIA_WAYS = `' + '\n'.join(ways) + '`', s0, flags=re.S)
s0 = re.sub(r'SERIA_BLD = ".*?"', lambda m: 'SERIA_BLD = "' + ' '.join(blds) + '"', s0)
if 'Temburong' not in s0.split('\n')[0]: s0 = s0.replace('\n', ' Temburong: the bridge and Bangar added from OpenStreetMap (ODbL).\n', 1)
open(BN, 'w').write(s0)
