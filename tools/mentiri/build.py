# The Mentiri Tunnel as planned: data-mentiri-topology.js and data-mentiri-heights.js.
# Route: OpenStreetMap (drawn there as under construction). Heights and the place of each entrance: our own design, see STATUS.
# Run twice: the heights are measured from the game's own ground, which is levelled along the roads. build.py 1, then PROFP=/tmp/w/mprof.json, then build.py 2 <output of PROFP>
import json,math,re,sys,shapely
from shapely.ops import substring
W=json.load(open('/tmp/w/mway.json'));G=json.load(open('/tmp/w/gw2.json'));OUT='/home/user/ds/'
L={k:shapely.LineString(W[k]['p']) for k in('988355616','286437183','286437187','286437186','286437185','286437181')}
def lerp(K,s):
    for (a,b),(c,d) in zip(K,K[1:]):
        if s<=c:return b+(d-b)*max(0,min(1,(s-a)/(c-a)))
    return K[-1][1]
def smooth(K,s,r=45):
    lo,hi=K[0][0],K[-1][0];r=min(r,s-lo,hi-s)
    return lerp(K,s) if r<1 else sum(lerp(K,s+r*q/8) for q in range(-8,9))/17
F=66 # the fork at the west end, metres above the sea
MAIN=[(0,14),(209,7.4),(282,6.9),(540,-8),(1900,-8),(3546,F)]
# way: line, start, end, heights, borders of the pieces (m), kinds
def cutpt(l,x,y):return l.project(shapely.Point(x,y))
a=L['988355616'];b=L['286437183'];sa=cutpt(a,77269.9,-35571.7);sb=cutpt(b,77278.3,-35585.2)
print('stub ends',sa,a.interpolate(sa),sb,b.interpolate(sb),b.length-sb)
ea=lambda s:smooth(MAIN,s/a.length*3546)
eb=lambda s:smooth(MAIN,(b.length-s)/b.length*3546)
R={'286437187':[(0,F),(240,65.3),(405,65),(729,None)],'286437186':[(0,F),(120,66),(330,65),(506,None)],'286437185':[(0,None),(290,69),(400,69),(788,F)],'286437181':[(0,None),(718,F)]}
END={'286437187':55.2,'286437186':63.0,'286437185':65.8,'286437181':55.1}
if len(sys.argv)>2:
    P={};
    for l in open(sys.argv[2]):
        if l.startswith('PROFP'):
            _,k,ln,*v=l.split();P[k]=[float(q.split(':')[1]) for q in v]
    for k in END:END[k]=P[k][0 if R[k][0][1] is None else -1]
else:P=None
print(END)
def er(k):
    K=[(s,END[k] if h is None else h) for s,h in R[k]];K[-1]=(L[k].length,K[-1][1]);return lambda s:smooth(K,s,30)
