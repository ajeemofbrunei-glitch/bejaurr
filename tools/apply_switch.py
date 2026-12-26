#!/usr/bin/env python3
"""Puts the Stage 3 switch and the game's small hooks into a copy of index.html. Every change is found by the exact text it replaces, which must be there exactly once,
so it stops with a clear message if the game has changed at that place.
usage: python3 tools/apply_switch.py index.html [out.html] [--patch file]      (without out.html the file is changed in place)
Bandar (bsb) is on since the owner's yes of 26 December 2026. With the switch off R3 is null: no Stage 3 file is loaded and every hook takes the game's own way."""
import sys, difflib

SWITCH = '''// ---------- Stage 3 roads: one switch for each area. An area is turned on only after the owner's yes; off again brings back today's roads for that area alone ----------
// With an area on, its new roads take the place of today's inside its edge, and routes, auto drive and traffic use them. ?roads3=bsb tries it on this phone only, ?roads3=off shows today's roads.
const ROADS3 = { bsb: true, belait: false, tutong: false, brunei: false, temburong: false }, ROADS3_FILE = { bsb: ['data-bsb-topology.js', 'data-bsb-heights.js', 'data-bsb-ground.js'] };
let R3 = null; // the new roads, or null: then every Stage 3 line below is passed over
{ const ask = (new URLSearchParams(location.search).get('roads3') || '').split(','), on = Object.keys(ROADS3).filter(k => (ROADS3[k] = !ask.includes('off') && (ROADS3[k] || ask.includes(k))) && ROADS3_FILE[k]);
  if (on.length) { const js = u => new Promise((ok, no) => { const s = document.createElement('script'); s.src = u; s.onload = ok; s.onerror = () => no(new Error(u + ' did not load')); document.head.appendChild(s); });
    try { const t = performance.now(); await Promise.all(['road-engine.js', 'roads3-game.js', ...on.flatMap(k => ROADS3_FILE[k])].map(js)); R3 = window.BejRoads3.start(window.BejRoads.load(on.map(k => window.BEJ_TOPO[k]), on.map(k => window.BEJ_HEIGHTS[k])), on).swap(WAYS); window.__roads3 = R3; window.__roads3ms = Math.round(performance.now() - t); console.log('roads3', on.join(' '), window.__roads3ms + ' ms'); }
    catch (e) { R3 = null; window.__roads3 = null; console.warn('roads3 stays off:', e.message); } } }
'''
AT = 'ax + ux * (s + e) / 2 + nx * off, ay + uy * (s + e) / 2 + ny * off, curW'
# (what it is for, [(text to find, text to put there), ...other versions of the game's text], how many times it is there, or 'new' for text that older versions don't have yet)
H = [
 ('the switch, after the roundabouts are put back', [('window.BEJ_RINGS_ADDED = kept.length; }\n', 'window.BEJ_RINGS_ADDED = kept.length; }\n' + SWITCH)]),
 ('new roads bring their own width', [('for (const w of roads) w.rw = RWL(w.t, isTrunk(w), w.lanes);', 'for (const w of roads) if (!w.r3) w.rw = RWL(w.t, isTrunk(w), w.lanes);')]),
 ('new roads bring their own levels', [('window.BEJ_XCUT = XCUT.length;\n', 'if (R3) R3.levels(OVER, XCUT, WAYS);\nwindow.BEJ_XCUT = XCUT.length;\n')]),
 ('height of a new road', [('const liftOf = (w, x, y) => { ', 'const liftOf = (w, x, y) => { if (w.r3) return R3.rise(w, x, y); ')]),
 ('no footpaths or verges on ramps and decks', [('const cutNear = (w, x, y) => { ', 'const cutNear = (w, x, y) => { if (w.r3) return R3.raised(w, x, y); ')]),
 ('a sunken road is out of the way too', [('const ghost = (sg, x, y) => (sg.wid.lift && liftOf(sg.wid, x, y) > 1.5)', 'const ghost = (sg, x, y) => (sg.wid.lift && Math.abs(liftOf(sg.wid, x, y)) > 1.5)')]),
 ('the car keeps its own level', [('const liftHere = (x, y, h) => { ', 'const liftHere = (x, y, h) => { if (R3) { const z = R3.level(x, y, S); if (z !== null) return z; } ')]),
 ('buildings stay clear of new flyovers', [('      if (ghost(sg, px, py)) continue;\n      const dx = px - b.x', '      if (!sg.wid.r3 && ghost(sg, px, py)) continue;\n      const dx = px - b.x')]),
 ('no kerbs on ramps and decks', [('if (townAt(pts[i][0], pts[i][1])) run.push(pts[i]);', 'if (townAt(pts[i][0], pts[i][1]) && !(w.r3 && R3.raised(w, pts[i][0], pts[i][1]))) run.push(pts[i]);')]),
 ('paint stops at a junction on the same level', [('!(curW.ramp ? onRoadAny(', f'!(curW.r3 ? R3.over({AT}, segs, segDist, curW.slip ? .6 : -.3) : curW.ramp ? onRoadAny('), (f'!onOtherRoad({AT}, -.3)', f'!(curW.r3 ? R3.over({AT}, segs, segDist, curW.slip ? .6 : -.3) : onOtherRoad({AT}, -.3))')]),
 ('paint by the map\'s lanes', [('    if (w.ramp) { dashes(W, w.p, h, .2, y, 6, 0);', '    if (w.r3) { R3.paint(w, (off, wid, dash, gap, to) => dashes(to || W, w.p, off, wid, y, dash, gap)); continue; }\n    if (w.ramp) { dashes(W, w.p, h, .2, y, 6, 0);'), ('    if (isTrunk(w)) { if (w.lanes >= 3) { dashes(W,', '    if (w.r3) { R3.paint(w, (off, wid, dash, gap, to) => dashes(to || W, w.p, off, wid, y, dash, gap)); continue; }\n    if (isTrunk(w)) { if (w.lanes >= 3) { dashes(W,')]),
 ('ramps stand on retaining walls', [('bot = top - Math.min(lf, 1.2);', 'bot = w.r3 && !w.bridge ? top - lf - .35 : top - Math.min(lf, 1.2);')]),
 ('piers only under bridges', [('if (lf > 3 && ++pc % 5 === 0)', 'if (lf > 3 && !(w.r3 && !w.bridge) && ++pc % 5 === 0)')]),
 ('the ground under the new roads', [('const tileAt = (x, y) => TERR.map.get(', 'if (R3) R3.ground(TERR, Object.values(window.BEJ_GROUND || {}));\nconst tileAt = (x, y) => TERR.map.get(')]),
 ('underpasses', [("// ---------- the Temburong Bridge's towers: white pointed arches", "if (R3) R3.dig({ THREE, scene, H, RY, segs, segDist, densify, meshFrom, terrTiles, groundMat, grassTex, asphaltTex, markMat, L, span: TERR ? TERR.span : 0 });\n// ---------- the Temburong Bridge's towers: white pointed arches")]),
 ('the median barrier keeps to the ground', [('if (!isTrunk(w) || w.sea || w.navAp || w.ramp || w.p[', 'if (!isTrunk(w) || w.sea || w.navAp || w.ramp || w.slip || w.p['), ('if (!isTrunk(w) || w.sea || w.navAp || w.p[', 'if (!isTrunk(w) || w.sea || w.navAp || w.slip || w.p['), ('if (!isTrunk(w) || w.sea || w.p[', 'if (!isTrunk(w) || w.sea || w.slip || w.p[')]),
 ('and off flyovers and underpasses', [('[x, y] = pts[i];\n      let best = null; for (const sg of segs.near(x, y, 1)) { if (!sg.trunk || sg.wid === w) continue;', '[x, y] = pts[i]; if (w.r3 && R3.raised(w, x, y)) { flush(); continue; }\n      let best = null; for (const sg of segs.near(x, y, 1)) { if (!sg.trunk || sg.wid === w || sg.wid.slip) continue;')]),
 ('roundabout islands', [('const inIsland = (x, y) =>', 'if (R3) ISLANDS.push(...R3.islands());\nconst inIsland = (x, y) =>')]),
 ('street lamps only beside roads on the ground', [('if (!onWater(x, y) && !nearBuilding(x, y, 1) && offRoad(x, y, 1.8)', 'if (!(w.r3 && R3.raised(w, ax + ux * s, ay + uy * s)) && !onWater(x, y) && !nearBuilding(x, y, 1) && offRoad(x, y, 1.8)')]),
 ('lamps on decks', [('  for (const [x, y] of spots) poleGrid.add({ x, y }, x, y, x, y);\n', '  if (R3) R3.unlamp(spots);\n  for (const [x, y] of spots) poleGrid.add({ x, y }, x, y, x, y);\n  if (R3) R3.lamps(spots);\n')]),
 ('', [('spots.forEach(([x, y, a], i) => { q.setFromEuler(e.set(0, -a, 0)); m.compose(new THREE.Vector3(x, H(x, y), y), q, one); for (const im of [pole, arm, head, glow])', 'spots.forEach(([x, y, a, z = 0], i) => { q.setFromEuler(e.set(0, -a, 0)); m.compose(new THREE.Vector3(x, H(x, y) + z, y), q, one); for (const im of [pole, arm, head, glow])')]),
 ('marker posts too', [('if (!townAt(x, y) && clearSpot(x, y, .6, 1)) spots.push(', 'if (!(w.r3 && R3.raised(w, ax + ux * s, ay + uy * s)) && !townAt(x, y) && clearSpot(x, y, .6, 1)) spots.push(')]),
 ('guardrails: not on slip roads', [('  for (const w of roads) if (isTrunk(w) && !w.sea) {\n    const pts = densify(w.p, 4);', '  for (const w of roads) if (isTrunk(w) && !w.sea && !w.slip) {\n    const pts = densify(w.p, 4);')]),
 ('guardrails: at the edge of a wider road', [('const off = (RW.P / 2 + 1.1) * side', 'const off = ((w.r3 ? w.rw : RW.P) / 2 + 1.1) * side')]),
 ('guardrails: decks have walls instead', [('const o = railOk(x, y, w); okp.push(o);', 'const o = railOk(x, y, w) && !(w.r3 && (R3.raised(w, pts[i][0], pts[i][1]) || R3.taper(w, pts[i][0], pts[i][1]))); okp.push(o);')]),
 ('today\'s planner and traffic lines keep to today\'s roads', [('const routes = [];\n', "const routes = [], groads = R3 ? roads.filter(w => !w.r3) : roads; // the new roads have their own planner: joining roads by nearness would undo the map's own joins\n")]),
 ('', [('{ const L2 = roads.filter(isTrunk)', '{ const L2 = groads.filter(isTrunk)')]),
 ('', [('routeOf(roads.filter(', 'routeOf(groads.filter(')], 5),
 ('', [("for (const w of roads) if (w.t === 'R' && plen(w.p) > 12)", "for (const w of groads) if (w.t === 'R' && plen(w.p) > 12)")]),
 ('', [("for (const w of roads) if (w.t === 'R' && plen(w.p) > 900)", "for (const w of groads) if (w.t === 'R' && plen(w.p) > 900)")]),
 ('traffic on the new roads', [('const traffic = [];\n', 'if (R3) { R3.hand(routes); routes.push(...R3.lines()); }\nconst traffic = [];\n')]),
 ('', [('const laneFor = (r, fast) => ', 'const laneFor = (r, fast) => r.r3 ? R3.laneOf(r, fast) : ')]),
 ('no giving way to a car on another level', [('if (ahead > 0 && ahead < 30 && side < 2.6) target', 'if (!c.apart && ahead > 0 && ahead < 30 && side < 2.6) target')]),
 ('', [('if (rx * rx + ry * ry < 1800 && rv2 > .5)', 'if (!c.apart && rx * rx + ry * ry < 1800 && rv2 > .5)')]),
 ('no stopping on a flyover for the lights below', [('{ const sd = sigStop(c.x, c.y, c.h, 70);', '{ const sd = c.r.r3 && Math.abs(c.z3 || 0) > 2 ? 99 : sigStop(c.x, c.y, c.h, 70);')]),
 ('traffic keeps its distance and gives way on the new roads', [('    if (c.wait > 0) { c.wait -= dt; target = 0; }\n', '    if (c.r.r3) target = Math.min(target, R3.gap(c, traffic, S));\n    if (c.wait > 0) { c.wait -= dt; target = 0; }\n')]),
 ('traffic goes on by the map\'s joins', [('    if (c.s > r.len || c.s < 0) {\n', '    if (r.r3) { if (!R3.drive(c)) { if (!respawnCar(c, 250)) { c.s = clamp(c.s, 0, c.r.len); c.v = 0; } continue; } }\n    else if (c.s > r.len || c.s < 0) {\n')]),
 ('', [('c.y = tp.y - Math.cos(h) * lane; c.h = c.hs;\n', 'c.y = tp.y - Math.cos(h) * lane; c.h = c.hs; if (c.r.r3) R3.ease(c, dt);\n')]),
 ('', [('H(c.x, c.y) + liftHere(c.x, c.y, c.h) + .1', 'H(c.x, c.y) + (c.r.r3 ? c.z3 || 0 : liftHere(c.x, c.y, c.h)) + .1')]),
 ('', [('- H(c.x - fx2 * sl, c.y - fy2 * sl), c.car.spec.L)', '- H(c.x - fx2 * sl, c.y - fy2 * sl) + (c.r.r3 ? R3.tilt(c, sl) : 0), c.car.spec.L)')]),
 ('a trip starts on a new road', [('const P = PLACES[k], T = toward && PLACES[toward]; let best = null;\n', 'const P = PLACES[k], T = toward && PLACES[toward]; let best = null; if (R3) { const q = R3.start(P, T); if (q) { S.h = q.h; S.x = q.x; S.y = q.y; S.v = 0; S.cruise = 0; camSnap = true; bldT = 0; return; } }\n')]),
 ('the picture of the way on the front page', [("let plan = null; if (best) { const sd = AP.dir;", "if (R3 && R3.g) { const q = R3.nearRoad(A.x, A.y, 300); if (q && q.d < bd) best = { r: q.r, s: q.s }; }\n  let plan = null; if (best) { const sd = AP.dir;")]),
 ('back on the road', [("setAuto(false); let r = null; for (let rad = 1;", "setAuto(false); if (R3) { const q = R3.back(S); if (q) { S.x = q.x; S.y = q.y; S.h = q.h; S.v = 0; S.steer = 0; cruiseOff(); camSnap = true; closeSheet(); return; } } let r = null; for (let rad = 1;")]),
 ('auto drive finds its road', [('function apFind(rad = 30) { let best = null;', 'function apFind(rad = 30) { let best = R3 ? R3.find(S, rad) : null;'), ('function apFind() { let best = null;', 'function apFind() { let best = R3 ? R3.find(S, 30) : null;')]),
 ('the way to a place', [('function navPlan(r0, s0, k, big) { ', 'function navPlan(r0, s0, k, big) { if (R3) { siteGet(k); return R3.plan(r0, s0, k); } '), ('function navPlan(r0, s0, k, big) {\n', 'function navPlan(r0, s0, k, big) {\n  if (R3) return R3.plan(r0, s0, k);\n')]),
 ('the stores\' driveways join the new roads', [('P = { x: 0, y: 0, h: 0 }; bd = 40; for (const r of aroutes)', 'P = { x: 0, y: 0, h: 0 }; bd = 40; for (const r of R3 ? aroutes.concat(R3.roadsNear(gx, gy)) : aroutes)')]),
 ('', [('out[0] - w.W[n - 6][0]); bd = 40; for (const r of aroutes)', 'out[0] - w.W[n - 6][0]); bd = 40; for (const r of R3 ? aroutes.concat(R3.roadsNear(out[0], out[1])) : aroutes)')]),
 ('', [('if (w.r) PLACES[k].gate = { x: gx, y: gy };', 'if (w.r) PLACES[k].gate = { x: gx, y: gy, way: w.r.r3 && w.r.r3.w.id };')]),
 ('slow down for the driveway in good time, also over short pieces of road', [('(AP.plan && AP.r !== w.r)) return Infinity;', '(AP.plan && AP.r !== w.r && !(R3 && AP.leg > AP.plan.length - 5))) return Infinity;')]),
 ('', [('// where the plan is d metres ahead of the car', 'if (R3) R3.nav({ aroutes, NAVG, navBuild, PLACES, AP, S, H, traffic, driveTo, setAuto, get NAV() { return NAV; }, get route() { return route; } });\n// where the plan is d metres ahead of the car')]),
 ('directions from the roads themselves', [('NAV.pts = pts; NAV.cum = cum; NAV.off = 0;', 'NAV.pts = pts; NAV.cum = cum; NAV.off = 0; if (R3) R3.turns(plan, NAV);')]),
 ('', [("$('navName').textContent = !t ? ", "$('navName').textContent = t && t.say ? t.say : !t ? ")]),
 ('from today\'s roads onto the new ones', [('function apNext() { const r0 = AP.r; ', 'function apNext() { const r0 = AP.r; if (R3) { const q = R3.enter(r0, AP.dir); if (q) return q; } ')]),
 ('free roaming on auto', [('  if (AP.plan) return apDrive(c, r, v, la);\n', '  if (AP.plan) return apDrive(c, r, v, la);\n  if (R3 && r.r3 && depth < 3) { const p = R3.wander(r, AP.s, AP.dir); if (p) { p.free = true; AP.plan = p; AP.leg = 0; AP.r = p[0].r; AP.s = p[0].s0; AP.dir = p[0].dir; return autoPilotCore(c, depth + 1); } }\n')]),
 ('', [('if (route && !route.done && !AP.plan && depth === 0 &&', 'if (route && !route.done && (!AP.plan || (AP.plan.free && !AP.arrive)) && depth === 0 &&')], 'new'),
 ('a closer look ahead on the new roads', [('AP.capV = Infinity; const v = Math.max(0, S.v), la = 7 + v * .8;', 'AP.capV = Infinity; const v = Math.max(0, S.v), la = (r.r3 ? 5 : 7) + v * .8;')]),
 ('auto drive uses the new road\'s lanes', [('function apSteer(c, r, h, sample, kmax, uturn) { if (!r.oneway) AP.lt', 'function apSteer(c, r, h, sample, kmax, uturn) { if (r.r3) R3.lane(AP, r); else if (!r.oneway) AP.lt')]),
 ('and its pace', [('const open = r.oneway ? 36.1', 'const open = r.r3 ? r.vopen : r.oneway ? 36.1')]),
 ('', [('const LL = 1.375, LR = -2.275, lanesTwo = r.oneway,', 'const LL = r.r3 ? r.ll : 1.375, LR = r.r3 ? r.lr : -2.275, lanesTwo = r.oneway && LL !== LR, isL = () => r.r3 ? AP.lt === LL : AP.lt > 0,')]),
 ('', [('if (lanesTwo) { const inLeft = AP.lt > 0,', 'if (lanesTwo) { const inLeft = isL(),')]),
 ('', [('if ((AP.lt > 0 ? !leftClear : !rightClear) && Math.abs(AP.lo - AP.lt) > 1.2) AP.lt = AP.lt > 0 ? LR : LL;', 'if ((isL() ? !leftClear : !rightClear) && Math.abs(AP.lo - AP.lt) > 1.2) AP.lt = isL() ? LR : LL;')]),
 ('people and lights on another level', [('for (const p of PEDS) { if (!p.on) continue; const dx = p.x - S.x', 'for (const p of PEDS) { if (!p.on || (R3 && Math.abs(R3.z) > 1.5)) continue; const dx = p.x - S.x')]),
 ('', [('{ const sd = sigStop(S.x, S.y, S.h, 90);', '{ const sd = R3 && Math.abs(R3.z) > 2 ? 99 : sigStop(S.x, S.y, S.h, 90);')]),
 ('rails on the ground don\'t stop a car above or below them', [('if (liftHere(S.x, S.y, S.h) < 2) for (const rl', 'if (Math.abs(liftHere(S.x, S.y, S.h)) < 2) for (const rl')]),
 ('', [('for (const p of PEDS) { if (!p.on || p.down > 0) continue; const dx = p.x - nx', 'for (const p of PEDS) { if (!p.on || p.down > 0 || (R3 && Math.abs(R3.z) > 1.5)) continue; const dx = p.x - nx')]),
 ('walls of flyovers and underpasses are solid', [('  const cy = coastY(nx) + 4;', "  if (R3) { const q = R3.wall(S, nx, ny); if (q) { nx = q.x; ny = q.y; if (q.f > .25 && Math.abs(S.v) > 5) accident(Math.abs(S.v) * Math.max(q.f, .5), q.what); else if (Math.abs(S.v) > 2) bump(); S.v *= q.f > .25 ? .25 : .7; S.h += Math.atan2(Math.sin(q.a - S.h), Math.cos(q.a - S.h)) * .5; cruiseOff(); } }\n  const cy = coastY(nx) + 4;")]),
 ('other players keep their own level', [('g.position.set(x, H(x, y) + liftHere(x, y, h) + .1, y);', 'const z3 = R3 ? R3.follow(r, x, y, h) : null; g.position.set(x, H(x, y) + (z3 === null ? liftHere(x, y, h) : z3) + .1, y);')]),
 ('keep hold of the road the car is on', [('  if (live) { road = physics(dt); updateTrial(dt); }\n', '  if (live) { road = physics(dt); updateTrial(dt); }\n  if (R3) R3.track(S);\n')]),
 ('', [('updateTraffic(running ? dt : dt * .6);', 'updateTraffic(running ? dt : dt * .6); if (R3) R3.mind(traffic);')]),
 ('the camera in an underpass', [('tmp.y = Math.max(tmp.y, H(tmp.x, tmp.z) + 1.5);', 'tmp.y = Math.max(tmp.y, H(tmp.x, tmp.z) + 1.5); if (R3) R3.view(tmp, hc, ht, 1.5, H);')]),
 ('', [('tmp.y = Math.max(tmp.y, H(tmp.x, tmp.z) + 1.2);', 'tmp.y = Math.max(tmp.y, H(tmp.x, tmp.z) + 1.2); if (R3) R3.view(tmp, hc, ht, 1.2, H);')]),
 ('a mapped tunnel has its own floor, drawn with it', [('    if (!w.cut) { ribbon(densify(w.p, 6)', '    if (w.r3 && w.r3.tunnel) continue;\n    if (!w.cut) { ribbon(densify(w.p, 6)')]),
 ('the Bandar trips, closed until the new Bandar is ready, open with it', [('if (BANDAR_CLOSED) for (const r of ROUTES)', 'if (BANDAR_CLOSED && !(R3 && ROADS3.bsb)) for (const r of ROUTES)')], 'new'),
 ('the name of the road the car is on', [("rr && rr.d < rr.s.w / 2 + 12 ? rr.s.name : 'Off road'", "R3 && R3.mine ? roadName(R3.mine) : rr && rr.d < rr.s.w / 2 + 12 ? rr.s.name : 'Off road'")]),
]

