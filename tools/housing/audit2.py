exec(open('audit.py').read().split("areas=[]")[0])
import csv
HX=json.load(open('/home/user/s3/stage3/housing-extra.json'));Q=np.array(json.load(open('bldpts.json')));BT=STRtree(shapely.points((Q[:,0]-114.3175)*KX,-(Q[:,1]-4.605)*KY))
G=np.array(json.load(open('boxes.json')));GT=STRtree(shapely.points(G[:,0],G[:,1]))
cand={q['name']:q for q in json.load(open('/tmp/w/cand.json')) if q.get('housing')}
census={}
for l in '''STKRJ Lambak Kiri|304
Perumahan Negara Lambak Kanan Kawasan 1|612
Perumahan Negara Lambak Kanan Kawasan 2|691
Perumahan Negara Lambak Kanan Kawasan 3|324
Perumahan Negara Lambak Kanan Kawasan 4|598
Perumahan Negara Lambak Kanan Kawasan 5|253
STKRJ Rimba|660
Perumahan Negara Rimba Kawasan 1|240
Perumahan Negara Rimba Kawasan 2|573
Perumahan Negara Rimba Kawasan 3|418
Perumahan Negara Rimba Kawasan 4|363
Perumahan Negara Rimba Kawasan 5|753
STKRJ Tungku Kawasan 1|158
STKRJ Tungku Kawasan 2|274
STKRJ Tungku Kawasan 3|355
STKRJ Mata-Mata Kawasan 1|389
STKRJ Mata-Mata Kawasan 2|432
STKRJ Mata-Mata Kawasan 3|466
Perpindahan Mata-Mata|345
Perumahan Negara Mentiri Kawasan A|371
Perumahan Negara Mentiri Kawasan B|424
Perumahan Negara Lumut Kawasan 1|401
Perumahan Negara Lumut Kawasan 2|1141
Perumahan Negara Lorong Tengah Seria|270'''.split('\n'): n,v=l.split('|');census[n]=int(v)
AR={a[0].replace('STRKJ','STKRJ'):(i,a) for i,a in reversed(list(enumerate(H['a']))) if a[1]!='k'}
seen={};
for l in json.load(open('links.json')): seen.setdefault((l['w'],tuple(sorted((tuple(l['p'][0]),tuple(l['p'][-1]))))),l)
LG=[shapely.LineString(l['p']) for l in seen.values() if len(l['p'])>1];LT=STRtree(LG)
seg=pq.read_table(S+'ov_segment.parquet',columns=['subtype','class','geometry']).to_pylist()
RG=[toM(shapely.from_wkb(s['geometry'])) for s in seg if s['subtype']=='road' and s['class'] in('motorway','trunk','primary','secondary','tertiary','residential','unclassified','living_street')];RT=STRtree(RG)
GOV=lambda n,k:k in'gp';rows=[]
for n,q in cand.items():
    p=shapely.Point(q['x'],q['y']);i,a=AR.get(n,(None,None));kind=a[1] if a else 'g'
    g=next((u for u in lu.get(n,[])+lu.get(n.replace('STKRJ','STRKJ'),[]) if u.distance(p)<700),None);how='map outline'
    if g is None:
        r=[(z[2],z[3]) for z in H['r'] if z[1]==i] if a else []
        r=[z for z in r if math.hypot(z[0]-q['x'],z[1]-q['y'])<1500]
        if len(r)>=8:g=shapely.union_all([shapely.Point(z).buffer(90) for z in r]);how='round its named roads'
        else:R={'RPN Bukit Beruang':1000,'RPN Rataie':500}.get(n,300 if kind in'gp' else 120);g=p.buffer(R);how=f'{R} m round its point'
    real=[RG[j].intersection(g) for j in RT.query(g,'intersects')];km=sum(x.length for x in real)/1e3;I=LT.query(g.buffer(30),'intersects')
    near=shapely.union_all([LG[j].buffer(12) for j in I]) if len(I) else shapely.Point(0,0)
    got=sum(x.intersection(near).length for x in real)/1e3
    rows.append(dict(name=n,type={'g':'government scheme','p':'government resettlement','e':'private estate','h':'company housing area','s':'staff housing'}[kind],district=q['d'],x=q['x'],y=q['y'],by=q['by'],how=how,km=round(km,2),game=round(got,2),houses=int(len(BT.query(g,'contains'))),drawn=int(len(GT.query(g,'contains'))),census=census.get(n,'')))
