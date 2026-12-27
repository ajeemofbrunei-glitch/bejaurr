"""Make data-public.js: named public buildings that OpenStreetMap has and the game does not (schools, mosques, clinics, government and community buildings), as plain blocks in the game's own form.
usage: python3 build_public.py <ov folder> <audit out folder> <camps.geojson> <repo> <report.csv> <survey2016_all_districts.geojson>
Place, size and turn come from the mapped outline (its smallest rectangle). Height, floors, roof and colours are NOT in the source, except where 'floors' says so: the game's usual look for the kind is used, an estimate.
Churches and temples get the plain public look, not a mosque's.
Left out: places outside Brunei, army camps, police, prison and palace sites, anything the seven stores' or the towns' own building files cover, outlines that do not fill at least 55 % of their rectangle, and blocks that touch a building the game has or a road."""
import sys, re, csv, json, math, numpy as np, shapely, pyarrow.parquet as pq
from shapely import STRtree
from shapely.geometry import shape
OV, OUT, CAMPS, REPO, REP, DIST = sys.argv[1:7]; KX = 111320 * math.cos(math.radians(4.605)); KY = 110574; T = lambda g: shapely.transform(g, lambda c: np.stack([(c[:, 0] - 114.3175) * KX, -(c[:, 1] - 4.605) * KY], 1))
KIND = {}
for ks, c in (('school university college kindergarten education', 's'), ('mosque', 'm'), ('public government civic hospital clinic medical library post_office church temple religious', 'g')):
    for k in ks.split(): KIND[k] = c
NAME = [(r'\b(sekolah|school|maktab|kolej|college|universiti|university|politeknik|tadika)\b', 's'), (r'\b(masjid|surau|balai ibadat|mosque)\b', 'm'), (r'\b(hospital|klinik|clinic|pusat kesihatan|health cent|jabatan|kementerian|ministry|department|pejabat|dewan|balairaya|balai raya|perpustakaan|library|mahkamah|post office|pejabat pos|pusat)\b', 'g')]
NOT = re.compile(r'\b(istana|penjara|prison|tentera|army|navy|garrison|garison|camp|kem|kemp|gurkha|polis|police|bomba|fire station|rejimen|askar|cemetery|hostel|asrama|toilet|tandas|elektrik|substation|cafe|restoran|kedai|store|car park|parking|guard|petrol|kecantikan)\b', re.I)
RAD = [(-9919, 1741, 420), (864, -1097, 420), (57303, -36833, 720), (66450, -33367, 420), (69010, -37066, 420), (70351, -39817, 420), (72991, -39499, 420), (69230, -31500, 640), (59430, -39980, 480), (56850, -37690, 350), (57975, -38740, 290), (58985, -38960, 250), (57500, -38200, 450), (37750, -22250, 640), (83700, -11430, 520), (82850, -46720, 640), (58080, -31130, 500), (58650, -28800, 470), (55250, -18180, 420), (44250, -8600, 420)]
ca = [T(shape(f['geometry'])).buffer(60) for f in json.load(open(CAMPS))['features'] if f['geometry']['type'] != 'Point']; G = json.load(open(f'{OUT}/game.json')); BN = shapely.unary_union([shapely.make_valid(T(shape(f['geometry']))) for f in json.load(open(DIST))['features']]); shapely.prepare(BN)
box = [shapely.Polygon([(x + u * w / 2 * math.cos(a) - v * d / 2 * math.sin(a), y + u * w / 2 * math.sin(a) + v * d / 2 * math.cos(a)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) for x, y, w, d, a in (b[:5] for b in G['boxes'])]; BT = STRtree(box)
rd = [shapely.LineString(r['p']).buffer((r.get('rw') or 6) / 2 + 1.5, cap_style='flat') for r in G['roads'] if len(r['p']) > 1]; RT = STRtree(rd)
t = pq.read_table(f'{OV}/building.parquet', columns=['id', 'names', 'sources', 'class', 'num_floors', 'geometry', 'is_underground']).to_pylist(); out, left, rep = [], {}, []; placed = []
for b in t:
    n = (b['names'] or {}).get('primary') or ''
    if (b['class'] or '') in ('parking', 'grandstand'): continue
    if not n or not any(s['dataset'] == 'OpenStreetMap' for s in b['sources']) or b['is_underground']: continue
    k = KIND.get(b['class'] or '') or next((c for r, c in NAME if re.search(r, n, re.I) and (b['class'] or '') not in ('commercial', 'retail', 'apartments', 'house', 'residential', 'industrial', 'roof', 'service', 'warehouse', 'hotel')), None)
    if not k: continue
    no = lambda w: (left.__setitem__(w, left.get(w, 0) + 1), rep.append([n, b['class'] or '', k, round(g.centroid.x), round(g.centroid.y), round(g.area), src, 'left out: ' + w])); g = T(shapely.from_wkb(b['geometry'])); src = next(s['record_id'] for s in b['sources'] if s['dataset'] == 'OpenStreetMap')
    if g.area < 120 or not BN.contains(g.centroid): continue
    if k == 'g' and re.search(NAME[1][0], n, re.I): k = 'm'
    if NOT.search(n): no('kind of place'); continue
    c = g.centroid
    if any(p.contains(c) or p.intersects(g) for p in ca): no('army camp'); continue
    if any(math.hypot(c.x - x, c.y - y) < r for x, y, r in RAD): no('covered by a store or town file'); continue
    q = shapely.minimum_rotated_rectangle(g); P = list(q.exterior.coords)[:4]; w, d = math.dist(P[0], P[1]), math.dist(P[1], P[2]); a = math.atan2(P[1][1] - P[0][1], P[1][0] - P[0][0]); f = g.area / q.area; m = q.centroid
    i = BT.query(q)
    if sum(box[j].intersection(q).area for j in i) > .02 * q.area: no('the game has a building there'); continue
    if f < .55: no('shape too far from a rectangle'); continue
    if any(rd[j].intersects(q) for j in RT.query(q)): no('its block would touch a road'); continue
    if any(p.intersects(q) for p in placed): no('its block would touch another'); continue
    placed.append(q); fl = b['num_floors'] or 0; out.append((round(m.x), round(m.y), round(w), round(d), round(a * 100), k, int(fl))); rep.append([n, b['class'] or '', k, round(m.x), round(m.y), round(g.area), src, 'added' + (f', {int(fl)} floors from the map' if fl else ', height estimated') + f', outline fills {round(f * 100)} % of the block'])
out.sort(); body = ' '.join(f'{x},{y},{w},{d},{a},{k}{f or ""}' for x, y, w, d, a, k, f in out)
open(f'{REPO}/data-public.js', 'w', encoding='utf-8', newline='\n').write(f'// {len(out)} named public buildings that were missing: schools (s), mosques (m), clinics, government and community buildings (g). x,y,width,depth,turn (hundredths of a radian),kind and floors where the map has them.\n// Built by tools/build_public.py from the outlines in OpenStreetMap, by way of Overture Maps 2026-12-16.0. Map data (c) OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright. Heights without a floor count are estimates.\nwindow.BEJ_PUBLIC = "{body}";\n')
w = csv.writer(open(REP, 'w', encoding='utf-8', newline='')); w.writerow(['name', 'class in the open map', 'kind', 'x', 'y', 'outline m2', 'source id', 'result']); w.writerows(sorted(rep, key=lambda r: (r[7], r[0]))); print(len(out), 'added', {k: sum(o[5] == k for o in out) for k in 'smg'}, 'with floors', sum(o[6] > 0 for o in out), left)
