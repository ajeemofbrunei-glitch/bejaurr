import pickle,json,re
from shapely import wkb
from shapely.geometry import box
exec(open('/tmp/w/area.py').read().split('for n,q in(')[0])
from shapely.geometry import Polygon as _P
inv=lambda x,y,z=None:(x/KX+114.3175,4.605-y/KY)
A2B=transform(inv,A2.buffer(300))
S=pickle.load(open('/tmp/w/miri/base-segment.pkl','rb'));B=A2B;o=set()
for s in S:
    if s['subtype']=='road' and wkb.loads(s['geometry']).intersects(B):
        for q in s['sources']:
            m=re.match(r'w(\d+)@',q.get('record_id') or '')
            if m:o.add(int(m[1]))
json.dump(sorted(o),open('/tmp/w/ids.json','w'));print(len(o))
