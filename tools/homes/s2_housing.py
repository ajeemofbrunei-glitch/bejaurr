# Sentinel-2 roof colours for every building outline in Brunei's housing areas (estimate, 10 m pixels)
import urllib.request,re,json,os,math,sys,numpy as np,pyproj,rasterio,shapely,pyarrow.parquet as pq
from rasterio.windows import from_bounds
from shapely import STRtree
from concurrent.futures import ThreadPoolExecutor
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CURL_CA_BUNDLE=os.path.expanduser('~/.ccr/ca-bundle.crt'),GDAL_HTTP_MULTIRANGE='YES',GDAL_HTTP_MERGE_CONSECUTIVE_RANGES='YES')
B='https://sentinel-cogs.s3.us-west-2.amazonaws.com/'
OUT='/home/user/w/s2'; os.makedirs(OUT,exist_ok=True)
def ls(p):
    for k in range(3):
        try: d=urllib.request.urlopen(f"{B}?list-type=2&prefix={p}&delimiter=/&max-keys=1000",timeout=30).read().decode(); return re.findall(r'<Prefix>([^<]+)</Prefix>',d)[1:]
        except Exception: pass
    return []
def meta(p):
    n=p.strip('/').split('/')[-1]
    try: j=json.load(urllib.request.urlopen(B+p+n+'.json',timeout=30)); return j['properties']['eo:cloud_cover'],p,n
    except Exception: return 999,p,n
EXTRA={'Panaga','Kampong Pandan A','Kampong Pandan B','Kampong Pandan C','Kampong Bukit Beruang','Kampong Lorong Tiga Selatan','Kampong Mumong A','Kampong Telisai','Kampong Sungai Liang','Lambak Kanan','Lambak Kiri','Rimba','Mentiri','Meragang','Tanah Jambu','Lugu','Mata-Mata','Tungku','Katok','Serasa','Mengkubau','Panchor','Salar','Kilugus','Lumapas','Sungai Buloh','Bunut Perpindahan','Kampong Lumut I','Kampong Lumut II'}
G=json.load(open('/mnt/project-files/bejaurr-research-27-dec/out/perumahan/areas.geojson'))
F=[f for f in G['features'] if f['properties']['kind']!='kampong' or f['properties']['name'] in EXTRA]
AG=[shapely.make_valid(shapely.geometry.shape(f['geometry'])) for f in F]; AN=[f['properties']['name'] for f in F]
print(len(F),'areas',flush=True)
def zone(lon): return (49,'HF') if lon<114.30 else (50,'KL')
scenes={}
for z,sq in [(49,'HF'),(50,'KL')]:
    with ThreadPoolExecutor(16) as ex:
        P=[]; 
        for r in ex.map(ls,[f'sentinel-s2-l2a-cogs/{z}/N/{sq}/{y}/{m}/' for y in (2024,2025,2026) for m in range(1,13)]): P+=r
        M=sorted(ex.map(meta,P))[:14]
    scenes[(z,sq)]=M; print(z,sq,len(P),[(round(c,1),n) for c,p,n in M],flush=True)
Bd=pq.read_table('/home/user/w/ov/building.parquet',columns=['id','geometry','bbox']).to_pylist()
tree=STRtree(AG)
res={}
# group buildings by area
groups={}
for r in Bd:
    bb=r['bbox']; p=shapely.Point((bb['xmin']+bb['xmax'])/2,(bb['ymin']+bb['ymax'])/2)
    h=tree.query(p,predicate='within')
    if len(h): a=int(min(h,key=lambda i:AG[i].area)); groups.setdefault(a,[]).append(r)
def rd(args):
    p,b,win,shape=args
    try:
        with rasterio.open('/vsicurl/'+B+p+b+'.tif') as r: return r.read(1,window=from_bounds(*win,r.transform),out_shape=shape,boundless=True,fill_value=0).astype('float32')
    except Exception: return None
for a,L in sorted(groups.items(),key=lambda kv:-len(kv[1])):
    x0,y0,x1,y1=AG[a].bounds; z,sq=zone((x0+x1)/2)
    T=pyproj.Transformer.from_crs(4326,32600+z,always_xy=True)
    e0,n0=T.transform(x0,y0); e1,n1=T.transform(x1,y1); e0-=60;n0-=60;e1+=60;n1+=60
    e0=math.floor(e0/10)*10; n0=math.floor(n0/10)*10; e1=math.ceil(e1/10)*10; n1=math.ceil(n1/10)*10
    shape=(int((n1-n0)/10),int((e1-e0)/10)); win=(e0,n0,e1,n1)
    jobs=[(p,b,win,shape) for c,p,n in scenes[(z,sq)] for b in ('B04','B03','B02')]
    with ThreadPoolExecutor(12) as ex: R=list(ex.map(rd,jobs))
    stack=[]
    for i in range(0,len(R),3):
        if all(q is not None for q in R[i:i+3]) and min(q.min() for q in R[i:i+3])>0: stack.append(np.stack(R[i:i+3]))
    if not stack: print('no scenes',AN[a]); continue
    A=np.stack(stack); med=np.median(A,0)
    out=[]
    for r in L:
        g=shapely.from_wkb(r['geometry']); gp=shapely.transform(g,lambda c:np.array(T.transform(c[:,0],c[:,1])).T)
        if gp.area<60: continue
        c=gp.centroid; vals=[]
        bx0,by0,bx1,by1=gp.buffer(-2).bounds if not gp.buffer(-2).is_empty else gp.bounds
        for yy in np.arange(math.floor(by0/10)*10+5,by1,10):
            for xx in np.arange(math.floor(bx0/10)*10+5,bx1,10):
                if gp.buffer(-1.5).contains(shapely.Point(xx,yy)):
                    i=int((n1-yy)//10); j=int((xx-e0)//10)
                    if 0<=i<shape[0] and 0<=j<shape[1]: vals.append(med[:,i,j])
        if not vals:
            i=int((n1-c.y)//10); j=int((c.x-e0)//10)
            if 0<=i<shape[0] and 0<=j<shape[1]: vals.append(med[:,i,j])
        if not vals: continue
        v=np.median(np.array(vals),0)/10000; rc=np.clip(v*1.9,0,1)**(1/2.2)*255; rc=rc.mean()+(rc-rc.mean())*(1.75 if v[0]>v[2]*1.35 else 1.2)
        rc=np.clip(rc,0,255)
        out.append([r['id'],int(rc[0]),int(rc[1]),int(rc[2]),round(gp.area),len(vals)])
    res[AN[a]]=res.get(AN[a],[])+out
    print(AN[a],len(L),'roofs',len(out),'scenes',len(stack),flush=True)
json.dump(res,open(OUT+'/roofs_s2.json','w'))
print('done',sum(len(v) for v in res.values()))
