exec(open('audit.py').read().split("areas=[]")[0])
import collections,csv
SG=[s for s in json.load(open('segs.json')) if s['c'] not in('footway','path','steps','pedestrian','cycleway','bridleway')]
RG=[toM(shapely.from_wkb(bytes.fromhex(s['g']))) for s in SG];RT=STRtree(RG)
Lk=[l for l in json.load(open('links.json')) if len(l['p'])>1];LG=[shapely.LineString(l['p']) for l in Lk];LT=STRtree(LG)
def cov(g):
    I=LT.query(g.buffer(14),'intersects')
    if not len(I): return 0
    u=shapely.union_all([LG[j].buffer(9) for j in I]);return g.intersection(u).length/max(g.length,.01)
COV=[None]*len(SG)
def c(i):
    if COV[i] is None: COV[i]=cov(RG[i])
    return COV[i]
rows=json.load(open('audit2.json'));out=[];AREA={}
for r in rows:
    p=shapely.Point(r['x'],r['y']);n=r['name'];g=next((u for u in lu.get(n,[])+lu.get(n.replace('STKRJ','STRKJ'),[]) if u.distance(p)<700),None)
    if g is None:
        i=next((i for i,a in enumerate(H['a']) if a[0].replace('STRKJ','STKRJ')==n and a[1]!='k'),None);q=[(z[2],z[3]) for z in H['r'] if z[1]==i and math.hypot(z[2]-r['x'],z[3]-r['y'])<1500]
        g=shapely.union_all([shapely.Point(z).buffer(90) for z in q]) if len(q)>=8 else p.buffer({'RPN Bukit Beruang':1000,'RPN Rataie':500}.get(n,300 if r['type'].startswith('gov') else 120))
    AREA[n]=g;A=g.buffer(25);b=A.boundary;E=[]
    for j in RT.query(b,'intersects'):
        x=RG[j].intersection(b)
        for q in ([x] if x.geom_type=='Point' else getattr(x,'geoms',[])):
            if q.geom_type!='Point':q=q.centroid
            near=RG[j].intersection(q.buffer(30));E.append((q.x,q.y,SG[j],j,cov(near)))
    ok=[e for e in E if e[4]>.8];miss=[e for e in E if e[4]<=.8]
    out.append((n,r['type'],len(E),len(ok),miss))
ctr=collections.Counter()
for n,t,e,o,m in out:
    for q in m: ctr[(q[2]['c'],str(q[2]['sc']))]+=1
print('areas',len(out),'entrances',sum(o[2] for o in out),'in game',sum(o[3] for o in out),'missing by class',ctr)
print('areas with no way in at all',[(o[0],o[2]) for o in out if o[3]==0])
for n,t,e,o,m in out:
    if 'Jambu' in n: print(n,e,o,[(round(q[0]),round(q[1]),q[2]['c'],q[2]['sc'],q[2]['n'],q[2]['w'],round(q[4],2)) for q in m])
main=[(n,round(q[0]),round(q[1]),q[2]['c'],q[2]['n'],q[2]['ds'],q[2]['w'],round(q[4],2),round(RG[q[3]].length)) for n,t,e,o,m in out for q in m if q[2]['c'] not in('service','track')]
print(len(main));[print(x) for x in main]
import pickle;pickle.dump((out,AREA),open('ways.pkl','wb'))
