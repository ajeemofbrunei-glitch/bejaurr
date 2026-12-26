from near import *; import numpy as np, pickle, json, pyproj
from PIL import Image, ImageDraw
from concurrent.futures import ProcessPoolExecutor
def svc():
    t=pq.read_table('data/ov_segment.parquet',columns=['class','subclass','geometry','bbox','names']).to_pylist(); o={k:[] for k in S}
    for r in t:
        b=r['bbox'];cx,cy=XY((b['xmin']+b['xmax'])/2,(b['ymin']+b['ymax'])/2)
        for k,(x,y) in S.items():
            if abs(cx-x)<900 and abs(cy-y)<900:
                g=shapely.transform(shapely.from_wkb(r['geometry']),lambda a:np.column_stack(XY(a[:,0],a[:,1])))
                if g.distance(shapely.Point(x,y))<420: o[k].append((r['class'],r['subclass'],(r['names'] or {}).get('primary'),g))
    pickle.dump(o,open('data/svc.pkl','wb')); return o
def draw(k):
    o=pickle.load(open('data/prep.pkl','rb'))[k]; sv=pickle.load(open('data/svc.pkl','rb'))[k]; G=json.loads(open('data/game.txt').readline()[len('roads EVAL '):])[k]
    x0,y0=S[k]; R=360; Z=1500/(2*R); P=lambda x,y:((x-x0+R)*Z,(y-y0+R)*Z)
    keep=[]
    s=np.load(f'data/s2_{k}.npz'); m=s['med']; m=np.clip(m/2600,0,1)**.75*255; im=Image.fromarray(m.transpose(1,2,0).astype('uint8')).resize((int(840*Z),)*2,Image.BICUBIC); a=int(60*Z); im=im.crop((a,a,a+1500,a+1500))
    h=np.load(f'data/h_{k}.npz')['A'][1].astype('float32'); hi=Image.fromarray((np.clip(h/ (30 if h.max()>40 else 18),0,1)*255).astype('uint8')).convert('RGB').resize((int(800*Z),)*2); a=int(40*Z); hi=hi.crop((a,a,a+1500,a+1500))
    for im,c in((im,(255,255,0)),(hi,(255,120,0))):
        d=ImageDraw.Draw(im)
        for g in G['s']: d.line([P(g[0],g[1]),P(g[2],g[3])],fill=(0,200,255),width=2)
        for c1,c2,n,g in sv:
            if c1 in('service','footway','pedestrian','steps','path') and g.geom_type=='LineString': d.line([P(*q) for q in g.coords],fill=(255,0,255) if c1=='service' else (120,255,120),width=1)
        for i,q in enumerate(o):
            for gg in getattr(q['g'],'geoms',[q['g']]): d.line([P(*p) for p in gg.exterior.coords],fill=c if q['src']=='OpenStreetMap' else (255,60,60),width=2)
            if q['area']>150: cx,cy=P(q['g'].centroid.x,q['g'].centroid.y); d.text((cx-14,cy-6),f"{i}:{q['h'][0]:.0f}" if q['h'] else str(i),fill=(255,255,255),stroke_width=2,stroke_fill=(0,0,0),font_size=17)
        cx,cy=P(x0,y0); d.ellipse((cx-8,cy-8,cx+8,cy+8),outline=(255,0,0),width=4); keep.append(im)
    keep[0].save(f"maps/{k}-sat.jpg",quality=88); keep[1].save(f"maps/{k}-h.jpg",quality=88)
    s2,_=None,None
    return k
def save(k):
    pass
if __name__=='__main__':
    import os; os.makedirs('maps',exist_ok=True); o=svc(); print({k:collections.Counter(q[0] for q in v) for k,v in o.items()})
    with ProcessPoolExecutor(4) as p: print(list(p.map(draw,S)))
