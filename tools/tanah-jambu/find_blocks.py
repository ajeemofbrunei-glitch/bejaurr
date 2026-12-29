"""Sharpened Sentinel-2 picture (step 1) and the terrace blocks found on it (step 2) -> blocks.json, saved as blocks.csv. Kept as it was run; paths point to a work folder."""
# ---- step 1: s2.py + sr.py
import urllib.request,re,json,os,numpy as np,pyproj,rasterio,math
from rasterio.windows import from_bounds
from concurrent.futures import ThreadPoolExecutor
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CURL_CA_BUNDLE=os.path.expanduser('~/.ccr/ca-bundle.crt'))
B='https://sentinel-cogs.s3.us-west-2.amazonaws.com/'
def ls(p):
    try: d=urllib.request.urlopen(f"{B}?list-type=2&prefix={p}&delimiter=/&max-keys=1000",timeout=20).read().decode(); return re.findall(r'<Prefix>([^<]+)</Prefix>',d)[1:]
    except Exception as e: return []
KX=111320*math.cos(math.radians(4.605)); KY=110574
T=pyproj.Transformer.from_crs(4326,32650,always_xy=True)
u=lambda x,y:T.transform(x/KX+114.3175,-y/KY+4.605)
x0,y0=u(73000,-41000); x1,y1=u(79500,-47600); x0,x1=int(x0//10*10),int(x1//10*10); a,b=sorted((y0,y1)); y0,y1=int(a//10*10),int(b//10*10); w,h=(x1-x0)//10,(y1-y0)//10
def meta(p):
    n=p.strip('/').split('/')[-1]
    try: return json.load(urllib.request.urlopen(B+p+n+'.json',timeout=20))['properties']['eo:cloud_cover'],p,n
    except Exception: return 999,p,n
def rd(a):
    c,p,n=a
    try:
        o=[]
        for b in ('B02','B03','B04','B08','SCL'):
            with rasterio.open('/vsicurl/'+B+p+b+'.tif') as r: o.append(r.read(1,window=from_bounds(x0,y0,x1,y1,r.transform),out_shape=(h,w),boundless=True).astype('float32'))
        return n,np.stack(o)
    except Exception as e: return n,None
for tag,mon in (('2023',[(2023,m) for m in range(1,13)]),('2026',[(2026,m) for m in range(3,13)])):
    with ThreadPoolExecutor(16) as ex:
        P=[q for r in ex.map(ls,[f'sentinel-s2-l2a-cogs/50/N/KL/{y}/{m}/' for y,m in mon]) for q in r]; M=[m for m in sorted(ex.map(meta,P)) if m[0]<70][:16]
        X=[q for q in ex.map(rd,M) if q[1] is not None]
    A=np.stack([q[1] for q in X]); scl=A[:,4]; D=A[:,:4].copy(); bad=np.isin(scl,[0,1,3,8,9,10,11]); D[np.repeat(bad[:,None],4,1)]=np.nan
    med=np.nanmedian(D,0); print(tag,len(P),len(X),[q[0] for q in X][:16],np.isnan(med).mean()); np.savez_compressed(f'/home/user/w/data/s2_{tag}.npz',med=med,x0=x0,y0=y0,w=w,h=h)

# exec(open('/home/user/w/s2.py').read().split("for tag,mon in")[0])
# from scipy.ndimage import zoom,shift
# from skimage.registration import phase_cross_correlation
# from concurrent.futures import ThreadPoolExecutor
# P=[]
# with ThreadPoolExecutor(16) as ex:
#     for r in ex.map(ls,[f'sentinel-s2-l2a-cogs/50/N/KL/2026/{m}/' for m in range(4,13)]): P+=r
#     M=[m for m in sorted(ex.map(meta,P)) if m[0]<85]; print(len(P),len(M))
#     X=[q for q in ex.map(rd,M) if q[1] is not None]
# # area of the three new parts
# x0u,y1u=u(76250,-43950); xa,ya=int((x0u-x0)//10),int((y0+h*10-u(76250,-45750)[1])//10); xb,yb=int((u(78500,-43950)[0]-x0)//10),int((y0+h*10-y1u)//10)
# S=4; out=[];ref=None
# for n,A in X:
#     c=A[:,ya:yb,xa:xb]; bad=np.isin(c[4],[0,1,3,8,9,10,11]).mean()
#     if bad>.08 or (c[:3]<=0).mean()>.01: continue
#     out.append((n,c[:4]))
# print(len(out),[o[0][4:21] for o in out])
# ref=np.median(np.stack([o[1][:3].mean(0) for o in out]),0); acc=[]
# for n,c in out:
#     g=c[:3].mean(0); s,_,_=phase_cross_correlation(ref,g,upsample_factor=20)
#     if np.abs(s).max()>1.6: print('skip',n,s); continue
#     U=np.stack([shift(zoom(b,S,order=3,grid_mode=True,mode='nearest'),s*S,order=1,mode='nearest') for b in c]); acc.append(U); print(n[4:12],s.round(2),end=' ')
# sr=np.median(np.stack(acc),0); print('\nused',len(acc)); np.savez_compressed('/home/user/w/data/sr.npz',a=sr,x0=x0+xa*10,y1=y0+h*10-ya*10,px=10/S)
# ---- step 2
# finds the new terrace blocks on the sharpened 2026 picture -> blocks.json [x, y, length, depth, angle] in game metres
import json,math,sys,numpy as np,pyproj,shapely,pyarrow.parquet as pq
from scipy.ndimage import gaussian_filter,label,maximum_filter,map_coordinates
from skimage.segmentation import watershed
KX=111320*math.cos(math.radians(4.605)); KY=110574; W='/home/user/w/data/'
T=pyproj.Transformer.from_crs(4326,32650,always_xy=True); I=pyproj.Transformer.from_crs(32650,4326,always_xy=True)
def back(e,n): lo,la=I.transform(e,n); return (lo-114.3175)*KX,-(la-4.605)*KY
u=lambda x,y:T.transform(np.asarray(x)/KX+114.3175,-np.asarray(y)/KY+4.605)
z=np.load(W+'sr.npz'); X0,Y1,px=float(z['x0']),float(z['y1']),float(z['px']); a=z['a'][:3]; gray=a.mean(0); nd=(z['a'][3]-z['a'][2])/(z['a'][3]+z['a'][2])
POLY={'rect':[(279395,554480),(279500,554395),(279790,554370),(279830,554560),(279815,554932),(279640,554950),(279540,554962),(279420,554810)],'rect2':[(279355,554905),(279355,554965),(279460,554905),(279440,554862)],
'fan':[(278930,554015),(278935,554050),(279040,554218),(279090,554212),(279160,554225),(279250,554205),(279312,554125),(279332,553945),(279270,553930),(279262,553742),(279216,553742),(279216,553830),(279000,553832),(278912,553868),(278950,553990)],
'west':[(280425,553580),(280480,553545),(280560,553650),(280660,553800),(280645,553850),(280690,553845),(280800,554000),(280900,554180),(280905,554268),(280860,554268),(280830,554190),(280800,554170),(280610,553860),(280520,553730)],
'east':[(280478,553492),(280512,553478),(280600,553605),(280690,553738),(280720,553775),(280765,553845),(280842,553955),(280880,554000),(280978,554222),(280940,554240),(280850,554020),(280790,553950),(280725,553850),(280675,553800),(280560,553620)]}
g=json.load(open(W+'game.json')); S=np.array(g['s']); su=np.column_stack([*u(S[:,0],S[:,1]),*u(S[:,2],S[:,3])]); ln=shapely.linestrings(su.reshape(-1,2,2)); RT=shapely.STRtree(ln)
import pickle; G=pickle.load(open(W+'tj.pkl','rb'))[2]; GT=shapely.STRtree(G)
H,Wd=gray.shape; yy,xx=np.mgrid[:H,:Wd]; E=X0+(xx+.5)*px; N=Y1-(yy+.5)*px; out=[]
SG={'rect':3.2,'rect2':3.2,'fan':2.8,'west':1.9,'east':2.4}
for nm,p in POLY.items():
    P=shapely.Polygon(p); M=shapely.contains_xy(P,E,N); s=SG[nm]; hp=gaussian_filter(gray,.8)-gaussian_filter(gray,s*3); hp2=gaussian_filter(gray,s*.75)-gaussian_filter(gray,s*3.2)
    mk=M&(hp>(np.percentile(hp[M],97)*.18)); pk=(hp2==maximum_filter(hp2,size=int(s*3.4)|1))&mk&(hp2>np.percentile(hp2[M],97)*.25); lab,n=label(pk); L=watershed(-hp2,lab,mask=mk); k=0
    for i in range(1,n+1):
        q=L==i; ar=q.sum()*px*px
        if ar<150: continue
        e,nn=E[q],N[q]; w=np.clip(hp[q],0,None); ce,cn=np.average(e,weights=w),np.average(nn,weights=w)
        c=np.cov(e,nn); va,ve=np.linalg.eigh(c); ax=math.atan2(ve[1,1],ve[0,1]) # long way of the blob
        best=None
        for j in RT.query(shapely.Point(ce,cn).buffer(48)):
            r=su[j]; t=math.atan2(r[3]-r[1],r[2]-r[0]); l=math.hypot(r[3]-r[1],r[2]-r[0]); d=ln[j].distance(shapely.Point(ce,cn)); dd=abs((t-ax+math.pi/2)%math.pi-math.pi/2); f_=((ce-r[0])*math.cos(t)+(cn-r[1])*math.sin(t))/max(l,1); sc=d+dd*(25 if va[1]>1.5*va[0] else 14)+(0 if -.3<f_<1.3 else 10)
            if best is None or sc<best[0]: best=(sc,t)
        t=best[1] if best else ax
        U=(e-ce)*math.cos(t)+(nn-cn)*math.sin(t); V=-(e-ce)*math.sin(t)+(nn-cn)*math.cos(t); lo,hi=np.percentile(U,[1.5,98.5]); vl,vh=np.percentile(V,[3,97]); m=(lo+hi)/2; ce,cn=ce+m*math.cos(t),cn+m*math.sin(t)
        b=shapely.Point(ce,cn).buffer(6)
        if any(G[j].area>=40 and G[j].intersects(b) for j in GT.query(b)): continue
        x,y=back(ce,cn); x2,y2=back(ce+10*math.cos(t),cn+10*math.sin(t)); out.append([round(float(x),2),round(float(y),2),round(float(hi-lo),1),12.0,round(math.atan2(y2-y,x2-x),4),nm,round(float(vh-vl),1)]); k+=1
    print(nm,k)

GS=gaussian_filter(gray,.6); at=lambda e,n: (lambda q: q if np.ndim(e) else float(q[0]))(map_coordinates(GS,[np.atleast_1d((Y1-np.asarray(n))/px-.5),np.atleast_1d((np.asarray(e)-X0)/px-.5)],order=1))
def uv(o): e,n=u(o[0],o[1]); e2,n2=u(o[0]+math.cos(o[4]),o[1]+math.sin(o[4])); return float(e),float(n),math.atan2(n2-n,e2-e)
def mk2(e,n,t,L,nm): x,y=back(e,n); x2,y2=back(e+10*math.cos(t),n+10*math.sin(t)); return [round(float(x),2),round(float(y),2),round(float(L),1),12.0,round(math.atan2(y2-y,x2-x),4),nm]
# not a roof: grey (a road) or on a road
br=np.median([at(*uv(o)[:2]) for o in out]); k=[]
for o in out:
    e,n,t=uv(o); r=shapely.LineString([(e-o[2]*.35*math.cos(t),n-o[2]*.35*math.sin(t)),(e+o[2]*.35*math.cos(t),n+o[2]*.35*math.sin(t))]); q=ln[RT.query_nearest(shapely.Point(e,n))[0]]
    if at(e,n)<.72*br or q.distance(shapely.Point(e,n))<3: print('out',o[5],round(e),round(n),round(float(at(e,n)/br),2),round(q.distance(shapely.Point(e,n)),1)); continue
    k.append(o)
# two halves of one block
m=True
while m:
    m=False
    for i in range(len(k)):
        for j in range(i+1,len(k)):
            a_,b_=k[i],k[j]; da=abs((a_[4]-b_[4]+math.pi/2)%math.pi-math.pi/2)
            if da>.12 or a_[2]+b_[2]>58: continue
            e,n,t=uv(a_); f,o,_=uv(b_); U=(f-e)*math.cos(t)+(o-n)*math.sin(t); V=-(f-e)*math.sin(t)+(o-n)*math.cos(t)
            if abs(V)<5 and abs(U)-(a_[2]+b_[2])/2<3:
                lo=min(-a_[2]/2,U-b_[2]/2); hi=max(a_[2]/2,U+b_[2]/2); c=(lo+hi)/2; k[i]=mk2(e+c*math.cos(t)-V/2*math.sin(t),n+c*math.sin(t)+V/2*math.cos(t),t,hi-lo,a_[5]); k.pop(j); m=True; break
        if m: break
# rows that ran together are cut at the dark gaps
o2=[]
for o in k:
    if o[2]<62: o2.append(o); continue
    e,n,t=uv(o); d=np.arange(-o[2]/2-6,o[2]/2+6,1.); p=np.mean([at(e+d*math.cos(t)-w*math.sin(t),n+d*math.sin(t)+w*math.cos(t)) for w in (-4,0,4)],0); p=gaussian_filter(p,2); lm=[i for i in range(6,len(d)-6) if p[i]==p[i-6:i+7].min() and p[i]<.93*max(p[max(0,i-25):i].max(),1) and p[i]<.93*max(p[i:i+25].max(),1)]
    c=[d[0]+6-4]+[d[i] for i in lm if o[2]/2-abs(d[i])>14]+[d[-1]-6+4]; print('cut',o[5],round(o[2]),[round(v) for v in c])
    for q,r in zip(c,c[1:]): L=r-q-8; o2.append(mk2(e+(q+r)/2*math.cos(t),n+(q+r)/2*math.sin(t),t,L,o[5]))
R2=[]
for o in o2:
    e,n,t=uv(o); d=np.arange(-46,46.5,.5); p=np.mean([at(e+d*math.cos(t)-w*math.sin(t),n+d*math.sin(t)+w*math.cos(t)) for w in (-4,0,4)],0); c0=len(d)//2; p0=np.median(p[c0-14:c0+15]); en=[]
    for sg in (-1,1):
        lowest=p0; at_=None; q=[p[c0+sg*i] for i in range(0,92)]; 
        for i in range(10,91):
            lowest=min(lowest,q[i])
            if q[i]>lowest+.35*(p0-lowest) and lowest<.9*p0: break
        th=p0-.5*(p0-lowest); w_=next((i for i in range(10,91) if q[i]<th),int(o[2])); en.append(sg*w_*.5)
    L=en[1]-en[0]; c=(en[0]+en[1])/2; R2.append(mk2(e+c*math.cos(t),n+c*math.sin(t),t,min(L,62),o[5]))
out=[o for o in R2 if o[2]>=14]
# the same block found twice
z_=[]
for o in sorted(out,key=lambda o:-o[2]):
    if all(math.hypot(o[0]-q[0],o[1]-q[1])>16 for q in z_): z_.append(o)
out=z_
# read by eye from the same picture (UTM east, north, length, angle in degrees): blocks that touch each other or lie at a corner
EYE=[(279466,554788,28,-6),(279008,554159,28,57),(279164,554152,28,0),(279205,554149,28,-24),(279185,554091,46,6),(279185,554064,46,6),(279291,554034,46,17),(279291,554006,46,17),(279028,554003,28,-6),(279023,553972,46,-8),(279109,553921,42,5),(278945,553851,46,-12),(279233,554066,28,10),(279079,554176,32,33),(279243,553767,34,86),(279246,553808,34,86),(280853,554230,58,68),(280874,554223,58,68),(280765,554033,50,62),(280617,553820,48,56)]
NO=[(280701,553976),(280550,553759),(280525,553720),(280770,554037),(280760,554026),(280860,554262),(280874,554243),(280851,554205),(279461,554780)]
far=lambda o,L,r: all(math.hypot(uv(o)[0]-q[0],uv(o)[1]-q[1])>r for q in L)
out=[o for o in out if far(o,EYE,17) and far(o,NO,9)]+[mk2(e,n,math.radians(t),L,'eye') for e,n,L,t in EYE]
print(len(out),'blocks; length',np.percentile([o[2] for o in out],[0,5,25,50,75,95,100]),'width seen',np.percentile([12],[5,50,95]),'total length',sum(o[2] for o in out))
json.dump(out,open('/home/user/w/data/blocks.json','w'))
