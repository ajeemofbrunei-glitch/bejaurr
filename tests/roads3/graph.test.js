// Stage 3, Phase 2 tests of the road graph itself. usage: node tests/roads3/graph.test.js <area> <source.json.gz> [out.json]
// The source is read here a second time, by this file's own code, so the engine is compared with the map and not with itself.
const fs = require('fs'), zlib = require('zlib'), path = require('path'), root = path.join(__dirname, '../..'), E = require(path.join(root, 'road-engine.js'));
const [, , AREA, SRC, OUT] = process.argv, spec = JSON.parse(fs.readFileSync(path.join(root, 'stage3/areas.json')))[AREA];
const window = {}; new Function('window', fs.readFileSync(path.join(root, spec.file), 'utf8'))(window); const T = window.BEJ_TOPO[AREA];
const src = JSON.parse(zlib.gunzipSync(fs.readFileSync(SRC))), faults = JSON.parse(fs.readFileSync(path.join(root, 'stage3/results/' + AREA + '-faults-in-live-game.json')));
const res = []; const test = (name, n, bad, note = '') => { res.push({ test: name, checked: n, wrong: bad.length, examples: bad.slice(0, 5), note }); console.log(bad.length ? 'FAIL' : 'PASS', name, '| checked', n, '| wrong', bad.length, bad.length ? JSON.stringify(bad.slice(0, 3)) : '', note); };
const F = E.decode(T), net = E.build([F]);

// the map's side, straight from the source
const M = src.ways.filter(w => net.ways.has(w.id)), share = new Map(); for (const w of M) w.nodes.forEach((n, k) => { if (!share.has(n)) share.set(n, []); share.get(n).push([w.id, k]); });
const oneway = t => ({ yes: 1, true: 1, 1: 1, '-1': -1, reverse: -1, no: 0 })[t.oneway] ?? (['roundabout', 'circular'].includes(t.junction) || t.highway === 'motorway' ? 1 : 0);

function joins(net) { const miss = [], extra = []; let n = 0;
  for (const [id, l] of share) { const s = new Set(l.map(q => q[0])); if (s.size < 2) continue; n++; const g = net.nodes.get(id), h = new Set(g ? g.ways.map(q => q.way) : []); if (!g || !g.joint || [...s].some(w => !h.has(w))) miss.push(id); }
  for (const g of net.nodes.values()) { const s = new Set((share.get(g.id) || []).map(q => q[0])); if (g.ways.some(q => !s.has(q.way))) extra.push(g.id); }
  return { n, miss, extra }; }
function directions(net) { const want = new Map(), bad = []; let n = 0; // each short piece of road, each way it may be driven, must be in the graph exactly once
  for (const w of M) { const d = oneway(w.tags); for (let k = 1; k < w.nodes.length; k++) { if (d >= 0) want.set(w.id + ':' + (k - 1) + '>' + k, 0); if (d <= 0) want.set(w.id + ':' + k + '>' + (k - 1), 0); } }
  for (const l of net.links) for (let k = l.from; k !== l.to; k += l.dir) { const s = l.way + ':' + k + '>' + (k + l.dir); n++; if (!want.has(s)) bad.push('may not be driven: ' + s); else want.set(s, want.get(s) + 1); }
  for (const [s, c] of want) if (c !== 1) bad.push((c ? 'twice: ' : 'missing: ') + s); return { n, bad }; }
{ const j = joins(net); test('Every shared map point joins its roads', j.n, j.miss); test('No road is joined where the map gives no shared point', net.nodes.size, j.extra);
  const d = directions(net); test('Every road can be driven the way the map says, and only that way', d.n, d.bad, '| one-way roads: ' + M.filter(w => oneway(w.tags)).length); }

// roads that cross on the map without a shared point (bridges, underpasses): found by geometry alone
{ const cell = 60, G = new Map(), S = [], P = id => net.nodes.get(id); for (const w of net.ways.values()) for (let k = 1; k < w.nodes.length; k++) { const a = P(w.nodes[k - 1]), b = P(w.nodes[k]), i = S.push([w, a, b, k]) - 1;
    for (let x = Math.floor(Math.min(a.x, b.x) / cell); x <= Math.floor(Math.max(a.x, b.x) / cell); x++) for (let y = Math.floor(Math.min(a.y, b.y) / cell); y <= Math.floor(Math.max(a.y, b.y) / cell); y++) { const q = x + ',' + y; if (!G.has(q)) G.set(q, []); G.get(q).push(i); } }
  const seen = new Set(), cross = [], o = (p, q, r) => (q.x - p.x) * (r.y - p.y) - (q.y - p.y) * (r.x - p.x);
  for (const l of G.values()) for (let i = 0; i < l.length; i++) for (let j = i + 1; j < l.length; j++) { const [w1, a, b] = S[l[i]], [w2, c, d] = S[l[j]]; if (w1.id === w2.id || a.id === c.id || a.id === d.id || b.id === c.id || b.id === d.id) continue; const key = Math.min(l[i], l[j]) + '-' + Math.max(l[i], l[j]); if (seen.has(key)) continue; seen.add(key);
    if (o(a, b, c) * o(a, b, d) < 0 && o(c, d, a) * o(c, d, b) < 0) { const t = o(c, d, a) / (o(c, d, a) - o(c, d, b)); cross.push({ a: w1.id, b: w2.id, x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t, la: w1.level.n, lb: w2.level.n, known: w1.level.known || w2.level.known }); } }
  const near = c => net.joined(c.a, c.b).filter(n => Math.hypot(P(n).x - c.x, P(n).y - c.y) < 3); test('Roads that cross without a shared point stay apart at the crossing', cross.length, cross.filter(c => near(c).length));
  const flat = cross.filter(c => c.la === c.lb); test('At each such crossing the map says which road is on top', cross.length, flat.map(c => c.a + ' / ' + c.b)); net.crossings = cross; }

