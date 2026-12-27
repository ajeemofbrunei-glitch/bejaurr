"""Make data-stations.js: Brunei's fire, police and petrol stations with their own models (drawn by stations-game.js).
usage: python3 build_stations.py <ov folder> <game.json made by dump_game.mjs with ?stations=off> <repo>
Place, size and turn: the smallest rectangle round the mapped outline (OpenStreetMap, Google Open Buildings, Microsoft, by way of Overture Maps), or, where an outline is an L or a row, the parts of it listed in PARTS below.
Pump roofs: the mapped roof outline itself, where the map has one (cp = 0); else the front of the mapped block is taken as the roof (cp = 1, an estimate).
The front looks to the nearest road (an estimate, it is not in the map). Storeys, bays, roofs, towers and colours: read from photos, see README.md; 'est' marks a station with no photo seen, drawn in the usual look of its kind.
Left out on purpose: stations whose building cannot be told from the map (Mentiri fire station, SPARK fire station, the police posts at Bebuloh junction and Lumapas jetty)."""
import sys, re, json, math, numpy as np, shapely, pyarrow.parquet as pq
from shapely import STRtree
from shapely.geometry import Point, LineString, Polygon
OV, GAME, REPO = sys.argv[1:4]; KX = 111320 * math.cos(math.radians(4.605)); KY = 110574; T = lambda g: shapely.transform(g, lambda c: np.stack([(c[:, 0] - 114.3175) * KX, -(c[:, 1] - 4.605) * KY], 1))
RED, DRED, BRN, BLUE, CREAM, WHITE, GREY, PALE = '#b3261e', '#8e1f1b', '#6d4a35', '#2456a6', '#efe4c8', '#f3f1ea', '#c9ccd0', '#e8e3d3'
# key, name, pin, look. parts: [x, y, w, d, turn] of the main block when the outline's own rectangle will not do; ext: further blocks [x, y, w, d, turn, floors, roof]
F = lambda key, name, x, y, **o: dict(k='fire', key=key, n=name, x=x, y=y, o=o)
Q = lambda key, name, x, y, **o: dict(k='police', key=key, n=name, x=x, y=y, o=o)
S = [
 F('f_bangar', 'BANGAR', 83722, -11612, wall=CREAM, bays=3, fl=1, roof='flat', tower='wall', side=-1),
 F('f_beribi', 'BERIBI', 65226, -31773, wall=CREAM, bays=4, fl=2, roof='flat', tower='wall', est=1),
 F('f_jerudong', 'JERUDONG', 57818, -35545, wall=CREAM, bays=3, fl=2, roof='flat', over='fin', tower='wall', fas=PALE),
 F('f_pbatu', 'PENGKALAN BATU', 56305, -20366, wall=CREAM, bays=3, fl=1, roof='barrel', tower='wall', ext=[[56312, -20394, 25, 22, -1.19, 3, 'hip']]),
 F('f_sliang', 'SUNGAI LIANG', 23026, -10950, wall=CREAM, bays=3, fl=2, roof='flat', over='fin', tower='wall'),
 F('f_tumasek', 'TUMASEK', 67350, -29992, wall=CREAM, bays=3, fl=1, roof='gables', gn=3, tower='wall'),
 F('f_bsb', 'BANDAR SERI BEGAWAN', 68757, -31952, wall=CREAM, bays=4, fl=2, roof='flat', over='win', porch=1, main=[68757.5, -31952, 33.5, 20, -.49], ext=[[68752.2, -31920, 73, 13, -.506, 2, 'flat']]),
 F('f_berakas', 'BERAKAS', 68270, -35406, wall=CREAM, bays=4, fl=1, roof='flat', porch=1, tower='wall', ext=[[68236, -35400, 28, 19, 2.16, 3, 'hip']]),
 F('f_skebun', 'SUNGAI KEBUN', 69470, -30416, wall=WHITE, bays=4, fl=1, roof='gables', gn=5, rc=BLUE, fas=BLUE, tower='lattice', tc=BLUE),
 F('f_labi', 'LABI', 16217, 24516, wall=WHITE, bays=2, fl=1, roof='centre'),
 F('f_lambak', 'LAMBAK KANAN', 71880, -40653, wall=CREAM, bays=2, fl=2, roof='flat', fas=BRN, porch=1, tower='wall'),
 F('f_lamunin', 'LAMUNIN', 43760, -8047, wall=CREAM, bays=2, fl=3, roof='flat', porch=1),
 F('f_muara', 'MUARA', 83013, -46765, wall=CREAM, bays=2, fl=1, roof='mono', tower='wall'),
 F('f_pelan', 'PELANCARAN', 68660, -31887, wall='#c6cdd2', bays=2, fl=1, roof='gable', boat=1),
 F('f_rimba', 'RIMBA', 65608, -38540, wall=WHITE, bays=4, fl=2, roof='barrels', gn=4, tower='wall'),
 F('f_seria', 'SERIA', 2201, -1068, wall=WHITE, bays=4, fl=2, roof='flat', over='block'),
 F('f_tutong', 'TUTONG', 37573, -21930, wall=WHITE, bays=2, fl=2, roof='flat', over='block', tower='wall'),
 F('f_kb', 'KUALA BELAIT', -12692, 3080, wall=CREAM, bays=4, fl=2, roof='flat', fas=DRED, over='fin', tower='wall'),
 F('f_rataie', 'RATAIE', 82733, -5796, wall=CREAM, bays=3, fl=1, roof='gable', tower='wall', side=-1, ext=[[82770, -5783, 16, 14, 0, 3, 'barrel']]),
 Q('p_berakas', 'BERAKAS', 69381, -37220, st='low', rc=BRN, mast=1), Q('p_kb', 'KUALA BELAIT', -13990, 2259, st='low', rc='#d8d2c0', mast=1),
 Q('p_panaga', 'PANAGA', -3536, 594, st='centre', fl=2, main=[-3547.5, 588.5, 46, 13.5, .46], ext=[[-3508.5, 609.5, 41, 11.5, .46, 2, 'flat']], mast=1),
 Q('p_bandar', 'BANDAR SERI BEGAWAN', 69072, -31659, st='portal', fl=2), Q('p_limau', 'LIMAU MANIS', 55202, -18267, st='low', rc=BRN, est=1),
 Q('p_lebuh', 'LEBUHRAYA', 52354, -29718, st='hut', est=1), Q('p_taman', 'TAMAN', 69364, -31393, st='hut', rc='#33373c'), Q('p_stujoh', 'SUNGAI TUJOH', -26691, 2098, st='hut', est=1),
 Q('p_lambak', 'LAMBAK KANAN', 71681, -41622, st='block', fl=2, rc='#8a4b36', est=1), Q('p_kgbeb', 'BEBULOH', 52237, -15216, st='post', fl=2, est=1), Q('p_kasat', 'KASAT', 69960, -24347, st='post', fl=2, est=1),
 Q('p_kiulap', 'KIULAP', 67652, -33173, st='hut', est=1), Q('p_lumapas', 'LUMAPAS', 66437, -25082, st='post', fl=2, est=1), Q('p_puni', 'PUNI', 80915, -10330, st='post', fl=2, est=1),
 Q('p_putat', 'PUTAT', 73900, -25098, st='post', fl=2, est=1), Q('p_telisai', 'TELISAI', 26786, -14113, st='post', fl=2, est=1),
 Q('p_hq', 'IBU PEJABAT', 65182, -33965, st='hq', fl=4, mast=1), Q('p_sengk', 'SENGKURONG', 58061, -31101, st='low', rc=BRN),
 Q('p_sliang', 'SUNGAI LIANG', 19648, -7915, st='block', fl=3, rc='#cbb79c', ext=[[19633, -7910, 13.6, 13.2, .91, 1, 'hip']], mast=1), Q('p_tutong', 'TUTONG', 37480, -21858, st='gable', mast=1),
 Q('p_seria', 'SERIA', 1452, -797, st='low', rc=BRN), Q('p_bangar', 'BANGAR', 83995, -11198, st='block', fl=3, rc='#d9b98a'),
 Q('p_muara', 'MUARA', 83040, -47040, st='low', rc=BRN, est=1, nof=1), Q('p_lamunin', 'LAMUNIN', 44137, -8395, st='low', rc=BRN, est=1), Q('p_labi', 'LABI', 16287, 20873, st='low', rc=BRN, est=1),
]
for l in open(f'{REPO}/data-poi.js', encoding='utf-8').read().split('\n'):
    a = l.split('|')
    if a[0] == 'fuel': x, y = map(float, re.sub(r'[^-0-9.,]', '', a[2]).split(',')[:2]); S.append(dict(k='fuel', key='g_%d' % len(S), n=a[1], x=x, y=y, o={}))
