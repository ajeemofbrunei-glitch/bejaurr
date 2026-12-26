// Bejaurr Stage 3 road engine, Phase 2: the road graph. It runs beside the game's own navigation and drives nothing yet.
// Two roads are joined only when OpenStreetMap gives them the same point (node id). Nothing is joined because it is near.
// Works in the page (window.BejRoads) and in Node (require), so the tests run the same code as the game.
(function (root, make) { if (typeof module === 'object' && module.exports) module.exports = make(); else root.BejRoads = make(); })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  const n36 = s => parseInt(s, 36), intOr = s => /^-?\d+$/.test(s) ? +s : null; // blank or odd values stay null: never filled in

  // one area file (window.BEJ_TOPO.<area>) as plain objects
  function decode(T) {
    if (!T || T.v !== 1) throw new Error('unknown road file version');
    const nodes = [], ways = [], rules = []; let id = 0, x = 0, y = 0;
    for (const l of T.nodes.split('\n')) { const [a, b, c, m] = l.split(','); id += n36(a); x += n36(b); y += n36(c); nodes.push({ id, x: x / 10, y: y / 10, marks: m || '' }); }
    id = 0;
    for (const l of T.ways.split('\n')) {
      const [a, c, nm, f, lanes, speed, layer, more, g] = l.split('|'); id += n36(a); let p = 0; const pts = g.split(' ').map(s => nodes[p += n36(s)].id), tags = {};
      if (more) for (const s of more.split(';;')) { const k = s.indexOf('='); tags[T.tags[+s.slice(0, k)]] = s.slice(k + 1); }
      ways.push({ id, area: T.area, cls: T.classes[+c], name: nm ? T.names[n36(nm)] : '', nodes: pts, dir: f.includes('1') ? 1 : f.includes('-') ? -1 : 0, ring: f.includes('r'), bridge: f.includes('b'), tunnel: f.includes('t'), priv: f.includes('p'),
        lanes: intOr(lanes), speed: intOr(speed), layer: intOr(layer), tags });
    }
    if (T.rules) for (const l of T.rules.split('\n')) { const [i, type, from, via, to, except, when] = l.split('|'); rules.push({ id: +i, type, from: from.split(' ').filter(Boolean).map(Number), via: via.split(' ').filter(Boolean).map(s => ({ kind: s[0] === 'n' ? 'node' : 'way', id: +s.slice(1) })), to: to.split(' ').filter(Boolean).map(Number), except, when }); }
    return { area: T.area, nodes, ways, rules };
  }

  // which storey a road is on. known = OpenStreetMap says it; otherwise it follows OpenStreetMap's own reading of bridge (+1) and tunnel (-1)
  const levelOf = w => w.layer !== null ? { n: w.layer, known: true } : w.bridge ? { n: 1, known: false } : w.tunnel ? { n: -1, known: false } : { n: 0, known: false };

  // the graph of one or more areas. Areas meet at the points they share, by id, so nothing has to be matched by distance.
  function build(files) {
    const N = new Map(), W = new Map(), R = new Map();
    for (const f of files) {
      for (const n of f.nodes) if (!N.has(n.id)) N.set(n.id, { id: n.id, x: n.x, y: n.y, marks: n.marks, ways: [], out: [], in: [] });
      for (const w of f.ways) if (!W.has(w.id)) W.set(w.id, { ...w, level: levelOf(w) });
      for (const r of f.rules) if (!R.has(r.id)) R.set(r.id, r);
    }
    for (const w of W.values()) w.nodes.forEach((n, k) => N.get(n).ways.push({ way: w.id, at: k }));
    // a point is a joint when a road ends there or when it carries more than one road (or one road twice)
    const joint = n => n.ways.length > 1 || n.ways.some(q => { const w = W.get(q.way); return q.at === 0 || q.at === w.nodes.length - 1; });
    for (const n of N.values()) n.joint = joint(n);
    const links = []; // one per direction a car may take between two joints
    for (const w of W.values()) { let a = 0; const L = w.nodes.length;
      for (let k = 1; k < L; k++) { if (!N.get(w.nodes[k]).joint) continue; let len = 0;
        for (let i = a + 1; i <= k; i++) { const p = N.get(w.nodes[i - 1]), q = N.get(w.nodes[i]); len += Math.hypot(q.x - p.x, q.y - p.y); }
        for (const d of [1, -1]) { if (w.dir && w.dir !== d) continue; const l = { i: links.length, way: w.id, dir: d, a: w.nodes[d > 0 ? a : k], b: w.nodes[d > 0 ? k : a], from: d > 0 ? a : k, to: d > 0 ? k : a, len }; links.push(l); N.get(l.a).out.push(l.i); N.get(l.b).in.push(l.i); }
        a = k; } }
    return new Net(N, W, R, links);
  }

  class Net {
    constructor(nodes, ways, rules, links) { this.nodes = nodes; this.ways = ways; this.rules = rules; this.links = links; }
    open(l) { return !this.ways.get(l.way).priv; } // private roads are kept in the file, but not used for driving
    waysAt(node) { return [...new Set(this.nodes.get(node).ways.map(q => q.way))]; }
    joined(a, b) { const s = new Set(this.ways.get(a).nodes); return this.ways.get(b).nodes.filter(n => s.has(n)); } // the shared points of two roads
    arms(node) { let k = 0; for (const q of this.nodes.get(node).ways) { const L = this.ways.get(q.way).nodes.length; k += (q.at > 0) + (q.at < L - 1); } return k; }
    points(l) { const w = this.ways.get(l.way), o = []; for (let k = l.from; k !== l.to + l.dir; k += l.dir) o.push(this.nodes.get(w.nodes[k])); return o; }
    // separate pieces: roads that touch each other, whatever the direction
    pieces() { const seen = new Set(), out = [];
      for (const w0 of this.ways.values()) { if (seen.has(w0.id)) continue; const q = [w0.id], g = []; seen.add(w0.id);
        while (q.length) { const w = this.ways.get(q.pop()); g.push(w.id); for (const n of w.nodes) for (const r of this.nodes.get(n).ways) if (!seen.has(r.way)) { seen.add(r.way); q.push(r.way); } }
        out.push(g); }
      return out.sort((a, b) => b.length - a.length); }
    // groups of joints that can all reach each other when every one-way road is obeyed (Tarjan, without recursion)
    reach() { const G = this.nodes, L = this.links, I = new Map(), low = new Map(), on = new Set(), st = [], out = []; let c = 0;
      for (const s of G.values()) { if (!s.joint || I.has(s.id)) continue; const call = [[s.id, 0]];
        while (call.length) { const f = call[call.length - 1], v = f[0];
          if (f[1] === 0) { I.set(v, c); low.set(v, c++); st.push(v); on.add(v); }
          const o = G.get(v).out; let down = false;
          while (f[1] < o.length) { const l = L[o[f[1]++]]; if (!this.open(l)) continue; if (!I.has(l.b)) { call.push([l.b, 0]); down = true; break; } if (on.has(l.b)) low.set(v, Math.min(low.get(v), I.get(l.b))); }
          if (down) continue; if (f[1] === 0) f[1] = 1;
          call.pop(); if (call.length) { const u = call[call.length - 1][0]; low.set(u, Math.min(low.get(u), low.get(v))); }
          if (low.get(v) === I.get(v)) { const g = []; let w; do { w = st.pop(); on.delete(w); g.push(w); } while (w !== v); out.push(g); } } }
      return out.sort((a, b) => b.length - a.length); }
    km(f) { let s = 0; for (const l of this.links) if ((l.dir > 0 || this.ways.get(l.way).dir) && (!f || f(this.ways.get(l.way)))) s += l.len; return s / 1000; }
    summary() { const W = [...this.ways.values()], J = [...this.nodes.values()].filter(n => n.joint); return { roads: W.length, points: this.nodes.size, km: +this.km().toFixed(1), joints: J.length, junctions: J.filter(n => this.arms(n.id) > 2).length, links: this.links.length, oneWay: W.filter(w => w.dir).length, bridges: W.filter(w => w.bridge).length, tunnels: W.filter(w => w.tunnel).length, rules: this.rules.size }; }
  }
  return { version: 'phase2', decode, build, load: list => build(list.map(decode)), levelOf };
});