ev={'988355616':ea,'286437183':eb,**{k:er(k) for k in R}}
span={'988355616':(sa,a.length),'286437183':(0,sb),**{k:(0,L[k].length) for k in R}}
ground=lambda k,s:(lambda v,i:v[min(i,len(v)-1)]+(v[min(i+1,len(v)-1)]-v[min(i,len(v)-1)])*(s/STEP-i))(P[k],int(s//STEP))
STEP=4
json.dump({k:[list(l.interpolate(s).coords[0]) for s in [i*STEP for i in range(int(l.length//STEP)+1)]+[l.length]] for k,l in L.items()},open('/tmp/w/mprof.json','w'))
NM={(0,1e9):'Mentiri Tunnel'}
pieces=[]
for k,l in L.items():
    s0,s1=span[k];main=k in('988355616','286437183')
    if not P:pieces.append((k,s0,s1,'',main));continue
    n=int((s1-s0)//4);kind=[]
    for i in range(n+1):
        s=s0+(s1-s0)*i/n;z=ev[k](s)-ground(k,s);kind.append('t' if z<-5.75 else 'b' if z>2.2 else '')
    # short bits take the kind of what is before them; a roof does not open again for less than 60 m
    runs=[]
    for i,q in enumerate(kind):
        if runs and runs[-1][0]==q:runs[-1][2]=i
        else:runs.append([q,i,i])
    ch=True
    while ch:
        ch=False
        for j,(q,i0,i1) in enumerate(runs):
            if (i1-i0+1)*4<32 and len(runs)>1:
                m=j-1 if j else j+1;runs[m][1]=min(runs[m][1],i0);runs[m][2]=max(runs[m][2],i1);runs.pop(j);ch=True
                if 0<j<len(runs)+0 and runs[j-1][0]==runs[j][0]:runs[j-1][2]=runs[j][2];runs.pop(j)
                break
    at=lambda i:s0+(s1-s0)*i/n
    for j,(q,i0,i1) in enumerate(runs):
        p0=s0 if j==0 else at(i0);p1=s1 if j==len(runs)-1 else at(runs[j+1][1]);m=max(1,round((p1-p0)/420)) if q=='t' else 1
        print(k,q or '-',round(p0),round(p1),'z',round(ev[k](p0)-ground(k,p0),1),round(ev[k](p1)-ground(k,p1),1))
        for t in range(m):pieces.append((k,p0+(p1-p0)*t/m,p0+(p1-p0)*(t+1)/m,q,main))
known={};
for w,p,n,_ in G:
    for i,x,y in n:known.setdefault((round(x,1),round(y,1)),i)
KN={('286437187','e'):2901113314,('286437186','e'):2901112686,('286437185','s'):2901113304,('286437181','s'):2901113312}
pos={i:(x,y) for w,p,n,_ in G for i,x,y in n};syn=71*10**11;NODE={}
def nid(x,y):
    global syn
    q=(round(x,1),round(y,1))
    if q not in NODE:syn+=1;NODE[q]=syn;pos[syn]=q
    return NODE[q]
def b36(n):
    q='-' if n<0 else '';n=abs(n);d='0123456789abcdefghijklmnopqrstuvwxyz';o=''
    while True:
        n,r=divmod(n,36);o=d[r]+o
        if not n:return q+o
ways=[];HT=[]
for t,(k,p0,p1,q,main) in enumerate(pieces):
    c=list(substring(L[k],p0,p1).coords);ids=[nid(*v) for v in c]
    if (k,'s') in KN and p0<.01:ids[0]=KN[k,'s']
    if (k,'e') in KN and p1>L[k].length-.01:ids[-1]=KN[k,'e']
    ids=[v for i,v in enumerate(ids) if i==0 or v!=ids[i-1]];wid=71*10**11+t+1
    ways.append((wid,'Mentiri Tunnel' if main else '','1'+q,ids,k,'1' if main else 'l'))
    pp=[pos[i] for i in ids];ln=sum(math.dist(u,v) for u,v in zip(pp,pp[1:]))
    if P:
        n=max(1,round((p1-p0)/5));o=[]
        for i in range(n+1):
            s=p0+(p1-p0)*i/n;z=ev[k](s)-ground(k,s)
            if abs(z)<.04:z=0
            o.append(f'{round(ln*10*i/n)}:{round(z*100)}')
        HT.append(f'{wid}|'+' '.join(o))
nl=sorted({v for w in ways for v in w[3]});ix={v:t for t,v in enumerate(nl)};N=[];pi=px=py=0
for v in nl:
    x,y=(round(t*10) for t in pos[v]);N.append(f'{b36(v-pi)},{b36(x-px)},{b36(y-py)}');pi,px,py=v,x,y
CL=['trunk','trunk_link'];names=['Mentiri Tunnel'];WL=[];pw=0
for w in ways:
    g=[];p=0
    for v in w[3]:g.append(b36(ix[v]-p));p=ix[v]
    WL.append('|'.join([b36(w[0]-pw),'0' if w[5]=='1' else '1','0' if w[1] else '',w[2],'2' if w[5]=='1' else '','','','0=w'+w[4],' '.join(g)]));pw=w[0]
lic='Map data © OpenStreetMap contributors, Open Database License 1.0, https://www.openstreetmap.org/copyright'
head={'v':1,'area':'mentiri','name':'Mentiri Tunnel, as planned','source':'OpenStreetMap by way of Overture Maps, release 2026-12-16; there it is marked as under construction','licence':lic,'classes':CL,'tags':['osm'],'names':names,'counts':{'nodes':len(nl),'ways':len(ways),'rules':0}}
note='The Mentiri Tunnel between the Temburong Bridge and Jalan Utama Mentiri as it was planned. It is NOT built in reality: satellite pictures of December 2026 show forest. In the game by the owner\'s wish of 27 December 2026.'
j=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
open(OUT+'data-mentiri-topology.js','w').write(f"// Bejaurr: {note} Built by tools/mentiri/build.py on the branch stage3-next; don't edit by hand.\n// {lic}\nwindow.BEJ_TOPO = window.BEJ_TOPO || {{}};\nwindow.BEJ_TOPO.mentiri = Object.assign({j(head)}, {{\nnodes: `"+'\n'.join(N)+"`,\nways: `"+'\n'.join(WL)+"`,\nrules: ``\n});\n")
hh={'v':1,'area':'mentiri','note':'Road surface above the ground in centimetres, at tenths of a metre along each road. All of it is our own design: no real heights are published.','given':[]}
open(OUT+'data-mentiri-heights.js','w').write("// Bejaurr: heights of the Mentiri Tunnel, our own design. Built by tools/mentiri/build.py on the branch stage3-next; don't edit by hand.\nwindow.BEJ_HEIGHTS = window.BEJ_HEIGHTS || {};\nwindow.BEJ_HEIGHTS.mentiri = Object.assign("+j(hh)+", {\nroads: `"+'\n'.join(HT)+"`\n});\n")
print(len(ways),'ways',len(nl),'nodes')
