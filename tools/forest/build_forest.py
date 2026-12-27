"""Where forest really stands, for data-forest.js: a grid of 60 m squares, one bit each, near the game's roads.
Source: ESA WorldCover 2021 (CC BY 4.0, contains modified Copernicus Sentinel data), as the land_cover layer of Overture Maps (release 2026-12-16.0). Forest and mangrove; shrub, grass, crops, wetland and towns stay open.
python3 build_forest.py <land_cover.parquet> <net.json> <data-forest.js>"""
import sys, json, math, numpy as np, shapely, pyarrow.parquet as pq
from shapely.geometry import LineString
KX = 111320 * math.cos(math.radians(4.605)); KY = 110574; C = 60
tr = lambda g: shapely.transform(g, lambda a: np.column_stack(((a[:, 0] - 114.3175) * KX, -(a[:, 1] - 4.605) * KY)))
rows = pq.read_table(sys.argv[1]).to_pylist(); F = []
for r in rows:
    if r['cartography']['min_zoom'] < 8 or r['subtype'] not in ('forest', 'mangrove'): continue
    F.append(shapely.make_valid(tr(shapely.from_wkb(r['geometry']))))
net = json.load(open(sys.argv[2])); N = net['nodes']; L = [LineString([N[str(n)][:2] for n in w['nodes']]) for w in net['ways'] if len(w['nodes']) > 1]
b = shapely.total_bounds(L); x0, y0 = math.floor((b[0] - 3000) / C) * C, math.floor((b[1] - 3000) / C) * C; nx, ny = int((b[2] + 3000 - x0) // C) + 1, int((b[3] + 3000 - y0) // C) + 1
X, Y = np.meshgrid(x0 + (np.arange(nx) + .5) * C, y0 + (np.arange(ny) + .5) * C); P = shapely.points(X.ravel(), Y.ravel()); T = shapely.STRtree(F)
i, _ = T.query(P, predicate='intersects'); G = np.zeros(nx * ny, bool); G[i] = True
R = shapely.STRtree(L); j, _ = R.query(P[G], predicate='dwithin', distance=2900); k = np.where(G)[0][np.unique(j)]; Z = np.zeros(nx * ny, bool); Z[k] = True
near = np.zeros(nx * ny, bool)
# runs, open and forest in turn, in base 36; squares far from any road count as whatever keeps the run going
v = Z.astype(np.int8); d = np.flatnonzero(np.diff(np.concatenate([[0], v]))); e = np.diff(np.concatenate([[0], d, [len(v)]])); s = ' '.join(np.base_repr(int(q), 36).lower() for q in e)
open(sys.argv[3], 'w').write('// Where forest stands, in squares of 60 m. ESA WorldCover 2021, CC BY 4.0 (contains modified Copernicus Sentinel data), through Overture Maps. Built by tools/forest/build_forest.py\nwindow.BEJ_FOREST = ' + json.dumps(dict(c=C, x0=x0, y0=y0, nx=nx, ny=ny, runs=s)) + ';\n')
print(nx, ny, 'forest share', G.mean().round(3), 'kept', int(Z.sum()), 'file', len(s))
from PIL import Image
Image.fromarray((Z.reshape(ny, nx) * 200 + 30).astype(np.uint8)).resize((nx // 2, ny // 2)).save('/root/w/ov/forest.png')
