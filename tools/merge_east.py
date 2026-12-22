"""Join the raw Kuala Belait-Seria map (data-kb.js as the workflow wrote it, before clipping) with the corridor east to Jerudong (data-east.raw.js).
East of x=5600 only what lies near the highway, the old Tutong road, Jalan Jerudong and the towns is kept,
so phones stay light. Writes data-bn.js. Map data (c) OpenStreetMap contributors, ODbL 1.0."""
import re, math, sys, collections
KB, EAST, OUT = sys.argv[1:4]
X0, X1 = 3000, 62000
AX0, AY0, AY1 = -15600, -2700, 5200
def load(f):
    s = open(f).read()
    w = re.search(r'SERIA_WAYS = `(.*?)`', s, re.S).group(1).strip().split('\n')
    b = re.search(r'SERIA_BLD = "(.*?)"', s).group(1).split()
    return w, b
kw, kb = load(KB); ew, eb = load(EAST)
seen_l = set(); allw = []
for l in kw + ew:
    if l not in seen_l: seen_l.add(l); allw.append(l)
P = lambda l: [tuple(map(float, p.split(','))) for p in l.split('|')[1].split()]
TOWNS = [(14700, -6745, 2000), (19400, -8500, 1500), (28000, -13800, 1200), (37000, -22200, 3000), (57800, -36000, 3500)]
ANCH = {'Jalan Tutong', 'Jalan Jerudong', 'Jalan Kuala Tutong'}
# anchor points every 50 m, hashed in 500 m cells
cells = collections.defaultdict(list)
for l in ew:
    r = l.split('|')
    if not ((len(r) > 3 and r[3] == '1') or (len(r) > 2 and r[2] in ANCH)): continue
    pts = P(l)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / 50))
        for k in range(n + 1):
            x, y = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
            if X0 - 500 <= x <= X1: cells[(int(x // 500), int(y // 500))].append((x, y))
def dA(x, y, lim):
    i, j, R = int(x // 500), int(y // 500), int(lim // 500) + 1; best = 1e9
    for a in range(i - R, i + R + 1):
        for b in range(j - R, j + R + 1):
            for px, py in cells.get((a, b), ()):
                d = (px - x) ** 2 + (py - y) ** 2
                if d < best: best = d
    return math.sqrt(best)
def town(x, y, extra=0): return any(math.hypot(x - tx, y - ty) < tr + extra for tx, ty, tr in TOWNS)
def keep(x, y, c):
    if AX0 <= x < X0 and AY0 <= y <= AY1: return True
    if not (X0 <= x <= X1): return False
    lim = {'P': 2500, 'S': 1500, 'T': 1200, 'R': 650, 'W': 1500, 'G': 1000, 'F': 1500, 'B': 500}[c]
    return town(x, y, 400 if c == 'R' else 1000) or dA(x, y, lim) < lim
out, coast = [], []
for l in allw:
    r = l.split('|'); c = r[0]
    if c == 'C': coast.append(P(l)); continue
    pts = P(l); rest = '|' + '|'.join(r[2:]) if len(r) > 2 else ''
    closed = len(pts) > 3 and pts[0] == pts[-1]
    if closed and c in 'WGF':
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        inA = min(xs) >= AX0 and max(xs) < X0 and min(ys) >= AY0 and max(ys) <= AY1
        inB = max(xs) - min(xs) < 4000 and max(ys) - min(ys) < 4000 and min(xs) >= X0 and max(xs) <= X1 and keep((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, c)
        if inA or inB: out.append(l)
        continue
    run = []
    for p in pts + [None]:
        if p is not None and keep(p[0], p[1], c): run.append(p); continue
        if len(run) >= 2: out.append(c + '|' + ' '.join(f'{round(x)},{round(y)}' for x, y in run) + rest)
        run = []
# coastline: join the east pieces end to end, splice onto the Kuala Belait coast
def join(pieces):
    pieces = [list(p) for p in pieces]; done = True
    while done:
        done = False
        for i in range(len(pieces)):
            for j in range(len(pieces)):
                if i == j: continue
                a, b = pieces[i], pieces[j]
                if a[-1] == b[0]: pieces[i] = a + b[1:]
                elif a[-1] == b[-1]: pieces[i] = a + b[::-1][1:]
                elif a[0] == b[-1]: pieces[i] = b + a[1:]
                elif a[0] == b[0]: pieces[i] = b[::-1] + a[1:]
                else: continue
                pieces.pop(j); done = True; break
            if done: break
    return pieces
ech = max(join(coast), key=len)
if ech[0][0] < ech[-1][0]: ech = ech[::-1]
coastline = [p for p in ech if -17600 <= p[0] <= X1 + 3000 and (p[0] >= X0 or AY0 - 2000 <= p[1] <= AY1 + 2000)]
def cross(a, b, c, d):
    def o(p, q, r): return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0
# cut loops so the sea is one simple shape: where the line crosses itself, skip the loop
out_c = []
for p in coastline:
    while len(out_c) >= 3:
        hit = next((j for j in range(len(out_c) - 2) if cross(out_c[j], out_c[j + 1], out_c[-1], p)), None)
        if hit is None: break
        del out_c[hit + 1:]
    out_c.append(p)
# keep x going one way (west), as the game reads the coast as a line along x
mono = [out_c[0]]
for p in out_c[1:]:
    if p[0] < mono[-1][0]: mono.append(p)
print('coast pieces', len(coast), 'points', len(coastline), 'after loops', len(out_c), 'monotone', len(mono))
# resample every 40 m along x and smooth, so groynes and river mouths don't leave a saw edge
xs = [q[0] for q in mono][::-1]; ys = [q[1] for q in mono][::-1]
import bisect
def yat(x):
    i = bisect.bisect_left(xs, x); i = min(max(i, 1), len(xs) - 1)
    a, b = xs[i - 1], xs[i]; t = 0 if b == a else (x - a) / (b - a); return ys[i - 1] + (ys[i] - ys[i - 1]) * t
x = xs[-1]; rs = []
while x > xs[0]: rs.append([x, yat(x)]); x -= 40
rs.append([xs[0], ys[0]])
sm = []
for i in range(len(rs)):
    win = sorted(r[1] for r in rs[max(0, i - 4):i + 5]); med = win[len(win) // 2]
    sm.append((rs[i][0], med))
sm2 = [(sm[i][0], sum(q[1] for q in sm[max(0, i - 2):i + 3]) / len(sm[max(0, i - 2):i + 3])) for i in range(len(sm))]
def rdp(pts, eps):
    if len(pts) < 3: return pts
    (ax, ay), (bx, by) = pts[0], pts[-1]; dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy) or 1e-9
    dm, im = 0, 0
    for i in range(1, len(pts) - 1):
        d = abs((pts[i][0] - ax) * dy - (pts[i][1] - ay) * dx) / L
        if d > dm: dm, im = d, i
    if dm <= eps: return [pts[0], pts[-1]]
    return rdp(pts[:im + 1], eps)[:-1] + rdp(pts[im:], eps)
import sys; sys.setrecursionlimit(10000)
coastline = rdp(sm2, 4)
print('coast after smoothing', len(coastline))
ways = out + ['C|' + ' '.join(f'{round(x)},{round(y)}' for x, y in coastline)]
seen = set(); bl = []
for t in kb + eb:
    x, y, *_ = map(float, t.split(','))
    k = f'{round(x)},{round(y)}'
    if k in seen or not keep(x, y, 'B'): continue
    seen.add(k); bl.append(t)
with open(OUT, 'w') as f:
    f.write('// Kuala Belait to Jerudong, Brunei. Map data (c) OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright\n')
    f.write('window.SERIA_WAYS = `' + '\n'.join(ways) + '`;\n')
    f.write('window.SERIA_BLD = "' + ' '.join(bl) + '";\n')
print('ways', len(ways), collections.Counter(l[0] for l in ways), 'buildings', len(bl), 'east kept lines', len(out))
