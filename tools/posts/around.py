#!/usr/bin/env python3
"""The real buildings round each immigration post, in the format of places/<store>.js. Runs the builder of the McDonald's areas (tools/places/build_places.py)
unchanged, with the posts in place of the stores. Hand notes for single buildings: looks/<post>.json. Usage: around.py <data folder> <out folder> <post> ..."""
import sys, os, json, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); DATA, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); ks = sys.argv[3:]
P = json.load(open(HERE + '/posts.json'))
src = open(ROOT + '/tools/places/build_places.py').read()
src = re.sub(r"^STORE = \{.*?\}\n", "", src, count=1, flags=re.S | re.M); src = src[:src.rindex('for k in sys.argv[2:]')]
game = {}
G0 = json.load(open(DATA + '/game.json'))
for k, g in G0.items(): x, y = P[k]['at']; game[k] = dict(s=[q[:8] for q in g['s']], lots=[], b=[b for b in g['b'] if b[6]] + [[x + 9000, y, 1, 1, 0, 1, 0]])  # the builder wants a store: a stand-in 9 km away
open(DATA + '/game.txt', 'w').write('roads EVAL ' + json.dumps(game) + '\n')
# only what stands inside each post's circle: outside it the game keeps its own boxes
import pickle, math
if not os.path.exists(DATA + '/prep_all.pkl'): os.rename(DATA + '/prep.pkl', DATA + '/prep_all.pkl')
pr = pickle.load(open(DATA + '/prep_all.pkl', 'rb')); pickle.dump({k: [b for b in L if math.hypot(b['g'].centroid.x - P[k]['at'][0], b['g'].centroid.y - P[k]['at'][1]) < P[k]['r'] - 8] for k, L in pr.items()}, open(DATA + '/prep.pkl', 'wb'))
sys.argv = ['build_places.py', DATA]
for d in ('places', 'tools/places/inventory', 'tools/places/looks'): os.makedirs(f'{OUT}/{d}', exist_ok=True)
for k in ks:
    lp = f'{HERE}/looks/{k}.json'; open(f'{OUT}/tools/places/looks/{k}.json', 'w').write(open(lp).read() if os.path.exists(lp) else '{}')
    ns = {'__name__': 'x', '__file__': f'{OUT}/tools/places/build_places.py'}; s = src.replace('R = 350 ', f"R = {P[k]['r']} "); exec(compile(s, 'build_places', 'exec'), ns)
    ns['STORE'] = {q: (*P[q]['at'], P[q]['pack']) for q in P}; ns['build'](k)
