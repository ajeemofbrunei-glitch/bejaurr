"""Make data-civic.js: schools, health centres, mosques and prayer halls that were missing from Bejaurr, with models of their own (drawn by civic-game.js).
usage: python3 build_civic.py <ov folder> <game.json made by dump_game.mjs with ?civic=off> <repo> [only these keys, with commas: the others stay as they are in data-civic.js]
Place, size and turn: the mapped outlines (OpenStreetMap, Google Open Buildings, Microsoft, by way of Overture Maps), cut into rectangles where an outline is an L or a comb.
That each place exists and is still in use: see README.md. Storeys, roofs and colours are the usual look of such buildings in Brunei, not measured, unless the README says otherwise."""
import sys, json, math, numpy as np, shapely, shapely.ops, pyarrow.parquet as pq
from shapely import STRtree
from shapely.geometry import Point, LineString, Polygon, box as sbox
OV, GAME, REPO = sys.argv[1:4]; ONLY = sys.argv[4].split(',') if len(sys.argv) > 4 else None; KX = 111320 * math.cos(math.radians(4.605)); KY = 110574; T = lambda g: shapely.transform(g, lambda c: np.stack([(c[:, 0] - 114.3175) * KX, -(c[:, 1] - 4.605) * KY], 1))
WHITE, CREAM, PALEB, PEACH = '#f3f1ea', '#efe6cc', '#dfe9ee', '#f0d9c2'; GREY, BRN, RED, OLIVE, GRN, BLUE = '#666d73', '#5e3527', '#7d2c21', '#6c6943', '#1f6242', '#2f5d8c'
# key, sign (one or two lines), pins inside each mapped building, look. fl: storeys for each pin; hall: pins that are halls; area: every building inside the mapped site
S = lambda key, sign, pins, **o: dict(k='s', key=key, t=sign, pins=pins, o=o)
C = lambda key, sign, pins, **o: dict(k='c', key=key, t=sign, pins=pins, o=o)
M = lambda key, sign, pins, **o: dict(k='m', key=key, t=sign, pins=pins, o=o)
B = lambda key, sign, pins, **o: dict(k='b', key=key, t=sign, pins=pins, o=o)
L = [
 S('maa', 'MAKTAB ANTHONY ABELL', [], area=(1518, -460), wall=WHITE, trim=BLUE, rc=GREY, fl=2, min=180),
 S('sukang', 'SEKOLAH RENDAH DATO MAHARAJA SETIA DIAN|SUKANG', [(34074, 32510)], main=0, wall=CREAM, trim=GRN, rc=BRN, fl=1),
 S('labi', 'SEKOLAH RENDAH LABI', [(16415, 21146), (16375, 21146), (16404, 21110)], main=0, wall=WHITE, trim=BLUE, rc=GREY, fls=[2, 1, 1], hall=[2]),
 S('melilas', 'SEKOLAH RENDAH MELILAS', [(37856, 38306)], wall=CREAM, trim=BRN, rc=RED, fl=1),
 S('merangking', 'SEKOLAH RENDAH MERANGKING', [(28574, 8722), (28577, 8683)], wall=WHITE, trim=GRN, rc=GREY, fls=[2, 1]),
 S('yusof', 'SEKOLAH RENDAH PENGIRAN SETIA NEGARA|PENGIRAN MOHD YUSOF', [(1361, 1004), (1334, 981), (1420, 943), (1293, 1016), (1380, 969)], wall=CREAM, trim=OLIVE, rc=GREY, fls=[2, 2, 2, 1, 1], hall=[3]),
 S('menunggol', 'SEKOLAH RENDAH NAKHODA ABDUL RASHID|MENUNGGOL', [(73416, -28447), (73440, -28441), (73390, -28434)], wall='#d9c39a', trim=GRN, rc='#86331f', fls=[1, 1, 1], wood=1),
 S('imas', 'SEKOLAH RENDAH ORANG KAYA BESAR|IMAS SUBOK', [(72743, -32412), (72770, -32436), (72714, -32424)], wall=PEACH, trim=BRN, rc=BRN, fls=[2, 2, 1]),
 S('tjambu', 'SEKOLAH RENDAH TANAH JAMBU', [(76015, -43371), (75998, -43383), (75981, -43400), (75985, -43322), (75948, -43294)], wall=PALEB, trim=BLUE, rc=GREY, fls=[1, 1, 1, 1, 2], hall=[3]),
 S('selapon', 'SEKOLAH RENDAH SELAPON', [(97713, -7863), (97735, -7842)], wall=WHITE, trim=GRN, rc=GRN, fls=[1, 1]),
 S('tmaya', 'SEKOLAH RENDAH ABDUL RASHID|TANJONG MAYA', [(38746, -15564), (38715, -15536), (38740, -15528)], main=0, wall=CREAM, trim=BRN, rc=BRN, fls=[2, 1, 1]),
 S('benutan', 'SEKOLAH RENDAH BENUTAN', [(44804, 679), (44820, 679)], wall=WHITE, trim=BLUE, rc=GREY, fls=[1, 1]),
 S('bukit', 'SEKOLAH RENDAH KAMPONG BUKIT', [(34073, 493), (34087, 548), (34072, 512), (34080, 530), (34095, 565), (34085, 575)], wall=PALEB, trim=BLUE, rc=GREY, fls=[2, 1, 1, 1, 1, 1]),
 S('panchong', 'SEKOLAH RENDAH PANCHONG', [(40022, -3900), (40042, -3919), (40033, -3886)], main=0, wall=WHITE, trim=BRN, rc=RED, fls=[2, 1, 1]),
 S('rambai', 'SEKOLAH RENDAH RAMBAI', [(36989, -3705)], wall=CREAM, trim=GRN, rc=GREY, fls=[2]),
 S('bendahara', 'SEKOLAH RENDAH BENDAHARA LAMA', [(68654, -31072)], wall=CREAM, trim=BRN, rc='#86331f', wet=1, fl=2),
 S('siamas', 'SEKOLAH RENDAH SUNGAI SIAMAS', [(69920, -29951)], wall=PALEB, trim=BLUE, rc=GREY, wet=1, fl=2),
 S('seca', 'SEKOLAH CEMERLANG ABEJESS', [(80972, -46685), (80977, -46675)], wall=WHITE, trim=BLUE, rc=BLUE, fls=[2, 1]),
 S('tg', 'SEKOLAH TANGGA GEMILANG', [(79529, -45092), (79541, -45114)], wall=WHITE, trim=RED, rc=RED, fls=[2, 1]),
 # Bebuloh: the long classroom block, the hall and a small block, as drawn on OpenStreetMap; pale roofs and the paved forecourt as on the satellite picture (Sentinel-2)
 S('bebuloh', 'SEKOLAH RENDAH BEBULOH', [(52311, -15266), (52297, -15219), (52352, -15287)], main=0, to=(52330, -15225), wall=WHITE, trim=BLUE, rc='#aeb4b6', fls=[2, 1, 1], hall=[1], field=1, pv=[[(52250, -15262), (52266, -15270), (52283, -15250), (52302, -15240), (52281, -15229), (52284, -15222), (52262, -15233)]], sg=(52252, -15236)),
 C('berakas', 'PUSAT KESIHATAN BERAKAS', [(71955, -40172)], front=1, wall=WHITE, rc=GREY),
 C('lamunin', 'PUSAT KESIHATAN LAMUNIN', [(44064, -8275)], wall=WHITE, rc='#456677'),
 M('m_bukit', 'MASJID KAMPONG BUKIT', [(34209, 311)], wall=WHITE, rc=GRN, dome='gold'),
 M('m_kupang', 'MASJID KAMPONG KUPANG', [(52866, -26333)], wall=CREAM, rc='#6b3323', dome='gold'),
 M('m_layong', 'MASJID KAMPONG LAYONG', [(39932, -9506)], wall=WHITE, rc='#4c6d79', dome=None),
 M('m_mashor', 'MASJID AL-MASHOR|SUNGAI MAU', [(19076, 5527)], wall=CREAM, rc=GRN, dome=None),
 M('m_menunggol', 'MASJID KAMPONG MENUNGGOL', [(73338, -28609)], wall=CREAM, rc=GRN, dome='green'),
 M('m_mokti', 'MASJID PEHIN DATU IMAM|HAJI ABDUL MOKTI', [(68435, -30133)], wall=WHITE, rc='#336482', dome='gold', wet=1),
 B('b_semabat', 'BALAI IBADAT KAMPONG SEMABAT', [(84058, 4322)], wall=CREAM, rc=GRN), B('b_sukang', 'BALAI IBADAT KAMPONG SUKANG', [(34070, 32464)], wall=WHITE, rc=BRN),
 B('b_aminah', 'BALAI IBADAT HAJAH AMINAH', [(35266, 4912)], wall=WHITE, rc=GRN), B('b_melilas', 'BALAI IBADAT KAMPONG MELILAS', [(38065, 38397)], wall=CREAM, rc=RED),
 B('b_saba', 'BALAI IBADAT MUKIM SABA', [(69836, -30598)], wall=WHITE, rc=GRN, wet=1), B('b_taqwa', 'BALAI IBADAT NUR TAQWA', [(69861, -30209)], wall=CREAM, rc=BLUE, wet=1),
 # the timber hall on posts, from photos of the real one (looked at only): the public building beside the car park on OpenStreetMap, its long side to the car park and the porch on the small wing. yard: in metres along (west) and out from the front.
 # fall: how much lower the yard is at the gate end; gate, ramp: the gate for cars and where its way meets the car park; uc: middle of the porch; pad, bank: the levelled yard and the foot of its grass bank; toe, walkTo: the end of the steps and of the walk; edge: the white fence; hit: what stops a car (the hall, the steps, posts, fences and banks); vf: the front posts of the porch; swing: which way the gate opens
 B('b_bebuloh', 'RUMAH KEGIATAN UGAMA|KAMPONG BEBULOH', [(52249, -15122)], wall='#523429', trim='#5b3026', rc='#aeb5b2', side=1, pv=[[(52294, -15135), (52273.8, -15167.6), (52261.1, -15159.8), (52281.3, -15127.2)], [(52290.9, -15137.8), (52286.2, -15145.4), (52297, -15151), (52301.7, -15143.4)]], sg=(52292, -15128),
   yard=dict(uc=-.8, pad=[[15, 27], [-5, 27], [-22, 9], [-22, -11.5], [-5, -11.5], [15, -11.5]], bank=[[15, 32], [-6, 32], [-26.5, 11], [-27, -15], [-5, -15], [15, -15]], top=27, toe=32, walkTo=37.3, fall=1.2,
             edge=[[[14, 26.75], [.6, 26.75]], [[-2.2, 26.75], [-4.9, 26.75]], [[-4.9, 26.75], [-14.7, 16.4]], [[-19.4, 11.4], [-21.8, 8.9]], [[-21.8, 8.9], [-21.8, -11.3]], [[-21.8, -11.3], [12.8, -11.3]]], vf=16.4, swing=-1, gate=[[-15, 16.1], [-19.1, 11.7]], ramp=[[-20.7, 21.4], [-25.4, 17.7]],
             hit=[[-18.3, 18.3, -7.7, 7.8], [-4.2, 2.6, 7.8, 11.9], [-5.64, -5.16, 16.16, 16.64], [3.56, 4.04, 16.16, 16.64], [-5.64, -5.16, 11.26, 11.74], [3.56, 4.04, 11.26, 11.74], [-6.7, -5.9, 17, 17.8],
                  [-5.5, 13.9, 26.7, 32], [-11.63, 23.28, 14.2, 5, 46.6], [-22.4, 11.9, 3.6, 5, 46.6], [-14.8, 16.3, .4, .4, 46.6], [-19.25, 11.55, .4, .4, 46.6], [-26.5, -21.7, -14, 9], [-26.5, 10, -14.5, -11.2]])),
]
if ONLY: L = [s for s in L if s['key'] in ONLY]
t = pq.read_table(f'{OV}/building.parquet', columns=['geometry', 'num_floors', 'names']).to_pylist(); G = [T(shapely.from_wkb(b['geometry'])) for b in t]; tr = STRtree(G)
lu = [(b['class'], T(shapely.from_wkb(b['geometry']))) for b in pq.read_table(f'{OV}/land_use.parquet', columns=['class', 'geometry']).to_pylist() if b['class'] in ('school', 'college')]
J = json.load(open(GAME)); rd = [r for r in J['roads'] if len(r['p']) > 1]; RL = [LineString(r['p']) for r in rd]; RW = [(r.get('rw') or 6) / 2 for r in rd]; RT = STRtree(RL)
rect = lambda x, y, w, d, a: Polygon([(x + u * w / 2 * math.cos(a) - v * d / 2 * math.sin(a), y + u * w / 2 * math.sin(a) + v * d / 2 * math.cos(a)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
BX = [rect(*b[:5]) for b in J['boxes']]; BT = STRtree(BX)
W2 = lambda q, u, v: (q[0] + u * math.cos(q[4]) - v * math.sin(q[4]), q[1] + u * math.sin(q[4]) + v * math.cos(q[4]))
def mrr(g):
    r = shapely.minimum_rotated_rectangle(g); c = list(r.exterior.coords); e = math.dist(c[0], c[1]), math.dist(c[1], c[2]); i = 0 if e[0] >= e[1] else 1; return [r.centroid.x, r.centroid.y, e[i], e[1 - i], math.atan2(c[i + 1][1] - c[i][1], c[i + 1][0] - c[i][0])]
def cut(g): # an L, U or comb outline as up to six rectangles along its own directions
    m = mrr(g); a = m[4]
    if g.area > .86 * m[2] * m[3]: return [m]
    s = shapely.simplify(g, .8); loc = lambda p: ((p[0] - m[0]) * math.cos(a) + (p[1] - m[1]) * math.sin(a), -(p[0] - m[0]) * math.sin(a) + (p[1] - m[1]) * math.cos(a)); P = Polygon([loc(p) for p in s.exterior.coords]).buffer(0)
    def ax(v):
        o = []
        for q in sorted(v):
            if not o or q - o[-1] > 1.6: o.append(q)
        return o
    U, V = ax(p[0] for p in P.exterior.coords), ax(p[1] for p in P.exterior.coords); out = []; rest = P
    for _ in range(6):
        best = None
        for i in range(len(U)):
            for j in range(i + 1, len(U)):
                for k in range(len(V)):
                    for l in range(k + 1, len(V)):
                        b = sbox(U[i], V[k], U[j], V[l]); ar = b.area
                        if (best is None or ar > best[0]) and min(U[j] - U[i], V[l] - V[k]) > 5 and rest.intersection(b).area > .88 * ar: best = ar, b
        if not best or best[0] < 45: break
        b = best[1].bounds; w, d = b[2] - b[0], b[3] - b[1]; x, y = W2(m, (b[0] + b[2]) / 2, (b[1] + b[3]) / 2); out.append([x, y, w, d, a] if w >= d else [x, y, d, w, a + math.pi / 2]); rest = rest.difference(best[1].buffer(.3))
    return out or [m]
def gap(g): return min((g.distance(RL[j]) - RW[j] for j in RT.query(g.buffer(60), predicate='intersects')), default=60)
def face(q, to, long=.5): # turn the front to a point, a long side if it can
    x, y, w, d, a = q; vx, vy = to[0] - x, to[1] - y; n = math.hypot(vx, vy) or 1; best = None
    for k in range(4):
        b = a + k * math.pi / 2; W, D = (w, d) if k % 2 == 0 else (d, w); s = (-math.sin(b) * vx + math.cos(b) * vy) / n + (long if W >= D * 1.05 else 0)
        if best is None or s > best[0]: best = s, [x, y, W, D, math.atan2(math.sin(b), math.cos(b))]
    return best[1]
def fit(q, m=2.6): # pull a block in until it is clear of every road
    q = list(q)
    for _ in range(34):
        if gap(rect(*q)) >= m: return q
        q[2] *= .975; q[3] *= .965
    return None
r1 = lambda v: round(v * 10) / 10
rq = lambda q: [r1(q[0]), r1(q[1]), r1(q[2]), r1(q[3]), round(math.atan2(math.sin(q[4]), math.cos(q[4])), 3)]
ring = lambda p: [r1(v) for c in shapely.geometry.polygon.orient(p).exterior.coords[:-1] for v in c]
polys = lambda g: [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > 12]
out, log = [], []
for s in L:
    o = dict(s['o']); k = s['k']; wet = o.get('wet', 0); ids = []
    if 'area' in o:
        pa = Point(o.pop('area')); A = next(g for c, g in lu if g.contains(pa)); ids = [j for j in tr.query(A, predicate='intersects') if G[j].area > o['min'] and A.contains(G[j].centroid)]; ids.sort(key=lambda j: -G[j].area)
    for p in s['pins']:
        c = Point(p); j = min(tr.query(c.buffer(12), predicate='intersects'), key=lambda j: (round(G[j].distance(c), 1), G[j].area))
        if j not in ids: ids.append(j)
    PVX, SG, TO, YARD = [Polygon(p) for p in o.pop('pv', [])], o.pop('sg', None), o.pop('to', None), o.pop('yard', None); o.pop('min', 0); fls, halls = o.pop('fls', None), o.pop('hall', []); fl0 = o.pop('fl', 1); Q = []; used = []
    for i, j in enumerate(ids):
        g = G[j] if G[j].geom_type == 'Polygon' else max(G[j].geoms, key=lambda z: z.area)
        parts = [mrr(g)] if k in 'mb' and not o.get('side') or wet else cut(g)
        for z in parts:
            z = fit(z, 1.2 if wet else 2.6)
            if not z: log.append((s['key'], 'block too close to a road')); continue
            for _ in range(16): # keep clear of the blocks before it
                over = sum(rect(*z).intersection(u).area for u in used)
                if over < .5: break
                z = [z[0], z[1], z[2] * .95, z[3] * .95, z[4]]
            if over > .06 * z[2] * z[3] or z[2] * z[3] < 38: continue
            used.append(rect(*z).buffer(.4)); hall = i in halls or z[3] > 17 and z[2] < 2.2 * z[3]; fl = (fls[i] if fls and i < len(fls) else fl0) if len(parts) == 1 or z[2] * z[3] > 170 else 1
            Q.append(dict(q=z, fl=1 if hall else fl, h=int(hall)))
    own = shapely.union_all([rect(*b['q']) for b in Q]); cen = own.centroid
    J2 = sorted((own.distance(RL[j]) - RW[j], j) for j in RT.query(own.buffer(400), predicate='intersects')); near = J2[0] if J2 else None
    rp = RL[near[1]].interpolate(RL[near[1]].project(cen)) if near else Point(cen.x, cen.y + 50)
    # the front block is the one nearest the road; the others look to the yard between them
    if k == 's' and not wet:
        cand = [Q[o.pop('main')]] if 'main' in o else [b for b in Q if not b['h'] and b['q'][2] * b['q'][3] > 150] or Q; rest = lambda b: shapely.union_all([rect(*z['q']) for z in Q if z is not b] + [BX[i] for i in BT.query(own.buffer(40), predicate='intersects') if not any(rect(*z['q']).buffer(1).contains(BX[i].centroid) for z in Q)] or [Point(1e7, 0)])
        def yard(b, to): # how much of the ground right in front of a block is taken by something else
            q = face(b['q'], to, 1.2); g = rect(*W2(q, 0, q[3] / 2 + 8), min(q[2], 16), 14, q[4]); return g.intersection(rest(b)).area / g.area + (1 if gap(g) < -2 else 0), q
        opt = []
        for b in cand:
            q = b['q']; back = (2 * q[0] - rp.x, 2 * q[1] - rp.y)
            for to, x in (((rp.x, rp.y), 0), (back, 14)): f, _ = yard(b, to); opt.append((rect(*q).distance(RL[near[1]]) - q[2] * .25 + f * 45 - q[2] * .15 + x, id(b), b, to))
        _, _, main, to0 = min(opt, key=lambda z: z[:2]); Q.remove(main); Q.insert(0, main)
        if TO: to0 = TO
        for b in Q: b['q'] = face(b['q'], to0 if b is main else (rp.x, rp.y) if len(Q) < 3 and rect(*b['q']).distance(RL[near[1]]) < 30 else (cen.x, cen.y) if len(Q) > 2 else (main['q'][0], main['q'][1]), 1.2)
    elif k == 'c': Q.sort(key=lambda b: rect(*b['q']).distance(RL[near[1]]) - b['q'][2] * .2); [b.__setitem__('q', face(b['q'], (rp.x, rp.y), 1.2)) for b in Q]; Q.insert(0, Q.pop(o.get('front', 0)))
    elif wet and k == 's': Q[0]['q'] = face(Q[0]['q'], (rp.x, rp.y), 1.2)
    elif k in 'mb': # people face Mecca, west-north-west from Brunei, so the front is to the east-south-east, on whichever side of the outline is nearest to that
        q = Q[0]['q']; Q[0]['q'] = face(q, (q[0] + 93, q[1] + 37), 0)
    if k in 'mb': [b.update(h=int(i > 0)) for i, b in enumerate(Q)] # a side wing is drawn low and plain
    e = dict(k=k, key=s['key'], t=s['t'], **{z: v for z, v in o.items() if v is not None and z not in ('front', 'side', 'field')}); e['bl'] = [rq(b['q']) + [b['fl'], b['h']] for b in Q]; q = Q[0]['q']; e['x'], e['y'] = round(cen.x), round(cen.y)
    mine = [rect(*b['q']) for b in Q]
    if not wet:
        env = own.buffer(130); RD = shapely.union_all([RL[j].buffer(RW[j], cap_style='flat') for j in RT.query(env, predicate='intersects')] or [Point(1e7, 0)])
        oth = [BX[i] for i in BT.query(env, predicate='intersects') if BX[i].intersection(own.buffer(1)).area < .3 * BX[i].area and not own.contains(BX[i].centroid)]; OT = shapely.union_all(oth).buffer(.6) if oth else Point(1e7, 0)
        # the way in, from the front to the nearest road that can be reached without crossing a building
        way = None; ST = [W2(q, 0, q[3] / 2 + 5)]; tries = [W2(b['q'], u, v) for b in Q for u, v in ((0, b['q'][3] / 2 + 4), (0, -b['q'][3] / 2 - 4), (b['q'][2] / 2 + 4, 0), (-b['q'][2] / 2 - 4, 0))]
        for st, j in [(st, j) for st in ST for j in RT.query(Point(st).buffer(150), predicate='intersects')] or []:
            for z in range(-70, 71, 5):
                m0 = RL[j].project(Point(st)); p = RL[j].interpolate(min(max(0, m0 + z), RL[j].length)); g = LineString([st, p]); D = g.length
                if D < 150 and g.buffer(3.2).intersection(OT).area < 1 and g.buffer(2.6).intersection(own.buffer(.3)).area < 1 and (way is None or D < way[0]): way = D, p.x, p.y, j, st
        if not way: # not from the front: then from any side of any block
            for st in tries:
                for j in RT.query(Point(st).buffer(110), predicate='intersects'):
                    p = RL[j].interpolate(RL[j].project(Point(st))); g = LineString([st, p])
                    if g.buffer(3.2).intersection(OT).area < 1 and g.buffer(2.6).intersection(own.buffer(.3)).area < 1 and (way is None or g.length < way[0]): way = g.length, p.x, p.y, j, st
        fr = Polygon([W2(q, u, v) for u, v in ((-q[2] / 2 - 1, q[3] / 2 - 1), (q[2] / 2 + 1, q[3] / 2 - 1), (q[2] / 2 + 1, q[3] / 2 + 13), (-q[2] / 2 - 1, q[3] / 2 + 13))]); Y = fr.union(own.buffer(2.2, join_style='mitre'))
        hull = own.convex_hull
        if k == 's' and hull.area < 3.4 * own.area and not o.get('field'): Y = Y.union(hull)
        lane = Point(1e7, 0)
        if way: lane = LineString([way[4], (way[1], way[2])]).buffer(3.1, cap_style='square'); Y = Y.union(lane)
        Y = shapely.union_all([Y] + PVX); Y = Y.difference(RD).difference(OT).buffer(-.6).buffer(.6).simplify(.5); Y = [p for p in polys(Y) if p.distance(own) < 3]
        if YARD: # a timber hall on a levelled yard: only the mapped car park is asphalt
            yq = (*q[:2], 0, 0, q[4] + 1.5 * math.pi); yw = lambda u, v: W2(yq, u, v); hit = YARD.pop('hit'); e.update(look='timber', **YARD, yard=[r1(z) for p in YARD['bank'][:1] + [[.7, YARD['toe']], [.7, YARD['walkTo']], [-2.3, YARD['walkTo'] - 2.4], [-2.3, YARD['toe']]] + YARD['bank'][1:2] + YARD['ramp'] + YARD['bank'][2:] for z in yw(*p)], hit=[rq((*yw(z[0], z[1]), z[2], z[3], yq[4] + math.radians(z[4])) if len(z) > 4 else (*yw((z[0] + z[1]) / 2, (z[2] + z[3]) / 2), z[1] - z[0], z[3] - z[2], yq[4])) for z in hit])
            Y = polys(shapely.union_all(PVX).difference(RD).buffer(0))
            # the parking lot is the first paved polygon: its road side A to B, its other side D to C. Bays 2.7 m wide and 4.8 m deep on both sides, clear of the way in, the gate and the steps
            A, Bq, Cq, Dq = [np.array(p) for p in PVX[0].exterior.coords[:4]]; ln = np.linalg.norm(Bq - A); al = (Bq - A) / ln; ac = (Dq - A) / np.linalg.norm(Dq - A); W = np.linalg.norm(Dq - A); P = lambda a, c: A + al * a + ac * c
            white, cars = [], []; seg = lambda p, r: [r1(v) for v in (*p, *r)]
            for a0, n, c0, c1, full in ((14.5, 8, .4, 5.2, {0: '#d9dadb', 1: '#22262b', 3: '#8e949a', 6: '#7d1f22', 7: '#e8e8e4'}), (12.8, 8, W - .4, W - 5.2, {0: '#e8e8e4', 1: '#33507a', 2: '#aab0b4', 5: '#1d2023'})):
                white += [seg(P(a0 + 2.7 * i, c0), P(a0 + 2.7 * i, c1)) for i in range(n + 1)]
                for i, c in full.items(): p = P(a0 + 2.7 * i + 1.35, c0 + (c1 - c0) * .5); d = ac * (1 if (i + n) % 3 else -1); cars.append([r1(p[0]), r1(p[1]), round(math.atan2(d[1], d[0]), 3), c, int(i in (1, 6))]); e['hit'].append([r1(p[0]), r1(p[1]), 4.2, 1.8, round(math.atan2(d[1], d[0]), 3)])
            l = P(ln - .5, -.6); e['hit'].append([r1(l[0]), r1(l[1]), .3, .3, 0]); e['lot'] = dict(white=white, yellow=[seg(P(a, W / 2), P(a + 3, W / 2)) for a in range(3, 36, 5)], cars=cars, lamp=[r1(l[0]), r1(l[1]), round(math.atan2(ac[1], ac[0]), 3)])
        e['pave'] = [[ring(p)] + [[r1(v) for c in h.coords[:-1] for v in c] for h in p.interiors if Polygon(h).area > 6] for p in Y]; PV = shapely.union_all(Y) if Y else Point(1e7, 0)
        put = []; free = lambda g, m=2.2: g.distance(RD) >= m and g.distance(OT) > .8 and g.distance(own) > .8 and not g.intersects(lane) and not any(g.distance(z) < 1 for z in put)
        if way: # the name board beside the way in
            j = way[3]; Lr = RL[j]; m0 = Lr.project(Point(way[1], way[2])); best = None
            for off in range(-40, 41, 2):
                if not 0 < m0 + off < Lr.length: continue
                p, p1, p2 = (Lr.interpolate(min(max(0, m0 + off + z), Lr.length)) for z in (0, -.5, .5)); ta = math.atan2(p2.y - p1.y, p2.x - p1.x); sg = 1 if -math.sin(ta) * (cen.x - p.x) + math.cos(ta) * (cen.y - p.y) > 0 else -1
                for back in (3.4, 5, 7):
                    x, y = p.x - math.sin(ta) * sg * (RW[j] + back), p.y + math.cos(ta) * sg * (RW[j] + back); g = rect(x, y, 5, 1, ta)
                    if free(g): sc = abs(off) + back if not SG else math.dist((x, y), SG); best = min(best or (1e9,), (sc, x, y, ta + (math.pi if sg > 0 else 0))); break
            if best and best[0] < 60 and way[0] < 110: e['sign'] = [r1(best[1]), r1(best[2]), round(best[3], 3)]; put.append(rect(best[1], best[2], 5, 1.4, best[3]))
        for u in (.3, -.3, .42, -.42, .15, -.15):
            p = W2(q, u * q[2], q[3] / 2 + (9 if k in 'sc' else 7)); g = rect(*p, 5, 1, q[4])
            if k in 'sc' and free(g, 2.5): e['flag'] = [r1(p[0]), r1(p[1])]; put.append(g); break
        if k == 'm': # the minaret beside the prayer hall
            for u, v in ((.5, .5), (-.5, .5), (.5, -.5), (-.5, -.5)):
                p = W2(q, math.copysign(abs(u) * q[2] + 3.4, u), v * q[3] - math.copysign(1.5, v)); g = Point(p).buffer(1.9)
                if free(g, 2.6): e['mi'] = [r1(p[0]), r1(p[1])]; put.append(g); break
        # car park bays along the front, where there is room for them
        n = int(min(q[2] - 2, 46) // 2.6); bays = []
        for i in range(n):
            u = (i - (n - 1) / 2) * 2.6; g = rect(*W2(q, u, q[3] / 2 + 13.2), 2.5, 4.8, q[4])
            if g.distance(RD) > 1.2 and g.distance(OT) > .8 and not g.intersects(lane.buffer(.3)) and not any(g.distance(z) < .5 for z in put): bays.append(r1(u))
        if len(bays) >= 4 and k != 'b' and not o.get('field'):
            P2 = shapely.union_all([rect(*W2(q, u, q[3] / 2 + 13.2), 2.8, 5.4, q[4]) for u in bays] + [PV]).difference(RD).difference(OT).buffer(.3).buffer(-.3).simplify(.4); e['pave'] = [[ring(p)] + [[r1(v) for c in h.coords[:-1] for v in c] for h in p.interiors if Polygon(h).area > 6] for p in polys(P2) if p.distance(own) < 4]; P3 = shapely.union_all([p for p in polys(P2) if p.distance(own) < 4]); bays = [u for u in bays if P3.contains(Point(W2(q, u, q[3] / 2 + 14)))]
            if len(bays) >= 3: e['bay'] = [r1(q[3] / 2 + 13.2), bays]
        # covered walks from the front block to the others
        walk = []
        if k == 's' and len(Q) > 1:
            done = [mine[0]]
            for g in mine[1:]:
                a, b = shapely.ops.nearest_points(shapely.union_all(done), g); w = LineString([a, b])
                if 2.5 < w.length < 34 and w.buffer(1.4).intersection(RD).area < .1 and w.buffer(1.4).intersection(OT).area < .5: walk.append([r1(a.x), r1(a.y), r1(b.x), r1(b.y)])
                done.append(g)
        if walk: e['walk'] = walk
        if k == 's': # a low fence where the yard meets the road, open at the way in
            fe = []; c = shapely.union_all([own.buffer(16, join_style='mitre'), PV]).convex_hull; F = c.exterior.difference(RD.buffer(2.2)).difference(OT.buffer(1)).difference(lane.buffer(1.2)).difference(own.buffer(2.5)).difference(PV.buffer(-.1) if PV.area > 20 else Point(1e7, 0)).difference(shapely.union_all(put + [Point(1e7, 0)]).buffer(.6)).simplify(.5)
            for l in getattr(F, 'geoms', [F]):
                if l.geom_type == 'LineString' and l.length > 6 and not LineString([l.interpolate(.5, normalized=True), cen]).intersects(RD): fe.append([r1(v) for c2 in l.coords for v in c2])
            if fe: e['fence'] = fe
        log.append((k, s['key'], len(Q), 'blocks', [(round(b['q'][2]), round(b['q'][3]), b['fl'], b['h']) for b in Q], 'road %.0f' % way[0] if way else 'NO WAY IN', 'sign' in e, 'minaret' if 'mi' in e else '', 'bays %d' % len(e.get('bay', [0, []])[1]), 'gap %.1f' % gap(own), 'pts', sum(len(z) for p in e['pave'] for z in p) // 2))
    else: log.append((k, s['key'], 'on the river', rq(q)))
    out.append(e)
if ONLY: # the places that are not made again stay as they are
    t = open(f'{REPO}/data-civic.js', encoding='utf-8').read(); was = json.loads(t[t.index('= [') + 2:t.rindex(']') + 1]); new = {e['key']: e for e in out}; out = [new.pop(e['key'], e) for e in was] + list(new.values())
hd = f"// {len(out)} places that were missing: {sum(e['k'] == 's' for e in out)} schools, {sum(e['k'] == 'c' for e in out)} health centres, {sum(e['k'] == 'm' for e in out)} mosques, {sum(e['k'] == 'b' for e in out)} balai ibadat. Made by tools/civic/build_civic.py: do not edit by hand.\n// Outlines: OpenStreetMap, Google Open Buildings and Microsoft, by way of Overture Maps 2026-12-16.0. (c) OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright. Looks are the usual ones for such buildings, see tools/civic/README.md.\n"
open(f'{REPO}/data-civic.js', 'w', encoding='utf-8', newline='\n').write(hd + 'window.BEJ_CIVIC = [\n' + ',\n'.join(json.dumps(e, separators=(',', ':'), ensure_ascii=False) for e in out) + '\n];\n')
for l in log: print(*l)
