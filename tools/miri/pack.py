import json,gzip,os
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/'  # packs/miri.js and its line in packs/index.json; NB=<number of buildings>
t="// Miri for Bejaurr: the roads, ground and buildings of this area are files of their own (data-miri-*.js, houses/miri.bin, posts/); there are no plain blocks here. Map data (c) OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright\n(window.BEJ_PACK = window.BEJ_PACK || {})[\"miri\"] = { bld: \"\", btag: \"\" };\n"
open(R+'packs/miri.js','w').write(t)
fs=[f for f in ['data-miri-topology.js','data-miri-heights.js','data-miri-ground.js','data-miri-land.js','border-game.js','houses/miri.bin','houses/miri-more.bin','posts/icqs.js','posts/mytoll.js','posts/emartt.js','posts/emartr.js','packs/miri.js'] if os.path.exists(R+f)]
b=[open(R+f,'rb').read() for f in fs]
J=json.load(open(R+'packs/index.json'));J['miri']=dict(name='Miri, Malaysia',bytes=sum(map(len,b)),gz=sum(len(gzip.compress(x)) for x in b),v=1,buildings=int(os.environ.get('NB',0)))
json.dump(J,open(R+'packs/index.json','w'),indent=1);print(J['miri'])
