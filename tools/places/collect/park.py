from near import *; import pickle
r=near('infrastructure',400); pickle.dump({k:[g for d,g,q in v if q['class']=='parking' and 'olygon' in g.geom_type] for k,v in r.items()},open('data/park.pkl','wb')); print({k:[round(g.area) for d,g,q in v if q['class']=='parking'] for k,v in r.items()})
