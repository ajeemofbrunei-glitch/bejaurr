# Jerudong Park: everything on the map in the box round the park, the hospitals and BRIDEX, in the game's metres (for build_park.py)
import pyarrow.parquet as pq, math, shapely, numpy as np, pickle
KX = 111320 * math.cos(math.radians(4.605)); KY = 110574
f = lambda a: np.column_stack(((a[:, 0] - 114.3175) * KX, -(a[:, 1] - 4.605) * KY)); out = {}
for t in ('building', 'infrastructure', 'land_use', 'segment'):
    T = pq.read_table(f'data/ov_{t}.parquet'); b = T['bbox'].combine_chunks(); x = (b.field('xmin').to_numpy() - 114.3175) * KX; y = -(b.field('ymin').to_numpy() - 4.605) * KY
    m = (abs(x - 57250) < 900) & (abs(y + 37150) < 1300); out[t] = [(shapely.transform(shapely.from_wkb(r['geometry']), f), r) for r in T.take(np.nonzero(m)[0]).to_pylist()]
pickle.dump(out, open('data/jp.pkl', 'wb'))
