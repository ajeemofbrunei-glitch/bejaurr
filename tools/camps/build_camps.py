"""Army camps for Bejaurr: writes camps-data.js from tools/camps/camps.geojson (outer outlines and public names only) and the game's own roads.
usage: node tools/camps/dump_roads.cjs <repo> ways.json ; python3 tools/camps/build_camps.py ways.json <repo>
Works out, for each camp with a fence: the fence line, kept clear of every open road; and where each road crosses it (an automatic gate). The road network itself is not changed.
Nothing inside a camp is written: no inner road, building or use."""
import sys,json,math,collections
import numpy as np, shapely
from shapely.geometry import shape,LineString,Point,Polygon
from shapely.ops import nearest_points
WAYS,REPO=sys.argv[1:3]; LON0,LAT0,KX,KY=114.3175,4.605,110960.645,110574
NOFENCE={'medicina':'the outline is only its airfield'}
# the air base: its outline on the open map stops 155 m short of the runway and shares this line with the civil airport. The line stays open, with no fence between the base and the airfield
AIRSIDE={'rimba-air':[(114.917663,4.929158),(114.918512,4.930547),(114.929461,4.948896),(114.932981,4.95478),(114.932673,4.954965),(114.932625,4.954895),(114.932557,4.954845),(114.932476,4.954818),(114.932391,4.95482),(114.93231,4.954848),(114.93225,4.954895),(114.932206,4.954956),(114.932181,4.955029),(114.932179,4.955104),(114.932198,4.955178),(114.932964,4.956426),(114.934066,4.958096)]}
# the naval base has no outline on the open map, only a gate across Jalan Pelumpong. This short fence at that gate is an estimate, in game metres: FRONT is what is drawn, BACK only closes the shape (no fence there, no colour on the map)
FRONT={'muara-navy':[(84561.6,-47510.4),(84565,-47487),(84569.9,-47453),(84593.5,-47456.4)]}; BACK={'muara-navy':[(84602,-47516)]}
MAIN={'rimba-air':{46623947,297430615},'muara-navy':{518497785}} # the roads with the guard post and the name wall
SKIP={'rimba-reserve':'one source only'}
OPEN={'tutong':['Jalan Padang']} # roads the owner keeps open through a camp: a fence runs along both sides and the camp becomes two parts with one name
OFF=2 # metres from the shared line that still count as on it
SIDE=3.5 # metres of verge between such a road and its fence
xy=lambda g:shapely.transform(g,lambda a:np.column_stack([(a[:,0]-LON0)*KX,-(a[:,1]-LAT0)*KY]))
W=json.load(open(WAYS)); 
for w in W: w['l']=LineString(w['p'])
tree=shapely.STRtree([w['l'] for w in W])
NEW=9*10**14; nid=NEW
out=[]; cuts={}; closed=set(); report=[]
def comp(pieces):
    par={}
    def f(a):
        while par.setdefault(a,a)!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for n in pieces:
        for a,b in zip(n,n[1:]): par[f(a)]=f(b)
    c=collections.Counter(f(x) for x in list(par)); m=c.most_common(1)[0][0]; return {x for x in par if f(x)==m}
