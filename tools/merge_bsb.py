"""Add the Jerudong to Bandar Seri Begawan map (data-bsb.raw.js) onto data-bn.js. Only what lies east of the old edge is added:
every main road, and side streets and buildings near the main roads and round the McDonald's restaurants there, so phones stay light.
Map data (c) OpenStreetMap contributors, ODbL 1.0."""
import re, math, sys
BN, BSB = sys.argv[1:3]
EDGE = 61900  # the old map stops at about x 62000 (lon 114.88)
SPOTS = [(66450, -33367), (69010, -37066), (70351, -39817), (72991, -39499), (69100, -31300), (69300, -30500), (68400, -30700)]  # the four east McDonald's, central Bandar, Kampong Ayer
def load(f):
    s = open(f).read()
    return s, re.search(r'SERIA_WAYS = `(.*?)`', s, re.S).group(1).strip().split('\n'), re.search(r'SERIA_BLD = "(.*?)"', s).group(1).split()
s0, w0, b0 = load(BN); _, w1, b1 = load(BSB)
P = lambda l: [tuple(map(float, p.split(','))) for p in l.split('|')[1].split()]
main = [l for l in w1 if l[0] in 'PS' or l.split('|')[3:4] == ['1']]
pts = []
for l in main:
    q = P(l)
    for (ax, ay), (bx, by) in zip(q, q[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / 40))
        pts += [(ax + (bx - ax) * k / n, ay + (by - ay) * k / n) for k in range(n + 1)]
cells = {}
for x, y in pts: cells.setdefault((int(x // 200), int(y // 200)), []).append((x, y))
def nearMain(x, y, r):
    i, j = int(x // 200), int(y // 200)
    for a in range(i - 1, i + 2):
        for b in range(j - 1, j + 2):
            for px, py in cells.get((a, b), ()):
                if (px - x) ** 2 + (py - y) ** 2 < r * r: return True
    return False
nearSpot = lambda x, y, r: any(math.hypot(x - sx, y - sy) < r for sx, sy in SPOTS)
# old lines, to tell a new line that only repeats one
ocells = {}
def addcells(cl, l):
    q = P(l)
    for (ax, ay), (bx, by) in zip(q, q[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / 3))
        for k in range(n + 1):
            x, y = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
            cl.setdefault((l[0], int(x // 20), int(y // 20)), []).append((x, y))
def near1(cl, code, x, y, r):
    i, j = int(x // 20), int(y // 20)
    return any((px - x) ** 2 + (py - y) ** 2 < r * r for a in range(i - 1, i + 2) for b in range(j - 1, j + 2) for px, py in cl.get((code, a, b), ()))
def covered(cl, l, r=3, share=.9):
    q = P(l); n = c = 0
    # a line that runs on past the old one (an old piece cut at the old edge) is not a repeat
    if not (near1(cl, l[0], *q[0], r * 3) and near1(cl, l[0], *q[-1], r * 3)): return False
    for (ax, ay), (bx, by) in zip(q, q[1:]):
        m = max(1, int(math.hypot(bx - ax, by - ay) / 5))
        for k in range(m + 1):
            x, y = ax + (bx - ax) * k / m, ay + (by - ay) * k / m; n += 1
            i, j = int(x // 20), int(y // 20)
            if any((px - x) ** 2 + (py - y) ** 2 < r * r for a in range(i - 1, i + 2) for b in range(j - 1, j + 2) for px, py in cl.get((l[0], a, b), ())): c += 1
    return c >= n * share
for l in w0:
    if max(x for x, _ in P(l)) > EDGE - 3000: addcells(ocells, l)
seen = set(w0); add = []
for l in w1:
    if l in seen: continue
    q = P(l)
    ring = l[0] in 'PSTR' and len(q) > 3 and q[0] == q[-1]
    # inside the old map, only roundabouts are added: the old map's own rings had shrunk to a point
    if max(x for x, _ in q) < EDGE and not ring: continue
    if covered(ocells, l): continue
    if ring and max(x for x, _ in q) < EDGE: add.append(l); seen.add(l); continue
    c = l[0]
    mx, my = q[len(q) // 2]
    if c in 'PS' or l.split('|')[3:4] == ['1'] or c in 'CWF' or (c == 'T' and nearMain(mx, my, 1500)) or (c in 'RG' and (nearSpot(mx, my, 1400) or nearMain(mx, my, 150))):
        add.append(l); seen.add(l)
# old lines cut off at the old edge, now drawn whole by a new line: drop the old piece
ncells = {}
for l in add: addcells(ncells, l)
drop = {l for l in w0 if l[0] in 'PSTRWF' and max(x for x, _ in P(l)) > EDGE - 400 and covered(ncells, l)}
w0 = [l for l in w0 if l not in drop]
print('old pieces replaced', len(drop))
addb = []
for b in b1:
    x, y = map(float, b.split(',')[:2])
    if x < EDGE: continue
    if nearSpot(x, y, 900) or nearMain(x, y, 110): addb.append(b)
print('ways added', len(add), 'buildings added', len(addb), 'of', len(b1))
ways = w0 + add; blds = b0 + addb
s = re.sub(r'SERIA_WAYS = `.*?`', lambda m: 'SERIA_WAYS = `' + '\n'.join(ways) + '`', s0, count=1, flags=re.S)
s = re.sub(r'SERIA_BLD = ".*?"', lambda m: 'SERIA_BLD = "' + ' '.join(blds) + '"', s, count=1)
s = s.replace('Kuala Belait to Jerudong, Brunei.', 'Kuala Belait to Bandar Seri Begawan, Brunei.', 1)
open(BN, 'w').write(s)
