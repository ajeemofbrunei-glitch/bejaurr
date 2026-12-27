"""Miri, step 1: which buildings. Every outline within 110 m of a road of the Miri area (90 m for machine-made ones), in the shape tools/houses/heights.py, roofs.py and build_houses.py read.
   python3 cand_miri.py <base-building.pkl: Overture Maps 2026-12-16.0 rows> <roads.json from the running game>   (run in a folder with data/)"""
import sys, json, math, pickle, collections, numpy as np, shapely
LON0, LAT0 = 114.3175, 4.605; KX = 111320 * math.cos(math.radians(LAT0)); KY = 110574
rows = pickle.load(open(sys.argv[1], 'rb')); g = shapely.transform(shapely.from_wkb([r['geometry'] for r in rows]), lambda a: np.column_stack(((a[:, 0] - LON0) * KX, -(a[:, 1] - LAT0) * KY)))
gm = json.load(open(sys.argv[2])); S = np.array([q[:5] for q in gm['s']], float); RT = shapely.STRtree(shapely.linestrings(S[:, :4].reshape(-1, 2, 2))); c = shapely.centroid(g); A = shapely.area(g)
d = np.full(len(c), 1e9); i, dd = RT.query_nearest(c, max_distance=110, return_distance=True, all_matches=False); d[i[0]] = dd
osm = np.array([r['sources'][0]['dataset'] == 'OpenStreetMap' for r in rows]); idx = np.nonzero((d < np.where(osm, 110, 90)) & (A >= np.where(osm, 18, 40)) & (shapely.get_x(c) < -26560))[0]
keep = ('id', 'sources', 'num_floors', 'subtype', 'class', 'names'); R = [{k: rows[j][k] for k in keep} for j in idx]
pickle.dump((R, g[idx], [], None), open('data/cand.pkl', 'wb')); json.dump(dict(s=[q[:5] for q in gm['s']], b=[]), open('data/game.json', 'w'))
print(len(idx), 'buildings', collections.Counter(r['sources'][0]['dataset'] for r in R), 'in 60 m', int((d[idx] < 60).sum()))