t = pq.read_table(f'{OV}/building.parquet', columns=['class', 'num_floors', 'geometry']).to_pylist(); G = [T(shapely.from_wkb(b['geometry'])) for b in t]; tr = STRtree(G)
J = json.load(open(GAME)); rd = [r for r in J['roads'] if len(r['p']) > 1]; RL = [LineString(r['p']) for r in rd]; RW = [(r.get('rw') or 6) / 2 for r in rd]; RT = STRtree(RL)
rect = lambda x, y, w, d, a: Polygon([(x + u * w / 2 * math.cos(a) - v * d / 2 * math.sin(a), y + u * w / 2 * math.sin(a) + v * d / 2 * math.cos(a)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
BX = [rect(*b[:5]) for b in J['boxes']]; BT = STRtree(BX)
def mrr(g): c = list(shapely.minimum_rotated_rectangle(g).exterior.coords); m = shapely.minimum_rotated_rectangle(g).centroid; e = math.dist(c[0], c[1]), math.dist(c[1], c[2]); i = 0 if e[0] >= e[1] else 1; return [m.x, m.y, e[i], e[1 - i], math.atan2(c[i + 1][1] - c[i][1], c[i + 1][0] - c[i][0])]
def bld(x, y, ok=lambda i: True):
    i = [i for i in tr.query(Point(x, y).buffer(14), predicate='intersects') if ok(i)]; hit = [j for j in i if G[j].distance(Point(x, y)) < .5]; i = hit or i
    return max(i, key=lambda j: G[j].area) if hit else min(i, key=lambda j: G[j].distance(Point(x, y))) if i else None
def road(g, R=260):
    c = g.centroid; i = RT.query(c.buffer(R), predicate='intersects'); b = min(((g.distance(RL[j]) - RW[j], j) for j in i if rd[j]['t'] != 'R' or True), default=None)
    if not b: return None
    p = RL[b[1]].interpolate(RL[b[1]].project(c)); return b[0], p.x, p.y, b[1]
def face(q, long=.45, to=None):
    x, y, w, d, a = q; r = to or road(rect(*q)); best = None; vx, vy = ((r[1] - x, r[2] - y) if r else (0, 1)); L = math.hypot(vx, vy) or 1
    for k in range(4):
        b = a + k * math.pi / 2; W, D = (w, d) if k % 2 == 0 else (d, w); s = (-math.sin(b) * vx + math.cos(b) * vy) / L + (long if W >= D else 0)
        if best is None or s > best[0]: best = s, [x, y, W, D, math.atan2(math.sin(b), math.cos(b))]
    return best[1]
W2 = lambda q, u, v: (q[0] + u * math.cos(q[4]) - v * math.sin(q[4]), q[1] + u * math.sin(q[4]) + v * math.cos(q[4]))
def roadgap(g): return min((g.distance(RL[j]) - RW[j] for j in RT.query(g.buffer(40), predicate='intersects')), default=40)
def fit(q, m=3): # pull the block in until it is clear of every road
    q = list(q)
    for _ in range(40):
        if roadgap(rect(*q)) >= m: return q
        q[2] *= .97; q[3] *= .95
    return None
r1 = lambda v: round(v * 10) / 10
rq = lambda q: [r1(q[0]), r1(q[1]), r1(q[2]), r1(q[3]), round(q[4], 3)]
ring = lambda p: [r1(v) for c in shapely.geometry.polygon.orient(p).exterior.coords[:-1] for v in c]
out, log = [], []
for s in S:
    o = s['o']; k = s['k']; e = dict(k=k, key=s['key'], n=s['n']); mine = []
    if k != 'fuel':
        q = o.pop('main', None) or mrr(G[bld(s['x'], s['y'])]); q = fit(face(q, .45 if k == 'fire' else .3))
        if not q: log.append((s['n'], 'too close to a road')); continue
        ext = [e2[:5] + e2[5:] for e2 in o.pop('ext', [])]; e['q'] = rq(q); e['ext'] = [rq(z[:5]) + z[5:] for z in ext]; e.update(o); mine = [rect(*q)] + [rect(*z[:5]) for z in ext]
        dep = 13 if k == 'fire' else 7 if o.get('st') not in ('hut',) else 2.5; side = 1; fr = Polygon([W2(q, u, v) for u, v in ((-q[2] / 2 - 1, q[3] / 2 - 9 if k == 'fire' else q[3] / 2 - 1), (q[2] / 2 + 1, q[3] / 2 - 9 if k == 'fire' else q[3] / 2 - 1), (q[2] / 2 + 1, q[3] / 2 + dep), (-q[2] / 2 - 1, q[3] / 2 + dep))]); gate = 9 if k == 'fire' else 6; start = W2(q, 0, q[3] / 2 + dep / 2)
    else:
        i = bld(s['x'], s['y'], lambda i: t[i]['class'] == 'roof' and G[i].area > 80); can = shop = None
        if i is not None:
            can = G[i] if G[i].geom_type == 'Polygon' else max(G[i].geoms, key=lambda g: g.area); c = can.centroid; e['cp'] = 0
            near = [j for j in tr.query(can.buffer(11), predicate='intersects') if t[j]['class'] != 'roof' and 60 < G[j].area < 700 and G[j].intersection(can).area < .35 * G[j].area]
            if near: j = max(near, key=lambda j: min(G[j].area, 420) - 10 * G[j].distance(can)); shop = mrr(G[j]); e['sf'] = int(t[j]['num_floors'] or 1)
        else:
            i = bld(s['x'], s['y'], lambda i: G[i].area > 100); q = face(mrr(G[i])); e['cp'] = 1; w, d = q[2:4]
            if d > 12: sd = min(9, max(5, d * .36)); shop = [*W2(q, 0, -d / 2 + sd / 2), min(w, 46), sd, q[4]]; cd = min(d - sd - .3, 16); can = rect(*W2(q, 0, -d / 2 + sd + .3 + cd / 2), min(w, 38), cd, q[4])
            else: can = rect(*q)
        can = shapely.simplify(can, .6); m = mrr(can)
        if shop: # the shop looks at the pumps
            shop = face(shop, 0, (0, can.centroid.x, can.centroid.y)); g = rect(*shop)
            if g.intersection(can).area > 0: # overlapping outlines: keep the shop behind the roof's edge
                for _ in range(30):
                    if rect(*shop).intersection(can).area < 6: break
                    shop[3] -= .3; shop[0], shop[1] = W2(shop, 0, -.15)
            e['shop'] = rq(shop); mine.append(rect(*shop))
        e['can'] = ring(can); e['a'] = round(m[4], 3); isl = []
        rows = max(1, int((m[3] - 1.5) // 7.1)); cols = max(1, int((m[2] - 1) // 9.5)); keep = can.buffer(-1.6); sb = rect(*shop).buffer(3.2) if shop else None
        for a in range(cols):
            for b in range(rows):
                u = (a - (cols - 1) / 2) * m[2] / cols; v = (b - (rows - 1) / 2) * m[3] / rows; z = rect(*W2(m, u, v), 5.2, 1.3, m[4])
                if keep.contains(z.buffer(-.3)) and not (sb and sb.intersects(z)): isl += [r1(c) for c in W2(m, u, v)]
        if not isl: isl = [r1(m[0]), r1(m[1])]
        e['isl'] = isl; mine_all = mine + [can]; q = m; fr = can.buffer(6.5, join_style='mitre').union(rect(*shop).buffer(2, join_style='mitre') if shop else can); gate = 9; start = (can.centroid.x, can.centroid.y)
    x, y = q[0], q[1]; e['x'], e['y'] = round(x), round(y); own = shapely.union_all(mine + ([can] if k == 'fuel' else []))
    # other buildings: the game's, but for those the station itself replaces
    oth = [BX[i] for i in BT.query(own.buffer(90), predicate='intersects') if BX[i].intersection(own.buffer(1)).area < .3 * BX[i].area and not BX[i].contains(own.centroid)]; OT = shapely.union_all(oth).buffer(.4) if oth else Point(1e7, 0)
    RD = shapely.union_all([RL[j].buffer(RW[j], cap_style='flat') for j in RT.query(own.buffer(120), predicate='intersects')]) if len(RT.query(own.buffer(120), predicate='intersects')) else Point(1e7, 0)
    # the way in: from the yard to the nearest road that can be reached without crossing a building
    way = None; c0 = Point(start)
    for j in RT.query(c0.buffer(85), predicate='intersects'):
        L = RL[j]; m0 = L.project(c0)
        for z in range(-60, 61, 6):
            p = L.interpolate(min(max(0, m0 + z), L.length)); g = LineString([start, p]); D = g.length
            if D < 85 and g.buffer(gate / 2).intersection(OT).area < 1 and (k == 'fuel' or g.buffer(gate / 2).intersection(own.buffer(-1)).area < 1) and (way is None or D < way[0]): way = D, p.x, p.y, j
    pv = fr
    if way:
        L = RL[way[3]]; m0 = L.project(Point(way[1], way[2])); ways = [(way[1], way[2])]
        if k == 'fuel' and own.distance(L) - RW[way[3]] < 34: ways = [(p.x, p.y) for p in (L.interpolate(max(0, m0 - 13)), L.interpolate(min(L.length, m0 + 13)))] + ways
        for p in ways:
            g = LineString([start, p]).buffer(gate / 2, cap_style='flat')
            if g.intersection(OT).area < 1: pv = pv.union(g)
        if k == 'fuel': pv = pv.convex_hull if pv.convex_hull.intersection(OT).area < 1 else pv
    pv = pv.difference(RD).difference(OT).buffer(-.4).buffer(.4).simplify(.4); pv = [p for p in getattr(pv, 'geoms', [pv]) if p.area > 12 and p.distance(own) < 3]
    e['pave'] = [[r for r in [ring(p)] + [[r1(v) for c in h.coords[:-1] for v in c] for h in p.interiors if Polygon(h).area > 3]] for p in pv]; PV = shapely.union_all(pv) if pv else Point(1e7, 0)
    lane = shapely.union_all([LineString([start, (way[1], way[2])]).buffer(gate / 2 + .4)]) if way else Point(1e7, 0)
    free = lambda g, m=2.2, also=None: g.distance(RD) >= m and g.distance(OT) > .8 and g.distance(own) > .8 and not g.intersects(lane) and not (also and any(g.distance(z) < 1 for z in also))
    put = []
    # the board or price sign beside the way in
    if way and not (k == 'police' and o.get('st') == 'hut'):
        j = way[3]; L = RL[j]; m0 = L.project(Point(way[1], way[2])); best = None
        for off in range(-40, 41, 2):
            if not 0 < m0 + off < L.length: continue
            p = L.interpolate(m0 + off); p2 = L.interpolate(min(L.length, m0 + off + .5)); p1 = L.interpolate(max(0, m0 + off - .5)); ta = math.atan2(p2.y - p1.y, p2.x - p1.x); sgn = 1 if (-math.sin(ta) * (x - p.x) + math.cos(ta) * (y - p.y)) > 0 else -1
            for back in (3.2, 5, 7):
                px, py = p.x - math.sin(ta) * sgn * (RW[j] + back), p.y + math.cos(ta) * sgn * (RW[j] + back); g = rect(px, py, 1.4, 2.6, ta) if k == 'fuel' else rect(px, py, 3.4, .8, ta)
                if free(g): sc = abs(off) + back + own.distance(g) * .5; best = min(best or (1e9,), (sc, px, py, ta, sgn)); break
        if best and best[0] < 75: e['sign'] = [r1(best[1]), r1(best[2]), round(best[3] + (math.pi if best[4] > 0 else 0), 3)]; put.append(Point(best[1], best[2]).buffer(2))
    if k != 'fuel':
        if o.get('st') != 'hut':
            for u in (.32, -.32, .45, -.45, .15, -.15): # three flagpoles in front
                p = W2(q, u * q[2], q[3] / 2 + (15 if k == 'fire' else 5)); g = rect(*p, 5, 1, q[4])
                if free(g, 2.5, put): e['flag'] = [r1(p[0]), r1(p[1])]; put.append(g); break
        if o.get('mast'):
            for u, v in ((.3, -3.2), (-.3, -3.2), (.5, -3.2), (-.5, -3.2), (0, -3.2)):
                p = W2(q, u * q[2] + (math.copysign(3, u) if abs(u) > .4 else 0), -q[3] / 2 + v); g = Point(p).buffer(1.6)
                if free(g, 4, put): e['at'] = [r1(p[0]), r1(p[1])]; put.append(g); break
            e.pop('mast', None)
        if k == 'police' and o.get('st') != 'hut' and not e.pop('nof', 0): # the fence along the front, open at the way in
            v = q[3] / 2 + 10.5; Lf = LineString([W2(q, -q[2] / 2 - 4, v), W2(q, q[2] / 2 + 4, v)]); Lf = Lf.difference(RD.buffer(2.4)).difference(OT.buffer(1)).difference(lane.buffer(.6)).difference(shapely.union_all(put).buffer(.6) if put else Point(1e7, 0))
            fe = [[r1(v) for c in l.coords for v in c] for l in getattr(Lf, 'geoms', [Lf]) if l.length > 4 and l.geom_type == 'LineString']
            if fe: e['fence'] = fe
    log.append((k, s['n'], 'road %.0f m' % way[0] if way else 'no way in', 'sign' in e, len(e.get('isl', [])) // 2, 'gap %.1f' % roadgap(own))); out.append(e)
hd = f"// {len(out)} stations: {sum(e['k'] == 'fire' for e in out)} fire, {sum(e['k'] == 'police' for e in out)} police, {sum(e['k'] == 'fuel' for e in out)} petrol. Made by tools/stations/build_stations.py: do not edit by hand.\n// Outlines (c) OpenStreetMap contributors, Google Open Buildings and Microsoft ML Buildings by way of Overture Maps, ODbL 1.0. Looks: read from photos (tools/stations/README.md); est = 1 and cp = 1 are estimates. Outsides only.\n"
open(f'{REPO}/data-stations.js', 'w', encoding='utf-8', newline='\n').write(hd + 'window.BEJ_STATIONS = [\n' + ',\n'.join(json.dumps(e, separators=(',', ':'), ensure_ascii=False) for e in out) + '\n];\n')
for l in log: print(*l)
