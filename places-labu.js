// The Mukim Labu monument: the yellow and green flower in the middle of the roundabout where the Temburong Bridge meets Jalan Labu.
// Made after two photos from the owner (27 December 2026). What was measured in them, and what is a guess: tools/places/LABU-MONUMENT.md.
// Its switch is LABU_ON in index.html. It needs Temburong's download and the rebuilt junction. Nothing here moves or changes a road.
window.BejLabu = (() => {
  const X = 94719.95, Y = -16880.95, WALL = 18.5, TOP = 1.9, N = 12, SEG = 24; // centre of the island (its grass reaches 32.5 m), the round wall's radius and height, petals, wall panels
  const FRONT = Math.atan2(-1, -1); // the smooth pale panel looks north-west, towards cars coming off the bridge
  const P = { x: X, y: Y, r: 31 }, TAU = Math.PI * 2, step = TAU / N;
  let night = null;

  // no wild trees, bushes or tall grass on the island: the photos show a mown lawn
  P.keep = (x, y) => (x - X) ** 2 + (y - Y) ** 2 < 32 * 32;
  // the wall stops the car
  P.boxes = () => { const o = []; for (let i = 0; i < SEG; i++) { const t = FRONT + i / SEG * TAU, a = t + Math.PI / 2, w = TAU * WALL / SEG + .2, d = .5; o.push({ x: X + Math.cos(t) * WALL, y: Y + Math.sin(t) * WALL, w, d, hw: w / 2, hd: d / 2, a, c: Math.cos(a), s: Math.sin(a), nb: 'labu' }); } return o; };
  P.night = on => { if (night) night(on); };

  P.draw = ({ THREE, scene, H, L, texOf, cnv, chunks }) => {
    const V = (x, y, z) => new THREE.Vector3(x, y, z), std = (c, o = {}) => new THREE.MeshStandardMaterial({ color: L(c), roughness: .75, envMapIntensity: .7, ...o });
    const lerp = (a, b, t) => a + (b - a) * t, sm = t => t * t * (3 - 2 * t), hz = H(X, Y), ims = [], up = (r, a, h) => V(Math.cos(a) * r, h, Math.sin(a) * r);
    // heights are above the wall's top, in metres
    const table = (T, h) => { let i = 0; while (i < T.length - 2 && h > T[i + 1][0]) i++; const p = T[Math.max(0, i - 1)], a = T[i], b = T[i + 1], q = T[Math.min(T.length - 1, i + 2)], d = b[0] - a[0], t = Math.max(0, Math.min(1, (h - a[0]) / d)), m0 = (b[1] - p[1]) / (b[0] - p[0]) * d, m1 = (q[1] - a[1]) / (q[0] - a[0]) * d; return (2 * t ** 3 - 3 * t * t + 1) * a[1] + (t ** 3 - 2 * t * t + t) * m0 + (3 * t * t - 2 * t ** 3) * b[1] + (t ** 3 - t * t) * m1; };
    const skirt = h => table([[0, 7.8], [2, 6.2], [4.5, 4.75], [7.9, 3.1], [10, 2.25], [12.4, 1.75], [16, 1.65], [20, 1.65]], h); // how far the tubes stand from the middle
    const leaf = h => .97 * step / 2 * Math.pow(Math.sin(Math.PI * Math.pow(Math.min(1, h / 7.9), .8)), .7); // half the width of a petal, as an angle
    const side = h => h < 7.9 ? leaf(h) : -step * (h > 12.4 ? 1 : Math.pow((h - 7.9) / 4.5, .85)); // past its tip a petal's edges cross and run on to the next columns

    // ---- one mesh for each surface
    const geo = (gs, mat, cast = true) => { let n = 0; for (const g of gs) n += g.attributes.position.count; const p = new Float32Array(n * 3), q = new Float32Array(n * 3); let o = 0; for (const g of gs) { p.set(g.attributes.position.array, o); q.set(g.attributes.normal.array, o); o += g.attributes.position.array.length; g.dispose(); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(q, 3)); g.computeBoundingSphere(); const m = new THREE.Mesh(g, mat); m.position.set(X, hz + TOP, Y); m.castShadow = cast; m.receiveShadow = true; scene.add(m); ims.push(m); return m; };
    const tube = (pts, r, n, k = 6) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), n, r, k, false).toNonIndexed();
    // a sheet between two edges, bulged outwards a little in its middle
    const sheet = (A, B, out) => { const v = [], C = A.map((a, i) => a.clone().add(B[i]).multiplyScalar(.5).addScaledVector(out(i), A[i].distanceTo(B[i]) * .05)); for (let i = 0; i < A.length - 1; i++) for (const [p, q] of [[A, C], [C, B]]) for (const w of [p[i], q[i], q[i + 1], p[i], q[i + 1], p[i + 1]]) v.push(w.x, w.y, w.z); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.computeVertexNormals(); return g; };
    const yellow = std(0xe39405, { roughness: .42, envMapIntensity: .9, emissive: L(0xffa510), emissiveIntensity: .05 }), teal = std(0x0c5f63, { roughness: .16, metalness: .25, envMapIntensity: 1, side: THREE.DoubleSide, emissive: L(0x0f8f86), emissiveIntensity: .05 }), green = std(0x63b51c, { roughness: .5, side: THREE.DoubleSide, emissive: L(0x62c81a), emissiveIntensity: .08 }), stone = std(0x8f9193, { roughness: .9 }), floor = std(0x7d7f7b, { roughness: .95 }), pale = std(0x9fb9c4, { roughness: .25, envMapIntensity: 1 });

    const Y1 = [], T1 = [];
    for (let i = 0; i < N; i++) { const a = i * step;
      // the foot: a long petal, whose two edges climb on as the columns
      for (const s of [-1, 1]) { const q = []; for (const h of [0, .12, .45, 1, 1.8, 2.8, 4, 5.2, 6.4, 7.3, 7.9, 8.7, 9.6, 10.6, 11.5, 12.4, 14, 17, 19.8]) q.push(up(skirt(h) + (s > 0 ? .07 : -.07), a + s * side(h), h)); Y1.push(tube(q, .15, 44)); }
      { const A = [], B = []; for (let k = 0; k <= 14; k++) { const h = 7.9 * Math.pow(k / 14, 1.25); A.push(up(skirt(h) - .05, a - leaf(h) * .97, h)); B.push(up(skirt(h) - .05, a + leaf(h) * .97, h)); } T1.push(sheet(A, B, () => up(1, a, .25).normalize())); }
      // the flower: petals that rise from the columns and turn outwards, broad in the middle, pointed at the tip
      const mid = t => up(lerp(1.65, 7.7, Math.pow(t, 1.12)), a, 19.6 + 4.1 * Math.sin(Math.PI / 2 * Math.pow(t, .82))), half = t => .1 + 1.12 * Math.pow(Math.sin(Math.PI * Math.pow(t, 1.25)), .8), tan = V(-Math.sin(a), 0, Math.cos(a)), A = [], B = [];
      for (let k = 0; k <= 16; k++) { const t = k / 16, m = mid(t), w = t === 1 ? 0 : half(t); A.push(m.clone().addScaledVector(tan, -w)); B.push(m.clone().addScaledVector(tan, w)); }
      Y1.push(tube(A, .13, 30), tube(B, .13, 30)); T1.push(sheet(A.slice(2), B.slice(2), () => V(0, -1, 0)));
      { const g = new THREE.SphereGeometry(.2, 8, 6).toNonIndexed(), m = mid(1); g.translate(m.x, m.y, m.z); Y1.push(g); } }
    // rings that tie the columns together
    for (const [h, r] of [[15.9, 1.72], [19.5, 1.72]]) { const g = new THREE.TorusGeometry(r, .09, 6, 36).toNonIndexed(); g.rotateX(Math.PI / 2); g.translate(0, h, 0); Y1.push(g); }
    geo(Y1, yellow); geo(T1, teal);
    // the woven ball round the columns: two families of slanting hoops
    { const B = []; for (let i = 0; i < 20; i++) for (const s of [-1, 1]) { const q = []; for (let k = 0; k <= 12; k++) { const e = lerp(-1.02, 1.02, k / 12), a = i / 20 * TAU + s * k / 12 * 1.5; q.push(up(2.75 * Math.cos(e), a, 17.6 + 2.2 * Math.sin(e))); } B.push(tube(q, .035, 14, 4)); } geo(B, yellow); }
    // the green dome inside the flower
    { const q = [[0, 22.5], [2.6, 22.5], [3.4, 22.95], [4.2, 23.3], [4.35, 23.45]]; for (let k = 1; k <= 8; k++) q.push([4.35 * Math.cos(k / 8 * Math.PI / 2), 23.45 + 2.1 * Math.sin(k / 8 * Math.PI / 2)]); geo([new THREE.LatheGeometry(q.map(([x, y]) => new THREE.Vector2(Math.max(0, x), y)), 32).toNonIndexed()], green); }

    // ---- the round wall with its carved panels, and the paved floor behind it
    { const W = [], S = [], w = TAU * WALL / SEG, put = (g, t, r, h, list) => { g = g.toNonIndexed(); g.rotateY(-t + Math.PI / 2); g.translate(Math.cos(t) * r, h, Math.sin(t) * r); list.push(g); };
      for (let i = 0; i < SEG; i++) { const t = FRONT + i / SEG * TAU; put(new THREE.BoxGeometry(w + .08, TOP + .8, .45), t, WALL, -(TOP + .8) / 2, W); put(new THREE.BoxGeometry(w + .2, .14, .7), t, WALL, .02, W); }
      geo(W, stone);
      const d = new THREE.CircleGeometry(WALL, 48).toNonIndexed(); d.rotateX(-Math.PI / 2); d.translate(0, -.06, 0); geo([d], floor, false);
      for (const k of [-1, 0, 1]) put(new THREE.BoxGeometry(w + .12, TOP - .25, .1), FRONT + k / SEG * TAU, WALL + .27, -(TOP - .25) / 2 - .1, S); geo(S, pale);
      // two kinds of panel in turn: four round rosettes, and a fine carved field. Both patterns are made up: the photos are too small to copy them
      const art = kind => texOf(cnv(512, 160, (g, cw, ch) => { g.fillStyle = '#6f7577'; g.fillRect(0, 0, cw, ch); g.strokeStyle = '#a9adac'; g.lineWidth = 5; g.strokeRect(6, 6, cw - 12, ch - 12); g.lineWidth = 4;
        if (kind) for (let i = 0; i < 4; i++) { const x = 70 + i * 124, y = ch / 2; g.strokeStyle = '#363c3f'; g.fillStyle = '#4a5154'; g.beginPath(); g.arc(x, y, 52, 0, 7); g.fill(); g.stroke(); g.strokeStyle = '#a3a8a7'; for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4; g.beginPath(); g.ellipse(x + Math.cos(a) * 27, y + Math.sin(a) * 27, 20, 8, a, 0, 7); g.stroke(); } g.beginPath(); g.arc(x, y, 9, 0, 7); g.stroke(); }
        else for (let r = 0; r < 4; r++) for (let c = 0; c < 14; c++) { const x = 30 + c * 35, y = 28 + r * 35; g.strokeStyle = (r + c) % 2 ? '#3a4144' : '#9da3a2'; g.beginPath(); g.arc(x, y, 13, (r + c) % 4 * 1.57, (r + c) % 4 * 1.57 + 4.4); g.stroke(); g.beginPath(); g.arc(x, y, 5, 0, 7); g.stroke(); } }));
      for (const kind of [0, 1]) { const v = [], n = [], uv = []; for (let i = 2; i < SEG - 1; i++) { if (i % 2 !== kind) continue; const t = FRONT + i / SEG * TAU, r = WALL + .25, hw = w * .42, a = Math.cos(t), b = Math.sin(t), c = (s, h) => [a * r + b * s * hw, h, b * r - a * s * hw], lo = -TOP + .4, hi = -.35, q = [[-1, lo, 0, 0], [1, lo, 1, 0], [1, hi, 1, 1], [-1, lo, 0, 0], [1, hi, 1, 1], [-1, hi, 0, 1]]; for (const [s, h, e, f] of q) { v.push(...c(s, h)); n.push(a, 0, b); uv.push(e, f); } }
        const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.computeBoundingSphere(); const m = new THREE.Mesh(g, std(0xffffff, { map: art(kind), roughness: .9 })); m.position.set(X, hz + TOP, Y); m.receiveShadow = true; scene.add(m); ims.push(m); } }
    // low round bushes along the foot of the wall
    { const B = []; for (let i = 0; i < 40; i++) { const t = i / 40 * TAU + Math.sin(i * 7.3) * .05, r = WALL + 1.6 + Math.sin(i * 3.1) * .5, s = .35 + (Math.sin(i * 5.7) + 1) * .16, g = new THREE.IcosahedronGeometry(s, 1).toNonIndexed(), x = Math.cos(t) * r, y = Math.sin(t) * r; g.translate(x, H(X + x, Y + y) - hz - TOP + s * .6, y); B.push(g); } geo(B, std(0x4f7a26, { roughness: .95 })); }

    night = on => { yellow.emissiveIntensity = on ? .42 : .05; teal.emissiveIntensity = on ? .4 : .05; green.emissiveIntensity = on ? .5 : .08; }; // lit up after dark: a guess, both photos are by day
    chunks.push({ x: X, y: Y, ims }); };
  return P;
})();