base=comp([w['n'] for w in W if not w['priv']])
allp={w['id']:[(w['n'],w['p'],bool(w['priv']))] for w in W}
fences=[]
for ft in json.load(open(REPO+'/tools/camps/camps.geojson'))['features']:
    P=ft['properties']; k=P['id']; g=xy(shape(ft['geometry']))
    if k in SKIP: continue
    c=g.representative_point() if g.geom_type!='Point' else g
    r=dict(id=k,name='Rimba Air Force Base' if k=='rimba-air' else P['name'],at=[round(c.x),round(c.y)])
    if k in FRONT: g=Polygon(FRONT[k]+BACK[k])
    elif g.geom_type=='Point' or k in NOFENCE: out.append(r); continue
    g0=g
    if k in OPEN: g=g.difference(shapely.union_all([w['l'].buffer(w['rw']/2+SIDE) for w in W if w['name'] in OPEN[k] and w['l'].intersects(g)]))
    line=LineString(FRONT[k]) if k in FRONT else None; air=xy(LineString(AIRSIDE[k])) if k in AIRSIDE else None
    isopen=lambda q,line=line,air=air:(line is not None and line.distance(q)>1) or (air is not None and air.distance(q)<OFF)
    # roads into the camp
    gates=[]
    for i in tree.query(g):
        w=W[i]; l=w['l']; ends=[Point(w['p'][0]),Point(w['p'][-1])]
        # a road that ends at the fence where a road already closed in the game goes on: a gate, no cut
        if l.intersection(g).length<2:
            for e,n,o in ((ends[0],w['n'][0],w['p'][1]),(ends[1],w['n'][-1],w['p'][-2])):
                if g.distance(e)<6 and any(v['priv'] and n in v['n'] for v in (W[t] for t in tree.query(e.buffer(1)))): gates.append(dict(x=e.x,y=e.y,h=math.atan2(e.y-o[1],e.x-o[0]),w=w['rw'],n=w['name'],cls=w['cls'],node=n,i=w['id']))
            continue
        acc=[0]; 
        for a,b in zip(w['p'],w['p'][1:]): acc.append(acc[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
        X=l.intersection(g.boundary); X=[X] if X.geom_type=='Point' else list(getattr(X,'geoms',[])); S=[]
        for d in sorted(l.project(x) for x in X if x.geom_type=='Point'):
            k0=max(q for q in range(len(acc)-1) if acc[q]<=d+1e-9); a,b=acc[k0],acc[k0+1]
            if b-a<1.2: d=(a+b)/2
            else: d=min(max(d,a+.6),b-.6)
            if S and d-S[-1][0]<4 or d<1 or d>l.length-1: continue
            S.append((d,k0))
        if w['priv'] and not S: continue
        nn=[w['n'][0]]; pp=[w['p'][0]]; pcs=[]; c0=[]; B=[0]+[d for d,_ in S]+[l.length]
        isin=[shapely.ops.substring(l,B[t],B[t+1]).intersection(g).length>.5*(B[t+1]-B[t]) for t in range(len(B)-1)]; t=0
        for q in range(len(acc)-1):
            for d,k0 in S:
                if k0!=q: continue
                x=l.interpolate(d); nid+=1; z=[round(x.x,1),round(x.y,1)]; c0.append([q,*z,nid]); nn.append(nid); pp.append(z); pcs.append((nn,pp,isin[t] or bool(w['priv']))); nn=[nid]; pp=[z]; t+=1
                h=math.atan2(w['p'][q+1][1]-w['p'][q][1],w['p'][q+1][0]-w['p'][q][0])
                if isin[t-1]: h+=math.pi # h points into the camp
                if isin[t]!=isin[t-1]: gates.append(dict(x=z[0],y=z[1],h=h,w=w['rw'],n=w['name'],cls=w['cls'],node=nid,i=w['id']))
            nn.append(w['n'][q+1]); pp.append(w['p'][q+1])
        pcs.append((nn,pp,isin[t] or bool(w['priv']))); allp[w['id']]=pcs
        if c0: cuts[w['id']]=c0
    gates=[q for q in gates if not isopen(Point(q['x'],q['y']))]
    for j,part in enumerate(sorted(getattr(g,'geoms',[g]),key=lambda q:-q.area)):
        if part.area<2000 and k not in FRONT: continue
        c=part.representative_point(); s=r if k not in OPEN else dict(r,at=[round(c.x),round(c.y)],o=g0 if j==0 else None)
        fences.append((k,part,[q for q in gates if part.distance(Point(q['x'],q['y']))<1],s,isopen)); out.append(s)
# roads outside a fence that can only be reached through the camp: listed, they stay open
openp=[n for ps in allp.values() for n,p,c in ps if not c]; main=comp(openp); lost=[]
name={w['id']:w for w in W}
for i,ps in allp.items():
    for j,(n,p,c) in enumerate(ps):
        if c or not any(x in base for x in n) or n[0] in main or n[-1] in main: continue
        lost.append((i,name[i]['name'],name[i]['cls'],round(LineString(p).length),i in cuts)) # stays open: the gates let cars through
print('reached only through a camp:'); [print('  ',q) for q in lost]
opens=[(LineString(p),name[i]['rw'],n) for i,ps in allp.items() for n,p,c in ps if not c]; ot=shapely.STRtree([o[0] for o in opens])
for k,g,gates,r,isopen in fences:
    keep=[]
    gn={q['node'] for q in gates}
    for i in ot.query(g.buffer(15)):
        l,rw,n=opens[i]
        if n[0] in gn or n[-1] in gn: # the open end of a road at its gate: keep the last metres
            a=l.length; e0=14 if n[0] in gn else 0; e1=14 if n[-1] in gn else 0
            if a-e0-e1<3: continue
            l=shapely.ops.substring(l,e0,a-e1)
        keep.append(l.buffer(rw/2+2.2,cap_style='flat'))
    f=g.difference(shapely.union_all(keep)) if keep else g; f=max(getattr(f,'geoms',[f]),key=lambda q:q.area).simplify(.4); ring=[[round(a,1),round(b,1)] for a,b in f.exterior.coords][:-1]
    r['f']=ring; F=Polygon(ring)
    o=[i for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])) if isopen(Point((a[0]+b[0])/2,(a[1]+b[1])/2))]
    if o: r['o']=o # sides without a fence
    if k in FRONT: r['n']=1 # no outline known: nothing is coloured on the map
    r['g']=[]; back=({q[0] for q in lost}|{i for i in name if name[i]['priv']})-MAIN.get(k,set()) # crossings no public road leads to get a plain gate, without a guard post
    gates.sort(key=lambda q:q['i'] in back)
    for q in gates:
        if any(math.hypot(q['x']-t[0],q['y']-t[1])<3 for t in r['g']): continue
        s=F.exterior.distance(Point(q['x'],q['y'])); r['g'].append([q['x'],q['y'],round(math.atan2(math.sin(q['h']),math.cos(q['h'])),3),q['w']]+([1] if q['i'] in back and k not in OPEN else [])); q['kept']=q['i'] not in back
        if s>1: print('  gate off the fence',k,q['x'],q['y'],round(s,1))
    # one name board: beside the biggest gate, or where the fence comes closest to a named road
    rank=lambda c:('residential','unclassified','tertiary','secondary','primary').index(c) if c in('residential','unclassified','tertiary','secondary','primary') else -1
    K=[q for q in gates if q.get('kept')]
    def free(x,y): return all(opens[i][0].distance(Point(x,y))>opens[i][1]/2+1.3 for i in ot.query(Point(x,y).buffer(12))) and not F.contains(Point(x,y))
    r['b']=[]
    for q in K[:]:
        for s in (-1,1):
            d=q['w']/2+2.6; x=q['x']-math.cos(q['h'])*3+math.sin(q['h'])*d*-s*-1; y=q['y']-math.sin(q['h'])*3-math.cos(q['h'])*d*-s*-1
            if any(math.hypot(x-t[0],y-t[1])<60 for t in r['b']): break
            if free(x,y): r['b'].append([round(x,1),round(y,1),round(q['h'],3)]); break
    if not K:
        best=None
        for i in ot.query(g.buffer(60)):
            l,rw,n=opens[i]; a,b=nearest_points(l,F); d=a.distance(b)
            if best is None or d<best[0]: best=(d,l,rw,a,b)
        if best:
            d,l,rw,a,b=best; s=l.project(a); a0=l.interpolate(max(0,s-2)); a1=l.interpolate(min(l.length,s+2)); h=math.atan2(a1.y-a0.y,a1.x-a0.x); t=(rw/2+1.6)/max(d,.1); x=a.x+(b.x-a.x)*t; y=a.y+(b.y-a.y)*t
            if free(x,y): r['b'].append([round(x,1),round(y,1),round(h,3)])
    if k in OPEN: # side gates along the open road: 2 = first and last, with a guard house and a name board; 1 = a plain gate
        road,road_w=next((w['l'],w['rw']) for w in W if w['name'] in OPEN[k] and w['l'].distance(F)<30); s=lambda q:road.project(Point(q[0],q[1])); allg=[q for a,_,b,_,_ in fences if a==k for q in b]; sp=sorted(s((q['x'],q['y'])) for q in allg); lo,hi=sp[0],sp[-1]
        for q in r['g']: q.append(2 if min(abs(s(q)-lo),abs(s(q)-hi))<1 else 1)
        r['b']=[]; o=r.pop('o') # the name stands beside the open road at each end of the camp
        if o is not None:
            X=road.intersection(o.boundary)
            for t in sorted(road.project(x) for x in getattr(X,'geoms',[X])):
                p=road.interpolate(t); f=1 if o.contains(road.interpolate(t+3)) else -1; a,b=road.interpolate(t-f*3),road.interpolate(t); h=math.atan2(b.y-a.y,b.x-a.x); d=road_w/2+2.6
                for z in (-1,1):
                    x=a.x+math.sin(h)*d*z; y=a.y-math.cos(h)*d*z
                    if free(x,y): r['b'].append([round(x,1),round(y,1),round(h,3)]); break
    print(k,'fence',round(F.exterior.length),'m, gates',[(q['x'],q['y'],q['n'],q['cls']) for q in K],'boards',r['b'])
open(REPO+'/camps-data.js','w').write('// Army camps: outer fence lines, public names and gates only, made by tools/camps/build_camps.py: do not edit by hand. Outlines (c) OpenStreetMap contributors, ODbL 1.0; points Overture Maps Foundation.\nwindow.BEJ_CAMPS = '+json.dumps(dict(camps=out),separators=(',',':'))+';\n')
