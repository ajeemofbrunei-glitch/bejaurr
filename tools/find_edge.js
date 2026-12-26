// Finds a good line for the edge of an area: where today's roads and the new roads can be joined with the fewest crossings, square on, on the ground and away from junctions.
// usage: node tools/find_edge.js [bsb|belait|tutong]   (or: bsb keep, after moving points by hand)   (writes "edge" into stage3/areas.json and copies it into roads3-game.js). The boxes that say which roads are in the road file stay as they are; the edge runs up to 800 m inside them.
'use strict';
const fs = require('fs'), path = require('path'), ROOT = path.join(__dirname, '..'), area = process.argv[2] || 'bsb', R = require('../road-engine.js'); global.window = {};
require(`../data-${area}-topology.js`); require(`../data-${area}-heights.js`);
const N = R.load([window.BEJ_TOPO[area]], [window.BEJ_HEIGHTS[area]]), AJ = JSON.parse(fs.readFileSync(path.join(ROOT, 'stage3/areas.json'), 'utf8')), A = AJ[area];
new Function('window', fs.readFileSync(path.join(ROOT, 'data-bn.js'), 'utf8'))(window);
const len = p => p.reduce((s, q, i) => i ? s + Math.hypot(q[0] - p[i - 1][0], q[1] - p[i - 1][1]) : 0, 0);
const old = window.SERIA_WAYS.trim().split('\n').map(l => l.split('|')).filter(r => 'PSTR'.includes(r[0])).map(r => ({ big: r[0] === 'P' || r[0] === 'S', bridge: /b/.test(r[4] || ''), p: r[1].trim().split(' ').map(s => s.split(',').map(Number)) })).filter(w => !(w.bridge && len(w.p) > 3000));
class G { constructor(c) { this.c = c; this.m = new Map(); } add(o, a, b) { const c = this.c; for (let i = Math.floor((Math.min(a[0], b[0]) - 1) / c); i <= Math.floor((Math.max(a[0], b[0]) + 1) / c); i++) for (let j = Math.floor((Math.min(a[1], b[1]) - 1) / c); j <= Math.floor((Math.max(a[1], b[1]) + 1) / c); j++) { const k = i * 100003 + j; this.m.has(k) ? this.m.get(k).push(o) : this.m.set(k, [o]); } } at(x, y) { return this.m.get(Math.floor(x / this.c) * 100003 + Math.floor(y / this.c)) || []; } }
const NG = new G(50), OG = new G(50), JG = new G(50);
for (const w of N.ways.values()) { const S = N.along(w.id); if (w.bridge && S[S.length - 1] > 3000) continue; for (let k = 1; k < w.nodes.length; k++) { const p = N.nodes.get(w.nodes[k - 1]), q = N.nodes.get(w.nodes[k]), a = [p.x, p.y], b = [q.x, q.y]; NG.add({ a, b, w, s: S[k - 1], l: S[k] - S[k - 1] }, a, b); } }
for (const w of old) for (let k = 1; k < w.p.length; k++) OG.add({ a: w.p[k - 1], b: w.p[k], w }, w.p[k - 1], w.p[k]);
for (const n of N.nodes.values()) if (n.joint && N.arms(n.id) !== 2) JG.add(n, [n.x - 30, n.y - 30], [n.x + 30, n.y + 30]);
const hit = (a, b, c, d) => { const ex = b[0] - a[0], ey = b[1] - a[1], fx = d[0] - c[0], fy = d[1] - c[1], z = ex * fy - ey * fx; if (Math.abs(z) < 1e-9) return null; const t = ((c[0] - a[0]) * fy - (c[1] - a[1]) * fx) / z, u = ((c[0] - a[0]) * ey - (c[1] - a[1]) * ex) / z; return t >= 0 && t < 1 && u >= 0 && u < 1 ? { t, u, sin: Math.abs(z) / Math.hypot(ex, ey) / Math.hypot(fx, fy) } : null; };
const memo = new Map();
function price(a, b) { const k = a + '|' + b; if (memo.has(k)) return memo.get(k); const seen = new Set(), H = [], O = []; const n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 25) + 1;
  for (let i = 0; i <= n; i++) { const x = a[0] + (b[0] - a[0]) * i / n, y = a[1] + (b[1] - a[1]) * i / n; for (const [g, o] of [[NG, H], [OG, O]]) for (const s of g.at(x, y)) { if (seen.has(s)) continue; seen.add(s); const h = hit(a, b, s.a, s.b); if (h) o.push({ ...h, s, x: a[0] + (b[0] - a[0]) * h.t, y: a[1] + (b[1] - a[1]) * h.t, d: Math.atan2(s.b[1] - s.a[1], s.b[0] - s.a[0]) }); } }
  let c = 0; const used = new Set(); for (const h of H) { const w = h.s.w, big = /motorway|trunk|primary|secondary/.test(w.cls), z = N.heightAt(w.id, h.s.s + h.s.l * h.u); let q = big ? 3 : 1; if (h.sin < .6) q += big ? 12 : 4; if (Math.abs(z) > .05) q += 30; if (/_link/.test(w.cls)) q += 6; if (w.ring) q += 40;
    if (JG.at(h.x, h.y).some(n => Math.hypot(n.x - h.x, n.y - h.y) < 28)) q += big ? 10 : 4; let m = null; O.forEach((o, i) => { const d = Math.hypot(o.x - h.x, o.y - h.y); if (used.has(i) || d > 14 || Math.abs(Math.sin(o.d - h.d)) > .4) return; if (!m || d < m.d) m = { i, d }; }); if (m) { used.add(m.i); q += m.d / 14; } else q += big ? 15 : .5; c += q; }
  O.forEach((o, i) => { if (!used.has(i)) c += o.s.w.big ? 15 : 3; }); memo.set(k, c); return c; }
