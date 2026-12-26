// The mosques of Tutong, Bangar, Muara, Sengkurong and Mulaut, and the running tracks in Bangar and Sengkurong. Loaded after places-town.js, whose tools it uses,
// when one of those places is switched on (PLACES_ON in index.html). The boxes that stop a car come from places/<town>.js.
// Outlines are OpenStreetMap's; the high part, its place and its height come from the 2023 height picture (Google Open Buildings 2.5D). Wall pattern, colours and dome shapes
// are guesses, because no photo could be used: see tools/places/TOWNS.md. Nothing here moves or changes a road.
window.BejTowns = (() => {
  const P = { on: [] };
  // c: middle of the town; everything else in metres east and south of it. ring: the outline, h: its height, up: the higher parts (a: turn, rise: roof height, top: 1 for a flat top),
  // poi: the game's own plain minaret nearby is left out, because the map shows where the real one stands
  const T = {
    tutong: { c: [37750, -22250], keep: [[205, -245, 345, -85]],
      mosque: { ring: [[468.8, -45.5], [460.1, -22.1], [473, -17.3], [468.6, -5.5], [474.7, -3.3], [476.3, -7.5], [483.5, -4.8], [486.2, -12.1], [483.8, -13], [487.4, -22.7], [496.4, -19.4], [492, -7.5], [501.8, -3.9], [512.5, -32.7], [502.4, -36.4], [498.2, -25], [489.5, -28.3], [492.6, -36.7]], h: 5, roof: 0xb9b3a6,
        up: [{ x: 476.4, y: -29.3, w: 23, d: 23, a: .354, h: 7.6, beams: 1, rise: 1.6, top: .45, roof: 0xd8d3c6, dome: [4.3, 5.2] }] } },
    bangar: { c: [83700, -11430], keep: [], track: { x: -26, y: -37, w: 62, l: 108, a: 1.5 },
      mosque: { ring: [[-140.4, 90.4], [-103.7, 103.8], [-89.9, 66.5], [-126.6, 53.1]], h: 7.6, beams: 1, roof: 0xb4b4ae, up: [{ x: -117, y: 71, w: 18, d: 18, a: .35, h: 10, beams: 0, rise: .5, top: .7, roof: 0xc2c2bc }] } },
    muara: { c: [82850, -46720], keep: [],
      mosque: { ring: [[-322, -147.1], [-315.3, -144.4], [-293.5, -197.2], [-318.7, -207.4], [-340.2, -155.5], [-333.1, -152.6], [-336.2, -145.3], [-324.7, -140.6]], h: 8, roof: 0xaaa89f, up: [{ x: -307.5, y: -189.2, w: 25, d: 27, a: .384, h: 10.6, rise: .6, top: .75, roof: 0xb9b7ae }], minaret: [-281, -183] } },
    sengkurong: { c: [58080, -31130], keep: [], track: { x: 132, y: -37, w: 60, l: 90, a: 1.38 },
      mosque: { ring: [[102, -210.8], [86.5, -171.7], [122.9, -157.5], [131.8, -180.1], [137.6, -177.8], [153.7, -218.3], [146.9, -220.9], [151.7, -232.9], [124.1, -243.6], [119.4, -231.7], [114.6, -233.6], [105.1, -209.6]], h: 5, roof: 0x9fa787,
        up: [{ x: 112.5, y: -187, w: 33, d: 34, a: .37, h: 9.6, rise: .8, top: .8, roof: 0x9fa787 }, { x: 133.5, y: -227.5, w: 25, d: 25, a: .37, h: 12, rise: 3, top: .4, roof: 0x9fa787, dome: [6.4, 8.4] }] } },
    mulaut: { c: [58650, -28800], keep: [],
      mosque: { ring: [[-109.6, 160.5], [-120.5, 188.2], [-96.9, 197.4], [-105.1, 218.2], [-91.1, 223.6], [-79, 193], [-70.6, 196.3], [-67.3, 187.9], [-75.7, 184.6], [-58.3, 140.3], [-71.8, 135.1], [-85.4, 169.9]], h: 6.4, roof: 0xb58b79,
        up: [{ x: -102.6, y: 178, w: 24, d: 27, a: .372, h: 9.4, rise: 2.4, top: .45, roof: 0xb58b79 }, { x: -102.6, y: 178, w: 11.5, d: 13, a: .372, h: 12.6, rise: 2.8, top: 0, roof: 0xb58b79 }] } },
  };
  P.names = Object.keys(T);
  const live = () => P.on.filter(k => T[k]).map(k => T[k]);
  const oval = (t, x, y) => { const c = Math.cos(t.a), s = Math.sin(t.a), dx = x - t.x, dy = y - t.y, u = dx * c + dy * s, v = -dx * s + dy * c; return Math.hypot(Math.max(0, Math.abs(u) - (t.l - t.w) / 2), v) < t.w / 2; };
  // no wild trees on the town field and the running tracks
  P.keep = (x, y) => live().some(t => { const u = x - t.c[0], v = y - t.c[1]; return t.keep.some(r => u > r[0] && u < r[2] && v > r[1] && v < r[3]) || !!t.track && oval(t.track, u, v); });
  P.join = N => { const old = N.paved; N.paved = (x, y) => old(x, y) || P.keep(x, y); };
  // is this map point one of the mosques above whose minaret is drawn at its real place?
  P.minaret = (x, y) => live().some(t => t.mosque && t.mosque.minaret && Math.hypot(x - t.c[0] - t.mosque.ring[0][0], y - t.c[1] - t.mosque.ring[0][1]) < 90);

  P.draw = ctx => { const t0 = performance.now(); for (const t of live()) { const K = window.BejTown.kit(ctx, ...t.c), { H, segs, segDist } = ctx, { at, add, geo, box, cyl, onion, hip, arcade, arcades, ringWall, done, WHITE, CREAM, SHADE } = K;
    const m = t.mosque; if (m) { const r = m.ring, n = r.length, hs = r.map(([x, y]) => H(t.c[0] + x, t.c[1] + y)), g = hs.reduce((a, b) => a + b) / n, lo = Math.min(...hs) - g;
      let turn = 0; r.forEach(([x, y], i) => { const [u, v] = r[(i + 1) % n]; turn += x * v - u * y; });
      at(0, 0, 0, g); ringWall(r, lo - 1, m.h, CREAM, m.roof);
      // arches along every wall, a pale edge under the roof, and the ends of the beams where the mosque is known for them
      r.forEach(([ax, ay], i) => { const [bx, by] = r[(i + 1) % n], l = Math.hypot(bx - ax, by - ay), k = turn > 0 ? 1 : -1, nx = (by - ay) / l * k, ny = -(bx - ax) / l * k, mx = (ax + bx) / 2, my = (ay + by) / 2, q = -Math.atan2(by - ay, bx - ax);
        box(l + .8, .6, .8, WHITE, mx, m.h - .3, my, q); if (l > 5) arcade(l - 1, m.h * .74, mx + nx * .07, .15, my + ny * .07, Math.atan2(nx, ny));
        if (m.beams) for (let j = 0, c = Math.floor(l / 2.6); j < c; j++) { const f = (j + .5) / c; box(.45, .5, 1.5, WHITE, ax + (bx - ax) * f + nx * .8, m.h - .95, ay + (by - ay) * f + ny * .8, Math.atan2(nx, ny)); } });
      for (const u of m.up) { at(u.x, u.y, u.a, g); const y0 = m.h - .6, high = u.h - y0; box(u.w, high, u.d, CREAM, 0, y0, 0); if (high > 2.6) arcades(u.w, high * .7, u.d, 0, y0 + high * .12, 0, 2.6); box(u.w + 1.4, .45, u.d + 1.4, WHITE, 0, u.h, 0); hip(u.w + 1.4, u.d + 1.4, u.rise, u.roof, 0, u.h + .45, 0, u.top);
        if (u.beams) for (const s of [-1, 1]) for (let i = 0; i < 9; i++) { const f = (i - 4) * 2.5; box(.4, .5, 1.5, WHITE, f, u.h - .5, s * (u.d / 2 + .7)); box(1.5, .5, .4, WHITE, s * (u.w / 2 + .7), u.h - .5, f); }
        if (u.dome) { const y = u.h + u.rise; cyl(u.dome[0] * .9, u.dome[0] * .95, 1.4, WHITE, 0, y - .5, 0, 24); onion(u.dome[0], u.dome[1], 0xffffff, 0, y + .8, 0, 'gold', 28); } }
      if (m.minaret) { const [x, y] = m.minaret; at(x, y, .384); box(4, 1.2, 4, SHADE, 0, -.6, 0); cyl(1.15, 1.4, 17, CREAM, 0, 0, 0, 8); cyl(2, 1.5, .9, WHITE, 0, 16.6, 0, 8); cyl(1, 1, 3.4, CREAM, 0, 17.4, 0, 8); cyl(1.6, 1.2, .5, WHITE, 0, 20.6, 0, 8); onion(1.35, 2.9, 0xffffff, 0, 21, 0, 'gold', 12); }
      done(r[0][0], r[0][1]); }
    // a running track: a red ring 6 m wide round a lawn, laid on the ground in short pieces, never on a road
    const k = t.track; if (k) { at(0, 0, 0, 0); const ring = q => { const o = [], w = k.w / 2 - q, s = (k.l - k.w) / 2, c = Math.cos(k.a), d = Math.sin(k.a), put = (u, v) => o.push([k.x + u * c - v * d, k.y + u * d + v * c]); for (let i = 0; i <= 16; i++) { const f = -Math.PI / 2 + i / 16 * Math.PI; put(s + Math.cos(f) * w, Math.sin(f) * w); } for (let i = 1; i < 6; i++) put(s - i / 6 * 2 * s, w); for (let i = 0; i <= 16; i++) { const f = Math.PI / 2 + i / 16 * Math.PI; put(-s + Math.cos(f) * w, Math.sin(f) * w); } for (let i = 1; i < 6; i++) put(-s + i / 6 * 2 * s, -w); return o; };
      const up = .1, pt = ([x, y]) => [x, H(t.c[0] + x, t.c[1] + y) + up, y], clear = ([x, y]) => ![...segs.near(t.c[0] + x, t.c[1] + y, 1)].some(s => segDist(s, t.c[0] + x, t.c[1] + y).d < s.w / 2 + 1), band = (A, B, col) => { const o = []; for (let i = 0; i < A.length; i++) { const j = (i + 1) % A.length; if (![A[i], A[j], B[i], B[j]].every(clear)) continue; const a = pt(A[i]), b = pt(A[j]), c = pt(B[i]), d = pt(B[j]); o.push(...a, ...c, ...b, ...b, ...c, ...d); } if (o.length) add('ground', geo(o), col); };
      const qs = [0, 3, 6]; for (let i = 0; i < 2; i++) band(ring(qs[i]), ring(qs[i + 1]), 0xa5503f); for (const q of [.1, 1.9, 3.8, 5.8]) { const A = ring(q), B = ring(q + .12); at(0, 0, 0, .02); band(A, B, 0xe8ded4); } at(0, 0, 0, 0); let q = 6; while (q < k.w / 2 - .5) { const e = Math.min(k.w / 2 - .01, q + 5); band(ring(q), ring(e), 0x6f8a4a); q = e; } done(k.x, k.y); } }
    P.ms = Math.round(performance.now() - t0); };
  return P;
})();