// the faults the audit found in the live game, one by one
{ const J = faults.notJoined, W = faults.wrongJoins, O = faults.oneWay; test("The live game's unjoined junctions are joined now", J.length, J.filter(j => { const g = net.nodes.get(j.node); return !g || !g.joint || j.ways.some(w => net.ways.has(w) && !g.ways.some(q => q.way === w)); }), '| ' + J.filter(j => j.sure).length + ' sure, ' + J.filter(j => !j.sure).length + ' unclear in the audit');
  test("The live game's wrong joins are gone", W.length, W.filter(j => net.ways.has(j.a) && net.ways.has(j.b) && net.joined(j.a, j.b).some(n => !(share.get(n) || []).length)));
  test("The live game's wrong directions are right now", O.length, O.filter(q => { const w = net.ways.get(q.way), s = M.find(m => m.id === q.way); return !w || w.dir !== oneway(s.tags); }), '| ' + (O.reduce((t, q) => t + q.metres, 0) / 1000).toFixed(0) + ' km');
  test("Every public road that the live game is missing here is in the graph", faults.missing.length, faults.missing.filter(q => !net.ways.has(q.way)), '| ' + (faults.missing.reduce((t, q) => t + q.metres, 0) / 1000).toFixed(0) + ' km'); }

// two files that meet: cut the area in two by road, load both, and the graph must be the same as from one file
{ const half = [[], []]; for (const w of F.ways) half[net.nodes.get(w.nodes[0]).x < 69000 ? 0 : 1].push(w); const part = half.map(ways => { const u = new Set(ways.flatMap(w => w.nodes)); return { area: 'x', nodes: F.nodes.filter(n => u.has(n.id)), ways, rules: F.rules }; });
  const two = E.build(part), key = l => l.way + ':' + l.from + '>' + l.to, A = new Set(net.links.map(key)), B = new Set(two.links.map(key)); test('Two area files join at their shared points into the same graph as one file', A.size, [...A].filter(k => !B.has(k)).concat([...B].filter(k => !A.has(k))), '| roads in each half: ' + half.map(h => h.length).join(' and ')); }

// the tests themselves: break the data on purpose, and each fault must be caught
{ const copy = () => ({ area: F.area, nodes: F.nodes.map(n => ({ ...n })), ways: F.ways.map(w => ({ ...w, nodes: w.nodes.slice() })), rules: F.rules }), missed = []; let n = 0;
  const shared = [...share].filter(([, l]) => new Set(l.map(q => q[0])).size > 1).map(q => q[0]);
  for (let i = 0; i < 12; i++) { // a lost shared point, a false join, a turned one-way road
    const id = shared[(i * 7919) % shared.length], c = copy(); const w = c.ways.find(w => w.nodes.includes(id)); c.nodes.push({ id: -1, x: 0, y: 0, marks: '' }); w.nodes[w.nodes.indexOf(id)] = -1; n++; if (!joins(E.build([c])).miss.length) missed.push('lost point ' + id);
    const d = copy(), a = d.ways[(i * 104729) % d.ways.length], b = d.ways[(i * 1299709 + 17) % d.ways.length]; a.nodes.splice(1, 0, b.nodes[b.nodes.length >> 1]); n++; if (!a.nodes.includes(b.nodes[b.nodes.length >> 1]) || !joins(E.build([d])).extra.length) missed.push('false join ' + a.id);
    const e = copy(), o = e.ways.filter(w => w.dir)[(i * 15485863) % e.ways.filter(w => w.dir).length]; o.dir = -o.dir; n++; if (!directions(E.build([e])).bad.length) missed.push('turned road ' + o.id); }
  test('Faults put in on purpose are all caught', n, missed); }

const s = net.summary(), p = net.pieces(), r = net.reach(); console.log(JSON.stringify(s), '| pieces', p.length, '| largest group that can all reach each other', r[0].length, 'of', s.joints);
const bad = res.filter(t => t.wrong).length; console.log(res.length - bad + ' of ' + res.length + ' tests passed');
if (OUT) fs.writeFileSync(OUT, JSON.stringify({ summary: s, tests: res, crossings: net.crossings }, null, 1)); process.exitCode = bad ? 1 : 0;
