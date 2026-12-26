"""Road accuracy check for one area: the game's roads (data-bn.js) against OpenStreetMap (bsb-topology.json from tools/fetch_topo.py).
Counts missing roads, real junctions the game doesn't join, one-way roads the game runs both ways, roads without lane data, bridges and
flyovers, and turn restrictions. Map data (c) OpenStreetMap contributors, ODbL 1.0."""
import re, sys, json, math, collections
BN, TOPO = sys.argv[1:3]; BOX = (63000, 75800, -42000, -27000)
inb = lambda x, y: BOX[0] <= x <= BOX[1] and BOX[2] <= y <= BOX[3]
src = open(BN).read(); lines = re.search(r'SERIA_WAYS = `(.*?)`', src, re.S).group(1).strip().split('\n')
G = []
for l in lines:
    r = l.split('|')
    if r[0] not in 'PSTR': continue
    p = [tuple(map(float, q.split(','))) for q in r[1].split()]
    if not any(inb(*q) for q in p): continue
    G.append({'t': r[0], 'p': p, 'name': r[2] if len(r) > 2 else '', 'trunk': len(r) > 3 and r[3] == '1', 'flags': r[4] if len(r) > 4 else ''})
T = json.load(open(TOPO)); N = {int(k): v for k, v in T['nodes'].items()}
CAR = {'motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'living_street', 'motorway_link', 'trunk_link', 'primary_link', 'secondary_link', 'tertiary_link'}
OW = [w for w in T['ways'] if w['tags'].get('highway') in CAR and w['tags'].get('access') not in ('private', 'no')]
C = 25; grid = collections.defaultdict(list)
for i, g in enumerate(G):
    for a, b in zip(g['p'], g['p'][1:]):
        for gx in range(int(min(a[0], b[0]) // C) - 1, int(max(a[0], b[0]) // C) + 2):
            for gy in range(int(min(a[1], b[1]) // C) - 1, int(max(a[1], b[1]) // C) + 2): grid[(gx, gy)].append((i, a, b))
def near(x, y, r=8):
    best = None
    for i, a, b in grid.get((int(x // C), int(y // C)), []):
        dx, dy = b[0] - a[0], b[1] - a[1]; l2 = dx * dx + dy * dy
        if not l2: continue
        t = max(0, min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / l2)); d = math.hypot(a[0] + t * dx - x, a[1] + t * dy - y)
        if d <= r and (best is None or d < best[0]): best = (d, i)
    return best
# 1 missing roads
miss_km = tot_km = 0; miss_n = 0; matched = {}
for w in OW:
    pts = [N[n] for n in w['nodes'] if n in N]; L = 0; hit = 0; votes = collections.Counter()
    for a, b in zip(pts, pts[1:]):
        l = math.hypot(b[0] - a[0], b[1] - a[1]); k = max(1, int(l // 10))
        for j in range(k):
            t = (j + .5) / k; q = near(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); L += l / k
            if q: hit += l / k; votes[q[1]] += 1
    tot_km += L / 1000
    if L and hit < .5 * L: miss_km += (L - hit) / 1000; miss_n += 1
    if votes: matched[w['id']] = votes.most_common(1)[0][0]
# 2 junctions: OSM nodes on two or more car ways
use = collections.Counter(n for w in OW for n in set(w['nodes']))
junc = [n for n, c in use.items() if c >= 2 and n in N and inb(*N[n])]
pts_of = collections.Counter(); ends = []
for g in G:
    for q in g['p']: pts_of[(round(q[0]), round(q[1]))] += 1
    ends += [g['p'][0], g['p'][-1]]
def game_joined(x, y):
    # a game junction near the OSM one: a shared point within 12 m, or a road end within 14 m of another road
    for dx in range(-12, 13, 3):
        for dy in range(-12, 13, 3):
            if pts_of.get((round(x) + dx, round(y) + dy), 0) >= 2: return True
    ws = set(i for i, a, b in grid.get((int(x // C), int(y // C)), []) if near(x, y, 14) is not None)
    close = [i for i in ws if (lambda q: q and q[0] <= 14)(min(((math.hypot(a[0] + max(0, min(1, ((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / (((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) or 1))) * (b[0] - a[0]) - x, a[1] + max(0, min(1, ((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / (((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) or 1))) * (b[1] - a[1]) - y), j) for j, a, b in grid.get((int(x // C), int(y // C)), []) if j == i), default=None))]
    return len(close) >= 2
missed = sum(1 for n in junc if not game_joined(*N[n]))
# 3 one-way roads the game runs both ways (game: only trunk pieces are one way)
ow_km = 0; ow_n = 0
for w in OW:
    if w['tags'].get('oneway') in ('yes', '1', '-1') or w['tags'].get('junction') == 'roundabout':
        gi = matched.get(w['id'])
        if gi is not None and not G[gi]['trunk']:
            pts = [N[n] for n in w['nodes'] if n in N]; ow_km += sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])) / 1000; ow_n += 1
# 4 lanes, 5 levels, 6 restrictions
nolane = sum(1 for g in G if 'L' not in g['flags']); lv = sum(1 for w in OW if w['tags'].get('bridge') or int(re.sub(r'[^-0-9]', '', w['tags'].get('layer', '0')) or 0) != 0)
tun = sum(1 for w in OW if w['tags'].get('tunnel')); ms = sum(1 for w in OW if 'maxspeed' in w['tags']); rb = sum(1 for w in OW if w['tags'].get('junction') == 'roundabout')
print(json.dumps({'area': 'Bandar', 'game_roads': len(G), 'osm_car_roads': len(OW), 'osm_km': round(tot_km, 1), 'missing_roads': miss_n, 'missing_km': round(miss_km, 1),
  'osm_junctions': len(junc), 'junctions_game_misses': missed, 'oneway_roads_run_both_ways': ow_n, 'oneway_km_run_both_ways': round(ow_km, 1),
  'game_roads_without_lanes': nolane, 'osm_bridge_or_layer_ways': lv, 'osm_tunnels': tun, 'osm_ways_with_speed_limit': ms, 'osm_roundabout_ways': rb,
  'turn_restrictions': len(T['restrictions'])}, indent=1))
