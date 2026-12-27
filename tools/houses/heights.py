# height of each candidate house from Google Open Buildings 2.5D Temporal 2023 (4 m real detail), read at 1 m
import sys, json, os, numpy as np, pickle, time, collections
src=open('scripts/areas.py').read().split("U=unary_union")[0]; exec(src.replace("print(r['name']","0 and print(r['name']").replace('<4e6','<5e6'))
from concurrent.futures import ThreadPoolExecutor
import pyproj, rasterio
from rasterio.windows import from_bounds
RP=[g.buffer(0) for r,g in lu if g.area<5e6]
U=unary_union([g for n,g in A]+RP).buffer(12); shapely.prepare(U)
t=pq.read_table('data/ov_building.parquet',columns=['id','sources','names','num_floors','height','subtype','class','geometry'])
G=tr(shapely.from_wkb(t['geometry'].to_numpy(zero_copy_only=False))); c=shapely.centroid(G); d=np.load('data/roadd.npy')
idx=np.nonzero(shapely.contains(U,c)&(d<110)&(shapely.area(G)>=18))[0]; R=t.take(idx).to_pylist(); G=G[idx]; print(len(idx),'candidates')
m=json.load(open('data/m32650.json')); T=pyproj.Transformer.from_crs(4326,32650,always_xy=True)
g2=shapely.transform(G,lambda a:np.column_stack(T.transform(a[:,0]/KX+LON0,-a[:,1]/KY+LAT0))); cu=shapely.centroid(g2)
srcs=[(s['uris'][0],s['affineTransform']) for ts in m['tilesets'] for s in ts['sources']]
C=collections.defaultdict(list)
for i,p in enumerate(cu): C[int(p.x//800),int(p.y//800)].append(i)
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CURL_CA_BUNDLE=os.path.expanduser('~/.ccr/ca-bundle.crt'),GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_RETRY_DELAY='1')
pre=m['uriPrefix'].replace('gs://',''); H=np.full(len(idx),np.nan); PR=np.full(len(idx),np.nan)
from shapely import contains_xy
def go(k):
    x0,y0=k[0]*800-40,k[1]*800-40; W=880; Q=None
    for u,a in srcs:
        X,Y=a['translateX'],a['translateY']
        if X<x0+W and x0<X+12500 and Y-12500<y0+W and y0<Y:
            try:
                with rasterio.open('/vsicurl/https://storage.googleapis.com/'+pre+u) as r:
                    b=r.read(indexes=[2,3],window=from_bounds(x0,y0,x0+W,y0+W,r.transform),boundless=True,fill_value=0,out_shape=(2,W,W)).astype('float32'); b[~np.isfinite(b)]=0; Q=b if Q is None else np.maximum(Q,b)
            except Exception as e: print(k,u,e)
    if Q is None: return 0
    for i in C[k]:
        g=g2[i]; q=g.buffer(-1); q=q if q.area>8 else g; bx=q.bounds
        xs=np.arange(int(bx[0]-x0),int(bx[2]-x0)+1); ys=np.arange(int(y0+W-bx[3]),int(y0+W-bx[1])+1); xs=xs[(xs>=0)&(xs<W)]; ys=ys[(ys>=0)&(ys<W)]
        if not len(xs) or not len(ys): continue
        XX,YY=np.meshgrid(xs,ys); inn=contains_xy(q,x0+XX+.5,y0+W-YY-.5)
        if inn.any(): v=Q[0][YY[inn],XX[inn]]; H[i]=np.percentile(v,75); PR[i]=Q[1][YY[inn],XX[inn]].mean()
    return 1
t0=time.time()
with ThreadPoolExecutor(8) as p: print(len(C),'cells',sum(p.map(go,C)),'read',round(time.time()-t0),'s')
pickle.dump((R,G,H,PR,[(n,g) for n,g in A],U),open('data/cand.pkl','wb')); print('known',np.isfinite(H).sum(),np.nanpercentile(H,[2,10,25,50,75,90,98]),np.nanpercentile(PR,[2,10,50]))
print(collections.Counter(r['sources'][0]['dataset'] for r in R))
