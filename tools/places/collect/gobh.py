import json,rasterio,pyproj,numpy as np,time
from rasterio.windows import from_bounds
from concurrent.futures import ThreadPoolExecutor
from stores import *; from near import LL
m=json.load(open('data/m32650.json'))
T=pyproj.Transformer.from_crs(4326,32650,always_xy=True)
srcs=[]
for ts in m['tilesets']:
    for s in ts['sources']:
        a=s.get('affineTransform'); srcs.append((s['uris'][0],a,s.get('dimensions')))
print(len(srcs),srcs[0], [b['id'] for b in m['bands']])
import os
def tile(x,y):
    lon,lat=LL(x,y); e,n=T.transform(lon,lat); o=[]
    for u,a,d in srcs:
        x0,y1=a['translateX'],a['translateY']
        if x0-400<e<x0+12500+400 and y1-12500-400<n<y1+400: o.append((u,x0,y1))
    return e,n,o
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CURL_CA_BUNDLE=os.path.expanduser('~/.ccr/ca-bundle.crt'))
def go(k):
    x,y=S[k]; e,n,t=tile(x,y); R=400; N=1600; A=np.zeros((3,N,N),'float32'); ok=0
    pre=m['uriPrefix'].replace('gs://','')
    for u,*_ in t:
        try:
            with rasterio.open('/vsicurl/https://storage.googleapis.com/'+pre+u) as r:
                w=from_bounds(e-R,n-R,e+R,n+R,r.transform); a=r.read(window=w,boundless=True,fill_value=0,out_shape=(3,N,N)).astype('float32'); a[~np.isfinite(a)]=0; A=np.maximum(A,a); ok+=1
        except Exception as ex: print(k,u,ex)
    np.savez_compressed(f'data/h_{k}.npz',A=A.astype('float16'),e=e,n=n,R=R); print(k,ok,len(t),A.max((1,2)))
t=time.time()
with ThreadPoolExecutor(7) as p: list(p.map(go,S))
print(time.time()-t)
