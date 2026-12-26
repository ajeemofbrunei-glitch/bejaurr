import pyarrow.parquet as pq, pyarrow.compute as pc, math, sys, collections, shapely
from stores import S,LON0,LAT0
KX=111320*math.cos(math.radians(LAT0));KY=110574
def XY(lon,lat): return ((lon-LON0)*KX, -(lat-LAT0)*KY)
def LL(x,y): return (x/KX+LON0, -y/KY+LAT0)
def near(typ,R):
    t=pq.read_table(f'data/ov_{typ}.parquet').to_pylist() if typ!='building' else None
    if t is None:
        T=pq.read_table('data/ov_building.parquet'); bb=T['bbox']; out={}
        x0=pc.struct_field(bb,'xmin');y0=pc.struct_field(bb,'ymin')
        for k,(x,y) in S.items():
            lon,lat=LL(x,y);d=(R+50)/KX
            m=pc.and_(pc.less(pc.abs(pc.subtract(x0,lon)),d),pc.less(pc.abs(pc.subtract(y0,lat)),d)); out[k]=T.filter(m).to_pylist()
    else: out={k:t for k in S}
    res={}
    for k,(x,y) in S.items():
        L=[]
        for r in out[k]:
            b=r['bbox']; cx,cy=XY((b['xmin']+b['xmax'])/2,(b['ymin']+b['ymax'])/2)
            if abs(cx-x)>R+3000 : continue
            g=shapely.from_wkb(r['geometry']); g=shapely.transform(g,lambda a:__import__('numpy').column_stack(XY(a[:,0],a[:,1])))
            d=g.distance(shapely.Point(x,y))
            if d<=R: L.append((d,g,r))
        res[k]=sorted(L,key=lambda q:q[0])
    return res
