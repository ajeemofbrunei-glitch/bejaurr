// Stage 8: journeys inside each district, on the whole network as the live game loads it. Every one-way road and turn rule is checked with the engine's own rule check.
// Starts and ends are picked at random from all roads that may be driven (private roads are left out). usage: node districts.test.cjs <game folder> <Belait|Tutong|Brunei-Muara|Temburong> [how many] [out.json]
'use strict';
const fs = require('fs'), path = require('path'), D = path.resolve(process.argv[2]), DI = process.argv[3], want = +process.argv[4] || 1000, OUT = process.argv[5]; global.window = {};
const OF = { Belait: ['belait', 'tujoh'], Tutong: ['tutong'], 'Brunei-Muara': ['bsb', 'brunei'], Temburong: ['temburong'] }, R = require(D + '/road-engine.js'), A = ['bsb', 'belait', 'tutong', 'brunei', 'temburong', 'tujoh', 'links', 'links2'].filter(a => fs.existsSync(`${D}/data-${a}-topology.js`));
for (const a of A) for (const f of ['topology', 'heights']) { const p = `${D}/data-${a}-${f}.js`; if (fs.existsSync(p)) require(p); }
const load = a => R.load(a.map(k => window.BEJ_TOPO[k]), a.map(k => window.BEJ_HEIGHTS[k])), mine = new Set(load(OF[DI]).ways.keys()), N = load(A), L = N.links, use = L.filter(l => mine.has(l.way) && N.open(l) && l.len > 20);
let seed = 20261227 + DI.length + (+process.env.PART || 0) * 7919; // PART=0..3 runs four different sets side by side
 const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, at = l => { const q = N.nodes.get(l.a); return [Math.round(q.x), Math.round(q.y)]; };
// both directions of a two-way road may be used, as in the game: a player can leave or arrive either way
const rev = new Map(L.map(l => [l.way + ' ' + l.from + ' ' + l.to, l])), both = l => [l, rev.get(l.way + ' ' + l.to + ' ' + l.from)].filter(Boolean).map(q => ({ link: q.i, at: q.len / 2, cost: 0 }));
let ok = 0, bad = 0, km = 0, far = 0; const none = [], t0 = Date.now();
for (let n = 0; n < want; n++) { const a = use[rnd() * use.length | 0]; let b = a; while (b.way === a.way) b = use[rnd() * use.length | 0]; const r = N.route(both(a), both(b));
  if (!r || !r.steps.length) { none.push({ from: at(a), fromWay: a.way, fromName: N.ways.get(a.way).name, to: at(b), toWay: b.way, toName: N.ways.get(b.way).name }); continue; }
  const ids = r.steps.map(q => q.link).filter(q => q !== undefined), d = ids.reduce((s, i) => s + L[i].len, 0) / 1000; ok++; if (!N.legal(ids).ok) bad++; km += d; far = Math.max(far, d); }
const out = { district: DI, journeys: want, planned: ok, noWay: none.length, breakARule: bad, averageKm: +(km / ok).toFixed(1), longestKm: +far.toFixed(1), seconds: Math.round((Date.now() - t0) / 1000), noWayList: none }; console.log(JSON.stringify({ ...out, noWayList: undefined })); if (OUT) fs.writeFileSync(OUT, JSON.stringify(out, null, 1)); process.exit(bad ? 1 : 0);
