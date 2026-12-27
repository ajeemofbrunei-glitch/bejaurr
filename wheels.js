// The cars' wheels: round tyres with a tread and a side wall, a rim design for each car, brakes behind it, and a second, smooth-spinning look for speed.
// All shapes and pictures are made here from numbers (no brand, no maker's design), so there is nothing to download but this file, and every wheel of every car shares one small picture.
// Why two looks: a screen shows 30 to 60 pictures a second. From about 30 km/h a rim turns so far between two pictures that its spokes seem to flicker, stand still or run backwards.
// So the spokes melt into what the eye sees on a real wheel, a soft disc with their average colour, before that happens. How early depends on the number of spokes and on how fast this phone draws.
// index.html calls make() when it builds a car and spin() on every picture.
window.BejWheels = (THREE, opt = {}) => {
  const TAU = Math.PI * 2, clamp = (x, a, b) => x < a ? a : x > b ? b : x, mix = (a, b, t) => a + (b - a) * t, smooth = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
  // ---------- one picture for all wheels: strips from top to bottom, 16 to the picture, repeating round the wheel ----------
  const ROWS = 16, S = 512, row = (r, f = .5) => 1 - (r + f) / ROWS, TREAD = [0, 4], WALL = [4, 5], M = { blur: 9, white: 10, alloy: 11, dark: 12, chrome: 13, black: 14, steel: 15 };
  const map = (() => { const c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d'), h = S / ROWS;
    // tread: four grooves all the way round, slanted cuts at the shoulders and short cuts between, a shade lighter where the road has worn it
    g.fillStyle = '#4b4a48'; g.fillRect(0, 0, S, h * 4); const T = h * 4; for (const [y, w] of [[.2, .035], [.4, .045], [.6, .045], [.8, .035]]) { g.fillStyle = '#1d1d1e'; g.fillRect(0, T * (y - w / 2), S, T * w); }
    g.strokeStyle = '#242425'; g.lineWidth = 5; for (let x = -32; x < S + 32; x += 32) { for (const [y0, y1, d] of [[0, .18, 14], [.82, 1, -14]]) { g.beginPath(); g.moveTo(x + 8, T * y0); g.lineTo(x + 8 + d, T * y1); g.stroke(); } g.lineWidth = 2.5; for (const [y0, y1, d] of [[.24, .37, 9], [.44, .56, -9], [.63, .76, 9]]) { g.beginPath(); g.moveTo(x + 20, T * y0); g.lineTo(x + 20 + d, T * y1); g.stroke(); } g.lineWidth = 5; }
    // side wall, from the shoulder to the rim: ribs, a smooth band with the size on it, the guard next to the rim
    const w0 = T, W = h * 5, ring = (y, hh, col) => { g.fillStyle = col; g.fillRect(0, w0 + W * y, S, W * hh); }; const l = g.createLinearGradient(0, w0, 0, w0 + W); l.addColorStop(0, '#454443'); l.addColorStop(.35, '#3b3b3b'); l.addColorStop(1, '#2f2f30'); g.fillStyle = l; g.fillRect(0, w0, S, W);
    for (let i = 0; i < 5; i++) ring(.06 + i * .035, .012, '#2b2b2c'); ring(.27, .014, '#5a5a5a'); ring(.76, .014, '#575757'); ring(.86, .05, '#232324');
    g.fillStyle = '#6a6a6a'; g.font = '700 ' + Math.round(W * .24) + 'px "Barlow Semi Condensed", Arial, sans-serif'; g.textBaseline = 'middle'; g.fillText('RADIAL', 26, w0 + W * .52); g.fillStyle = '#5c5c5c'; for (let i = 0; i < 14; i++) g.fillRect(300 + i * 12, w0 + W * .44, 4, W * .16);
    for (const [r, col] of [[M.blur, '#ffffff'], [M.white, '#e9e6dc'], [M.alloy, '#ffffff'], [M.dark, '#ffffff'], [M.chrome, '#ffffff'], [M.black, '#1b1b1c'], [M.steel, '#a9abad']]) { g.fillStyle = col; g.fillRect(0, r * h, S, h + 1); }
    const t = new THREE.CanvasTexture(c); t.wrapS = THREE.RepeatWrapping; t.encoding = THREE.sRGBEncoding; t.anisotropy = opt.aniso || 4; return t; })();
  // how rough (green) and how metallic (blue) each strip is
  const mr = (() => { const c = document.createElement('canvas'); c.width = 1; c.height = ROWS; const g = c.getContext('2d'); for (let r = 0; r < ROWS; r++) { const [ro, me] = r < 4 ? [.95, 0] : r < 9 ? [.8, 0] : { [M.blur]: [.55, .3], [M.white]: [.7, 0], [M.alloy]: [.34, .8], [M.dark]: [.42, .55], [M.chrome]: [.12, 1], [M.black]: [.9, 0], [M.steel]: [.38, .85] }[r]; g.fillStyle = `rgb(0,${Math.round(ro * 255)},${Math.round(me * 255)})`; g.fillRect(0, r, 1, 1); } const t = new THREE.CanvasTexture(c); t.magFilter = t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; return t; })();
  const mat = new THREE.MeshStandardMaterial({ map, roughnessMap: mr, metalnessMap: mr, metalness: 1, roughness: 1, vertexColors: true, envMapIntensity: 1.1 }); mat.name = 'wheel';

  // ---------- shapes ----------
  const bag = () => ({ P: [], N: [], U: [], C: [], I: [] });
  const vert = (b, p, n, u, v, c) => { b.P.push(p[0], p[1], p[2]); b.N.push(n[0], n[1], n[2]); b.U.push(u, v); b.C.push(c[0], c[1], c[2]); return b.P.length / 3 - 1; };
  const flat = (b, q, m, c) => { const [a, d, e] = q, x = [d[0] - a[0], d[1] - a[1], d[2] - a[2]], y = [e[0] - a[0], e[1] - a[1], e[2] - a[2]], n = [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]], l = Math.hypot(...n) || 1; n[0] /= l; n[1] /= l; n[2] /= l; const i = q.map(p => vert(b, p, n, .5, row(m), c)); for (let k = 2; k < i.length; k++) b.I.push(i[0], i[k - 1], i[k]); };
  // a shape turned round the axle. L: points [across, out from the axle, strip, colour, place in the strip], from the outer face inwards; sharp: corners kept hard
  function turned(b, L, seg, { sharp = false, rep = 1, tint, tyre = false } = {}) {
    const sg = tyre ? 1 : -1, nrm = (i, j) => { const dz = L[j][0] - L[i][0], dr = L[j][1] - L[i][1], l = (Math.hypot(dz, dr) || 1) * sg; return [dr / l, -dz / l]; }; // [across, out]; the tyre is drawn from the rim outwards, all else from the edge to the middle, so which side is the outside differs
    const put = (i, n) => { const [z, r, m, c, f] = L[i], v = typeof m === 'number' && f === undefined ? row(m) : f, o = b.P.length / 3; for (let s = 0; s <= seg; s++) { const a = s / seg * TAU, x = Math.cos(a), y = Math.sin(a), k = tint ? tint(s / seg, i) : 1; vert(b, [x * r, y * r, z], [x * n[1], y * n[1], n[0]], -s / seg * rep, v, [c[0] * k, c[1] * k, c[2] * k]); } return o; };
    const join = (o, q) => { for (let s = 0; s < seg; s++) sg > 0 ? b.I.push(o + s, q + s, o + s + 1, o + s + 1, q + s, q + s + 1) : b.I.push(o + s, o + s + 1, q + s, o + s + 1, q + s + 1, q + s); };
    if (sharp) { for (let i = 0; i + 1 < L.length; i++) { const n = nrm(i, i + 1); const a = put(i, n), c = put(i + 1, n); join(a, c); } return; }
    let last = -1; for (let i = 0; i < L.length; i++) { const a = nrm(Math.max(0, i - 1), Math.max(1, i)), c = nrm(Math.min(L.length - 2, i), Math.min(L.length - 1, i + 1)); let n = [a[0] + c[0], a[1] + c[1]]; const l = Math.hypot(...n) || 1; n = [n[0] / l, n[1] / l]; const o = put(i, n); if (last >= 0) join(last, o); last = o; }
  }
  const geo = b => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(b.P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(Int8Array.from(b.N, v => Math.round(clamp(v, -1, 1) * 127)), 3, true)); g.setAttribute('uv', new THREE.Float32BufferAttribute(b.U, 2)); g.setAttribute('color', new THREE.BufferAttribute(Uint8Array.from(b.C, v => Math.round(clamp(v, 0, 1) * 255)), 3, true)); g.setIndex(b.I); g.computeBoundingSphere(); return g; };

  // ---------- the designs. n: how often the pattern repeats round the wheel; rim: rim size against the tyre; face: how the spokes sit, from hub to edge ----------
  const c3 = h => { const f = v => { v /= 255; return v <= .04045 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }; return [f(h >> 16 & 255), f(h >> 8 & 255), f(h & 255)]; };
  const SILVER = c3(0xc9ccd0), GUN = c3(0x5b5f65), BLACK = c3(0x1a1b1d), CHROME = c3(0xe4e6e8), GOLD = c3(0xd2a23a), BRONZE = c3(0x8a6238), WHITE = c3(0xf2f2ee), INK = c3(0x232427), ONE = [1, 1, 1], HOLE = [.5, .5, .5];
  const D = {
    cap7: { n: 7, rim: .6, col: SILVER, m: M.alloy, hub: .34, wide: [.3, .42], deep: [.05, .1], cap: true },        // a plastic cover with seven slots
    star5: { n: 5, rim: .65, col: SILVER, m: M.alloy, hub: .24, wide: [.2, .3], deep: [.1, .03] },                   // five plain spokes
    twin5: { n: 5, rim: .66, col: SILVER, m: M.alloy, hub: .24, wide: [.1, .115], deep: [.12, .03], twin: [.1, .24] },  // five pairs
    multi10: { n: 10, rim: .67, col: SILVER, m: M.alloy, hub: .22, wide: [.085, .1], deep: [.12, .03] },
    blade: { n: 10, rim: .72, col: GUN, m: M.dark, hub: .2, wide: [.075, .085], deep: [.2, .03] },                   // thin and deep, for the quick ones
    six: { n: 6, rim: .6, col: SILVER, m: M.alloy, hub: .3, wide: [.2, .22], deep: [.08, .05], bolts: 6 },              // six strong spokes, for work
    beam: { n: 5, rim: .56, col: GUN, m: M.dark, hub: .3, wide: [.26, .34], deep: [.06, .05], bolts: 5, ring: true },
    square: { n: 5, rim: .66, col: BLACK, m: M.dark, hub: .24, wide: [.13, .1], deep: [.1, .03], twin: [.06, .22] },
    deep5: { n: 5, rim: .68, col: GUN, m: M.dark, hub: .2, wide: [.17, .13], deep: [.3, .16], lip: CHROME },
    rally: { n: 5, rim: .62, col: SILVER, m: M.alloy, hub: .4, wide: [.36, .4], deep: [.12, .16], lip: CHROME },        // slotted steel, bright ring
    dish: { n: 3, rim: .62, col: CHROME, m: M.chrome, dish: true, band: true },                                          // a full chrome cover, white band
    wire: { n: 24, rim: .66, col: CHROME, m: M.chrome, hub: .2, wide: [.03, .03], deep: [.02, .3], wire: true, band: true, lip: CHROME },
    // from the shop (mods.js); how big each one is against the tyre depends on the car it goes on
    rmulti: { n: 10, col: SILVER, m: M.alloy, hub: .22, wide: [.085, .1], deep: [.12, .03] },
    rfive: { n: 5, col: SILVER, m: M.alloy, hub: .24, wide: [.24, .3], deep: [.1, .03] },
    rmesh: { n: 10, col: SILVER, m: M.alloy, hub: .24, wide: [.055, .055], deep: [.1, .05], twin: [-.34, .52] },      // the arms cross each other
    rgold: { n: 10, col: GOLD, m: M.dark, hub: .24, wide: [.055, .055], deep: [.1, .05], twin: [-.34, .52], lip: CHROME },
    rturbo: { n: 16, col: WHITE, m: M.alloy, hub: .36, wide: [.12, .33], deep: [.02, .02] },                         // a fan: wide blades with narrow gaps
    rdish: { n: 5, col: SILVER, m: M.alloy, hub: .26, wide: [.24, .24], deep: [.27, .23], lip: CHROME },             // sits far back behind a wide bright edge
    rmag: { n: 5, col: GUN, m: M.dark, hub: .26, wide: [.17, .34], deep: [.05, .18], lip: CHROME },
    rwire: { n: 24, col: CHROME, m: M.chrome, hub: .2, wide: [.03, .03], deep: [.02, .3], wire: true, band: true, lip: CHROME },
    rwireg: { n: 24, col: GOLD, m: M.chrome, hub: .22, wide: [.03, .03], deep: [.02, .3], wire: true, band: true, lip: GOLD },
    rsix: { n: 6, col: INK, m: M.dark, hub: .32, wide: [.24, .26], deep: [.08, .05], bolts: 6 },
    rbead: { n: 8, col: BRONZE, m: M.dark, hub: .36, wide: [.16, .24], deep: [.1, .06], bolts: 6, ring: true },
    rsteel: { n: 8, col: WHITE, m: M.alloy, hub: .52, wide: [.3, .36], deep: [.06, .12], bolts: 6 }
  };
  const FOR = { Compact: 'cap7', Hatchback: 'twin5', MPV: 'multi10', Pickup: 'six', Sedan: 'multi10', 'Sports car': 'blade', Coupe: 'star5', SUV: 'twin5', 'Off-roader': 'beam', Wagon: 'star5', "Stinger '96": 'deep5', "Phoenix '93": 'star5', 'Muscle Classic': 'rally', "Cruiser '53": 'dish', "Lowrider '64": 'wire', 'Box 4x4': 'square' };

  function shapes(R, w, d, fine) {
    const h = w / 2, Rr = R * d.rim, t = R - Rr, seg = fine ? 48 : 20, lip = d.lip || d.col, W = f => 1 - (WALL[0] + f * WALL[1]) / ROWS, Tv = f => 1 - (TREAD[0] + f * TREAD[1]) / ROWS;
    const wall = s => (fine ? [[.8, 0, .98], [.92, .16, .84], [.99, .42, .56], [1, .62, .36], [.955, .84, .12], [.88, .955, .01]] : [[.82, 0, .98], [1, .5, .48], [.9, .94, .02]]).map(([z, r, f]) => [s * h * z, Rr + t * r, 0, ONE, W(f)]);
    const tread = [[.88, .955, 0], [.72, .99, .1], ...(fine ? [[.3, 1, .35], [-.3, 1, .65]] : []), [-.72, .99, .9], [-.88, .955, 1]].map(([z, r, f]) => [h * z, Rr + t * r, 0, ONE, Tv(f)]);
    const tyre = b => { const o = { rep: 4, tyre: true }; turned(b, wall(1), seg, o); turned(b, tread, seg, { tyre: true, rep: Math.max(4, Math.round(TAU * R / (w * 1.15))) }); if (fine) turned(b, wall(-1).reverse(), seg, o); // the other side, seen under the car and when steering
      if (d.band) turned(b, [[h * .94, Rr + t * .2, M.white, ONE], [h * 1.012, Rr + t * .5, M.white, ONE], [h * 1.01, Rr + t * .66, M.white, ONE]], seg, { tyre: true }); };
    // the rim: a bright edge, the inside of the barrel, and a dark back so that nothing shows through
    const edge = h * .86, r1 = Rr * .93, back = -h * .2;
    const barrel = b => { turned(b, [[h * .8, Rr * 1.005, d.m, lip], [edge, Rr * .995, d.m, lip], [edge, Rr * .955, d.m, lip], [edge - h * .1, r1, d.m, lip]], seg, { sharp: fine }); turned(b, [[edge - h * .1, r1, d.m, d.lip || GUN], [back, r1 * .95, d.m, GUN]], seg); turned(b, [[back, r1 * .96, M.black, HOLE], [back, .001, M.black, HOLE]], fine ? 24 : 10); };
    const face = f => edge - h * .06 - h * 2 * mix(d.deep ? d.deep[0] : 0, d.deep ? d.deep[1] : 0, f), th = h * .3, half = f => Rr * mix(...(d.wide || [0, 0]), f) / 2;
    const sharpB = bag(); tyre(sharpB); barrel(sharpB);
    if (d.dish) { const L = [[edge - h * .02, r1], [edge + h * .03, Rr * .84], [edge - h * .1, Rr * .72], [edge - h * .08, Rr * .5], [edge + h * .05, Rr * .36], [edge + h * .2, Rr * .22], [edge + h * .26, Rr * .1], [edge + h * .27, .001]]; turned(sharpB, L.map(p => [...p, M.chrome, CHROME]), fine ? 40 : 16);
      if (fine) for (let i = 0; i < 24; i++) { const a = i / 24 * TAU, c = Math.cos(a), s = Math.sin(a), q = (r, o, z) => [c * r - s * o, s * r + c * o, z]; flat(sharpB, [q(Rr * .54, -.006, edge - h * .06), q(Rr * .69, -.006, edge - h * .07), q(Rr * .69, .006, edge - h * .07), q(Rr * .54, .006, edge - h * .06)], M.dark, BLACK); } }
    else {
      const K = fine ? 4 : 1, hubR = Rr * d.hub, arms = d.wire ? [[-1, .55], [1, .55]] : d.twin ? [[-1, 0], [1, 0]] : [[0, 0]];
      for (let i = 0; i < d.n; i++) for (const [side, lean] of arms) { const a0 = i / d.n * TAU + Math.PI / 2; const ring = [];
        for (let k = 0; k <= K; k++) { const f = k / K, r = mix(hubR * .8, r1 * 1.0, f), hw = half(f), z = face(f) - (d.wire && side > 0 ? h * .12 : 0), off = d.twin ? side * Rr * mix(d.twin[0], d.twin[1], f) / 2 : 0, a = a0 + side * lean * f * .5, c = Math.cos(a), s = Math.sin(a), ch = Math.min(hw * .35, .008), q = (o, zz) => [c * r - s * (o + off), s * r + c * (o + off), zz]; ring.push(fine && !d.wire ? [q(-hw, z - th), q(-hw, z - ch), q(-hw + ch, z), q(hw - ch, z), q(hw, z - ch), q(hw, z - th)] : [q(-hw, z - th * (d.wire ? .1 : 1)), q(-hw, z), q(hw, z), q(hw, z - th * (d.wire ? .1 : 1))]); }
        for (let k = 0; k < K; k++) for (let e = 0; e + 1 < ring[0].length; e++) flat(sharpB, [ring[k][e], ring[k + 1][e], ring[k + 1][e + 1], ring[k][e + 1]], d.m, d.col); }
      const z0 = face(0) + h * .01, capC = d.m === M.dark ? GUN : d.col; turned(sharpB, [[z0 - th, hubR, d.m, d.col], [z0 - h * .03, hubR, d.m, d.col], [z0, hubR * .9, d.m, d.col], [z0, hubR * .42, d.m, d.col], [z0 + h * .05, hubR * .38, d.m, capC], [z0 + h * .055, .001, d.m, capC]], fine ? 24 : 8, { sharp: true });
      const nb = d.cap || d.wire ? 0 : d.bolts || 5; if (fine) for (let i = 0; i < nb; i++) { const a = (i + .5) / nb * TAU + Math.PI / 2, x = Math.cos(a) * hubR * .66, y = Math.sin(a) * hubR * .66, r = Rr * .034, e = [0, 1, 2, 3, 4, 5].map(k => [x + Math.cos(k / 6 * TAU) * r, y + Math.sin(k / 6 * TAU) * r]), zt = z0 + h * .045; flat(sharpB, e.map(p => [p[0], p[1], zt]), M.chrome, CHROME); e.forEach((p, k) => { const q = e[(k + 1) % 6]; flat(sharpB, [[p[0], p[1], zt], [p[0], p[1], z0], [q[0], q[1], z0], [q[0], q[1], zt]], M.chrome, SILVER); }); }
      if (d.ring && fine) for (let i = 0; i < 16; i++) { const a = i / 16 * TAU, x = Math.cos(a) * Rr * .97, y = Math.sin(a) * Rr * .97, r = Rr * .022, z = edge + h * .012; flat(sharpB, [0, 1, 2, 3, 4, 5].map(k => [x + Math.cos(k / 6 * TAU) * r, y + Math.sin(k / 6 * TAU) * r, z]), M.chrome, SILVER); }
    }
    // the look at speed: the same tyre with its pattern smoothed out, and the spokes as one soft disc in their average colour, with a few faint streaks that turn slowly enough to follow
    const blurB = bag(), up = 1.003, plain = L => L.map(([z, r, , c, v]) => [z * 1.004, r * up, 0, c, v]), grey = c3(0x3c3c3c).map(v => v * 1.0), rub = L => L.map(([z, r]) => [z * 1.004, r * up, M.white, grey]);
    const ty = { tyre: true }; turned(blurB, rub(wall(1)), seg, ty); turned(blurB, rub(tread), seg, ty); if (fine) turned(blurB, rub(wall(-1).reverse()), seg, ty); if (d.band) turned(blurB, [[h * .95, Rr + t * .2, M.white, ONE], [h * 1.02, Rr + t * .5, M.white, ONE], [h * 1.018, Rr + t * .66, M.white, ONE]], seg, ty);
    turned(blurB, [[h * .805, Rr * 1.008, d.m, lip], [edge * 1.004, Rr * .998, d.m, lip], [edge * 1.004, Rr * .95, d.m, lip]], seg);
    if (d.dish) turned(blurB, [[edge, r1], [edge + h * .035, Rr * .84], [edge - h * .09, Rr * .72], [edge - h * .07, Rr * .5], [edge + h * .06, Rr * .36], [edge + h * .21, Rr * .22], [edge + h * .27, Rr * .1], [edge + h * .28, .001]].map(p => [...p, M.chrome, CHROME]), fine ? 40 : 16);
    else { const L = [], N = fine ? 8 : 4, arms = d.twin || d.wire ? 2 : 1, dim = d.m === M.dark ? .8 : .5, lobes = d.n > 8 ? 5 : d.n; for (let k = N; k >= 0; k--) { const f = k / N, r = mix(Rr * d.hub * .96, Rr * .952, f), cov = clamp(d.n * arms * half(f) * 2 / (TAU * r), 0, 1) * (d.wire ? .9 : 1); L.push([face(f) + h * .012, r, M.blur, d.col.map(v => mix(.012, v * dim, cov))]); }
      turned(blurB, L, fine ? 60 : 20, { tint: u => 1 + (fine ? .3 : .22) * Math.cos(u * TAU * lobes) }); // a trace of the spokes, turning slowly enough to follow
      const z0 = face(0) + h * .013, hr = Rr * d.hub; turned(blurB, [[z0 - h * .03, hr * 1.02, d.m, d.col], [z0, hr * .93, d.m, d.col], [z0, hr * .42, d.m, d.col.map(v => v * .8)], [z0 + h * .05, hr * .38, d.m, d.m === M.dark ? GUN : d.col], [z0 + h * .058, .001, d.m, d.m === M.dark ? GUN : d.col]], fine ? 24 : 8, { sharp: true }); }
    return { sharp: geo(sharpB), blur: geo(blurB) };
  }
  // what stands still behind the spokes: the brake disc and its grip (the driven car only)
  function brake(R, w, d) { const b = bag(), h = w / 2, r = R * d.rim * .74, z = h * .12; turned(b, [[z, r, M.steel, ONE], [z, r * .48, M.steel, ONE], [z + h * .12, r * .46, M.black, ONE], [z + h * .12, .001, M.black, ONE]], 32, { sharp: true });
    const A = [], a0 = .35, a1 = 1.15, z1 = z + h * .16; for (let k = 0; k <= 5; k++) { const a = mix(a0, a1, k / 5), c = Math.cos(a), s = Math.sin(a); A.push([[c * r * 1.08, s * r * 1.08], [c * r * .62, s * r * .62]]); } const col = c3(0x8a8d90); for (let k = 0; k < 5; k++) { const [p, q] = A[k], [u, v] = A[k + 1]; flat(b, [[...q, z1], [...p, z1], [...u, z1], [...v, z1]], M.dark, col); flat(b, [[...p, z1], [...p, z - h * .1], [...u, z - h * .1], [...u, z1]], M.dark, col); flat(b, [[...v, z1], [...v, z], [...q, z], [...q, z1]], M.dark, col); } for (const [i, s] of [[0, 1], [5, -1]]) { const [p, q] = A[i], f = [[...p, z1], [...q, z1], [...q, z], [...p, z]]; flat(b, s > 0 ? f : f.reverse(), M.dark, col); }
    return geo(b); }

  const made = new Map(), once = (k, f) => { let g = made.get(k); if (!g) made.set(k, g = f()); return g; };
  // the four wheels of a car: at = [{ c: [x, y, z], r, w }]. Returns what the game expects, a group for each wheel whose first child turns
  // pick, size: a design from the shop instead of the car's own, and its rim size against the tyre
  function make(name, at, hero, grp, pick, size) {
    const id = D[pick] ? pick : FOR[name] || 'star5', d = size ? { ...D[id], rim: size } : D[id], car = { sym: TAU / (d.n * (d.wire ? 2 : 1)), a: 0, blurry: false, hero: !!hero, L: [] }, wheels = [];
    if (hero) { car.mat = mat.clone(); car.mat.transparent = true; car.mat.opacity = 0; }
    for (const w of at) { const k = [id, d.rim, w.r.toFixed(3), w.w.toFixed(3), hero ? 1 : 0].join('|'), g = once(k, () => shapes(w.r, w.w, d, !!hero)), piv = new THREE.Group(), spin = new THREE.Group(), side = w.c[2] < 0 ? Math.PI : 0; piv.position.set(w.c[0], w.c[1], w.c[2]);
      const s = new THREE.Mesh(g.sharp, mat), b = new THREE.Mesh(g.blur, hero ? car.mat : mat); s.rotation.y = b.rotation.y = side; b.visible = false; s.castShadow = !!hero; spin.add(s, b); piv.add(spin); if (hero && !d.dish) { const br = new THREE.Mesh(once(k + 'b', () => brake(w.r, w.w, d)), mat); br.rotation.y = side; if (w.c[0] < 0 !== (side > 0)) br.rotation.z = Math.PI - .2; piv.add(br); }
      grp.add(piv); wheels.push(piv); car.L.push({ spin, s, b, r: w.r, w: w.w }); }
    wheels.look = car; return wheels;
  }
  // every picture: v in m/s, dt the seconds since the last one
  function spin(wheels, v, dt) { const c = wheels.look; if (!c || !(dt > 0)) return; let far = 0;
    for (const w of c.L) { const a = v * dt / w.r, m = .3 * c.sym; far = Math.max(far, Math.abs(a)); w.spin.rotation.z = (w.spin.rotation.z - clamp(a, -m, m)) % TAU; } // never further than the eye can follow, so it never seems to turn back
    const want = smooth(.1, .28, far / c.sym);
    if (!c.hero) { const on = c.blurry ? want > .3 : want > .6; if (on !== c.blurry) { c.blurry = on; for (const w of c.L) { w.s.visible = !on; w.b.visible = on; } } return; }
    c.a += (want - c.a) * Math.min(1, dt * 7); const a = c.a < .02 ? 0 : c.a > .97 ? 1 : c.a; c.mat.opacity = a; c.mat.transparent = a < 1; for (const w of c.L) { w.s.visible = a < 1; w.b.visible = a > 0; } }
  // ---------- small parts on the outside of your own car: window seals, lamps in the bumper, reflectors, the fin on the roof. They are laid on the body where a ray meets it, so they sit right on any shape ----------
  const KIT = { Hatchback: { seal: [[.6, .914], [.3, .92], [-.02, .927], [-.31, .934], [-.6, .941], [-.85, .947], [-1.07, .953], [-1.3, .962]], fog: [.4, .6], reflector: [.47, .6], fin: -1.2 },
    Compact: { seal: [[.6, .862], [-.2, .888], [-.95, .915]], reflector: [.4, .48], lamp: [.68, .6] }, MPV: { seal: [[.98, 1.105], [.2, 1.14], [-.9, 1.172], [-1.9, 1.195]], reflector: [.42, .62], lamp: [.98, .92], fin: -1.75 },
    Pickup: { seal: [[.92, 1.14], [0, 1.162], [-.62, 1.178]], reflector: [.52, .72], lamp: [.98, .98], whip: [1.3, .7] }, Sedan: { seal: [[.64, .905], [-.2, .915], [-1.0, .94], [-1.22, .955]], reflector: [.44, .55], lamp: [.76, .64], whip: [1.05, .68] },
    'Sports car': { seal: [[.4, .652], [-.28, .682]], reflector: [.34, .6] }, Coupe: { seal: [[.54, .815], [-.5, .822], [-1.25, .84]], reflector: [.4, .55], lamp: [.68, .56], whip: [.85, .66] },
    SUV: { seal: [[.72, 1.14], [-.15, 1.165], [-1.0, 1.185], [-2.0, 1.212]], reflector: [.55, .7], lamp: [.76, .98], fin: -1.7 }, 'Off-roader': { seal: [[.26, 1.128], [-.4, 1.138], [-1.45, 1.145]], lamp: [.62, .86], whip: [.5, .66] },
    Wagon: { seal: [[.64, .905], [-.2, .912], [-1.05, .932], [-1.9, .945]], reflector: [.44, .55], lamp: [.76, .64], whip: [1.05, .68] } };
  function kit(name, body) { const K = KIT[name]; if (!K) return null; const b = bag(), ray = new THREE.Raycaster(), skins = body.children.filter(m => m.isMesh && m.material.userData && m.material.userData.paint !== undefined), O = new THREE.Vector3(), T = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
    if (!skins.length) return null; const hit = (o, d) => { ray.set(O.set(...o), T.set(...d)); const list = []; for (const m of skins) { const g = m.geometry, q = m.matrixWorld; m.matrixWorld = new THREE.Matrix4(); m.raycast(ray, list); m.matrixWorld = q; } list.sort((x, y) => x.distance - y.distance); return list[0] ? { p: list[0].point.clone(), n: list[0].face.normal.clone() } : null; };
    // a rounded bar or plate: w along, h up, d out, standing on the body
    const plate = (B, h, w, t, d, m, col, along) => { if (!h) return; const n = h.n, r = (along ? along.clone() : new THREE.Vector3().crossVectors(up, n)).normalize(), u = new THREE.Vector3().crossVectors(n, r).normalize(), L = [[1, -.004], [1, d * .55], [.82, d]], q = L.map(([k, z]) => { const a = []; for (let i = 0; i < 16; i++) { const an = i / 16 * TAU, cx = Math.sign(Math.cos(an)) * Math.pow(Math.abs(Math.cos(an)), .5) * (w / 2 - (1 - k) * t * .5), cy = Math.sign(Math.sin(an)) * Math.pow(Math.abs(Math.sin(an)), .5) * t / 2 * k; a.push([h.p.x + r.x * cx + u.x * cy + n.x * z, h.p.y + r.y * cx + u.y * cy + n.y * z, h.p.z + r.z * cx + u.z * cy + n.z * z]); } return a; }); for (let j = 0; j < 2; j++) for (let i = 0; i < 16; i++) flat(B, [q[j][i], q[j][(i + 1) % 16], q[j + 1][(i + 1) % 16], q[j + 1][i]], m, col); flat(B, q[2], m, col); };
    const RUBBER = c3(0x3a3b3d), LAMP = c3(0xf4f6f8), RED = c3(0xc01818);
    for (const s of [1, -1]) { const side = (x, y) => hit([x, y, s * 2], [0, 0, -s]);
      const Q = []; K.seal.forEach((p, i) => { const o = K.seal[i - 1]; if (o) for (let n = Math.ceil((o[0] - p[0]) / .26), k = 1; k < n; k++) Q.push([o[0] + (p[0] - o[0]) * k / n, o[1] + (p[1] - o[1]) * k / n]); Q.push(p); }); const S1 = Q.map(([x, y]) => side(x, y)); for (let i = 0; i + 1 < S1.length; i++) { const p = S1[i], q = S1[i + 1]; if (!p || !q) continue; const h = { p: p.p.clone().add(q.p).multiplyScalar(.5), n: p.n.clone().add(q.n).normalize() }; plate(b, h, p.p.distanceTo(q.p) + .004,   .022, .005, M.black, RUBBER, q.p.clone().sub(p.p).multiplyScalar(s > 0 ? -1 : 1).multiplyScalar(-1)); }
      if (K.fog) { const [y, z] = K.fog, h = hit([4, y, s * z], [-1, 0, 0]); plate(b, h, .12, .062, .008, M.chrome, LAMP); } if (K.lamp) plate(b, side(...K.lamp), .06, .026, .006, M.chrome, c3(0xff8a1e)); if (K.reflector) { const [y, z] = K.reflector, h = hit([-4, y, s * z], [1, 0, 0]); plate(b, h, .13, .028, .004, M.dark, RED); } }
    if (K.whip) { const h = hit([K.whip[0], 3, K.whip[1]], [0, -1, 0]); if (h) { const p = h.p, c = c3(0x141517), P3 = (t, a, w) => [p.x - t * .16 + Math.cos(a) * w, p.y - .004 + t * .62, p.z + Math.sin(a) * w]; for (const [t0, t1, w0, w1] of [[0, .035, .011, .008], [.035, 1, .0028, .0016]]) for (let i = 0; i < 6; i++) { const a = -i / 6 * TAU, e = -(i + 1) / 6 * TAU; flat(b, [P3(t0, a, w0), P3(t0, e, w0), P3(t1, e, w1), P3(t1, a, w1)], M.dark, c); } } }
    if (K.fin) { const h = hit([K.fin, 3, 0], [0, -1, 0]); if (h) { const p = h.p, c = c3(0x111214), A = [p.x + .085, p.y - .004, 0], B2 = [p.x - .075, p.y - .004, .017], C2 = [p.x - .075, p.y - .004, -.017], T2 = [p.x - .062, p.y + .06, 0]; flat(b, [A, T2, B2], M.dark, c); flat(b, [A, C2, T2], M.dark, c); flat(b, [B2, T2, C2], M.dark, c); } }
    const g = new THREE.Group(); g.add(new THREE.Mesh(once('kit' + name, () => geo(b)), mat)); return g; }
  const free = wheels => { if (wheels.look && wheels.look.mat) wheels.look.mat.dispose(); };
  return { make, spin, free, kit, FOR, D, mat };
};
