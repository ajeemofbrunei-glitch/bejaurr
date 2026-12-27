// The mosques of Tutong, Bangar, Muara, Sengkurong and Mulaut, and the running tracks in Bangar and Sengkurong. Loaded after places-town.js, whose tools it uses,
// when one of those places is switched on (PLACES_ON in index.html). The boxes that stop a car come from places/<town>.js; the minarets' own boxes are added here.
// Outlines are OpenStreetMap's. The first four mosques are modelled after photos on Wikimedia Commons, looked at only; Mulaut's still is a guess from the 2023 height picture.
// What is known and what is a guess for each: tools/places/TOWNS.md. Nothing here moves or changes a road.
window.BejTowns = (() => {
  const P = { on: [] };
  // c: middle of the town; everything else in metres east and south of it. ring: the outline, h: its height, model: its own model below,
  // minaret: where it stands and half its width; the game's own plain minaret for that mosque is then left out
  const T = {
    tutong: { c: [37750, -22250], keep: [[205, -245, 345, -85], [446, -62, 560, 60]],
      mosque: { model: 'tutong', ring: [[468.8, -45.5], [460.1, -22.1], [473, -17.3], [468.6, -5.5], [474.7, -3.3], [476.3, -7.5], [483.5, -4.8], [486.2, -12.1], [483.8, -13], [487.4, -22.7], [496.4, -19.4], [492, -7.5], [501.8, -3.9], [512.5, -32.7], [502.4, -36.4], [498.2, -25], [489.5, -28.3], [492.6, -36.7]], minaret: [437.5, 1.5, 1.5] } },
    bangar: { c: [83700, -11430], keep: [[-160, 38, -62, 128]], track: { x: -26, y: -37, w: 62, l: 108, a: 1.5 },
      mosque: { model: 'bangar', ring: [[-140.4, 90.4], [-103.7, 103.8], [-89.9, 66.5], [-126.6, 53.1]], minaret: [-142.5, 87, 1.5] } },
    muara: { c: [82850, -46720], keep: [],
      mosque: { model: 'muara', ring: [[-322, -147.1], [-315.3, -144.4], [-293.5, -197.2], [-318.7, -207.4], [-340.2, -155.5], [-333.1, -152.6], [-336.2, -145.3], [-324.7, -140.6]], minaret: [-281, -183, 1.4] } },
    sengkurong: { c: [58080, -31130], keep: [[84, -250, 176, -148]], track: { x: 132, y: -37, w: 60, l: 90, a: 1.38 },
      mosque: { model: 'sengkurong', ring: [[102, -210.8], [86.5, -171.7], [122.9, -157.5], [131.8, -180.1], [137.6, -177.8], [153.7, -218.3], [146.9, -220.9], [151.7, -232.9], [124.1, -243.6], [119.4, -231.7], [114.6, -233.6], [105.1, -209.6]], minaret: [141.5, -177, 1.7] } },
    mulaut: { c: [58650, -28800], keep: [],
      mosque: { ring: [[-109.6, 160.5], [-120.5, 188.2], [-96.9, 197.4], [-105.1, 218.2], [-91.1, 223.6], [-79, 193], [-70.6, 196.3], [-67.3, 187.9], [-75.7, 184.6], [-58.3, 140.3], [-71.8, 135.1], [-85.4, 169.9]], h: 6.4, roof: 0xb58b79,
        up: [{ x: -102.6, y: 178, w: 24, d: 27, a: .372, h: 9.4, rise: 2.4, top: .45, roof: 0xb58b79 }, { x: -102.6, y: 178, w: 11.5, d: 13, a: .372, h: 12.6, rise: 2.8, top: 0, roof: 0xb58b79 }] } },
  };
  P.names = Object.keys(T);
  const live = () => P.on.filter(k => T[k]).map(k => T[k]);
  const oval = (t, x, y) => { const c = Math.cos(t.a), s = Math.sin(t.a), dx = x - t.x, dy = y - t.y, u = dx * c + dy * s, v = -dx * s + dy * c; return Math.hypot(Math.max(0, Math.abs(u) - (t.l - t.w) / 2), v) < t.w / 2; };
  // no wild trees on the town field and the running tracks
  P.keep = (x, y) => live().some(t => { const u = x - t.c[0], v = y - t.c[1]; return t.keep.some(r => u > r[0] && u < r[2] && v > r[1] && v < r[3]) || !!t.track && oval(t.track, u, v); });
  P.join = N => { const old = N.paved, swap = N.swap; N.paved = (x, y) => old(x, y) || P.keep(x, y);
    // the minarets stop a car too
    N.swap = o => { swap(o); for (const t of live()) { const q = t.mosque && t.mosque.minaret; if (!q) continue; const [u, v, r] = q, x = t.c[0] + u, y = t.c[1] + v; if ([...o.segs.near(x, y, 2)].some(s => o.segDist(s, x, y).d < s.w / 2 + r)) continue; const b = { x, y, hw: r, hd: r, w: 2 * r, d: 2 * r, a: 0, c: 1, s: 0, nb: 'minaret' }; o.boxes.push(b); o.bgrid.add(b, x - r, y - r, x + r, y + r); } }; };
  // is this map point one of the mosques above whose minaret is drawn at its real place?
  P.minaret = (x, y) => live().some(t => t.mosque && t.mosque.minaret && Math.hypot(x - t.c[0] - t.mosque.ring[0][0], y - t.c[1] - t.mosque.ring[0][1]) < 90);

  // ---- the four mosques modelled after photos. K: the tools of places-town.js, m: the mosque's line above, base: the height of the ground there
  const models = K => { const { THREE, QP, TAU, at, add, geo, box, cyl, onion, hip, arcade, ringWall, pic, WHITE } = K, GOLDM = 0xb5812f, DARK = 0x2b3136, M = {};
    // a surface from rows of points (each row as long as the next), seen from outside
    const skin = (rows, c, x, y, z, m = 'flat', close = true) => { const o = []; for (let j = 0; j < rows.length - 1; j++) { const A = rows[j], B = rows[j + 1], n = A.length; for (let i = 0; i < (close ? n : n - 1); i++) { const k = (i + 1) % n; o.push(...A[i], ...A[k], ...B[k], ...A[i], ...B[k], ...B[i]); } } add(m, geo(o), c, x, y, z); };
    const circle = (r, y, n, f = () => 1, turn = 0) => Array.from({ length: n }, (_, i) => { const q = i / n * TAU + turn, k = r * f(i); return [Math.sin(q) * k, y, Math.cos(q) * k]; });
    const moon = (x, y, z, s) => { cyl(.05 * s, .09 * s, 1.1 * s, 0, x, y, z, 6, 'gold'); add('gold', new THREE.TorusGeometry(.42 * s, .09 * s, 6, 18, 5.1), 0, x, y + 1.5 * s, z, 0, 0, QP + .6); };
    // folded gold sheet, wider or narrower towards the top
    const folds = (r0, r1, h, n, x, y, z) => skin([circle(r0, 0, n * 2, i => i % 2 ? .87 : 1), circle(r1, h, n * 2, i => i % 2 ? .87 : 1)], 0, x, y, z, 'gold');
    // the slim minaret of Tutong and Bangar: a round shaft of upright ribs, a folded gold balcony, the loudspeakers, and a tall folded gold cone
    const ribbed = (h, r, rib, gap, x = 0, z = 0) => { const y1 = h * .6; cyl(r * .86, r * .86, h * .72, DARK, x, 0, z, 14); for (let i = 0; i < 16; i++) { const q = i / 16 * TAU; box(.26, h * .72, .3, i % 2 ? gap : rib, x + Math.sin(q) * r, 0, z + Math.cos(q) * r, q); } for (let y = 2.4; y < h * .7; y += 3.2) cyl(r * .97, r * .97, .22, rib, x, y, z, 16); cyl(r + .5, r + .6, .5, WHITE, x, 0, z, 16);
      folds(r * 1.6, r * 1.8, h * .085, 14, x, y1 - h * .085, z); cyl(r * 1.55, r * 1.55, .1, DARK, x, y1 - .3, z, 16); for (let i = 0; i < 4; i++) { const q = i * QP + .4; add('solid', new THREE.ConeGeometry(.42, .9, 10, 1, true), 0x8d9296, x + Math.sin(q) * (r + .8), y1 + h * .035, z + Math.cos(q) * (r + .8), -QP, 0, 0); }
      folds(r * 1.12, r * 1.45, h * .05, 12, x, h * .67, z); folds(r * 1.45, r * .9, h * .13, 12, x, h * .72, z); folds(r * .9, r * .16, h * .13, 12, x, h * .85, z); add('gold', new THREE.SphereGeometry(r * .24, 10, 8), 0, x, h * .985, z); cyl(.04, .08, 1.3, 0, x, h * .99, z, 6, 'gold'); };
    // an open gold dome on eight legs: pointed arches are cut out of its lower edge, with dark glass behind them
    const petals = (r, h, x, y, z) => { const N = 8, S = 6, rows = [], R = 9; for (let j = 0; j <= R; j++) { const row = []; for (let i = 0; i < N * S; i++) { const t = i % S / S, low = .46 * Math.pow(1 - Math.abs(2 * t - 1), .62), v = low + (1 - low) * j / R, q = i / (N * S) * TAU, k = Math.cos(Math.PI / N) / Math.cos((t - .5) * TAU / N); row.push([Math.sin(q) * r * Math.sqrt(Math.max(0, 1 - v * v * .998)) * (k * .5 + .5), h * v, Math.cos(q) * r * Math.sqrt(Math.max(0, 1 - v * v * .998)) * (k * .5 + .5)]); } rows.push(row); }
      skin(rows, GOLDM, x, y, z); const o = []; for (let i = 0; i <= 8; i++) o.push(new THREE.Vector2(r * .9 * Math.sqrt(1 - (i / 8 * .7) ** 2), h * i / 8 * .7)); add('solid', new THREE.LatheGeometry(o, 24), DARK, x, y - .2, z); moon(x, y + h, z, 1); };
    // a square tent roof with folds: it comes down to a ridge at each corner and over a small gable in the middle of each side, with a gutter between them
    const tent = (w, eave, up, top, r, c, x, z) => { const a = w / 2, out = [], inn = []; for (let s = 0; s < 4; s++) { const q = s * QP, C = Math.cos(q), S = Math.sin(q), P2 = (u, v, y) => [u * C + v * S, y, -u * S + v * C]; for (const [u, y] of [[-a, eave], [-a * .52, eave], [0, eave + up], [a * .52, eave]]) out.push(P2(u, a, y)); }
      for (const p of out) { const l = Math.hypot(p[0], p[2]); inn.push([p[0] / l * r, top - (Math.abs(Math.abs(p[0] / a) - .52) < .01 || Math.abs(Math.abs(p[2] / a) - .52) < .01 ? .5 : 0), p[2] / l * r]); } skin([out, inn], c, x, 0, z); skin([out.map(p => [p[0] * .8, p[1] - 1.1, p[2] * .8]), out.map(p => [p[0], p[1] - .5, p[2]])], 0xf0eee6, x, 0, z); skin([out.map(p => [p[0], p[1] - .5, p[2]]), out], 0xf0eee6, x, 0, z); };

    // Hassanal Bolkiah Mosque, Tutong: orange roofs, a wide gold dome, a blue and white saw-tooth band under the roof, white wide arches, the blue and orange minaret by the gate
    M.tutong = (m, g) => { const OR = 0xa03f17, W = 0xf1efe8, wing = (x, y, w, d, h, up, sides) => { at(x, y, .354, g); box(w + 1.6, .3, d + 1.6, W, 0, h - .3, 0); hip(w + 2.6, d + 2.6, up, OR, 0, h + .62, 0, .25); box(w + 2.4, .66, d + 2.4, W, 0, h, 0);
        const saw = (c, w1, h1) => { c.fillStyle = '#26408f'; c.fillRect(0, 0, w1, h1); c.fillStyle = '#f4f3ee'; const n = Math.round(w1 / h1 / 1.1), s = w1 / n; for (let i = 0; i < n; i++) { c.beginPath(); c.moveTo(i * s, 0); c.lineTo((i + .5) * s, h1 * .85); c.lineTo((i + 1) * s, 0); c.fill(); } };
        if (sides & 1) pic(w + 2.4, .66, saw, 0, h, d / 2 + 1.23, 0, 24); if (sides & 2) pic(w + 2.4, .66, saw, 0, h, -d / 2 - 1.23, Math.PI, 24); if (sides & 4) pic(d + 2.4, .66, saw, w / 2 + 1.23, h, 0, QP, 24); if (sides & 8) pic(d + 2.4, .66, saw, -w / 2 - 1.23, h, 0, -QP, 24); };
      at(0, 0, 0, g); ringWall(m.ring, -1.5, 5, W, 0xb9b3a6); arches(m, 3.9, 4.4);
      wing(476.4, -29.3, 23, 23, 5.6, 2.9, 15); at(476.4, -29.3, .354, g); cyl(6.6, 7.4, 1.5, OR, 0, 7.6, 0, 32); skin([[6.35, 0], [6.8, .45], [7.02, 1.1], [7, 1.7], [6.6, 2.4], [5.7, 3.1], [4.4, 3.8], [3, 4.5], [1.7, 5.2], [.8, 5.9], [.3, 6.6], [.12, 7.2]].map(([r, y]) => circle(r, y, 44)), 0, 0, 8.7, 0, 'gold'); add('gold', new THREE.SphereGeometry(.3, 10, 8), 0, 0, 16.2, 0); moon(0, 16.2, 0, 1.9);
      wing(502.2, -20.3, 10.6, 30.4, 4.7, 1.9, 15); wing(477.4, -11.2, 14, 13, 4.7, 1.6, 9);
      at(m.minaret[0], m.minaret[1], 0); ribbed(26, 1.25, 0xc9793f, 0x24398a); };

    // Utama Mohammad Salleh Mosque, Bangar: one low mustard-brown hall with a deep flat edge, flat pointed arches with green panels between the posts, a small gold dome in the middle of the flat roof
    M.bangar = (m, g) => { const BR = 0x67572a, ED = 0x51451f; at(-115.1, 78.4, .35, g); box(38.6, 9, 38.2, BR, 0, -1.6, 0); box(40.6, 1.7, 40.2, ED, 0, 6.1, 0); box(40.9, .25, 40.5, 0x786837, 0, 7.75, 0); box(39.4, .1, 39, 0x8f8c82, 0, 7.98, 0);
      const wall = (c, w, h) => { const n = 7, s = w / n; c.fillStyle = '#6f5f30'; c.fillRect(0, 0, w, h); for (let i = 0; i < n; i++) { const x0 = (i + .07) * s, x1 = (i + .93) * s, mid = (x0 + x1) / 2, top = h * .1, sh = h * .27; c.save(); c.beginPath(); c.moveTo(x0, h); c.lineTo(x0, sh); c.lineTo(mid, top); c.lineTo(x1, sh); c.lineTo(x1, h); c.clip(); const open = i === 0 || i === n - 1; c.fillStyle = '#31383a'; c.fillRect(x0, 0, x1 - x0, h); c.fillStyle = open ? '#59605c' : '#1f7d70'; if (open) for (let q = 0; q < 5; q++) c.fillRect(x0 + (q + .1) * (x1 - x0) / 5, h * .42, (x1 - x0) / 5 * .8, h * .3); else c.fillRect(x0, h * .33, x1 - x0, h * .67); if (open) { c.fillStyle = '#6f5f30'; c.fillRect(x0, h * .78, x1 - x0, h * .22); } c.strokeStyle = '#86753f'; c.lineWidth = 3; for (const f of [1 / 3, 2 / 3]) { c.beginPath(); c.moveTo(x0 + (x1 - x0) * f, 0); c.lineTo(x0 + (x1 - x0) * f, h * .33); c.stroke(); } c.restore(); c.strokeStyle = '#86753f'; c.lineWidth = 4; c.beginPath(); c.moveTo(x0, sh); c.lineTo(mid, top); c.lineTo(x1, sh); c.stroke(); } };
      pic(38.6, 6.1, wall, 0, 0, 19.17, 0, 24); pic(38.6, 6.1, wall, 0, 0, -19.17, Math.PI, 24); pic(38.2, 6.1, wall, 19.37, 0, 0, QP, 24); pic(38.2, 6.1, wall, -19.37, 0, 0, -QP, 24);
      for (let i = 0; i <= 7; i++) { const f = i / 7 - .5; for (const s of [-1, 1]) { box(.5, 7, .7, 0x786837, f * 38.4, -.9, s * 19.4); box(.7, 7, .5, 0x786837, s * 19.6, -.9, f * 38); } }
      cyl(4, 4.2, .5, BR, 0, 8, 0, 24); skin(Array.from({ length: 9 }, (_, j) => { const t = j / 8, k = t < .25 ? .93 + .07 * Math.sin(t / .25 * QP) : Math.pow(Math.cos((t - .25) / .75 * QP), .9) * (1 - .12 * Math.sin((t - .25) / .75 * Math.PI)); return circle(Math.max(.04, 3.8 * k), 3.7 * t, 48, i => i % 2 ? .955 : 1); }), 0, 0, 8.4, 0, 'gold'); cyl(.05, .3, 1.4, 0, 0, 12, 0, 8, 'gold'); add('gold', new THREE.SphereGeometry(.3, 10, 8), 0, 0, 13.1, 0); cyl(.02, .16, 3.6, 0, 0, 13.3, 0, 8, 'gold');
      at(m.minaret[0], m.minaret[1], 0); ribbed(26, 1.25, 0x7d6b45, 0x8d7a52); };

    // Setia Ali Mosque, Muara: a white folded roof that rises from six arches on each side to one point, low cream wings behind it, and a round white minaret with a gold cone
    M.muara = (m, g) => { const W = 0xeceae2, CR = 0xe9e0bf, RF = 0xdfe2e2; at(-311, -190, .384, g); const A = 13.7, n = 6, top = 11, o = [], rim = [];
      for (let s = 0; s < 4; s++) { const q = s * QP, C = Math.cos(q), S = Math.sin(q), R2 = (u, v, y) => [u * C + v * S, y, -u * S + v * C], e = 2 * A / n, X = [0, top, 0];
        for (let i = 0; i < n; i++) { const c = -A + (i + .5) * e, arc = Array.from({ length: 9 }, (_, j) => { const t = j / 4 - 1; return [c + t * e / 2, 3.1 + 1.9 * Math.sqrt(Math.max(0, 1 - t * t))]; });
          for (let j = 0; j < 8; j++) { const a = R2(arc[j][0], A, arc[j][1]), b = R2(arc[j + 1][0], A, arc[j + 1][1]), a1 = R2(arc[j][0], A + .02, arc[j][1] - .32), b1 = R2(arc[j + 1][0], A + .02, arc[j + 1][1] - .32); o.push(...a, ...b, ...X); rim.push(...a1, ...b1, ...b, ...a1, ...b, ...a); } }
        for (let i = 0; i <= n; i++) { const [x, , z] = R2(-A + i * e, A - .2, 0); box(.42, 4.2, .42, W, x, -1, z, q); if (i < n) { const [x1, , z1] = R2(-A + (i + .5) * e, A - .3, 0); box(e - .4, .16, .16, W, x1, 1, z1, q); } } }
      add('flat', geo(o), RF); add('flat', geo(rim), W); moon(0, top - .2, 0, 1.3); box(22.4, 5.6, 22.4, CR, 0, -1.2, 0); for (let s = 0; s < 4; s++) for (let i = 0; i < 5; i++) { const q = s * QP, u = (i - 2) * 4.4, C = Math.cos(q), S = Math.sin(q); box(3, 1.9, .16, DARK, u * C + 11.24 * S, 1.6, -u * S + 11.24 * C, q); }
      box(26.6, 5.4, 29, CR, 0, -1, 28.2); box(27.2, .5, 29.6, W, 0, 4.3, 28.2); hip(17, 17, 3.6, RF, 0, 4.8, 29, 0); box(17.4, .4, 17.4, W, 0, 4.6, 29); for (const s of [-1, 1]) for (let i = 0; i < 6; i++) box(.14, 1.3, 2.6, DARK, s * 13.34, 1.8, 16.6 + i * 4.6); box(12.2, 4.8, 7.4, CR, 2.6, -1, 45.7); box(12.8, .4, 8, W, 2.6, 3.8, 45.7);
      at(m.minaret[0], m.minaret[1], 0); cyl(1.2, 1.35, 11.4, W, 0, -.6, 0, 20); cyl(2, 1.25, .8, W, 0, 10.6, 0, 20); cyl(2.1, 2.1, .8, W, 0, 11.4, 0, 20); cyl(1.9, 1.9, .05, 0xb9b9b2, 0, 12.2, 0, 20); for (let i = 0; i < 4; i++) { const q = i * QP + .5; add('solid', new THREE.ConeGeometry(.42, .9, 10, 1, true), 0xb8bbbd, Math.sin(q) * 2.2, 12.7, Math.cos(q) * 2.2, -QP, 0, 0); }
      cyl(1.05, 1.1, 4.6, W, 0, 12, 0, 20); cyl(1.45, 1.05, 1, W, 0, 16.4, 0, 20); for (let i = 0; i < 12; i++) { const q = i / 12 * TAU; box(.12, .8, .1, DARK, Math.sin(q) * 1.28, 16.45, Math.cos(q) * 1.28, q); } cyl(1.35, 1.35, 1.1, 0, 0, 17.4, 0, 20, 'gold'); cyl(1.95, 1.75, .45, 0, 0, 18.4, 0, 20, 'gold'); for (let i = 0; i < 12; i++) { const q = i / 12 * TAU; cyl(.02, .3, .5, W, Math.sin(q) * 1.75, 18.8, Math.cos(q) * 1.75, 4); } cyl(.12, .85, 3.9, 0, 0, 18.8, 0, 8, 'gold'); cyl(.02, .05, 1, 0, 0, 22.6, 0, 6, 'gold'); };

    // Sultan Sharif Ali Mosque, Sengkurong: a folded olive roof over the big hall and a green one behind it, each under an open gold dome with pointed arches, and an eight-sided white minaret
    M.sengkurong = (m, g) => { const W = 0xf0eee6; at(0, 0, 0, g); ringWall(m.ring, -1.5, 4.3, W, 0x59605c); const r = m.ring, n = r.length; for (let i = 0; i < n; i++) { const [ax, ay] = r[i], [bx, by] = r[(i + 1) % n], l = Math.hypot(bx - ax, by - ay); if (l < 4) continue; box(l + 1.6, .3, 1.6, 0x4a4f4c, (ax + bx) / 2, 4.1, (ay + by) / 2, -Math.atan2(by - ay, bx - ax)); }
      windows(m, 1.1, 1.9, 2.8, 4.4);
      const hall = (x, y, w, e, up, top, r1, c, dh, pts) => { at(x, y, .37, g); box(w - 3.4, e - 3.6, w - 3.4, W, 0, 3.9, 0); tent(w, e, up, top, r1 * .96, c, 0, 0); for (let s = 0; s < 4; s++) for (const f of pts) { const q = s * QP, a = (w - 3.4) / 2 + .06, u = f * w; box(.8, 1.3, .14, DARK, u * Math.cos(q) + a * Math.sin(q), e - 2.2, -u * Math.sin(q) + a * Math.cos(q), q); } petals(r1, dh, 0, top - .5, 0); };
      hall(112.5, -187, 36, 6.9, 1.9, 12.4, 7.2, 0x68661f, 7.2, [-.34, -.3, -.12, -.06, .06, .12, .3, .34]); hall(133.5, -227.5, 25, 5.6, 1.2, 10, 5.8, 0x1c5a45, 5.8, [-.3, 0, .3]);
      at(m.minaret[0], m.minaret[1], .37); const H8 = Math.PI / 8, oct = (r0, r1, h, c, y, k = 'flat') => skin([circle(r0, 0, 8, undefined, H8), circle(r1, h, 8, undefined, H8)], c, 0, y, 0, k); oct(1.75, 1.35, 17.5, W, -.5); for (let i = 0; i < 4; i++) for (let j = 0; j < 8; j++) { const q = i * QP, y = 3 + j * 1.75, d = (1.75 - .4 * (y + 1) / 17.5) * Math.cos(H8); box(.42, 1.3, .12, DARK, Math.sin(q) * d, y, Math.cos(q) * d, q); }
      oct(1.35, 2.15, 1, W, 17); oct(2.15, 2.15, .9, W, 18); oct(1.2, 1.2, 2.6, 0x8a9096, 18.6); for (let i = 0; i < 8; i++) { const q = i * TAU / 8 + H8; box(.42, 2.6, .42, W, Math.sin(q) * 1.9, 18.8, Math.cos(q) * 1.9, q); } oct(2.1, 2.1, .7, W, 21.2); oct(2.35, 2.35, .16, DARK, 21.9); for (let i = 0; i < 8; i++) { const q = i * TAU / 8; add('arch', new THREE.PlaneGeometry(1.45, 2.4).toNonIndexed(), 0xffffff, Math.sin(q) * 1.93, 20.1, Math.cos(q) * 1.93, 0, q); }
      skin([circle(1.75, 0, 8, undefined, H8), circle(1.8, .7, 8, undefined, H8), circle(1.45, 2, 8, undefined, H8), circle(.8, 3.3, 8, undefined, H8), circle(.05, 4.3, 8, undefined, H8)], GOLDM, 0, 22, 0); moon(0, 26.1, 0, 1); };

    // along every wall of an outline: white arches, or dark windows
    const walls = (m, f) => { const r = m.ring, n = r.length; let turn = 0; r.forEach(([x, y], i) => { const [u, v] = r[(i + 1) % n]; turn += x * v - u * y; }); r.forEach(([ax, ay], i) => { const [bx, by] = r[(i + 1) % n], l = Math.hypot(bx - ax, by - ay), k = turn > 0 ? 1 : -1, nx = (by - ay) / l * k, ny = -(bx - ax) / l * k; if (l > 4) f(ax, ay, bx, by, l, nx, ny, Math.atan2(nx, ny)); }); };
    const arches = (m, h, bay) => walls(m, (ax, ay, bx, by, l, nx, ny, q) => arcade(l - .8, h, (ax + bx) / 2 + nx * .07, .1, (ay + by) / 2 + ny * .07, q, bay));
    const windows = (m, y, h, w, bay) => walls(m, (ax, ay, bx, by, l, nx, ny, q) => { const n = Math.floor(l / bay); for (let i = 0; i < n; i++) { const f = (i + .5) / n; box(w, h, .14, DARK, ax + (bx - ax) * f + nx * .03, y, ay + (by - ay) * f + ny * .03, q); } });
    return M; };

  P.draw = ctx => { const t0 = performance.now(); for (const t of live()) { const K = window.BejTown.kit(ctx, ...t.c), { H, segs, segDist } = ctx, { at, add, geo, box, cyl, onion, hip, arcade, arcades, ringWall, done, WHITE, CREAM, SHADE } = K;
    const m = t.mosque; if (m && m.model) { const hs = m.ring.map(([x, y]) => H(t.c[0] + x, t.c[1] + y)); models({ ...K, THREE: ctx.THREE })[m.model](m, hs.reduce((a, b) => a + b) / hs.length); done(m.ring[0][0], m.ring[0][1]); }
    if (m && !m.model) { const r = m.ring, n = r.length, hs = r.map(([x, y]) => H(t.c[0] + x, t.c[1] + y)), g = hs.reduce((a, b) => a + b) / n, lo = Math.min(...hs) - g;
      let turn = 0; r.forEach(([x, y], i) => { const [u, v] = r[(i + 1) % n]; turn += x * v - u * y; });
      at(0, 0, 0, g); ringWall(r, lo - 1, m.h, CREAM, m.roof);
      // arches along every wall, a pale edge under the roof, and the ends of the beams where the mosque is known for them
      r.forEach(([ax, ay], i) => { const [bx, by] = r[(i + 1) % n], l = Math.hypot(bx - ax, by - ay), k = turn > 0 ? 1 : -1, nx = (by - ay) / l * k, ny = -(bx - ax) / l * k, mx = (ax + bx) / 2, my = (ay + by) / 2, q = -Math.atan2(by - ay, bx - ax);
        box(l + .8, .6, .8, WHITE, mx, m.h - .3, my, q); if (l > 5) arcade(l - 1, m.h * .74, mx + nx * .07, .15, my + ny * .07, Math.atan2(nx, ny));
        if (m.beams) for (let j = 0, c = Math.floor(l / 2.6); j < c; j++) { const f = (j + .5) / c; box(.45, .5, 1.5, WHITE, ax + (bx - ax) * f + nx * .8, m.h - .95, ay + (by - ay) * f + ny * .8, Math.atan2(nx, ny)); } });
      for (const u of m.up) { at(u.x, u.y, u.a, g); const y0 = m.h - .6, high = u.h - y0; box(u.w, high, u.d, CREAM, 0, y0, 0); if (high > 2.6) arcades(u.w, high * .7, u.d, 0, y0 + high * .12, 0, 2.6); box(u.w + 1.4, .45, u.d + 1.4, WHITE, 0, u.h, 0); hip(u.w + 1.4, u.d + 1.4, u.rise, u.roof, 0, u.h + .45, 0, u.top);
        if (u.beams) for (const s of [-1, 1]) for (let i = 0; i < 9; i++) { const f = (i - 4) * 2.5; box(.4, .5, 1.5, WHITE, f, u.h - .5, s * (u.d / 2 + .7)); box(1.5, .5, .4, WHITE, s * (u.w / 2 + .7), u.h - .5, f); }
        if (u.dome) { const y = u.h + u.rise; cyl(u.dome[0] * .9, u.dome[0] * .95, 1.4, WHITE, 0, y - .5, 0, 24); onion(u.dome[0], u.dome[1], 0xffffff, 0, y + .8, 0, 'gold', 28); } }
      done(r[0][0], r[0][1]); }
    // a running track: a red ring 6 m wide round a lawn, laid on the ground in short pieces, never on a road
    const k = t.track; if (k) { at(0, 0, 0, 0); const ring = q => { const o = [], w = k.w / 2 - q, s = (k.l - k.w) / 2, c = Math.cos(k.a), d = Math.sin(k.a), put = (u, v) => o.push([k.x + u * c - v * d, k.y + u * d + v * c]); for (let i = 0; i <= 16; i++) { const f = -Math.PI / 2 + i / 16 * Math.PI; put(s + Math.cos(f) * w, Math.sin(f) * w); } for (let i = 1; i < 6; i++) put(s - i / 6 * 2 * s, w); for (let i = 0; i <= 16; i++) { const f = Math.PI / 2 + i / 16 * Math.PI; put(-s + Math.cos(f) * w, Math.sin(f) * w); } for (let i = 1; i < 6; i++) put(-s + i / 6 * 2 * s, -w); return o; };
      const up = .1, pt = ([x, y]) => [x, H(t.c[0] + x, t.c[1] + y) + up, y], clear = ([x, y]) => ![...segs.near(t.c[0] + x, t.c[1] + y, 1)].some(s => segDist(s, t.c[0] + x, t.c[1] + y).d < s.w / 2 + 1), band = (A, B, col) => { const o = []; for (let i = 0; i < A.length; i++) { const j = (i + 1) % A.length; if (![A[i], A[j], B[i], B[j]].every(clear)) continue; const a = pt(A[i]), b = pt(A[j]), c = pt(B[i]), d = pt(B[j]); o.push(...a, ...c, ...b, ...b, ...c, ...d); } if (o.length) add('ground', geo(o), col); };
      const qs = [0, 3, 6]; for (let i = 0; i < 2; i++) band(ring(qs[i]), ring(qs[i + 1]), 0xa5503f); for (const q of [.1, 1.9, 3.8, 5.8]) { const A = ring(q), B = ring(q + .12); at(0, 0, 0, .02); band(A, B, 0xe8ded4); } at(0, 0, 0, 0); let q = 6; while (q < k.w / 2 - .5) { const e = Math.min(k.w / 2 - .01, q + 5); band(ring(q), ring(e), 0x6f8a4a); q = e; } done(k.x, k.y); } }
    P.ms = Math.round(performance.now() - t0); };
  return P;
})();
