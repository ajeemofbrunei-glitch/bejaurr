// Writes the Phase 3 lists for one area: flyovers and underpasses, steep roads, roundabouts, junctions, turn rules, lanes. usage: node tools/report_levels.js <area> [out dir]
const fs = require('fs'), path = require('path'), R = path.join(__dirname, '..'), E = require(R + '/road-engine.js'), [, , AREA, DIR = R + '/stage3/results'] = process.argv, window = {};
const spec = JSON.parse(fs.readFileSync(R + '/stage3/areas.json'))[AREA], ST = JSON.parse(fs.readFileSync(R + `/stage3/${AREA}-structures.json`)); for (const f of [spec.file, `data-${AREA}-heights.js`]) new Function('window', fs.readFileSync(path.join(R, f), 'utf8'))(window);
const net = E.load([window.BEJ_TOPO[AREA]], [window.BEJ_HEIGHTS[AREA]]), L = net.links, W = net.ways, lat = y => (4.605 - y / 110574).toFixed(5), lon = x => (114.3175 + x / (111320 * Math.cos(4.605 * Math.PI / 180))).toFixed(5), nm = w => W.get(w).name || 'no name';
const q = v => v === null || v === undefined ? '' : /[",\n]/.test(v) ? '"' + String(v).replace(/"/g, '""') + '"' : v, csv = (f, h, rows) => fs.writeFileSync(path.join(DIR, `${AREA}-${f}.csv`), [h, ...rows].map(r => r.map(q).join(',')).join('\n') + '\n'), md = (h, rows) => ['| ' + h.join(' | ') + ' |', '|' + h.map(() => ' --- |').join(''), ...rows.map(r => '| ' + r.map(v => v ?? '').join(' | ') + ' |')].join('\n'), n = v => v.toLocaleString('en');
const at = (w, s) => { const A = net.along(w), P = W.get(w).nodes.map(i => net.nodes.get(i)); let k = 1; while (k < A.length - 1 && A[k] < s) k++; const t = (s - A[k - 1]) / ((A[k] - A[k - 1]) || 1); return [P[k - 1].x + (P[k].x - P[k - 1].x) * t, P[k - 1].y + (P[k].y - P[k - 1].y) * t]; };
// crossings, grouped into places
const C = net.crossings.map(c => { const [x, y] = at(c.over, c.overAt), hu = net.heightAt(c.over, c.overAt), hl = net.heightAt(c.under, c.underAt); return { ...c, x, y, hu, hl, gap: hu - hl }; });
csv('heights-at-crossings', ['lat', 'lon', 'road on top', 'its id', 'its height m', 'road below', 'its id', 'its height m', 'gap m', 'clearance sign m', 'from'], C.map(c => [lat(c.y), lon(c.x), nm(c.over), c.over, c.hu.toFixed(1), nm(c.under), c.under, c.hl.toFixed(1), c.gap.toFixed(1), c.sign, 'estimate' + (c.sign ? ', at least the signed clearance plus the deck' : '')]));
const G = []; for (const c of C) { const g = G.find(g => g.some(d => Math.hypot(c.x - d.x, c.y - d.y) < 150)); g ? g.push(c) : G.push([c]); }
const names = s => [...new Set(s)].sort((a, b) => (a === 'no name') - (b === 'no name')).slice(0, 3).join(' / '), places = G.sort((a, b) => b.length - a.length).map(g => [`${lat(g.reduce((s, c) => s + c.y, 0) / g.length).slice(0, -1)}, ${lon(g.reduce((s, c) => s + c.x, 0) / g.length).slice(0, -1)}`, names(g.map(c => nm(c.over))), names(g.map(c => nm(c.under))), g.length, `${Math.max(...g.map(c => c.hu)).toFixed(1)}`, `${Math.min(...g.map(c => c.hl)).toFixed(1)}`, `${Math.min(...g.map(c => c.gap)).toFixed(1)}`, g.find(c => c.sign) ? g.find(c => c.sign).sign + ' m' : '']);
// roads that leave the ground
const off = [...net.H].map(([w, p]) => { let s = 0; for (let k = 1; k < p.s.length; k++) if (p.s[k] - p.s[k - 1] > .5) s = Math.max(s, Math.abs(p.h[k] - p.h[k - 1]) / (p.s[k] - p.s[k - 1])); const w0 = W.get(w); return { w, top: Math.max(...p.h), low: Math.min(...p.h), s, len: p.s[p.s.length - 1], kind: w0.bridge ? 'bridge' : w0.tunnel ? 'tunnel' : Math.max(...p.h) > -Math.min(...p.h) ? 'ramp' : 'cutting' }; }).filter(r => Math.max(r.top, -r.low) >= .05);
csv('roads-off-the-ground', ['road id', 'name', 'type', 'what', 'level', 'length m', 'highest m', 'lowest m', 'steepest %', 'from'], off.sort((a, b) => b.s - a.s).map(r => [r.w, nm(r.w), W.get(r.w).cls, r.kind, W.get(r.w).level.n, Math.round(r.len), r.top.toFixed(1), r.low.toFixed(1), (r.s * 100).toFixed(1), 'estimate']));
// roundabouts
const rings = net.rings.map(r => { const J = r.loop.map(i => L[i].a), ins = J.flatMap(j => net.nodes.get(j).in.filter(i => net.open(L[i]) && !W.get(L[i].way).ring)), x = ins.length ? Math.max(...ins.map(i => net.exits(i).length)) : 0; return { r, ins: ins.length, x, h: net.height(L[r.loop[0]], 0) }; });
csv('roundabouts', ['lat', 'lon', 'name', 'round m', 'entrances', 'exits', 'height m', 'road ids'], rings.map(({ r, ins, x, h }) => [lat(r.y), lon(r.x), nm(r.ways[0]), Math.round(r.len), ins, x, h.toFixed(1), r.ways.join(' ')]));
// junctions and what runs them
const J = [...net.nodes.values()].filter(p => p.joint).map(p => net.junction(p.id)), K = {}, HOW = {}; for (const j of J) { K[j.kind] = (K[j.kind] || 0) + 1; if (j.arms > 2 && j.in.length > 1) HOW[j.how] = (HOW[j.how] || 0) + 1; }
// turn rules
const TY = {}; for (const r of net.rules.values()) { const u = net.ruleUse.get(r.id), k = r.type.replace(/_/g, ' '); TY[k] = TY[k] || [0, 0, 0]; TY[k][u.note ? 1 : 0]++; if (u.chains.length) TY[k][2]++; }
csv('turn-rules-in-use', ['rule id', 'kind', 'from road', 'over', 'to road', 'state'], [...net.rules.values()].map(r => [r.id, r.type.replace(/_/g, ' '), r.from.join(' '), r.via.map(v => v.kind + ' ' + v.id).join(' '), r.to.join(' '), net.ruleUse.get(r.id).note || 'in use']));
// lanes and arrows
const ln = { map: 0, derived: 0, blank: 0 }, conflict = new Map(); let km = 0, kl = 0, ks = 0; for (const l of L) { const q = net.lanes(l); ln[q.how || 'blank']++; km += l.len; if (q.here !== null) kl += l.len; if (net.speed(l) !== null) ks += l.len; const a = net.arrows(l); if (a && a.fits === false) conflict.set(l.way, [l.way, nm(l.way), q.here, a.lanes.length, a.lanes.map(s => s.join(' or ') || 'none').join(' | ')]); }
csv('lane-counts-that-disagree', ['road id', 'name', 'lanes on the map', 'lanes with arrows on the map', 'arrows from the left'], [...conflict.values()]);
const steep = off.filter(r => r.s > .08), sum = f => off.filter(f).length;
fs.writeFileSync(path.join(DIR, AREA + '-levels.md'), `# Levels, turns and lanes report: ${spec.name}

Built from the same map data as the road graph. Every height is an estimate. Nobody has measured them on the ground.

## 1. Roads that leave the ground

${md(['What', 'Roads'], [['Bridges and flyovers', sum(r => r.kind === 'bridge')], ['Ramps and approaches going up', sum(r => r.kind === 'ramp')], ['Tunnels', sum(r => r.kind === 'tunnel')], ['Approaches going down', sum(r => r.kind === 'cutting')]])}

The other ${[...W.values()].filter(w => w.bridge).length - sum(r => r.kind === 'bridge')} bridge pieces cross a river or stream at road level, so they stay level with the road.

## 2. Flyovers and underpasses

${C.length} crossings at ${G.length} places. Heights are metres above the ground.

${md(['Place', 'On top', 'Below', 'Crossings', 'Top road', 'Lower road', 'Least gap', 'Clearance sign'], places)}

## 3. Roads steeper than 8%

${md(['Road', 'Steepest', 'Why'], ST.steep.map(s => [`${nm(s.way)} (${s.way})`, (off.find(r => r.w === s.way).s * 100).toFixed(1) + '%', s.why]))}

${steep.length === ST.steep.length ? 'There are no others.' : 'Others: ' + steep.map(r => r.w).join(', ')}

## 4. Turn rules

${md(['Kind', 'In use', 'Not in use', 'Run over a road in between'], Object.entries(TY).sort((a, b) => b[1][0] - a[1][0]).map(([k, v]) => [k, ...v]))}

Not in use: ${[...net.ruleUse.values()].filter(u => u.note.startsWith('needs')).length} need a road of the next area, and ${[...net.ruleUse.values()].filter(u => u.note === 'not a ban').length} say a U-turn is allowed, which stops nothing.

## 5. Junctions

${md(['What runs a junction where two or more roads come in', 'Junctions'], [['Traffic lights, from the map', HOW.signals], ['Roundabout', HOW.roundabout], ['Mini roundabout', HOW['mini roundabout']], ['Stop or give way sign, from the map', HOW.signs], ['Not on the map: the bigger road goes first (worked out)', HOW.derived]].map(r => [r[0], n(r[1] || 0)]))}

${md(['Shape', 'Points'], [['Three roads', K['three-way']], ['Four roads', K.crossroads], ['Five or more roads', K['many ways']], ['Two one-way roads become one', K.merge], ['One road splits in two', K.split], ['On a roundabout', K.roundabout], ['Mini roundabout', K['mini roundabout']], ['Road carries on under a new ID', K['carries on']], ['Road ends', K.end], ['Carries on in the next area', K['next area']]].map(r => [r[0], n(r[1] || 0)]))}

## 6. Roundabouts

${net.rings.length} roundabouts, all closed circles that run clockwise. The biggest has ${Math.max(...rings.map(r => r.x))} exits. ${rings.filter(r => Math.abs(r.h) > .5).length} stand on a flyover.

## 7. Lanes and speed limits

${md(['Lane count for each direction', 'Stretches'], [["The map's own count", n(ln.map)], ['Two-way total on the map, shared equally (marked as worked out)', n(ln.derived)], ['Blank, because the map gives none', n(ln.blank)]])}

A lane count is known for ${Math.round(kl / km * 100)}% of the distance, and a speed limit for ${Math.round(ks / km * 100)}%.

On ${conflict.size} roads the map's lane count and its painted arrows disagree. Both are kept as they are and listed for checking.
`);
console.log(`${AREA}: ${off.length} roads off the ground, ${G.length} places, ${steep.length} steeper than 8%, ${conflict.size} lane conflicts`, JSON.stringify(HOW));