// cheapest line through a grid of 50 m steps, from any of the starts to any of the ends, staying inside the band
function walk(ok, starts, ends) { const D = new Map(), P = new Map(), Q = starts.map(s => [0, s + '']); for (const s of starts) D.set(s + '', 0); const E = new Set(ends.map(String)); while (Q.length) { let m = 0; for (let i = 1; i < Q.length; i++) if (Q[i][0] < Q[m][0]) m = i; const [c, k] = Q[m]; Q[m] = Q[Q.length - 1]; Q.pop(); if (c > D.get(k)) continue; if (E.has(k)) { const o = []; for (let v = k; v; v = P.get(v)) o.push(v.split(',').map(Number)); return { c, line: o.reverse() }; }
    const a = k.split(',').map(Number); for (const [dx, dy] of [[50, 0], [-50, 0], [0, 50], [0, -50], [50, 50], [50, -50], [-50, 50], [-50, -50]]) { const b = [a[0] + dx, a[1] + dy]; if (!ok(b[0], b[1])) continue; const n = c + price(a, b) + Math.hypot(dx, dy) / 5000; const kb = b + ''; if (n < (D.get(kb) ?? 1e9)) { D.set(kb, n); P.set(kb, k); Q.push([n, kb]); } } } return null; }
const simple = L => { const o = [L[0]]; let i = 0; while (i < L.length - 1) { let j = Math.min(L.length - 1, i + 60); for (; j > i + 1; j--) { let sum = 0; for (let k = i; k < j; k++) sum += price(L[k], L[k + 1]); if (price(L[i], L[j]) <= sum + .3) break; } o.push(L[j]); i = j; } return o; };
module.exports = { price, walk, simple, N };
if (require.main === module) (() => {
  if (process.argv[3] === 'keep') return save(A.edge, A.keep); // the line in stage3/areas.json was moved by hand: check it and copy it over

  if (area === 'belait') { // the east side in one line from the hills up into the sea, at Telisai, where the game's coast road carries on. West is the border, south is past the last roads that the game has
    const w = -16300, s = 6200, n = -16500; const st = [], en = []; for (let x = 25900; x <= 27900; x += 50) { st.push([x, s]); en.push([x, n]); }
    const e = walk((x, y) => x >= 25900 && x <= 27900 && y <= s && y >= n, st, en); console.log('east', e.c.toFixed(1), e.line.length); save([[w, n], [w, s], ...simple(e.line)], []); return; }
  if (area === 'tutong') { // the north-east side, from the sea to the hills, where the game's coast highway and Jalan Tutong carry on. The other sides are Belait's edge and the border, set by hand in stage3/areas.json
    const E = A.edge, i = E.findIndex(p => p[1] <= -38000), top = E[i][1], j = E.findIndex((p, k) => k > i && p[1] >= -20800), low = Math.round(E[j][1] / 50) * 50, st = [], en = []; for (let x = 50800; x <= 54600; x += 50) { st.push([x, top]); if (x <= 53000) en.push([x, low]); }
    const e = walk((x, y) => x >= 50800 && x <= 54600 && y >= top && y <= low, st, en); console.log('north-east', e.c.toFixed(1), e.line.length); save([...E.slice(0, i), ...simple(e.line), ...E.slice(j + 1)], []); return; }
  // Bandar and Muara: the west side in one line up into the sea, and the south side of the western half. The other sides run through water and forest with no roads
  const x0 = 62970, x1 = 75842, x2 = 93500, yn = -44600, top = -50000, ys = -26980, xm = 82350, y2 = -30961, W = 850, g = v => Math.round(v / 50) * 50, st = [], en = [], south = [], southEnd = [];
  for (let x = g(x0 + 50); x <= x0 + W; x += 50) { st.push([x, g(ys - 50)]); en.push([x, yn]); }
  const wn = walk((x, y) => x > x0 && x <= x0 + W && y >= yn && y < ys, st, en); console.log('west', wn.c.toFixed(1), wn.line.length);
  for (let y = g(ys - 50); y >= ys - W; y -= 50) { south.push([g(x0 + 50 + W), y]); southEnd.push([g(x1 - 50), y]); }
  const so = walk((x, y) => x > x0 + 40 && x < x1 && y < ys && y > ys - W, south, southEnd); console.log('south', so.c.toFixed(1), so.line.length);
  const a = simple(wn.line), b = simple(so.line);
  // close the shape: the line, over the sea, down the east side of Muara and of Mentiri, along the bottom of the eastern half, and back along the south line
  const edge = [...a, [a[a.length - 1][0], top], [x2, top], [x2, -41550], [xm, -41550], [xm, y2 - 50], [g(x1), y2 - 50], [g(x1), b[b.length - 1][1]], ...b.reverse()]; if (edge[0][1] !== edge[edge.length - 1][1]) edge.push([edge[edge.length - 1][0], edge[0][1]]);
  save(edge, [[77568, -35375, 900]]);
})();
function save(edge, keep) {
  let c = 0; for (let i = 0; i < edge.length; i++) c += price(edge[i], edge[(i + 1) % edge.length]); console.log('points', edge.length, 'price', c.toFixed(1)); A.edge = edge; A.keep = keep;
  AJ.note = AJ.note.replace(/ The new roads take over inside.*$/, '') + ' The new roads take over inside "edge" (game metres), except within the "keep" circles [x, y, metres] and on bridges longer than 3 km, where the game\'s own roads stay.';
  fs.writeFileSync(path.join(ROOT, 'stage3/areas.json'), JSON.stringify(AJ, null, 1).replace(/\[\s+(-?[\d.]+),\s+(-?[\d.]+)(?:,\s+(-?[\d.]+))?(?:,\s+(-?[\d.]+))?\s+\]/g, (m, ...v) => '[' + v.slice(0, 4).filter(q => q !== undefined).join(', ') + ']') + '\n');
  const G = path.join(ROOT, 'roads3-game.js'); if (fs.existsSync(G)) { const t = fs.readFileSync(G, 'utf8'), re = new RegExp(`(\\n    ${area}: )\\{.*\\}`); if (!re.test(t)) throw new Error('no place for this area in roads3-game.js'); fs.writeFileSync(G, t.replace(re, (m, a) => a + `{ edge: ${JSON.stringify(A.edge)}, keep: ${JSON.stringify(A.keep)} }`)); } }
