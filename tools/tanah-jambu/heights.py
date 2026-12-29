import sys,os,json,math,collections,urllib.request,numpy as np,shapely,pyproj,rasterio,pyarrow.parquet as pq,pickle
from concurrent.futures import ThreadPoolExecutor
from rasterio.windows import from_bounds
KX=111320*math.cos(math.radians(4.605)); KY=110574; W='/home/user/w/data/'
tr=lambda g: shapely.transform(g,lambda a:np.column_stack(((a[:,0]-114.3175)*KX,-(a[:,1]-4.605)*KY)))
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CURL_CA_BUNDLE=os.path.expanduser('~/.ccr/ca-bundle.crt'),GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_RETRY_DELAY='1')
if not os.path.exists(W+'m32650.json'): urllib.request.urlretrieve('https://storage.googleapis.com/open-buildings-temporal-data/v1/manifests/33_EPSG_32650_2023_06_30.json',W+'m32650.json')
m=json.load(open(W+'m32650.json')); pre=m['uriPrefix'].replace('gs://',''); srcs=[(s['uris'][0],s['affineTransform']) for ts in m['tilesets'] for s in ts['sources']]
T=pyproj.Transformer.from_crs(4326,32650,always_xy=True); utm=lambda g:shapely.transform(g,lambda a:np.column_stack(T.transform(a[:,0]/KX+114.3175,-a[:,1]/KY+4.605)))
t=pq.read_table(W+'building.parquet'); G=tr(shapely.from_wkb(t['geometry'].to_numpy(zero_copy_only=False)))
BB=shapely.box(73700,-47300,79000,-42000); i=np.nonzero(shapely.intersects(BB,shapely.centroid(G)))[0]; R=t.select(['id','sources','num_floors','class','subtype']).take(i).to_pylist(); G=G[i]; g2=utm(G)
B=shapely.total_bounds(g2); x0,y0=math.floor(B[0])-10,math.floor(B[1])-10; w,h=math.ceil(B[2])+10-x0,math.ceil(B[3])+10-y0
at=[(u,a) for u,a in srcs if a['translateX']<x0+w and x0<a['translateX']+12500 and a['translateY']-12500<y0+h and y0<a['translateY']]; print(len(at),[(u,a['translateX'],a['translateY']) for u,a in at],(x0,y0,w,h))
def rd(q):
    with rasterio.open('/vsicurl/https://storage.googleapis.com/'+pre+q[0]) as r: b=r.read(2,window=from_bounds(x0,y0,x0+w,y0+h,r.transform),boundless=True,fill_value=0,out_shape=(h,w)).astype('float32'); print(r.count,r.descriptions)
    b[~np.isfinite(b)]=0; return b
Q=np.zeros((h,w),'float32')
with ThreadPoolExecutor(4) as ex:
    for b in ex.map(rd,at): Q=np.maximum(Q,b)
H=np.zeros(len(G))
for k,g in enumerate(g2):
    q=g.buffer(-1); q=q if q.area>8 else g; bx=q.bounds; X,Y=np.meshgrid(np.arange(int(bx[0]-x0),int(bx[2]-x0)+1),np.arange(int(y0+h-bx[3]),int(y0+h-bx[1])+1)); inn=shapely.contains_xy(q,x0+X+.5,y0+h-Y-.5); H[k]=np.percentile(Q[Y[inn],X[inn]],75) if inn.any() else 0
pickle.dump((R,G,g2,H),open(W+'tj.pkl','wb')); np.savez_compressed(W+'height.npz',Q=Q[::2,::2],x0=x0,y0=y0,w=w,h=h)
c=shapely.centroid(G); X,Y=shapely.get_x(c),shapely.get_y(c); A=shapely.area(G); N=(Y<-45880)&(X>76800)&(X<77900)&(A>=40)
print('north',N.sum(),collections.Counter(np.array([r['sources'][0]['dataset'] for r in R])[N]),np.percentile(H[N],[5,25,50,75,95]),(H[N]>=2.5).sum()); print('all',np.percentile(H[A>40],[5,25,50,75,95]))
