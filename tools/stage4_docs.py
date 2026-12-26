"""The SHARED and DOCUMENTATION lists of the owner's Stage 4 layout, worked out from the district folders made by stage4_pack.cjs.
usage: python3 tools/stage4_docs.py <BEJAURR_STAGE4 folder> tutong belait"""
import collections, csv, json, math, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = sys.argv[1]; AREAS = sys.argv[2:]
def load(a, kind):
    t = open(f'{OUT}/{a.upper()}/data-{a}-{kind}.js', encoding='utf-8').read(); i = t.index('= [\n') + 2; return json.loads(t[i:t.rindex(']') + 1])
os.makedirs(OUT + '/SHARED', exist_ok=True); os.makedirs(OUT + '/DOCUMENTATION', exist_ok=True)
SRC = 'Source: OpenStreetMap contributors, ODbL 1.0, planet file of 21 December 2026. Read automatically. Not compared with an official road register or a survey.\n'
km = lambda P: sum(math.hypot((a[1] - b[1]) * 110574, (a[2] - b[2]) * 111320 * math.cos(math.radians(4.605))) for a, b in zip(P, P[1:])) / 1000
T = ['# Road reference list', '', SRC, 'Named roads, longest first. The two sides of a divided road are both counted. The CSV in each district folder lists every road, also those without a name, with its map number (way ID).', '']
F = ['# Flyover reference list', '', SRC, 'Places where one road passes over another. **All heights are estimates**: the map gives no deck heights and no survey was available.', '']
prof = {}
for a in AREAS:
    N = collections.defaultdict(lambda: [0, 0, set(), []])
    for r in load(a, 'roads'):
        if r['name']: q = N[r['name']]; q[0] += km(r['points']); q[1] += 1; q[2].add(r['class']); q[3].append(r['way'])
    T += [f'## {a.title()}: {len(N)} named roads', '', '| Road | km | Pieces | Class | First way ID |', '| --- | --- | --- | --- | --- |'] + [f'| {n} | {q[0]:.1f} | {q[1]} | {", ".join(sorted(q[2]))} | [{q[3][0]}](https://www.openstreetmap.org/way/{q[3][0]}) |' for n, q in sorted(N.items(), key=lambda t: -t[1][0])] + ['']
    X = list(csv.DictReader(open(f'{R}/stage3/results/{a}-crossings-on-two-levels.csv', encoding='utf-8-sig'))); K = list(X[0]) if X else []
    X = [{k.replace('in_the_live_game', 'in_the_game_before_the_rebuild'): v for k, v in x.items()} for x in X]; K = list(X[0]) if X else []
    F += [f'## {a.title()}: {len(X)} crossings on two levels', ''] + (['| ' + ' | '.join(k.replace('_', ' ') for k in K) + ' |', '|' + ' --- |' * len(K)] + ['| ' + ' | '.join(str(x[k]) for k in K) + ' |' for x in X] if X else ['None.']) + ['']
    up = [b for b in load(a, 'bridges') if b['highest_m'] > .05 or b['lowest_m'] < -.05]; prof[a] = [{k: b[k] for k in ('osm_way_id', 'name', 'kind', 'level', 'length_m', 'height_source', 'profile')} for b in up]
open(OUT + '/DOCUMENTATION/road-reference-list.md', 'w', encoding='utf-8').write('\n'.join(T)); open(OUT + '/DOCUMENTATION/flyover-reference-list.md', 'w', encoding='utf-8').write('\n'.join(F))
open(OUT + '/SHARED/flyover-profiles.js', 'w', encoding='utf-8').write("// Height profiles of every raised or sunken road, by district: [metres along the road, metres above the game's ground]. ALL ESTIMATES.\n// A copy to read and check: the live game reads the same numbers from its data-<district>-heights.js files.\n(g => { g.BEJ_FLYOVERS = " + json.dumps(prof, ensure_ascii=False, separators=(',', ':')).replace('},{"osm', '},\n{"osm') + "; })(typeof window === 'undefined' ? globalThis : window);\n")
open(OUT + '/SHARED/bridge-elevation.js', 'w', encoding='utf-8').write("""// One height for one place on a bridge or ramp: straight lines between the points of its profile.
// This is the same rule as heightAt() in the game's road-engine.js, which the drawn road, the player's car, other cars, collision and auto drive all ask.
(g => { g.bejHeight = (profile, metres) => { if (!profile || !profile.length) return 0; const P = profile, n = P.length - 1; if (metres <= P[0][0]) return P[0][1]; if (metres >= P[n][0]) return P[n][1]; let k = 1; while (P[k][0] < metres) k++; const [a, h] = P[k - 1], [b, z] = P[k]; return h + (z - h) * (metres - a) / ((b - a) || 1); }; })(typeof window === 'undefined' ? globalThis : window);
""")
print({a: len(v) for a, v in prof.items()})
