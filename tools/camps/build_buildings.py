"""Building outlines inside the camp fences for Bejaurr: writes camps-bld.js.
usage: python3 tools/camps/build_buildings.py buildings.parquet ways.json existing.json <repo>
buildings.parquet: Overture Maps buildings (OpenStreetMap, Microsoft ML Buildings, Google Open Buildings) for the area; existing.json: the boxes the game already has inside the fences.
Only plain outlines as boxes [x, y, length, width, angle x 100]. No use, name or height is written. Left out: buildings the game already has, anything under 30 m2,
and anything more than 60 m from a road on the open map, so nothing that stands by itself inside a camp is shown."""
import json,sys,math,shapely,numpy as np,pyarrow.parquet as pq
from shapely.geometry import Polygon,LineString,box
B0,WAYS,OLD,REPO=sys.argv[1:5]; LON0,LAT0,KX,KY=114.3175,4.605,110960.645,110574
xy=lambda g:shapely.transform(g,lambda a:np.column_stack([(a[:,0]-LON0)*KX,-(a[:,1]-LAT0)*KY]))
D=json.loads(open(REPO+'/camps-data.js').read().split('window.BEJ_CAMPS = ')[1].rstrip().rstrip(';'))
def rect(p):
    r=shapely.minimum_rotated_rectangle(p); q=list(r.exterior.coords); a,b,c=q[0],q[1],q[2]; w=math.dist(a,b); d=math.dist(b,c); t=math.atan2(b[1]-a[1],b[0]-a[0])
    if d>w: w,d,t=d,w,math.atan2(c[1]-b[1],c[0]-b[0])
    return r,w,d,t
def boxes(p,k=0):
    r,w,d,t=rect(p)
    if k<2 and w*d>150 and p.area/r.area<.72: # an L or a U: cut across the middle, so the box doesn't fill the yard
        m=r.centroid; c,s=math.cos(t),math.sin(t); H=lambda f:Polygon([(m.x+u*c-v*s,m.y+u*s+v*c) for u,v in((0,-w),(f*w,-w),(f*w,w),(0,w))]); o=[]
        for f in (-1,1):
            q=p.intersection(H(f))
            for g in getattr(q,'geoms',[q]):
                if g.geom_type=='Polygon' and g.area>12: o+=boxes(g,k+1)
        return o
    m=r.centroid; return [(round(m.x),round(m.y),max(3,round(w)),max(3,round(d)),round(t*100))]
G=[xy(g) for g in shapely.from_wkb(pq.read_table(B0,columns=['geometry']).column('geometry').to_pylist())]; T=shapely.STRtree(G)
W=json.load(open(WAYS)); L=[LineString(w['p']) for w in W]; LT=shapely.STRtree(L)
old=[]
for i,x,y,w,d,a in json.load(open(OLD)):
    c,s=math.cos(a/100),math.sin(a/100); old.append(Polygon([(x+u*w/2*c-v*d/2*s,y+u*w/2*s+v*d/2*c) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]))
OT=shapely.STRtree(old); out=[]; 
for c in D['camps']:
    if 'f' not in c: continue
    F=Polygon(c['f']); roads=len(LT.query(F,predicate='intersects'))>0; n=far=small=0
    inner=F.buffer(-3)
    for i in T.query(F):
        g=G[i].buffer(0)
        if g.geom_type!='Polygon' or not inner.contains(g): continue
        if len(OT.query(g,predicate='intersects')): continue
        if g.area<30: small+=1; continue
        j=LT.query_nearest(g,max_distance=60)
        if not len(j): far+=1; continue
        b=boxes(g); out+=b; n+=1
    print(c['id'],'added',n,'left out: small',small,'far from a road',far)
s=' '.join(','.join(map(str,q)) for q in out)
open(REPO+'/camps-bld.js','w').write('// Plain building outlines inside the camp fences, made by tools/camps/build_buildings.py: do not edit by hand. (c) OpenStreetMap contributors, Microsoft ML Buildings, Google Open Buildings, by way of Overture Maps, ODbL 1.0.\nwindow.BEJ_CAMPB = "'+s+'";\n'); print(len(out),'boxes',len(s)//1024,'KB')
