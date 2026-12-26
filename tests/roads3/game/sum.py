import json,sys,glob
o=[]
for f in sorted(glob.glob(sys.argv[1]+'/out*.json')): o+=json.load(open(f))
r=[x for x in o if 'name' in x]; T={}
for f in glob.glob(sys.argv[1]+'/in*.json'):
    for j in json.load(open(f)): T[j['name']]=j
k={}
for x in r:
    j=T[x['name']]; q=k.setdefault(j['kind'],[0,0,0,0,0,0]); q[0]+=1; ok=(x.get('end')=='arrived') or (j['to'] is None and x.get('end') in('drove on','time up')); q[1]+=ok; q[2]+=x.get('wrongWay',0)>0; q[3]+=x.get('lvl',0); q[4]+=x.get('crashes',0); q[5]+=x.get('km',0)
print({a:dict(drives=b[0],arrived=b[1],wrongway=b[2],level=b[3],crashes=b[4],km=round(b[5],1)) for a,b in k.items()})
print('errors',[x for x in o if 'errs' in x])
for x in r:
    j=T[x['name']]; ok=(x.get('end')=='arrived') or (j['to'] is None and x.get('end') in('drove on','time up'))
    if not ok or x.get('wrongWay',0)>0 or x.get('lvl') or x.get('crashes') or x.get('jumps') or x.get('offRoad',0)>3 or x.get('fail'): print(x['name'],x.get('end'),'km',x.get('km'),'of',x.get('planKm'),'s',x.get('secs'),'left',x.get('left'),'ww',x.get('wrongWay'),'off',x.get('offRoad'),'lvl',x.get('lvl'),'hits',x.get('hits'),'pos',x.get('pos'),x.get('fail',''),x.get('bad',[])[:6])