def apply(t):
    done = []
    for h in H:
        what, ways, n = h[0], h[1], h[2] if len(h) > 2 else 1
        if n == 'new' and not any(w[0] in t for w in ways): print('not in this version of the game: ' + ways[0][0][:70]); continue
        n = 1 if n == 'new' else n; hit = [w for w in ways if t.count(w[0]) == n]
        if not hit: raise SystemExit(f'STOP: "{what or ways[0][0][:60]}" has no place to go: ' + ', '.join(str(t.count(w[0])) + ' times' for w in ways) + ' instead of ' + str(n) + '. Look for: ' + ways[0][0][:120])
        a, b = hit[0]; t = t.replace(a, b); done.append(what)
    return t, len(done)

if __name__ == '__main__':
    a = sys.argv[1:]; patch = None
    if '--patch' in a: i = a.index('--patch'); patch = a[i + 1]; del a[i:i + 2]
    src = open(a[0], encoding='utf8').read()
    if 'const ROADS3 = ' in src: raise SystemExit('STOP: the switch is already in this file')
    out, n = apply(src); open(a[1] if len(a) > 1 else a[0], 'w', encoding='utf8').write(out)
    if patch: open(patch, 'w', encoding='utf8').write(''.join(difflib.unified_diff(src.splitlines(True), out.splitlines(True), 'a/index.html', 'b/index.html', n=1)))
    print(f'{n} places changed, {len(out) - len(src)} characters more')
