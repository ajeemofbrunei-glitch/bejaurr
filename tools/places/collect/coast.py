# The coast by Jerudong: golf course, polo fields and pitches on the map between the Polo Club and The Empire, in the game's metres (for build_coast.py)
import pyarrow.parquet as pq, math, shapely, numpy as np, pickle
KX = 111320 * math.cos(math.radians(4.605)); KY = 110574
f = lambda a: np.column_stack(((a[:, 0] - 114.3175) * KX, -(a[:, 1] - 4.605) * KY)); out = []
T = pq.read_table('data/ov_land_use.parquet'); b = T['bbox'].combine_chunks(); x = (b.field('xmin').to_numpy() - 114.3175) * KX; y = -(b.field('ymin').to_numpy() - 4.605) * KY
m = (x > 56300) & (x < 60400) & (y > -40600) & (y < -36900)
for r in T.take(np.nonzero(m)[0]).to_pylist():
    if r['class'] in ('fairway', 'green', 'tee', 'bunker', 'water_hazard', 'driving_range', 'pitch', 'playground'): out.append((r['class'], shapely.transform(shapely.from_wkb(r['geometry']), f), (r.get('source_tags') and dict(r['source_tags']) or {}).get('sport'), r['sources'][0]['record_id']))
pickle.dump(out, open('data/coast.pkl', 'wb')); import collections; print(collections.Counter(q[0] for q in out)); print([(q[2], q[3], round(q[1].centroid.x), round(q[1].centroid.y), round(q[1].area)) for q in out if q[0] == 'pitch'])
