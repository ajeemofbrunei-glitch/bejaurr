import json,math,heapq,collections,shapely
from shapely import wkb
KX=None
import re
src=open('/tmp/w/est/audit.py').read();m=re.search(r'KX\s*,\s*KY\s*=\s*[^\n;]*|KX\s*=\s*[^\n;]*;?\s*KY\s*=[^\n;]*',src);print(m.group(0));exec(m.group(0))
G=json.load(open('gw.json'));I=json.load(open('iso.json'));W={w:(p,n) for w,p,n,_ in G};W2={w:d for w,p,n,d in G};G=[g[:3] for g in G]
cut={w for g in I for w in g['ways']}
grid=collections.defaultdict(list)
for w,p,n in G:
    if p: continue
    for k,x,y in n: grid[(int(x//5),int(y//5))].append((k,x,y,w))
def at(x,y,r=1.5):
    b=None
    for i in(-1,0,1):
        for j in(-1,0,1):
            for k,a,c,w in grid.get((int(x//5)+i,int(y//5)+j),[]):
                d=math.hypot(a-x,c-y)
                if d<r and(b is None or d<b[0]): b=(d,k,w,a,c)
    return b
S=json.load(open('est/segs.json'));E=collections.defaultdict(list);P={};SEG=[]
for i,s in enumerate(S):
    if s['c'] not in('service','residential','unclassified','living_street','track','unknown','tertiary'):continue
    ac=json.loads(s['ac']) if s['ac'] else [];one=0;bad=False
    for a in ac:
        w=a.get('when') or {}
        if a['access_type']=='denied' and w.get('heading')=='backward':one=1
        elif a['access_type']=='denied' and w.get('heading')=='forward':one=-1
        elif a['access_type']=='denied' and not w.get('mode') and not w.get('vehicle') and not w.get('heading'):bad=True
        if w.get('recognized') and 'as_private' in w['recognized']:bad=True
    L=wkb.loads(bytes.fromhex(s['g']));L=shapely.LineString([((a-114.3175)*KX,-(b-4.605)*KY) for a,b in L.coords])
    ln=L.length
    for (c0,a0),(c1,a1) in zip(zip(s['cn'],s['ca']),zip(s['cn'][1:],s['ca'][1:])):
        P.setdefault(c0,L.interpolate(a0,normalized=True).coords[0]);P.setdefault(c1,L.interpolate(a1,normalized=True).coords[0])
        k=len(SEG);SEG.append((L,a0,a1,s['c'],s['sc'],s['w'],one,bad,s['n']));cost=(a1-a0)*ln*(3 if s['c']=='track' else 1)*(1.5 if s['sc'] in('driveway','parking_aisle') else 1)
        if bad:continue
        if one>=0:E[c0].append((c1,cost,k,1))
        if one<=0:E[c1].append((c0,cost,k,-1))
RE=collections.defaultdict(list)
for a,v in E.items():
    for b,c,k,d in v:RE[b].append((a,c,k,-d))
JN={c:at(*p) for c,p in P.items()}
res=[]
for g in I:
    if 'link' in g['cls'] or 'motorway' in g['cls'] or g['m']>1300 or g['m']<30 or 'primary' in g['cls']:continue
    me=set(g['ways']);two={w for w in me if W2[w]==0};inn={k for w in two for k,_,_ in W[w][1]};st=[c for c,j in JN.items() if j and j[1] in inn]
    row=[]
    for name,EE,need in(('way in',RE,g['noIn']),('way out',E,g['noOut'])):
        if not need:continue
        D={c:0 for c in st};pr={};q=[(0,c) for c in st];heapq.heapify(q);end=None
        while q:
            d,c=heapq.heappop(q)
            if d>D[c]or d>3000:continue
            j=JN[c]
            if j and c not in st and j[2] not in cut and not any(k==j[1] for w in me for k,_,_ in W[w][1]):end=c;break
            for b,co,k,dr in EE.get(c,[]):
                if d+co<D.get(b,1e9):D[b]=d+co;pr[b]=(c,k,dr);heapq.heappush(q,(d+co,b))
        if end is None:row.append((name,None));continue
        path=[];c=end
        while c in pr:path.append(pr[c][1:]);c=pr[c][0]
        row.append((name,round(D[end]),[round(v) for v in P[end]],[(SEG[k][3],SEG[k][4],SEG[k][5][0],SEG[k][6],round((SEG[k][2]-SEG[k][1])*SEG[k][0].length)) for k,_ in path]));res.append((g['x'],name,[k for k,_ in path]))
    print(g['m'],g['x'],g['y'],g['names'][:1],'starts',len(st));[print('   ',r) for r in row]
import pickle;pickle.dump((res,[(list(map(tuple,shapely.ops.substring(L,a0,a1,normalized=True).coords)),c,sc,w,one,n) for L,a0,a1,c,sc,w,one,b,n in SEG]),open('x','wb')) if False else None

# the ways to add: every stretch on those paths that is a street or service road, no track
def b36(n):
    q='-' if n<0 else '';n=abs(n);d='0123456789abcdefghijklmnopqrstuvwxyz';o=''
    while True:
        n,r=divmod(n,36);o=d[r]+o
        if not n:return q+o
use=[]
for x,name,ks in res:
    if any(SEG[k][3]=='track' for k in ks):continue
    for k in ks:
        if k not in use:use.append(k)
NODE={};pos={};syn=8*10**12;ways=[]
def nid(x,y,joint):
    global syn
    j=at(x,y) if joint else None
    if j:pos[j[1]]=(j[3],j[4]);return j[1]
    q=(round(x,1),round(y,1))
    if q not in NODE:syn+=1;NODE[q]=syn;pos[syn]=(x,y)
    return NODE[q]
from shapely.ops import substring
for i,k in enumerate(use):
    L,a0,a1,c,sc,w,one,bad,n=SEG[k];q=substring(L,a0,a1,normalized=True).coords;ids=[nid(x,y,t in(0,len(q)-1)) for t,(x,y) in enumerate(q)]
    ids=[v for t,v in enumerate(ids) if t==0 or v!=ids[t-1]]
    if one<0:ids.reverse()
    if len(ids)>1:ways.append((8*10**12+i+1,n,'1' if one else '',ids,w[0],c))
nl=sorted({v for w in ways for v in w[3]});ix={v:t for t,v in enumerate(nl)};N=[];pi=px=py=0
for v in nl:
    x,y=(round(t*10) for t in pos[v]);N.append(f'{b36(v-pi)},{b36(x-px)},{b36(y-py)}');pi,px,py=v,x,y
names=sorted({w[1] for w in ways if w[1]});WL=[];pw=0
for w in ways:
    g=[];p=0
    for v in w[3]:g.append(b36(ix[v]-p));p=ix[v]
    WL.append('|'.join([b36(w[0]-pw),'7',b36(names.index(w[1])) if w[1] else '',w[2],'','','','0=service;;1='+w[4].split('@')[0],' '.join(g)]));pw=w[0]
CL=['motorway','trunk','primary','secondary','tertiary','unclassified','residential','living_street']
lic='Map data © OpenStreetMap contributors, Open Database License 1.0, https://www.openstreetmap.org/copyright'
head={'v':1,'area':'links2','name':'Five more access roads to cut-off streets','source':'OpenStreetMap by way of Overture Maps, release 2026-12-16','licence':lic,'classes':CL,'tags':['highway','osm'],'names':names,'counts':{'nodes':len(nl),'ways':len(ways),'rules':0}}
out=f"// Bejaurr: {len(ways)} pieces of mapped access road that join five groups of streets still cut off (Simpang 1280, Simpang 38-7, Simpang 408, one near Seria, one near Tutong). Built by tools/build_links2.py; don't edit by hand.\n// {lic}\n// OpenStreetMap's class for all of them is highway=service; here they are the engine's slowest class.\nwindow.BEJ_TOPO = window.BEJ_TOPO || {{}};\nwindow.BEJ_TOPO.links2 = Object.assign({json.dumps(head,ensure_ascii=False,separators=(',',':'))}, {{\nnodes: `"+'\n'.join(N)+"`,\nways: `"+'\n'.join(WL)+"`,\nrules: ``\n});\nwindow.BEJ_HEIGHTS = window.BEJ_HEIGHTS || {};\nwindow.BEJ_HEIGHTS.links2 = {\"v\":1,\"area\":\"links2\",\"note\":\"no bridges among them\",\"roads\":\"\"};\n"
open('/home/user/ds/data-links2-topology.js','w').write(out);print(len(ways),'ways',len(nl),'points',sorted({w[5] for w in ways}))
