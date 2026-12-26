// A thousand made-up journeys inside one area, planned over the new roads: every one-way road and turn rule obeyed, with the planner that the game uses.
// usage: node tests/roads3/journeys.test.js <area> [how many] [out.json]
'use strict';
const fs = require('fs'), path = require('path'), R = require('../../road-engine.js'), area = process.argv[2], want = +process.argv[3] || 1000, OUT = process.argv[4]; global.window = {};
const all = area.split(','); for (const a of all) { require(`../../data-${a}-topology.js`); require(`../../data-${a}-heights.js`); } // the first area is where journeys start; with more areas (tutong,belait) they may end in any of them
const N = R.load(all.map(a => window.BEJ_TOPO[a]), all.map(a => window.BEJ_HEIGHTS[a])), mine = new Set(window.BEJ_TOPO[all[0]] && R.load([window.BEJ_TOPO[all[0]]], [window.BEJ_HEIGHTS[all[0]]]).ways.keys()), L = N.links;
let seed = 20261227; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, usable = L.filter(l => N.open(l) && l.len > 20), from = usable.filter(l => mine.has(l.way));
let ok = 0, illegal = 0, km = 0; const none = [], at = l => { const q = N.nodes.get(l.a); return [Math.round(q.x), Math.round(q.y)]; };
for (let n = 0; n < want; n++) { const a = from[rnd() * from.length | 0], b = usable[rnd() * usable.length | 0], r = N.route([{ link: a.i, at: a.len / 2 }], [{ link: b.i, at: b.len / 2 }]), p = r && r.steps;
  if (!p || !p.length) { none.push([at(a), at(b)]); continue; } const ids = p.map(q => typeof q === 'number' ? q : q.link); ok++; if (!N.legal(ids).ok) illegal++; km += ids.reduce((s, i) => s + L[i].len, 0) / 1000; }
const out = { area, journeys: want, planned: ok, noWay: none.length, breakARule: illegal, averageKm: +(km / ok).toFixed(1), noWayPlaces: none.slice(0, 40) }; console.log(JSON.stringify({ ...out, noWayPlaces: none.slice(0, 6) })); if (OUT) fs.writeFileSync(OUT, JSON.stringify(out, null, 1));
