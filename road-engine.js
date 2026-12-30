// Bejaurr Stage 3 road engine. Phase 2: the road graph. Phase 3: levels and heights, turn rules, junctions, roundabouts, lanes and speed limits.
// Phase 4: routes, and keeping a car on its own road and level (map matching).
// roads3-game.js connects it to the game, and only when an area's switch is on.
// Two roads are joined only when OpenStreetMap gives them the same point (node id). Nothing is joined because it is near.
// What the map doesn't say stays null. What the engine works out by itself is marked with how: 'derived' or 'estimate'.
// Works in the page (window.BejRoads) and in Node (require), so the tests run the same code as the game.
(function (root, make) { if (typeof module === 'object' && module.exports) module.exports = make(); else root.BejRoads = make(); })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  const ease = () => { if (globalThis.BEJ_EASE) globalThis.BEJ_EASE(); }; // Safari's clean-up while the map is made, see index.html
  const n36 = s => parseInt(s, 36), intOr = s => /^-?\d+$/.test(s) ? +s : null; // blank or odd values stay null: never filled in

  // one area file (window.BEJ_TOPO.<area>) as plain objects
  function decode(T) {
    if (!T || T.v !== 1) throw new Error('unknown road file version');
    const nodes = [], ways = [], rules = []; let id = 0, x = 0, y = 0;
    for (const l of T.nodes.split('\n')) { const [a, b, c, m] = l.split(','); id += n36(a); x += n36(b); y += n36(c); nodes.push({ id, x: x / 10, y: y / 10, marks: m || '' }); }
    id = 0;
    for (const l of T.ways.split('\n')) { ease();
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

  // one area's heights (window.BEJ_HEIGHTS.<area>): road surface above the ground along each road that leaves it. They are estimates; the file says how each was made
  function decodeHeights(H) {
    if (!H || H.v !== 1) throw new Error('unknown heights file version');
    const roads = new Map(), crossings = [];
    for (const l of H.roads.split('\n')) { if (!l) continue; /* an area without bridges */ const [i, p] = l.split('|'), s = [], h = []; for (const q of p.split(' ')) { const [a, b] = q.split(':'); s.push(a / 10); h.push(b / 100); } roads.set(+i, { s, h }); }
    if (H.crossings) for (const l of H.crossings.split('\n')) { const [a, as, b, bs, g, sign] = l.split('|'); crossings.push({ over: +a, overAt: as / 10, under: +b, underAt: bs / 10, least: g / 100, sign: sign ? +sign : null }); }
    return { area: H.area, roads, crossings, given: H.given || [] };
  }

  // a point of a road. Nine in ten only give a road its shape: one road, no turns. Those keep no lists of their own (a third of the graph's memory); ways then makes its list when it is asked for
  const NONE = Object.freeze([]);
  class Point { constructor(n) { this.id = n.id; this.x = n.x; this.y = n.y; this.marks = n.marks; this.way = 0; this.at = 0; this.list = null; this.out = NONE; this.in = NONE; this.joint = false; }
    get ways() { return this.list || (this.way ? [{ way: this.way, at: this.at }] : []); }
    add(way, at) { if (this.list) this.list.push({ way, at }); else if (this.way) this.list = [{ way: this.way, at: this.at }, { way, at }]; else { this.way = way; this.at = at; } }
    link(k, i) { if (this[k] === NONE) this[k] = [i]; else this[k].push(i); } }

  // the graph of one or more areas. Areas meet at the points they share, by id, so nothing has to be matched by distance.
  function build(files, heights = []) {
    const N = new Map(), W = new Map(), R = new Map();
    for (const f of files) {
      for (const n of f.nodes) if (!N.has(n.id)) N.set(n.id, new Point(n));
      for (const w of f.ways) if (!W.has(w.id)) W.set(w.id, { ...w, level: levelOf(w) });
      for (const r of f.rules) if (!R.has(r.id)) R.set(r.id, r);
    }
    // small moves where the map draws two roads closer together than they are wide, and names that short pieces lack (data-nudge.js)
    const G = globalThis; if (G.BEJ_NUDGE) { let id = 0; for (const q of G.BEJ_NUDGE.split(' ')) { const [a, dx, dy] = q.split(','), p = N.get(id += n36(a)); if (p) { p.x += dx / 10; p.y += dy / 10; } } G.BEJ_NUDGE = null; }
    for (const k in G.BEJ_ROADFIX || {}) { const w = W.get(+k), f = G.BEJ_ROADFIX[k]; if (w) { w.name = w.name || f[0]; w.cls = f[1] || w.cls; } }
    for (const w of W.values()) w.nodes.forEach((n, k) => N.get(n).add(w.id, k));
    // a point is a joint when a road ends there or when it carries more than one road (or one road twice)
    const joint = n => n.ways.length > 1 || n.ways.some(q => { const w = W.get(q.way); return q.at === 0 || q.at === w.nodes.length - 1; });
    for (const n of N.values()) n.joint = joint(n);
    const links = []; // one per direction a car may take between two joints
    for (const w of W.values()) { ease(); let a = 0; const L = w.nodes.length;
      for (let k = 1; k < L; k++) { if (!N.get(w.nodes[k]).joint) continue; let len = 0;
        for (let i = a + 1; i <= k; i++) { const p = N.get(w.nodes[i - 1]), q = N.get(w.nodes[i]); len += Math.hypot(q.x - p.x, q.y - p.y); }
        for (const d of [1, -1]) { if (w.dir && w.dir !== d) continue; const l = { i: links.length, way: w.id, dir: d, a: w.nodes[d > 0 ? a : k], b: w.nodes[d > 0 ? k : a], from: d > 0 ? a : k, to: d > 0 ? k : a, len }; links.push(l); N.get(l.a).link('out', l.i); N.get(l.b).link('in', l.i); }
        a = k; } }
    return new Net(N, W, R, links, heights);
  }

  class Net {
    constructor(nodes, ways, rules, links, heights) { this.nodes = nodes; this.ways = ways; this.rules = rules; this.links = links; this.H = new Map(); this.crossings = [];
      for (const h of heights) { for (const [k, v] of h.roads) this.H.set(k, v); this.crossings.push(...h.crossings); } this.hasHeights = heights.length > 0;
      this.setRules(); this.setRings(); }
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

    // ---- levels and heights ----
    along(way) { const w = this.ways.get(way); if (!w.at) { w.at = [0]; for (let k = 1; k < w.nodes.length; k++) { const p = this.nodes.get(w.nodes[k - 1]), q = this.nodes.get(w.nodes[k]); w.at.push(w.at[k - 1] + Math.hypot(q.x - p.x, q.y - p.y)); } } return w.at; } // how far along its road each point is (metres)
    heightAt(way, s) { if (!this.hasHeights) return null; const p = this.H.get(way); if (!p) return 0; const S = p.s, h = p.h; let a = 0, b = S.length - 1; if (s <= S[0]) return h[0]; if (s >= S[b]) return h[b]; while (b - a > 1) { const m = (a + b) >> 1; if (S[m] <= s) a = m; else b = m; } return h[a] + (h[b] - h[a]) * (s - S[a]) / ((S[b] - S[a]) || 1); } // metres above the ground; null when no heights are loaded
    height(l, d) { const A = this.along(l.way); return this.heightAt(l.way, A[l.from] + l.dir * d); } // d metres after the start of a link
    slope(l, d, e = 4) { const a = Math.max(0, d - e), b = Math.min(l.len, d + e); return b > a && this.hasHeights ? (this.height(l, b) - this.height(l, a)) / (b - a) : this.hasHeights ? 0 : null; }
    kind(way, s) { const w = this.ways.get(way), h = this.heightAt(way, s); if (w.bridge) return 'bridge'; if (w.tunnel) return 'tunnel'; return h === null ? null : h > .05 ? 'ramp' : h < -.05 ? 'cutting' : 'ground'; }

    // ---- turns ----
    aim(l, end) { const P = this.points(l), q = end ? P.slice().reverse() : P; let k = 1, d = Math.hypot(q[1].x - q[0].x, q[1].y - q[0].y); while (d < 12 && k < q.length - 1) { k++; d = Math.hypot(q[k].x - q[0].x, q[k].y - q[0].y); } const s = end ? -1 : 1; return [s * (q[k].x - q[0].x), s * (q[k].y - q[0].y)]; } // the way a link points where it starts or ends, over about 12 m
    angle(a, b) { const u = this.aim(a, true), v = this.aim(b, false); return Math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1]) * 180 / Math.PI; } // degrees from link a to link b, left is minus and right is plus (y runs south)
    back(l) { return this.nodes.get(l.b).out.find(i => { const m = this.links[i]; return m.way === l.way && m.dir === -l.dir && m.from === l.to && m.to === l.from; }); } // the same stretch the other way, if it may be driven
    // turn rules (restriction relations) as links: ban and only for rules at one point, chain for rules that run over a road in between
    setRules() {
      this.ban = new Map(); this.only = new Map(); this.chains = []; this.chainAt = new Map(); this.ruleUse = new Map(); const L = this.links, by = new Map(), add = (m, k, v) => m.has(k) ? m.get(k).add(v) : m.set(k, new Set([v]));
      for (const l of L) by.has(l.way) ? by.get(l.way).push(l) : by.set(l.way, [l]);
      const side = (r, a, list) => { if (list.length < 2) return list; const t = r.type, g = list.map(b => ({ b, d: this.angle(L[a], L[b]) })); // the road carries on both ways past the point: the rule's own word says which
        const f = t.endsWith('left_turn') || t === 'only_left' ? q => q.d < 0 : t.endsWith('right_turn') || t === 'only_right' ? q => q.d > 0 : null; if (f) return g.filter(f).map(q => q.b); g.sort((p, q) => Math.abs(p.d) - Math.abs(q.d)); return [t.includes('u_turn') ? g[g.length - 1].b : g[0].b]; };
      for (const r of this.rules.values()) {
        const use = { ban: [], only: [], chains: [], note: '' }; this.ruleUse.set(r.id, use);
        if (!/^(no|only)_/.test(r.type)) { use.note = 'not a ban'; continue; }
        if (/\b(motorcar|motor_vehicle|vehicle)\b/.test(r.except || '')) { use.note = 'not for cars'; continue; }
        if ([...r.from, ...r.to, ...r.via.filter(v => v.kind === 'way').map(v => v.id)].some(w => !this.ways.has(w))) { use.note = 'needs a road of the next area'; continue; }
        const no = r.type.startsWith('no_');
        for (const f of r.from) for (const t of r.to) {
          if (r.via.length === 1 && r.via[0].kind === 'node') { const n = this.nodes.get(r.via[0].id); if (!n) continue;
            for (const a of n.in) { if (L[a].way !== f) continue; const to = f === t ? [this.back(L[a])].filter(b => b !== undefined) : side(r, a, n.out.filter(b => L[b].way === t)); for (const b of to) { add(no ? this.ban : this.only, a, b); use[no ? 'ban' : 'only'].push([a, b]); } if (!no && !to.length) { this.only.has(a) || this.only.set(a, new Set()); } } }
          else { // from one road, over the roads in between, to the last road: every stretch in order
            let S = []; const v = r.via.map(q => q.id), w1 = new Set(this.ways.get(v[0]).nodes); for (const l of by.get(f) || []) if (w1.has(l.b)) S.push([l.i]);
            v.forEach((w, k) => { const nx = new Set(this.ways.get(k + 1 < v.length ? v[k + 1] : t).nodes), o = []; for (const c of S) { const st = L[c[c.length - 1]].b; for (const d of [1, -1]) { let at = st, q = c, g = 0; while (g++ < 200) { const m = this.nodes.get(at).out.find(i => L[i].way === w && L[i].dir === d); if (m === undefined || q.includes(m)) break; q = q.concat(m); at = L[m].b; if (nx.has(at)) { o.push(q); break; } } } } S = o; });
            for (const c of S) for (const b of side(r, c[c.length - 1], this.nodes.get(L[c[c.length - 1]].b).out.filter(i => L[i].way === t && i !== this.back(L[c[c.length - 1]])))) { const q = c.concat(b), id = this.chains.length; this.chains.push({ rule: r.id, no, path: q }); add(this.chainAt, q[0], id); use.chains.push(id); } } }
        if (!use.ban.length && !use.only.length && !use.chains.length) use.note = 'its turn can\'t be driven anyway'; } }
    // where a car may go from the end of a link. state remembers a rule that began on an earlier road; pass back the state that came with the last move
    moves(i, state = '') {
      const L = this.links, l = L[i], back = this.back(l), ban = this.ban.get(i), only = this.only.get(i), on = state ? state.split(' ').map(s => s.split('.').map(Number)) : [], out = [];
      const stop = b => (ban && ban.has(b)) || (only && !only.has(b)) || on.some(([c, k]) => { const C = this.chains[c]; return k === C.path.length - 2 && (C.path[k + 1] === b) === C.no; });
      const next = b => { const o = []; for (const [c, k] of on) if (this.chains[c].path[k + 1] === b && k + 1 < this.chains[c].path.length - 1) o.push(c + '.' + (k + 1)); for (const c of this.chainAt.get(i) || []) if (this.chains[c].path[1] === b) o.push(c + '.1'); return [...new Set(o)].sort().join(' '); };
      for (const b of this.nodes.get(l.b).out) if (b !== back && this.open(L[b]) && !stop(b)) out.push({ link: b, state: next(b), turn: this.angle(l, L[b]) });
      if (!out.length && back !== undefined && !stop(back)) out.push({ link: back, state: next(back), turn: 180 }); // turning round on the spot: only where there is no other way on. The engine's own rule, not the map's
      return out; }
    // is this list of links a drive that obeys every one-way road and turn rule?
    legal(path) { let st = ''; for (let k = 1; k < path.length; k++) { const m = this.moves(path[k - 1], st).find(q => q.link === path[k]); if (!m) return { ok: false, at: k, why: this.links[path[k - 1]].b !== this.links[path[k]].a ? 'not joined' : 'turn not allowed' }; st = m.state; } return { ok: true }; }
    static turnName(d) { const a = Math.abs(d), s = d < 0 ? 'left' : 'right'; return a < 25 ? 'straight' : a < 50 ? 'slight ' + s : a < 135 ? s : a < 165 ? 'sharp ' + s : 'u-turn'; }

    // ---- routes (Phase 4) ----
    // how much a stretch counts when choosing a way: its length, less on faster roads. The pace is only for planning; it is not a speed limit and is never shown as one
    static pace(cls) { return { motorway: 27.8, trunk: 27.8, primary: 19.4, secondary: 16.7, tertiary: 13.9, unclassified: 11.1, residential: 11.1, living_street: 8 }[cls.replace('_link', '')] * (cls.endsWith('_link') ? .75 : 1); }
    weight(l) { if (l.w === undefined) { const v = this.speed(l); l.w = l.len * Math.pow(27.8 / Math.min(27.8, v ? v / 3.6 : Net.pace(this.ways.get(l.way).cls)), 1.6); } return l.w; }
    // the cheapest legal drive. starts: [{ link, at, cost }], at = metres along the link. ends: [{ link, at, cost }]. The rules a car has begun to fall under travel with it, so a U-turn through a gap is refused too.
    // out (optional) lets a route run on over another road network: out.leave(link, gate) gives [{ place, cost }], out.step(place) gives [{ place, cost } or { link, at, cost }], out.end(place) gives the cost to finish there, or null
    route(starts, ends, out) {
      const L = this.links, D = new Map(), P = new Map(), heap = [], goal = new Map(); for (const e of ends) goal.has(e.link) ? goal.get(e.link).push(e) : goal.set(e.link, [e]);
      const push = (c, k, v, from) => { if (c >= (D.get(k) ?? Infinity)) return; D.set(k, c); P.set(k, { ...v, from }); heap.push([c, k]); let i = heap.length - 1; while (i > 0) { const p = (i - 1) >> 1; if (heap[p][0] <= heap[i][0]) break; [heap[p], heap[i]] = [heap[i], heap[p]]; i = p; } };
      const pop = () => { const t = heap[0], e = heap.pop(); if (heap.length) { heap[0] = e; let i = 0; for (;;) { let m = 2 * i + 1; if (m >= heap.length) break; if (m + 1 < heap.length && heap[m + 1][0] < heap[m][0]) m++; if (heap[i][0] <= heap[m][0]) break; [heap[i], heap[m]] = [heap[m], heap[i]]; i = m; } } return t; };
      const key = (i, st) => st ? i + '|' + st : i, rate = l => this.weight(l) / (l.len || 1), into = (c, i, st, from) => push(c, key(i, st), { link: i, state: st, at: 0 }, from), stop = v => { const g = L[v.link].gates; return g && g.find(q => q.out && q.at >= v.at - .01); }; let best = null; const finish = (c, k, e) => { if (!best || c < best.c) best = { c, k, e }; };
      for (const s of starts) { if (s.place !== undefined) { push(s.cost || 0, 'p' + s.place, { place: s.place }, null); continue; } push(s.cost || 0, 's' + s.link, { link: s.link, state: '', at: s.at || 0 }, null); }
      while (heap.length) { const [c, k] = pop(), v = P.get(k); if (c > D.get(k)) continue; if (best && c >= best.c) break;
        if (v.place !== undefined) { const f = out.end(v.place); if (f !== null) finish(c + f, k, { place: v.place }); for (const n of out.step(v.place)) n.link !== undefined ? push(c + n.cost, 'g' + n.link, { link: n.link, state: '', at: n.at || 0 }, k) : push(c + n.cost, 'p' + n.place, { place: n.place }, k); continue; }
        const l = L[v.link], r = rate(l), q = stop(v), end = q ? q.at : l.len; for (const e of goal.get(v.link) || []) if (e.at >= v.at - .01 && e.at <= end + .01) finish(c + (e.at - v.at) * r + (e.cost || 0), k, e);
        const c2 = c + (end - v.at) * r; if (q) { if (out) for (const n of out.leave(v.link, q.g)) push(c2 + n.cost, 'p' + n.place, { place: n.place, gate: q.g }, k); continue; } // the road runs over the edge here
        for (const m of this.moves(v.link, v.state)) { if (L[m.link].gone) continue; const a = Math.abs(m.turn); into(c2 + (a > 165 ? 260 : a > 120 ? 90 : a > 45 ? 25 : 0), m.link, m.state, k); }
        }
      if (!best) return null; const steps = []; for (let k = best.k; k !== null; k = P.get(k).from) steps.push(P.get(k)); steps.reverse(); return { cost: best.c, steps, end: best.e }; }

    // ---- the edge of the area ----
    // keep only the roads inside a shape: inside(x, y) says what is in, skip(road) leaves a whole road out, far(x0, y0, x1, y1) may say that a box is clear of the edge. Where a road runs over the edge there is a gate: the point where another road network takes over.
    // dir = +1 when the road leaves the shape there going the way its points run, -1 when it comes in
    // whole(road) = this road counts as inside from end to end, wherever it runs; where it ends without meeting another road of the map there is a gate
    clip(inside, skip, far, whole) { this.gates = []; this.grid = null;
      for (const w of this.ways.values()) { w.in = []; if (skip && skip(w)) continue; const A = this.along(w.id), P = w.nodes.map(n => this.nodes.get(n));
        if (whole && whole(w)) { const L = A[A.length - 1], r = [0, L]; for (const e of [0, 1]) { const n = P[e ? P.length - 1 : 0]; if (this.arms(n.id) > 1) continue; r[e] = e ? L - .05 : .05; this.gates.push({ id: this.gates.length, way: w.id, s: r[e], x: n.x, y: n.y, dir: e ? 1 : -1, whole: true }); } w.in.push(r); continue; }
        let was = inside(P[0].x, P[0].y), from = 0;
        if (far && far(Math.min(...P.map(q => q.x)), Math.min(...P.map(q => q.y)), Math.max(...P.map(q => q.x)), Math.max(...P.map(q => q.y)))) { if (was) w.in.push([0, A[A.length - 1]]); continue; }
        for (let k = 1; k < P.length; k++) { const a = P[k - 1], b = P[k], d = A[k] - A[k - 1], n = Math.max(1, Math.ceil(d / 4)), at = t => [a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t];
          for (let j = 1; j <= n; j++) { if (inside(...at(j / n)) === was) continue; let lo = (j - 1) / n, hi = j / n; for (let q = 0; q < 24; q++) { const m = (lo + hi) / 2; if (inside(...at(m)) === was) lo = m; else hi = m; }
            const s = A[k - 1] + d * hi, [x, y] = at(hi); this.gates.push({ id: this.gates.length, way: w.id, s, x, y, dir: was ? 1 : -1 }); if (was) w.in.push([from, s]); else from = s; was = !was; } }
        if (was) w.in.push([from, A[A.length - 1]]); }
      const by = new Map(); for (const g of this.gates) by.has(g.way) ? by.get(g.way).push(g) : by.set(g.way, [g]);
      for (const l of this.links) { const A = this.along(l.way), a = A[l.from], b = A[l.to], w = this.ways.get(l.way), m = (a + b) / 2; l.gates = (by.get(l.way) || []).filter(g => (g.s - a) * (g.s - b) < 0).map(g => ({ g, at: Math.abs(g.s - a), out: g.dir === l.dir })).sort((p, q) => p.at - q.at); l.gone = !l.gates.length && !w.in.some(r => m >= r[0] && m <= r[1]); } }
    covers(way, s) { const w = this.ways.get(way); return !w.in || w.in.some(r => s >= r[0] - .01 && s <= r[1] + .01); }

    // ---- which road is the car on? (map matching) ----
    // every straight piece of road, sorted into 50 m squares. Kept as plain numbers in a few long lists: as half a million small things it took 40 MB in Safari, and iPhones closed the game
    segs() { if (this.grid) return this.grid; const F = [], W = [], each = f => { for (let q = 0; q < W.length; q++) { const o = q * 6, ax = F[o], ay = F[o + 1], bx = F[o + 2], by = F[o + 3]; for (let x = Math.floor((Math.min(ax, bx) - 12) / 50); x <= Math.floor((Math.max(ax, bx) + 12) / 50); x++) for (let y = Math.floor((Math.min(ay, by) - 12) / 50); y <= Math.floor((Math.max(ay, by) + 12) / 50); y++) f(x * 100003 + y, q); } };
      for (const w of this.ways.values()) { ease(); const A = this.along(w.id); for (let k = 1; k < w.nodes.length; k++) for (const r of w.in || [[0, Infinity]]) { const s0 = Math.max(A[k - 1], r[0]), s1 = Math.min(A[k], r[1]); if (s1 - s0 < 1e-6) continue; const p = this.nodes.get(w.nodes[k - 1]), q = this.nodes.get(w.nodes[k]), d = A[k] - A[k - 1];
        F.push(p.x + (q.x - p.x) * (s0 - A[k - 1]) / d, p.y + (q.y - p.y) * (s0 - A[k - 1]) / d, p.x + (q.x - p.x) * (s1 - A[k - 1]) / d, p.y + (q.y - p.y) * (s1 - A[k - 1]) / d, s0, s1 - s0); W.push(w); } }
      // where each square's list begins: a table that is looked up by the square's number. T: number, first place, how many
      let n = 0, k0 = null, size = 1024; { const seen = new Set(); each(key => { n++; if (key !== k0) seen.add(k0 = key); }); while (size < seen.size * 1.4) size *= 2; } const T = new Int32Array(size * 3), mask = size - 1, slot = key => { let h = Math.imul(key, 0x9E3779B1) >>> 8 & mask; while (T[h * 3 + 2] && T[h * 3] !== key) h = h + 1 & mask; return h * 3; };
      each(key => { const t = slot(key); T[t] = key; T[t + 2]++; }); let at = 0; for (let t = 0; t < T.length; t += 3) { T[t + 1] = at; at += T[t + 2]; } const L = new Int32Array(n), put = new Int32Array(size); each((key, q) => { const t = slot(key); L[T[t + 1] + put[t / 3]++] = q; });
      return this.grid = { F: new Float64Array(F), W, L, T, slot }; }
    // the roads near a point, one answer for each: where on it, how far off, which way it runs, and its height there
    near(x, y, max = 12) { ease(); const best = new Map(), { F, W, L, T, slot } = this.segs(), R = Math.max(0, max - 12); for (let i = Math.floor((x - R) / 50); i <= Math.floor((x + R) / 50); i++) for (let j = Math.floor((y - R) / 50); j <= Math.floor((y + R) / 50); j++) { const c = slot(i * 100003 + j); for (let z = T[c + 1], e = z + T[c + 2]; z < e; z++) { const q = L[z], o = q * 6, ax = F[o], ay = F[o + 1], dx = F[o + 2] - ax, dy = F[o + 3] - ay, t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy || 1))), px = ax + dx * t, py = ay + dy * t, d = Math.hypot(x - px, y - py); if (d > max) continue; const id = W[q].id, b = best.get(id); if (!b || d < b.d) best.set(id, { way: id, s: F[o + 4] + t * F[o + 5], d, px, py, h: Math.atan2(dy, dx) }); } }
      for (const b of best.values()) { b.z = this.heightAt(b.way, b.s) || 0; if (this.flat) b.z = this.flat(b.way, b.s, x, y, b.z); } return [...best.values()]; }
    // follow a car: was = the last answer (or null). A road on another level, or one that the last road doesn't lead to, has to be much nearer to win
    match(was, x, y, h, max = 12) { let best = null; const ch = Math.cos(h), sh = Math.sin(h), last = was && this.ways.get(was.way), moved = was ? Math.hypot(x - was.x, y - was.y) : 1e9, near = moved < 60 ? was : null;
      for (const c of this.near(x, y, max)) { const w = this.ways.get(c.way), along = Math.cos(c.h) * ch + Math.sin(c.h) * sh; let k = c.d + (1 - Math.abs(along)) * 9; if (w.dir && along * w.dir < -.3) k += 6; if (w.priv) k += 2;
        if (near) { const dz = Math.abs(c.z - near.z); if (dz > 1.2 + moved * .15) k += 14 + dz; if (c.way !== was.way) k += last.nodes.some(n => this.nodes.get(n).ways.some(q => q.way === c.way)) ? .8 : 3; } else k += Math.abs(c.z) * .4;
        if (!best || k < best.k) best = { ...c, k, dir: w.dir || (along >= 0 ? 1 : -1), x, y }; }
      return best; }

    // ---- junctions ----
    static rank(cls) { const k = ['residential', 'living_street', 'unclassified', 'tertiary', 'secondary', 'primary', 'trunk', 'motorway'].indexOf(cls.replace('_link', '')); return k <= 1 ? 0 : k - (cls.endsWith('_link') ? .5 : 0); }
    // what the map says stands at the end of a link: 's' lights, 'p' stop, 'g' give way; it can stand on the joint or up to 40 m before it
    control(l, d = 0) { const P = this.points(l); for (let k = P.length - 1; k >= 0; k--) { if (k < P.length - 1) d += Math.hypot(P[k + 1].x - P[k].x, P[k + 1].y - P[k].y); if (d > 40 || k === 0) break; for (const c of 'spg') if (P[k].marks.includes(c)) return c === 's' ? 'signals' : c === 'p' ? 'stop' : 'give way'; }
      if (d > 40 || this.arms(l.a) !== 2) return null; const back = this.back(l), f = this.nodes.get(l.a).in.filter(i => i !== back); return f.length === 1 ? this.control(this.links[f[0]], d) : null; } // the road is only cut here, not joined: look further back
    junction(id) {
      const n = this.nodes.get(id), L = this.links, W = this.ways, I = n.in.filter(i => this.open(L[i])), O = n.out.filter(i => this.open(L[i])), arms = this.arms(id), ring = this.ringAt.get(id), ringIn = I.filter(i => W.get(L[i].way).ring), side = I.filter(i => !ringIn.includes(i));
      const kind = ring ? 'roundabout' : arms <= 1 ? (n.marks.includes('o') ? 'next area' : 'end') : arms === 2 ? 'carries on' : n.marks.includes('m') ? 'mini roundabout' : arms === 3 && I.length === 2 && O.length === 1 ? 'merge' : arms === 3 && I.length === 1 && O.length === 2 ? 'split' : arms === 3 ? 'three-way' : arms === 4 ? 'crossroads' : 'many ways';
      const con = I.map(i => ({ link: i, control: this.control(L[i]) })), sig = con.some(c => c.control === 'signals'), sign = con.filter(c => c.control === 'stop' || c.control === 'give way').map(c => c.link);
      let how = null, giveWay = [];
      if (arms > 2 && I.length > 1) {
        if (sig) how = 'signals'; else if (ring) { how = 'roundabout'; giveWay = side; } else if (kind === 'mini roundabout') { how = 'mini roundabout'; giveWay = I.slice(); } else if (sign.length) { how = 'signs'; giveWay = sign; }
        else { how = 'derived'; const rk = i => Net.rank(W.get(L[i].way).cls), top = Math.max(...I.map(rk)); giveWay = I.filter(i => rk(i) < top); // the bigger road goes first; on equal roads, the one that ends here gives way
          if (!giveWay.length) giveWay = I.filter(i => { const w = W.get(L[i].way), k = L[i].to; return (k === 0 || k === w.nodes.length - 1) && !O.some(b => b !== this.back(L[i]) && Math.abs(this.angle(L[i], L[b])) < 30); }); if (giveWay.length === I.length) giveWay = []; } }
      return { id, kind, arms, in: I, out: O, control: con, how, giveWay }; }

    // ---- roundabouts ----
    setRings() { this.rings = []; this.ringAt = new Map(); const L = this.links, step = new Map(); for (const l of L) if (this.ways.get(l.way).ring) step.set(l.a, step.has(l.a) ? -1 : l.i);
      for (const [a, i] of step) { if (this.ringAt.has(a) || i < 0) continue; const loop = [i]; let n = L[i].b; while (n !== a && step.get(n) >= 0 && loop.length < 500) { loop.push(step.get(n)); n = L[loop[loop.length - 1]].b; } if (n !== a) continue; // not a closed circle: left out, and the tests report it
        let A = 0, len = 0; const P = loop.flatMap(q => this.points(L[q]).slice(1)); P.forEach((p, k) => { const q = P[(k + 1) % P.length]; A += p.x * q.y - q.x * p.y; len += Math.hypot(q.x - p.x, q.y - p.y); });
        const R = { id: this.rings.length, ways: [...new Set(loop.map(q => L[q].way))], loop, len, clockwise: A > 0, x: P.reduce((s, p) => s + p.x, 0) / P.length, y: P.reduce((s, p) => s + p.y, 0) / P.length }; this.rings.push(R); loop.forEach((q, k) => this.ringAt.set(L[q].a, { ring: R.id, k })); } }
    // the exits in the order a car passes them after coming in by a link, numbered from 1. The road it came by, when it can also leave there, is the last
    exits(i) { const L = this.links, l = L[i], at = this.ringAt.get(l.b), leave = n => this.nodes.get(n).out.filter(b => this.open(L[b]) && !this.ways.get(L[b].way).ring), out = [];
      if (!at) { if (!this.nodes.get(l.b).marks.includes('m')) return null; const back = this.back(l); // a mini roundabout is one point: the exits go round clockwise from the left
        const o = this.nodes.get(l.b).out.filter(b => b !== back && this.open(L[b])).map(b => ({ b, d: this.angle(l, L[b]) })).sort((p, q) => p.d - q.d).map(q => q.b); if (back !== undefined) o.push(back); return o.map((b, k) => ({ n: k + 1, link: b, path: [i, b] })); }
      const R = this.rings[at.ring], path = [i]; for (let k = 0; k < R.loop.length; k++) { const q = R.loop[(at.k + k) % R.loop.length]; path.push(q); for (const b of leave(L[q].b).sort((p, r) => this.angle(L[q], L[p]) - this.angle(L[q], L[r]))) out.push({ n: out.length + 1, link: b, path: path.concat(b) }); }
      return out; }

    // ---- lanes and speed limits: only what the map gives ----
    lanes(l) { const w = this.ways.get(l.way), g = w.tags, f = intOr(g[l.dir > 0 ? 'lanes:forward' : 'lanes:backward'] || ''), o = intOr(g[l.dir > 0 ? 'lanes:backward' : 'lanes:forward'] || '');
      if (w.dir) return { here: w.lanes, how: w.lanes === null ? null : 'map' }; if (f !== null) return { here: f, how: 'map' };
      if (w.lanes === null) return { here: null, how: null }; if (o !== null && w.lanes > o) return { here: w.lanes - o, how: 'map' };
      if (w.lanes === 1) return { here: 1, how: 'map', shared: true }; return w.lanes % 2 ? { here: null, how: null, both: w.lanes } : { here: w.lanes / 2, how: 'derived' }; } // an even total for both directions, shared out equally; an odd one can't be, so it stays blank
    arrows(l) { const w = this.ways.get(l.way), t = w.tags[w.dir ? 'turn:lanes' : l.dir > 0 ? 'turn:lanes:forward' : 'turn:lanes:backward'] || (w.dir ? w.tags['turn:lanes:' + (w.dir > 0 ? 'forward' : 'backward')] : undefined); if (t === undefined) return null; // painted arrows per lane, from the left
      const a = t.split('/').map(s => s.split(';').filter(q => q && q !== 'none')), n = this.lanes(l); return { lanes: a, fits: n.here === null || n.how === 'derived' ? null : n.here === a.length }; }
    speed(l) { const w = this.ways.get(l.way), v = intOr(w.tags[l.dir > 0 ? 'maxspeed:forward' : 'maxspeed:backward'] || ''); return v !== null ? v : w.speed; } // km/h, or null
  }
  return { version: 'phase4', decode, decodeHeights, build, load: (list, heights = []) => build(list.map(decode), heights.map(decodeHeights)), levelOf, turnName: Net.turnName, pace: Net.pace };
});
