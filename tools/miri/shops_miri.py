"""Miri, the shops round the two Emarts: which real shops (Overture Maps places, 2026-12-16.0) get their name on a plain board, on the wall nearest to the mapped point that looks at a lane. The names are real, the exact spot on the row is as good as the map's point.
   python3 shops_miri.py <base-place.pkl> <cand.pkl> <roads.json>   prints the lines for plans_miri.py (SHOPS)"""
import sys, json, math, pickle, shapely
KX, KY = 110960.6, 110574; xy = lambda a: ((a[0] - 114.3175) * KX, -(a[1] - 4.605) * KY)
P = [(p, xy(shapely.from_wkb(p['geometry']).coords[0])) for p in pickle.load(open(sys.argv[1], 'rb'))]; G = pickle.load(open(sys.argv[2], 'rb'))[1]; T = shapely.STRtree(G)
S = [q[:4] for q in json.load(open(sys.argv[3]))['s']]; RD = shapely.linestrings([[q[:2], q[2:4]] for q in S]); RT = shapely.STRtree(RD)
W = {'emartr': ((-35965, 28847), {'KFC E-MART RIAM': 'KFC', '7-Eleven': '7-ELEVEN', 'Q10 Pharmacy': 'Q10 PHARMACY', 'Popular Lenscrafters': 'POPULAR LENSCRAFTERS', 'PMG DENTAL CLINIC - Riam, Miri': 'PMG DENTAL CLINIC', 'BR Riam Food Court': 'BR FOOD COURT', '96 Cafe': '96 CAFE', 'Restaurant Aseanika Catering': 'ASEANIKA', 'myDobi Riam': 'MYDOBI', 'HS Warehouse Sdn Bhd': 'HS WAREHOUSE', 'The Hills Bistro & Cafe': 'THE HILLS BISTRO', 'Beer Station': 'BEER STATION', 'Fellas Satay and Grill': 'FELLAS SATAY', 'Red Bundle Miri': 'RED BUNDLE', 'MT Hardware': 'MT HARDWARE'}),
     'emartt': ((-30744, 13933), {'KFC': 'KFC', '7-Eleven': '7-ELEVEN', 'MR DIY': 'MR DIY', 'Klinik Steven Ngo Sdn. Bhd.': 'KLINIK STEVEN NGO', 'New Fun Lin Seafood': 'NEW FUN LIN SEAFOOD', 'Curry House Tudan': 'CURRY HOUSE', 'De Joyful Wonderland': 'JOYFUL WONDERLAND', 'Big Baba Eatery Sdn. Bhd': 'BIG BABA EATERY', 'Union Alex Autotrim Car Accessories': 'UNION ALEX', "Chin Brother's Motor Ent": "CHIN BROTHERS MOTOR", '360 Fitness Gym Centre': '360 FITNESS', 'MyBeer Tudan': 'MYBEER', "Lee's Bundle Trading": "LEE'S BUNDLE", 'Bezhang Ink Tattoo Studio': 'BEZHANG INK', "Watson's-Emart Tudan": 'WATSONS'})}
for k, (c, names) in W.items():
    put, out = [], []
    for p, q in P:
        n = names.get((p['names'] or {}).get('primary')); d = math.dist(q, c)
        if not n or d > 196: continue
        i = T.query_nearest(shapely.Point(q)); g = G[i[0]]; r = shapely.get_parts(g)[0].exterior.coords; best = None
        if g.distance(shapely.Point(q)) > 25 or g.area > 6000: continue
        for a, b in zip(r, r[1:]):
            l = math.dist(a, b)
            if l < 7: continue
            ux, uy = (b[0] - a[0]) / l, (b[1] - a[1]) / l; t0 = min(max((q[0] - a[0]) * ux + (q[1] - a[1]) * uy, 4), l - 4) if l > 8 else l / 2
            for t in [t0] + [t0 + s * v for v in (8, 16, 24) for s in (1, -1)]:
                if not 3.5 <= t <= l - 3.5: continue
                x, y = a[0] + ux * t, a[1] + uy * t; nx, ny = uy, -ux
                if g.contains(shapely.Point(x + nx, y + ny)): nx, ny = -nx, -ny
                x += nx * .25; y += ny * .25; f = shapely.Point(x + nx * 6, y + ny * 6); near = RD[RT.query_nearest(f)[0]].distance(f)
                if near > 16 or any(math.dist((x, y), z) < 7.4 for z in put) or len(T.query(shapely.Point(x + nx * 1.5, y + ny * 1.5), predicate='intersects')): continue
                s = math.dist((x, y), q) + near
                if best is None or s < best[0]: best = (s, x, y, math.atan2(-nx, ny))
        if best: put.append(best[1:3]); out.append((round(best[1] - c[0], 1), round(best[2] - c[1], 1), round(best[3], 3), n)); names = {a: b for a, b in names.items() if b != n}
    print(f" '{k}': {out},")
