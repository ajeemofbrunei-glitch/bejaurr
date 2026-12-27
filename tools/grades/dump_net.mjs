// The network of the running game (every road file, beaches and links in), its boxes, landmarks and lights. node dump_net.mjs <repo> <out.json>
import { serve, launch, open, testCopy } from './lib_game.mjs'; import fs from 'fs';
const [repo, out] = process.argv.slice(2), d = testCopy(repo, '/tmp/dn-' + process.pid), s = await serve(d), b = await launch();
const g = await open(b, s.port, 'time=day&muted=1&weather=clear&packs=all&graphics=fast', { timeout: 100000 }); console.log('ready', g.ms);
const r = await g.page.evaluate(() => { const R = T.R3, N = R.N, o = { nodes: {}, ways: [] };
  for (const n of N.nodes.values()) o.nodes[n.id] = [+n.x.toFixed(2), +n.y.toFixed(2), n.marks];
  const pieces = N.pieces(), pieceOf = new Map(); pieces.forEach((g, i) => g.forEach(w => pieceOf.set(w, i)));
  for (const w of N.ways.values()) { const A = N.along(w.id); o.ways.push({ id: w.id, area: w.area, cls: w.cls, name: w.name, nodes: w.nodes, dir: w.dir, ring: !!w.ring, bridge: !!w.bridge, tunnel: !!w.tunnel, priv: !!w.priv, lanes: w.lanes, speed: w.speed, level: w.level && w.level.n, tags: w.tags, len: A[A.length - 1], h: w.nodes.map((n, k) => +(N.heightAt(w.id, A[k]) || 0).toFixed(2)), g: w.nodes.map(n => { const q = N.nodes.get(n); return +window.__roads3.g.H(q.x, q.y).toFixed(2); }), half: R.half(w.id), piece: pieceOf.get(w.id), in: R.inside(N.nodes.get(w.nodes[0]).x, N.nodes.get(w.nodes[0]).y), drawn: R.R.has(w.id) }); }
  o.rules = [...N.rules.values()].map(r => ({ id: r.id, type: r.type })); const scc = N.reach(); o.scc = scc.map(g => g.length); o.sccNodes = scc.slice(1).map(g => [...g]);
  o.boxes = T.boxes.map(b => [+b.x.toFixed(1), +b.y.toFixed(1), +b.w.toFixed(1), +b.d.toFixed(1), +(b.a || 0).toFixed(3), b.mcd ? 'm' : b.lm ? 'l' : b.nb ? 'n:' + b.nb : '', b.h || 0]);
  o.places = Object.fromEntries(Object.entries(T.PLACES).map(([k, p]) => [k, { name: p.name, x: p.x, y: p.y, inMap: p.inMap }])); o.roads = T.roads.map(w => ({ t: w.t, name: w.name || '', p: w.p, rw: w.rw, bridge: !!w.bridge, way: w.r3 ? w.r3.way : 0 })); return o; });
fs.writeFileSync(out, JSON.stringify(r)); console.log('ways', r.ways.length, 'nodes', Object.keys(r.nodes).length, 'boxes', r.boxes.length, 'scc', r.scc.slice(0, 5), 'errs', g.errs.filter(e => !/ERR_FAILED/.test(e)).slice(0, 3)); process.exit(0);
