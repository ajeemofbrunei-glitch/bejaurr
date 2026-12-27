// Bandtree's yard in Jerudong as a warehouse ("kilang"): three blue metal gables side by side, loading doors under a canopy, an office at the corner, containers, pallets, a forklift and a guard house.
// Loaded with the truck deliveries only (questOK in index.html). The outlines and the walls come from places/bandtree.js; this file adds the roofs, the front and the things in the yard.
// The owner asked for the look of a warehouse or kilang (27 December 2026); no photo was at hand, so every detail here is made up. See tools/depot/README.md.
window.BejDepot = (() => {
  const CX = 58030, CY = -38320, AX = 15.5, AY = 34.7, UX = .7935, UY = -.6086; // A: the warehouse's front left corner; u runs along the front (48 m), v into the building
  const X = (u, v) => CX + AX + u * UX + v * UY, Y = (u, v) => CY + AY + u * UY - v * UX, ANG = Math.atan2(UY, UX);
  const DOORS = [15, 21.4, 27.8, 34.2], GABLES = 3, EAVE = 8, RISE = 2.9, DEEP = 61.4, left = 3.9, right = v => 48.9 - .052 * v; // the building narrows a little towards the back
  // things that stop the car: [u, v, half length along the front, half depth]
  const OFFICE = [4.6, -2.2, 4.6, 2.2], CONT = [42.6, -1.9, 3.05, 1.25], FORK = [31, -3, 1.3, .65], PALLETS = [[18.2, -1.3], [24.6, -1.2], [25.9, -1.3], [37.6, -1.4]], HUT = [62, 9], P = {};

  P.boxes = () => { const o = [], put = (x, y, hw, hd, a) => o.push({ x, y, w: hw * 2, d: hd * 2, hw, hd, a, c: Math.cos(a), s: Math.sin(a), nb: 'bandtree' });
    for (const [u, v, a, b] of [OFFICE, CONT, FORK, ...PALLETS.map(p => [...p, .6, .6])]) put(X(u, v), Y(u, v), a, b, ANG); put(CX + HUT[0], CY + HUT[1], 1.3, 1.3, ANG); return o; };

  P.draw = ({ THREE, scene, H, L, texOf, cnv, chunks }) => {
    const J = window.BEJ_PLACES.bandtree, ims = [], std = (c, o) => new THREE.MeshStandardMaterial(Object.assign({ color: L(c), roughness: .7, envMapIntensity: .7 }, o)), sets = new Map();
    const into = m => { let s = sets.get(m); if (!s) sets.set(m, s = { p: [], n: [], uv: [] }); return s; };
    const tri = (m, a, b, c, n, ua = [0, 0], ub = [0, 0], uc = [0, 0]) => { const e = b.map((q, i) => q - a[i]), f = c.map((q, i) => q - a[i]), k = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]], l = Math.hypot(...k) || 1, out = k[0] * n[0] + k[1] * n[1] + k[2] * n[2] >= 0, s = into(m), N = k.map(q => q / l * (out ? 1 : -1)); // n: roughly outwards; it sets which side is seen
      s.p.push(...a, ...(out ? b : c), ...(out ? c : b)); s.uv.push(...ua, ...(out ? ub : uc), ...(out ? uc : ub)); for (let i = 0; i < 3; i++) s.n.push(...N); };
    const quad = (m, a, b, c, d, n, w = 1, h = 1) => { tri(m, a, b, c, n, [0, 0], [w, 0], [w, h]); tri(m, a, c, d, n, [0, 0], [w, h], [0, h]); };
    // a box given by its middle, half sizes and turn; w: how often the picture repeats along its long sides
    const box = (m, x, z, hw, hd, a, y0, y1, w = 1) => { const c = Math.cos(a), s = Math.sin(a), pt = (u, v, y) => [x + u * c - v * s, y, z + u * s + v * c], A = [[-hw, -hd], [hw, -hd], [hw, hd], [-hw, hd]]; quad(m, ...A.map(([u, v]) => pt(u, v, y1)), [0, 1, 0]); quad(m, ...A.map(([u, v]) => pt(u, v, y0)), [0, -1, 0]);
      for (let i = 0; i < 4; i++) { const p = A[i], q = A[(i + 1) % 4], n = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]; quad(m, pt(...p, y0), pt(...q, y0), pt(...q, y1), pt(...p, y1), [n[0] * c - n[1] * s, 0, n[0] * s + n[1] * c], i % 2 ? w * hd / hw : w); } };
    const fbox = (m, u0, u1, v0, v1, y0, y1, w) => box(m, X((u0 + u1) / 2, (v0 + v1) / 2), Y((u0 + u1) / 2, (v0 + v1) / 2), (u1 - u0) / 2, (v1 - v0) / 2, ANG, y0, y1, w), at = (u, v, y) => [X(u, v), y, Y(u, v)], OUT = [-UY, 0, UX], g = (u, v) => H(X(u, v), Y(u, v));

    // ---- surfaces: one ribbed sheet serves roofs, cladding, containers and doors
    const rib = (dark, n) => { const t = texOf(cnv(128, 128, (k, w, h) => { k.fillStyle = '#fff'; k.fillRect(0, 0, w, h); for (let i = 0; i < n; i++) { const x = i * w / n; k.fillStyle = dark; k.fillRect(x, 0, w / n * .22, h); k.fillStyle = 'rgba(0,0,0,.07)'; k.fillRect(x + w / n * .22, 0, w / n * .2, h); } })); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; };
    const ribs = rib('#a9adb1', 4), slats = ribs.clone(); slats.needsUpdate = true; slats.rotation = Math.PI / 2; slats.repeat.set(1, 1);
    const roof = c => std(c, { map: ribs, roughness: .5, metalness: .25, side: THREE.DoubleSide }), blue = roof(0x2f6ea8), clad = std(0xe9ebec, { map: ribs }), door = std(0xc9ced2, { map: slats, roughness: .5, metalness: .2 }), navy = std(0x1f3f6b), base = std(0x9a9d9e, { roughness: .95 }), black = std(0x1d1f22), yellow = std(0xf2b51d), steel = std(0x8d9499, { metalness: .4, roughness: .5 }), glass = std(0x1b2733, { roughness: .12, metalness: .4 }), white = std(0xf1f1ee), wood = std(0xb98a52, { roughness: .95 }), card = std(0xc9a06a, { roughness: .95 }), red = std(0xb5301f), boxBlue = std(0x24609a, { map: ribs }), boxRust = std(0xb2542a, { map: ribs });

    // ---- the warehouse
    const m = J.b[0].p.length / 2; let g0 = 0; for (let i = 0; i < m; i++) g0 += H(CX + J.b[0].p[i * 2] / 10, CY + J.b[0].p[i * 2 + 1] / 10) / m;
    const top = g0 + EAVE, low = Math.min(g(0, 0), g(24, 0), g(48, 0)) - .5, F = -.12, V0 = -1.1; // V0: how far the roof stands out over the front
    fbox(clad, left + .4, 48.1, F, .2, low + 1.6, top, 44 / 1.6); fbox(base, left + .4, 48.1, F - .04, .2, low, low + 1.6);
    for (let i = 0; i < GABLES; i++) { const U = (k, v) => left + (right(v) - left) * k / (GABLES * 2), a = i * 2, y0 = top + .1, y1 = top + RISE, back = DEEP + .6;
      for (const [p, q] of [[a, a + 1], [a + 2, a + 1]]) { const A = at(U(p, V0), V0, y0), B = at(U(p, back), back, y0), C = at(U(q, back), back, y1), D = at(U(q, V0), V0, y1); quad(blue, A, B, C, D, [0, 1, 0], (back - V0) / 1.2, 1); // the white edge of the roof
        const e = .34, dn = P0 => [P0[0], P0[1] - e, P0[2]]; quad(white, A, D, dn(D), dn(A), OUT); }
      for (const [v, n] of [[F, OUT], [DEEP - .1, OUT.map(q => -q)]]) tri(clad, at(U(a, v), v, y0 - .1), at(U(a + 2, v), v, y0 - .1), at(U(a + 1, v), v, y1 - .05), n, [0, 0], [9, 0], [4.5, 2]);
      { const u = U(a + 1, 0); fbox(steel, u - .8, u + .8, F - .1, 0, top + .75, top + 1.75); for (let k = 0; k < 4; k++) fbox(black, u - .72, u + .72, F - .14, F - .09, top + .84 + k * .23, top + .94 + k * .23); } // air slots in the gable
      for (let k = 0; k < 4; k++) { const v = 8 + k * 14, u = U(a + 1, v), c = new THREE.CylinderGeometry(.3, .3, .5, 10), s = new THREE.SphereGeometry(.48, 10, 7); for (const [q, y] of [[c, y1 + .2], [s, y1 + .7]]) { const t = q.toNonIndexed(), w = into(steel); t.translate(X(u, v), y, Y(u, v)); w.p.push(...t.attributes.position.array); w.n.push(...t.attributes.normal.array); w.uv.push(...t.attributes.uv.array); } } } // turning ventilators on the ridge
    // loading doors, each with a yellow and black frame, a number and two rubber buffers
    const nums = [];
    DOORS.forEach((u, i) => { const y = g(u, -.3); fbox(black, u - 2.35, u + 2.35, F - .1, 0, y - .3, y + 4.75); fbox(door, u - 2.05, u + 2.05, F - .16, 0, y + .02, y + 4.45, 1); quad(door, at(u - 2.05, F - .18, y + .02), at(u - 2.05, F - .18, y + 4.45), at(u + 2.05, F - .18, y + 4.45), at(u + 2.05, F - .18, y + .02), OUT, 5, 1);
      for (const s of [-1, 1]) { for (let k = 0; k < 4; k++) fbox(k % 2 ? black : yellow, u + s * 2.2 - .15, u + s * 2.2 + .15, F - .2, 0, y + k * .4, y + (k + 1) * .4); fbox(black, u + s * 1.3 - .2, u + s * 1.3 + .2, F - .42, 0, y + .5, y + 1); } nums.push([u, y + 3.65]); });
    // the canopy over them, hung from the wall
    { const u0 = DOORS[0] - 3, u1 = DOORS[3] + 3, y = Math.max(...DOORS.map(u => g(u, 0))) + 5.35, A = at(u0, -4.4, y), B = at(u1, -4.4, y), C = at(u1, F, y + .55), D = at(u0, F, y + .55); quad(blue, A, D, C, B, [0, 1, 0], 1, 1); fbox(white, u0, u1, -4.5, -4.35, y - .3, y + .06); for (let u = u0 + .1; u <= u1; u += (u1 - u0 - .2) / 4) { fbox(steel, u - .06, u + .06, -4.4, F, y - .12, y); const a = at(u - .05, -4.2, y), b = at(u + .05, -4.2, y), c = at(u + .05, F, y + 1.5), d = at(u - .05, F, y + 1.5); quad(steel, a, b, c, d, [0, 1, 0]); quad(steel, a, b, c, d, [0, -1, 0]); } }
    // the office: two floors with window strips and a door
    { const [u, v, hu, hv] = OFFICE, y = g(u, v), a = u - hu, b = u + hu, f = v - hv; fbox(white, a, b, f, .1, y - 1, y + 6.5); fbox(navy, a - .15, b + .15, f - .15, .1, y + 6.5, y + 6.95); for (const k of [.95, 4.1]) { fbox(glass, a + .5, k < 1 ? b - 3 : b - .5, f - .05, f + .1, y + k, y + k + 1.5); for (let q = a + .5; q < (k < 1 ? b - 3 : b - .5); q += 1.4) fbox(white, q - .04, q + .04, f - .08, f, y + k, y + k + 1.5); }
      fbox(glass, b - 2.3, b - .8, f - .06, f + .1, y, y + 2.4); fbox(navy, b - 2.8, b - .3, f - 1.1, f, y + 2.7, y + 2.85); fbox(navy, a, b, f - .03, f, y + 3.2, y + 3.45); }

    // ---- in the yard
    { const [u, v, hu, hv] = CONT, y = g(u, v); fbox(boxBlue, u - hu, u + hu, v - hv, v + hv, y - .1, y + 2.5, 5); fbox(boxRust, u - hu + .15, u + hu + .15, v - hv, v + hv, y + 2.52, y + 5.1, 5); }
    for (const [i, [u, v]] of PALLETS.entries()) { const y = g(u, v), n = 2 + i % 2; fbox(wood, u - .6, u + .6, v - .5, v + .5, y, y + .15); for (let k = 0; k < n; k++) for (const s of [-1, 1]) fbox(card, u + s * .29 - .27, u + s * .29 + .27, v - .46, v + .46, y + .16 + k * .46, y + .6 + k * .46); }
    { const [u, v] = FORK, y = g(u, v); fbox(yellow, u - .9, u + .5, v - .5, v + .5, y + .25, y + .95); fbox(black, u - 1, u - .6, v - .5, v + .5, y + .35, y + 1.15); for (const [a, b] of [[-.65, -.45], [-.65, .45], [.35, -.45], [.35, .45]]) { fbox(black, u + a - .25, u + a + .25, v + b - .1, v + b + .1, y, y + .5); fbox(black, u + a * .9 - .04, u + a * .9 + .04, v + b - .04, v + b + .04, y + .9, y + 2.1); }
      fbox(yellow, u - .7, u + .42, v - .52, v + .52, y + 2.1, y + 2.18); for (const b of [-.35, .35]) { fbox(steel, u + .6, u + .7, v + b - .05, v + b + .05, y + .05, y + 2.4); fbox(steel, u + .7, u + 1.6, v + b - .06, v + b + .06, y + .1, y + .16); } }
    // the guard house and its raised barrier
    { const x = CX + HUT[0], z = CY + HUT[1], y = H(x, z); box(white, x, z, 1.2, 1.2, ANG, y - .5, y + 1); box(glass, x, z, 1.14, 1.14, ANG, y + 1, y + 2.15); box(white, x, z, 1.2, 1.2, ANG, y + 2.15, y + 2.5); box(navy, x, z, 1.55, 1.55, ANG, y + 2.5, y + 2.68); const px = x + OUT[0] * 2, pz = z + OUT[2] * 2; box(yellow, px, pz, .16, .16, ANG, y - .3, y + 1.1); for (let k = 0; k < 6; k++) box(k % 2 ? white : red, px, pz, .06, .06, ANG, y + 1.1 + k * .75, y + 1.1 + (k + 1) * .75); }

    // ---- the smaller sheds round it: pitched metal roofs
    const tones = [0x8d9aa3, 0x7f3f33, 0x4d7a63, 0x9aa1a6].map(roof);
    J.b.slice(1).forEach((b, i) => { if (b.bad) return; const o = J.hit[b.x[0]]; let ar = 0; const n = b.p.length; for (let k = 0; k < n; k += 2) { const j = (k + 2) % n; ar += b.p[k] * b.p[j + 1] - b.p[j] * b.p[k + 1]; } if (Math.abs(ar) / 2 < o[2] * o[3] * .82) return; // not on L shapes: the roof would hang over nothing
      let [x, z, w, d, a] = o; x = CX + x / 10; z = CY + z / 10; w = w / 20 + .4; d = d / 20 + .4; a /= 1000; if (d > w) { [w, d] = [d, w]; a += Math.PI / 2; } const c = Math.cos(a), s = Math.sin(a); let gy = 0; for (let k = 0; k < n; k += 2) gy += H(CX + b.p[k] / 10, CY + b.p[k + 1] / 10) / (n / 2);
      const y = gy + b.h / 10 + .36, r = Math.min(2.6, d * .3), pt = (u, v, q) => [x + u * c - v * s, q, z + u * s + v * c], t = tones[i % 4]; for (const k of [-1, 1]) { quad(t, pt(-w, k * d, y), pt(w, k * d, y), pt(w, 0, y + r), pt(-w, 0, y + r), [0, 1, 0], w / .6, 1); tri(clad, pt(k * (w - .4), -d, y), pt(k * (w - .4), d, y), pt(k * (w - .4), 0, y + r), [k * c, 0, k * s], [0, 0], [d, 0], [d / 2, 1]); } });

    // ---- the name over the doors, and the door numbers, in one picture
    { const t = texOf(cnv(1024, 256, (k, w) => { k.fillStyle = '#1f3f6b'; k.fillRect(0, 0, w, 128); k.fillStyle = '#fff'; k.textAlign = 'center'; k.textBaseline = 'middle'; k.font = '800 100px system-ui, sans-serif'; k.fillText('BANDTREE', w / 2, 68, 900); k.fillStyle = '#c9ced2'; k.fillRect(0, 128, w, 128); k.fillStyle = '#1f3f6b'; k.font = '800 110px system-ui, sans-serif'; for (let i = 0; i < 4; i++) k.fillText(String(i + 1), 64 + i * 128, 196); }));
      const M = new THREE.MeshStandardMaterial({ map: t, roughness: .6 }), put = (u0, u1, v, y0, y1, s0, t0, s1, t1) => { const a = at(u0, v, y0), b = at(u1, v, y0), c = at(u1, v, y1), d = at(u0, v, y1); tri(M, a, b, c, OUT, [s0, t0], [s1, t0], [s1, t1]); tri(M, a, c, d, OUT, [s0, t0], [s1, t1], [s0, t1]); };
      const mid = (DOORS[0] + DOORS[3]) / 2; fbox(navy, mid - 8.6, mid + 8.6, F - .2, 0, top - 2.05, top + .1); put(mid - 8, mid + 8, F - .23, top - 1.97, top + .03, 0, .5, 1, 1); nums.forEach(([u, y], i) => put(u - .45, u + .45, F - .21, y - .45, y + .45, i / 8, 0, (i + 1) / 8, .5)); }

    for (const [mat, s] of sets) { const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(s.p, 3)); q.setAttribute('normal', new THREE.Float32BufferAttribute(s.n, 3)); q.setAttribute('uv', new THREE.Float32BufferAttribute(s.uv, 2)); q.computeBoundingSphere(); const o = new THREE.Mesh(q, mat); o.castShadow = o.receiveShadow = true; scene.add(o); ims.push(o); }
    chunks.push({ x: CX, y: CY, ims }); P.g0 = g0; P.front = [0, 12, 24, 36, 48].map(u => +(g(u, -2) - g0).toFixed(2)); };
  return P;
})();
