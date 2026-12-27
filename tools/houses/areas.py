import pyarrow.parquet as pq, csv, math, shapely, numpy as np, pickle, collections
from shapely.ops import unary_union
LAT0=LON0=None
exec([l for l in open('/home/user/bejaurr/tools/places/collect/stores.py') if 'LAT0' in l and '=' in l][0])
KX=111320*math.cos(math.radians(LAT0));KY=110574
tr=lambda g:shapely.transform(g,lambda a:np.column_stack(((a[:,0]-LON0)*KX,-(a[:,1]-LAT0)*KY)))
lu=[(r,tr(shapely.from_wkb(r['geometry']))) for r in pq.read_table('data/ov_land_use.parquet',columns=['names','class','geometry']).to_pylist() if r['class']=='residential']
A=[]
for r in csv.DictReader(open('/mnt/project-files/reports/housing-areas.csv')):
    x,y=float(r['x']),float(r['y']); P=shapely.Point(x,y)
    if float(r['road km real'])<.5: continue
    near=[g for q,g in lu if g.distance(P)<60 and g.geom_type.endswith('olygon') and g.area<4e6]
    g=unary_union([P.buffer(320)]+near) if r['area used']!='outline' or not near else unary_union(near)
    A.append((r['name'],g)); print(r['name'],round(g.area/1e4),'ha',len(near))
U=unary_union([g for n,g in A]).buffer(15)
print(U.area/1e6,'km2')
t=pq.read_table('data/ov_building.parquet',columns=['id','sources','names','num_floors','height','subtype','class','geometry'])
G=tr(shapely.from_wkb(t['geometry'].to_numpy(zero_copy_only=False))); c=shapely.centroid(G); shapely.prepare(U)
m=shapely.contains(U,c); idx=np.nonzero(m)[0]; R=t.take(idx).to_pylist()
out=[(r,G[i]) for r,i in zip(R,idx)]
pickle.dump((A,U,out),open('data/areas.pkl','wb'))
print(len(out),collections.Counter(r['sources'][0]['dataset'] for r,g in out),collections.Counter(r['class'] for r,g in out).most_common(12)); a=np.array([g.area for r,g in out]); print(np.percentile(a,[1,5,25,50,75,95,99]),(a>900).sum())
