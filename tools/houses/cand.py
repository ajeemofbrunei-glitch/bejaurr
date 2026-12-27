"""Step 1: which buildings. Every building outline inside a housing area (reports/housing-areas.csv) or a residential area drawn on OpenStreetMap, within 110 m of a road of the game.
   python3 cand.py housing-areas.csv   (run in a folder with data/ov_*.parquet from tools/places/collect/ov.py, data/east_*.parquet for the part east of 115.05, and data/game.json from dump.mjs)"""
import csv, math, sys, json, pickle, collections, numpy as np, shapely, pyarrow as pa, pyarrow.parquet as pq
from shapely.ops import unary_union
LON0, LAT0 = 114.3175, 4.605; KX = 111320 * math.cos(math.radians(LAT0)); KY = 110574
tr = lambda g: shapely.transform(g, lambda a: np.column_stack(((a[:, 0] - LON0) * KX, -(a[:, 1] - LAT0) * KY)))
lu = [(r, tr(shapely.from_wkb(r['geometry'])).buffer(0)) for f in ('ov', 'east') for r in pq.read_table(f'data/{f}_land_use.parquet', columns=['id', 'names', 'class', 'geometry']).to_pylist() if r['class'] == 'residential']
cols = ['id', 'sources', 'num_floors', 'subtype', 'class', 'geometry']
t = pa.concat_tables([pq.read_table(f'data/{f}_building.parquet', columns=cols) for f in ('ov', 'east')]); ids = t['id'].to_pylist(); _, first = np.unique(ids, return_index=True); t = t.take(np.sort(first))
G = tr(shapely.from_wkb(t['geometry'].to_numpy(zero_copy_only=False))); c = shapely.centroid(G)
S = np.array(json.load(open('data/game.json'))['s']); RT = shapely.STRtree(shapely.linestrings(S[:, :4].reshape(-1, 2, 2)))
d = np.full(len(c), 1e9); i, dd = RT.query_nearest(c, max_distance=110, return_distance=True, all_matches=False); d[i[0]] = dd
A = []; cx, cy = shapely.get_x(c), shapely.get_y(c)
for r in csv.DictReader(open(sys.argv[1])):
    if not r['x'] or r['confirmed'] == 'no': continue
    x, y = float(r['x']), float(r['y']); P = shapely.Point(x, y); near = [g for q, g in lu if g.distance(P) < 60 and g.area < 5e6]
    if r['area counted'] == 'map outline' and near: g = unary_union(near)
    else:  # no outline on the map: a circle that holds the buildings counted round its roads
        q = np.sort(np.hypot(cx - x, cy - y)); n = int(float(r['real buildings'] or 0) * 1.25); R = min(1000, max(300, q[min(n, len(q) - 1)])); g = P.buffer(R)
    A.append((r['name'], g))
U = unary_union([g for n, g in A] + [g for r, g in lu if g.area < 5e6]).buffer(12); shapely.prepare(U)
idx = np.nonzero(shapely.contains(U, c) & (d < 110) & (shapely.area(G) >= 18))[0]; R = t.select([c for c in cols if c != 'geometry']).take(idx).to_pylist()
pickle.dump((R, G[idx], A, U), open('data/cand.pkl', 'wb')); print(len(A), 'areas', round(U.area / 1e6, 1), 'km2', len(idx), 'buildings', collections.Counter(r['sources'][0]['dataset'] for r in R))
