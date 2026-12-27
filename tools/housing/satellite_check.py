import json,os,numpy as np,rasterio,math
from rasterio.windows import from_bounds
from concurrent.futures import ThreadPoolExecutor
from pyproj import Transformer
from PIL import Image,ImageDraw
os.environ.update(CURL_CA_BUNDLE=os.path.expanduser('~/.ccr/ca-bundle.crt'),GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR')
KX=111320*math.cos(math.radians(4.605));KY=110574
ll=lambda x,y:(114.3175+x/KX,4.605-y/KY)
T=Transformer.from_crs(4326,32650,always_xy=True)
x0,y0,x1,y1=73800,-38100,77800,-35100
a=T.transform(*ll(x0,y1));b=T.transform(*ll(x1,y0));B=(a[0],min(a[1],b[1]),b[0],max(a[1],b[1]))
L=json.load(open('/mnt/project-files/buildings-source-data/s2_lambak.json'));L=[l for l in L if '_2026' in l or '_2025' in l]
def get(l):
    d=l.split('_')[2];u=f'https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/50/N/KL/{d[:4]}/{int(d[4:6])}/{l}/TCI.tif'
    try:
        with rasterio.open(u) as f:return l,f.read(window=from_bounds(*B,f.transform)).transpose(1,2,0)
    except Exception as e:print(l,e)
with ThreadPoolExecutor(8) as p:R=[r for r in p.map(get,L) if r]
h=min(r[1].shape[0] for r in R);w=min(r[1].shape[1] for r in R);A=np.stack([r[1][:h,:w] for r in R]);print(A.shape)
A=np.where((A.max(3,keepdims=True)==0),255,A)
m=np.percentile(A,30,axis=0).astype(np.uint8);np.save('s2m.npy',m)
S=5;im=Image.fromarray(np.clip(m*1.6,0,255).astype(np.uint8)).resize((w*S,h*S),3);im.save('s2m0.png');d=ImageDraw.Draw(im)
W=json.load(open('mway.json'))
def px(x,y):
    e,n=T.transform(*ll(x,y));return((e-B[0])/10*S,(B[3]-n)/10*S)
import shapely
for k,c in(('988355616','yellow'),('286437183','cyan')):
    g=shapely.LineString(W[k]['p']);
    for s in range(0,int(g.length),100):
        q=g.interpolate(s);u=px(q.x,q.y);d.ellipse([u[0]-2,u[1]-2,u[0]+2,u[1]+2],fill=c)
        if s%500==0 and c=='yellow':d.text((u[0]+5,u[1]-22),str(s),fill='red')
    for f,b in W[k]['f']:
        if 'is_tunnel' in f:
            for t in b:q=g.interpolate(t*g.length);u=px(q.x,q.y);d.ellipse([u[0]-7,u[1]-7,u[0]+7,u[1]+7],outline='red',width=2)
im.save('s2m.png');print(im.size)
from PIL import ImageFont
print([r[0] for r in R])
for r in sorted(R,key=lambda r:r[0].split('_')[2])[-4:]:
    q=r[1][:h,:w];Image.fromarray(np.clip(q*1.5,0,255).astype(np.uint8)).resize((w*2,h*2)).save('s2_'+r[0].split('_')[2]+'.png')
F=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
im=Image.open('s2m0.png');d=ImageDraw.Draw(im)
g=shapely.LineString(W['988355616']['p']);
for s in range(260,int(g.length),60):
    a=g.interpolate(s);b=g.interpolate(min(s+32,g.length));d.line([px(a.x,a.y),px(b.x,b.y)],fill=(255,220,0),width=7)
def tag(x,y,t):
    b=d.textbbox((x,y),t,font=F(38));d.rectangle([b[0]-12,b[1]-10,b[2]+12,b[3]+10],fill=(0,0,0));d.text((x,y),t,font=F(38),fill='white')
tag(700,560,'Planned tunnel route (dashed)');tag(1380,1380,'Temburong Bridge');tag(40,30,'Jalan Utama Mentiri');tag(620,20,'Satellite, 2025 to Dec 2026')
os.makedirs('/mnt/project-files/temburong-bridge/',exist_ok=True);im.save('/mnt/project-files/temburong-bridge/mentiri-tunnel-satellite.jpg',quality=88)
im.save('mt.png')
