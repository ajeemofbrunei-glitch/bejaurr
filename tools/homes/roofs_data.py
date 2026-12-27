# Roof colours and house styles for the houses in Brunei's housing areas, for data-roofs.js.
# Roof colour: the middle value of 10-14 cloud-free Sentinel-2 pictures (2024-2026, 10 m pixels) over each building outline,
# read by s2_housing.py into roofs_s2.json; an estimate, as for the McDonald's areas (tools/places).
# Styles: set only where photos show the design (see the research notes): 1 Panaga 2000 Housing semi-detached pair, 2 its terrace row,
# 3 Mengkubau (RPN Panchor) two-storey terrace and semi-detached, 4 the Lambak Kanan flats.
# usage: python3 roofs_data.py <repo> <roofs_s2.json> <building.parquet> <areas.geojson> <osm way tags json>
import sys,json,math,re,shapely,numpy as np,pyarrow.parquet as pq
from shapely import STRtree
repo,s2f,bf,af=sys.argv[1:5]
KX=111320*math.cos(math.radians(4.605)); KY=110574
gx=lambda lon:(lon-114.3175)*KX; gy=lambda lat:-(lat-4.605)*KY
def boxes_of(text,key):
    m=re.search(key+r'\s*[:=]\s*"([^"]*)"',text)
    return [tuple(map(int,s.split(','))) for s in m.group(1).split()] if m else []
BX=[]
BX+=boxes_of(open(f'{repo}/data-bn.js').read(),'window.SERIA_BLD')
for k in json.load(open(f'{repo}/packs/index.json')): BX+=boxes_of(open(f'{repo}/packs/{k}.js').read(),'bld')
print('game boxes',len(BX))
S2=json.load(open(s2f)); col={}
for name,v in S2.items():
    for i,r,g,b,a,n in v: col[i]=(r,g,b)
pts=[];cs=[]
for r in pq.read_table(bf,columns=['id','bbox']).to_pylist():
    c=col.get(r['id'])
    if c: bb=r['bbox']; pts.append(shapely.Point(gx((bb['xmin']+bb['xmax'])/2),gy((bb['ymin']+bb['ymax'])/2))); cs.append(c)
tree=STRtree(pts)
G=json.load(open(af))
def poly(name):
    g=[shapely.geometry.shape(f['geometry']) for f in G['features'] if f['properties']['name']==name][0]
    return shapely.transform(g,lambda c:np.stack([gx(c[:,0]),gy(c[:,1])],1))
panchor=poly('Perumahan Negara Panchor'); T=json.load(open(sys.argv[5])); flats=[]
for r in pq.read_table(bf,columns=['bbox','sources']).to_pylist():
    s0=r['sources'][0]; t=T.get((s0.get('record_id') or '').split('@')[0][1:],{}) if s0['dataset']=='OpenStreetMap' else {}
    if t.get('building')=='apartments': bb=r['bbox']; flats.append(shapely.Point(gx((bb['xmin']+bb['xmax'])/2),gy((bb['ymin']+bb['ymax'])/2)))
flats=shapely.MultiPoint(flats); lambak=shapely.unary_union([poly(f'Perumahan Negara Lambak Kanan Kawasan {i}') for i in range(1,6)])
out=[]; st={}
for (x,y,w,d,a100) in BX:
    a=a100/100; c,s=math.cos(a),math.sin(a); hw,hd=w/2,d/2
    near=tree.query(shapely.Point(x,y).buffer(max(hw,hd)+1))
    got=[]
    for i in near:
        p=pts[i]; dx,dy=p.x-x,p.y-y; u=dx*c+dy*s; v=-dx*s+dy*c
        if abs(u)<=hw+.5 and abs(v)<=hd+.5: got.append(cs[i])
    style=0; P=shapely.Point(x,y); lo,hi=min(w,d),max(w,d)
    if -7700<x<-2900 and 900<y<2500 and ((lo,hi) in ((15,16),) or (hi>=30 and lo<=17)): style=1 if hi<20 else 2
    elif panchor.contains(P) and hi<80: style=3
    elif lambak.contains(P) and w*d>500 and shapely.Point(x,y).buffer(max(hw,hd)).intersects(flats): style=4
    if not got and not style: continue
    rgb=np.median(np.array(got),0) if got else None
    hx=('%x%x%x'%tuple(int(round(v/17)) for v in rgb)) if rgb is not None else '-'
    out.append(f'{x},{y},{hx}'+(f',{style}' if style else '')); st[style]=st.get(style,0)+1
s='// Roof colours (estimate) and house styles for houses in Brunei\'s housing areas. Made by tools/homes/roofs_data.py.\n// Roof colours: contains modified Copernicus Sentinel data 2024-2026. Styles from public photos, listed in tools/homes/DESIGNS.md.\nwindow.BEJ_ROOFS="'+' '.join(out)+'";\n'
open(f'{repo}/data-roofs.js','w').write(s); print(len(out),'houses',len(s)//1024,'KB',st)