json.dump(rows,open('audit2.json','w'))
gov=[r for r in rows if r['type'].startswith('gov')]
print(len(rows),len(gov),'road gaps',[(r['name'],r['km'],r['game']) for r in rows if r['km']-r['game']>.1],'no road',[r['name'] for r in rows if r['game']==0])
for r in sorted(gov,key=lambda r:(r['district'],r['name'])):print(f"{r['district'][:7]} {r['name']} | {r['how']} | road {r['game']}/{r['km']} | drawn {r['drawn']}/{r['houses']} | census {r['census']}")
o=[r for r in rows if r not in gov];print('others',len(o),'none drawn',sum(1 for r in o if r['drawn']==0 and r['houses']>2),sum(r['drawn'] for r in o),sum(r['houses'] for r in o))

N={'Perumahan Negara Mentiri Kawasan A':'Which part of the Mentiri scheme is Kawasan A is not confirmed','RPN Rataie':'Roads checked apart: 2.2 of 2.2 km within 300 m','RPN Bukit Beruang':'Borders of Areas 1 to 4 not confirmed; counted within 1 km','RPN Kampong Pandan A':'Borders of A, B and C not confirmed','RPN Kampong Pandan B':'Borders of A, B and C not confirmed','RPN Kampong Pandan C':'Borders of A, B and C not confirmed','RPN Kampong Panaga':'Borders of A, B and C not confirmed','STKRJ Mumong':'Border not confirmed','STKRJ Lorong Tiga Selatan Seria':'Border not confirmed','Perumahan Negara Lorong Tengah Seria':'Wikipedia also names Areas 2 and 3: not told apart here','Perumahan Negara Meragang':'Includes private houses next to it'}
W=[('STKRJ Rataie','Temburong','Named by Wikipedia; the map does not show where in Rataie it lies. Searching for it leads to RPN Rataie'),('STKRJ Lumut','Belait','On an older village list, not in the 2021 census list; its point on the map has no road or house near it. Left out of the search'),('New RPN in Kampong Katok','Brunei-Muara','Named in the news as being built; no position found'),('New RPN in Kampong Salambigar','Brunei-Muara','Named in the news as being built; no position found'),('Kg Perpindahan, Seria (Simpang 94)','Belait','Only in shop addresses; not in the census list'),('Beribi government housing','Brunei-Muara','One map entry only'),('Government housing at Berakas (Kawasan Jabatan-Jabatan dan Perumahan Kerajaan)','Brunei-Muara','In the 2021 census (230 households); no outline found')]
w=csv.writer(open('/mnt/project-files/reports/housing-areas.csv','w',newline=''));w.writerow(['name','type','district','x','y','confirmed','position from','area counted','road km on the real map','road km in game','real buildings','buildings drawn in game','share drawn %','households, 2021 census','note'])
for r in sorted(rows,key=lambda r:(not r['type'].startswith('gov'),r['drawn']-r['houses'])):
    n=r['name'];rk,rg=(2.16,2.16) if n=='RPN Rataie' else (r['km'],r['game'])
    w.writerow([n,r['type'],r['district'],r['x'],r['y'],'partly' if n in N and 'not ' in N[n] else 'yes',r['by'],r['how'],rk,rg,r['houses'],r['drawn'],round(100*r['drawn']/r['houses']) if r['houses'] else '',r['census'],N.get(n,'')])
for n,d,t in W:w.writerow([n,'',d,'','','no','','','','','','','','',t])
z=[r for r in gov if r['drawn']==0];print('GOV',len(gov),'none',len(z),'under 25%',sum(1 for r in gov if r['drawn']/max(1,r['houses'])<.25),'over half',[r['name'] for r in gov if r['drawn']/max(1,r['houses'])>=.5],'unconfirmed',len(W),[ (r['name'],r['houses'],r['drawn']) for r in gov if r['district'] in('Tutong','Temburong')])
print([r['name'] for r in z]);import collections;print(collections.Counter(r['district'] for r in gov),len(rows)+len(W))
