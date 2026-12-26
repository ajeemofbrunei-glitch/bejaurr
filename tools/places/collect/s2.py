import urllib.request,re,json,os,numpy as np,pyproj,rasterio
from rasterio.windows import from_bounds
from concurrent.futures import ThreadPoolExecutor
from stores import *; from near import LL
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CURL_CA_BUNDLE=os.path.expanduser('~/.ccr/ca-bundle.crt'))
B='https://sentinel-cogs.s3.us-west-2.amazonaws.com/'
def ls(p):
    d=urllib.request.urlopen(f"{B}?list-type=2&prefix={p}&delimiter=/&max-keys=1000",timeout=20).read().decode(); return re.findall(r'<Prefix>([^<]+)</Prefix>',d)[1:]
def meta(p):
    n=p.strip('/').split('/')[-1]
    try: j=json.load(urllib.request.urlopen(B+p+n+'.json',timeout=20)); return j['properties']['eo:cloud_cover'],p,n
    except Exception as e: return 999,p,n
def tile(z,sq,names):
    P=[]
    with ThreadPoolExecutor(16) as ex:
        months=[f'sentinel-s2-l2a-cogs/{z}/N/{sq}/{y}/{m}/' for y in (2024,2025,2026) for m in range(1,13)]
        for r in ex.map(ls,months): P+=r
        M=sorted(ex.map(meta,P))[:22]
    print(z,sq,len(P),[(round(c),n) for c,p,n in M[:8]])
    T=pyproj.Transformer.from_crs(4326,32600+z,always_xy=True)
    for k in names:
        e,n0=T.transform(*LL(*S[k])); R=420
        def rd(a):
            c,p,n=a
            try:
                o=[]
                for b in ('B04','B03','B02'):
                    with rasterio.open('/vsicurl/'+B+p+b+'.tif') as r: o.append(r.read(1,window=from_bounds(e-R,n0-R,e+R,n0+R,r.transform),out_shape=(84,84)).astype('float32'))
                return n,np.stack(o)
            except Exception as ex: return n,None
        with ThreadPoolExecutor(8) as ex: X=[q for q in ex.map(rd,M) if q[1] is not None and q[1].min()>0]
        A=np.stack([q[1] for q in X]); br=A.mean((1,2,3)); order=np.argsort(br)
        med=np.median(A,0); np.savez_compressed(f'data/s2_{k}.npz',med=med,e=e,n=n0,R=R,z=z); print(k,len(X),br.round())
        json.dump([q[0] for q in X],open(f'data/s2_{k}.json','w'))
import threading
a=threading.Thread(target=tile,args=(49,'HF',['kb']));b=threading.Thread(target=tile,args=(50,'KL',[k for k in S if k!='kb']))
a.start();b.start();a.join();b.join()
