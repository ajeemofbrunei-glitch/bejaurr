import json,math,heapq,collections,shapely
from shapely import wkb
KX=None
import re
src=open('/tmp/w/est/audit.py').read();m=re.search(r'KX\s*,\s*KY\s*=\s*[^\n;]*|KX\s*=\s*[^\n;]*;?\s*KY\s*=[^\n;]*',src);print(m.group(0));exec(m.group(0))
G=[g for g in json.load(open('gw.json')) if g[0]<8*10**12];W={w:(p,n) for w,p,n,_ in G};W2={w:d for w,p,n,d in G};G=[g[:3] for g in G]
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
def b36(n):
    q='-' if n<0 else '';n=abs(n);d='0123456789abcdefghijklmnopqrstuvwxyz';o=''
    while True:
        n,r=divmod(n,36);o=d[r]+o
        if not n:return q+o
use=[]
# the last pieces from the check of every public road (27 Dec 2026): whole ways, or the stretch of a way whose middle lies near a point
def way(w,*near):
    for k,s in enumerate(SEG):
        if not s[5] or s[5][0].split('@')[0]!=w or k in use:continue
        m=s[0].interpolate((s[1]+s[2])/2,normalized=True)
        if not near or any(math.hypot(m.x-x,m.y-y)<30 for x,y in near):use.append(k)
for w in('w844329937','w663996973','w663996976','w667579144','w667576159','w667785489','w667576161','w667576162','w667579128','w667579140'):way(w)
way('w663996977')
way('w667576163',(89577,-43745));way('w398705348',(73378,-38320)) # one side of Pulau Muara Besar's block; the bend that closes Simpang 370-86
for w,x,y in(('w182953355',66211,-34447),('w182953355',66235,-34435),('w1457811507',66233,-34404),('w1143832287',66222,-34380)):way(w,(x,y)) # from the slip road off Lebuhraya Tungku to the street
way('w379861302',(57952,-38795),(57923,-38776),(57891,-38754));way('w379861297');way('w379861306') # the loop at the coast that the slip road off Jalan Jerudong leads into
NODE={};pos={};syn=8*10**12;ways=[]
# the 22 pieces of the first version stay as they are: read back from the file as it went live (main d69eea5, saved as links2-v1.js)
old=open('links2-v1.js').read();un=lambda t:int(t,36) if t else 0
ns=re.search(r'nodes: `([^`]*)`',old).group(1).split('\n');wl=re.search(r'ways: `([^`]*)`',old).group(1).split('\n');nm=json.loads(re.search(r'Object\.assign\((\{.*?\}), \{\n',old).group(1))['names'];ON=[];i=x=y=0
for l in ns:
    a,b,c=map(un,l.split(','));i+=a;x+=b;y+=c;ON.append(i);pos[i]=(x/10,y/10)
    if i>8*10**12:syn=max(syn,i);NODE[(x/10,y/10)]=i
for t,l in enumerate(wl):
    f=l.split('|');c=0;ids=[]
    for d in f[8].split(' '):c+=un(d);ids.append(ON[c])
    ways.append((8*10**12+t+1,nm[un(f[2])] if f[2] else '',f[3],ids,f[7].split('1=')[-1],'service'))
first=len(ways)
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
    if len(ids)>1:ways.append((8*10**12+first+i+1,n,'1' if one else '',ids,w[0],c))
nl=sorted({v for w in ways for v in w[3]});ix={v:t for t,v in enumerate(nl)};N=[];pi=px=py=0
for v in nl:
    x,y=(round(t*10) for t in pos[v]);N.append(f'{b36(v-pi)},{b36(x-px)},{b36(y-py)}');pi,px,py=v,x,y
CL=['motorway','trunk','primary','secondary','tertiary','unclassified','residential','living_street']
names=sorted({w[1] for w in ways if w[1]});WL=[];pw=0
for w in ways:
    g=[];p=0
    for v in w[3]:g.append(b36(ix[v]-p));p=ix[v]
    WL.append('|'.join([b36(w[0]-pw),str(CL.index(w[5])) if w[5] in CL else '7',b36(names.index(w[1])) if w[1] else '',w[2],'','','',('0=service;;' if w[5]=='service' else '')+'1='+w[4].split('@')[0],' '.join(g)]));pw=w[0]
lic='Map data © OpenStreetMap contributors, Open Database License 1.0, https://www.openstreetmap.org/copyright'
head={'v':1,'area':'links2','name':'Access roads to cut-off streets, and the last public roads','source':'OpenStreetMap by way of Overture Maps, release 2026-12-16','licence':lic,'classes':CL,'tags':['highway','osm'],'names':names,'counts':{'nodes':len(nl),'ways':len(ways),'rules':0}}
out=f"// Bejaurr: {len(ways)} pieces of mapped road the area files don't have: 22 access roads to streets that were cut off, then the last public roads of the check on 27 Dec 2026 (Pulau Muara Besar, inland Belait, near Seria, Simpang 370-86) and the way on from two slip roads. Built by tools/housing/build_links2.py on the branch stage3-next; don't edit by hand.\n// {lic}\n// Most are highway=service in OpenStreetMap; here those are the engine's slowest class.\nwindow.BEJ_TOPO = window.BEJ_TOPO || {{}};\nwindow.BEJ_TOPO.links2 = Object.assign({json.dumps(head,ensure_ascii=False,separators=(',',':'))}, {{\nnodes: `"+'\n'.join(N)+"`,\nways: `"+'\n'.join(WL)+"`,\nrules: ``\n});\nwindow.BEJ_HEIGHTS = window.BEJ_HEIGHTS || {};\nwindow.BEJ_HEIGHTS.links2 = {\"v\":1,\"area\":\"links2\",\"note\":\"no bridges among them\",\"roads\":\"\"};\n"
open('/home/user/ds/data-links2-topology.js','w').write(out);print(len(ways),'ways',len(nl),'points',sorted({w[5] for w in ways}))
