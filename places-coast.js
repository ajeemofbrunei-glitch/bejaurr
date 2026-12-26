// The coast by Jerudong: The Empire's glass front, lagoon pool and golf course, the Polo Club's fields, Jerudong Beach and the entrance of Bukit Shahbandar.
// Loaded with places/jerudong.js, by the same switch (PLACES_ON in index.html), and drawn with the tools of places-park.js. The buildings are in places/empire.js, polo.js, beach.js and bukit.js.
// Where things stand: places/jerudong-coast.js, made by tools/places/build_coast.py. What each thing is based on, and what is a guess: tools/places/JERUDONG-COAST.md.
// Nothing here moves or changes a road.
window.BejCoast = P => { const K = window.BEJ_COAST; if (!K) return;
  // ---- ground that stays free of wild trees and bushes, on a 5 m chequer
  const X0 = 56200, Y0 = -40700, S = 5, W = 860, N = 780, G = new Uint8Array(W * N), fill = r => { let a = 1e9, b = -1e9; for (let i = 1; i < r.length; i += 2) { a = Math.min(a, r[i]); b = Math.max(b, r[i]); }
    for (let j = Math.max(0, Math.floor((a - Y0) / S)); j <= Math.min(N - 1, Math.floor((b - Y0) / S)); j++) { const y = Y0 + (j + .5) * S, xs = []; for (let i = 0, k = r.length - 2; i < r.length; k = i, i += 2) if ((r[i + 1] > y) !== (r[k + 1] > y)) xs.push((r[k] - r[i]) * (y - r[i + 1]) / (r[k + 1] - r[i + 1]) + r[i]); xs.sort((p, q) => p - q);
      for (let i = 0; i + 1 < xs.length; i += 2) for (let c = Math.max(0, Math.floor((xs[i] - X0) / S)); c <= Math.min(W - 1, Math.floor((xs[i + 1] - X0) / S)); c++) G[j * W + c] = 1; } };
  for (const k of ['fairway', 'green', 'tee', 'bunker', 'hazard', 'turf', 'court', 'sand']) for (const r of K[k]) fill(r[0]); for (const p of K.pool) fill(p.slice(1));
  P.keep2 = (x, y) => { const i = Math.floor((x - X0) / S), j = Math.floor((y - Y0) / S); return i >= 0 && j >= 0 && i < W && j < N && G[j * W + i] === 1; };
  P.trees2 = list => { for (const [x, y] of K.trees) list.push([x, y, (x * 7 + y * 3) % 9 === 0 ? 1 : 0, 1 + ((x * 1.7 + y * .9) % 1 + 1) % 1 * .5 + (x * 13 + y * 5) % 7 * .05]); };

  P.more.push(({ THREE, scene, H, V, std, MAT, at, add, box, cyl, pic, words, done, drape, wallRing, plate, chunks }) => { const QP = Math.PI / 2;
    // ---- golf course, turf, courts and sand: colours laid over the land, in squares of 400 m
    const cells = new Map(), sort = (rs, c, up) => { for (const r of rs) { const a = r[0], k = Math.floor(a[0] / 400) + ',' + Math.floor(a[1] / 400); let q = cells.get(k); if (!q) cells.set(k, q = []); q.push([r, c, up]); } };
    sort(K.sand, 0x9c885f, .16); sort(K.turf, 0x2c5a1c, .05); sort(K.fairway, 0x33621f, .07); sort(K.tee, 0x3f7228, .1); sort(K.green, 0x4a8430, .11); sort(K.bunker, 0xa89262, .1); sort(K.hazard, 0x1f4f62, .09); sort(K.court, 0x1f4f3e, .09);
    for (const [k, q] of cells) { const [i, j] = k.split(',').map(Number); for (const [r, c, up] of q) drape(r, c, up); done((i + .5) * 400, (j + .5) * 400); }
    // flags on the greens
    for (const [x, y] of K.flags) { at(x, y, .6); cyl(.03, .03, 2.4, 0xf4f4f0, 0, 1.2, 0, 6); box(.6, .4, .03, 0xd8412f, .32, 2.15, 0); done(x, y); }

    // ---- polo fields: white boards along the sides, goal posts 7.3 m apart at each end, the lines of the rule book
    for (const [x, y, l, w, a] of K.polo) { at(x, y, a); const h0 = H(x, y), c = Math.cos(a), s = Math.sin(a), up = (u, v) => H(x + u * c - v * s, y + u * s + v * c) - h0, line = (u0, v0, u1, v1, wd = .3) => { const L2 = Math.hypot(u1 - u0, v1 - v0), n = Math.ceil(L2 / 8), an = -Math.atan2(v1 - v0, u1 - u0); for (let i = 0; i < n; i++) { const A = i / n, B = (i + 1) / n, pa = up(u0 + (u1 - u0) * A, v0 + (v1 - v0) * A), pb = up(u0 + (u1 - u0) * B, v0 + (v1 - v0) * B), m = (A + B) / 2; add('solid', new THREE.BoxGeometry(L2 / n + .1, .05, wd).rotateZ(Math.atan2(pb - pa, L2 / n)), 0xf2f2ea, u0 + (u1 - u0) * m, (pa + pb) / 2 + .12, v0 + (v1 - v0) * m, 0, an); } };
      for (const t of [-1, 1]) { line(-l / 2, t * w / 2, l / 2, t * w / 2, .2); for (let i = 0; i < l / 8; i++) { const u = -l / 2 + (i + .5) * 8; box(7.9, .5, .12, 0xf4f4ee, u, up(u, t * w / 2) + .2, t * w / 2); }
        line(t * l / 2, -w / 2, t * l / 2, w / 2); line(t * (l / 2 - 27.4), -w / 2, t * (l / 2 - 27.4), w / 2); line(t * (l / 2 - 36.6), -w / 2, t * (l / 2 - 36.6), w / 2); for (const v of [-3.65, 3.65]) { cyl(.14, .16, 4.2, 0xf4f4ee, t * l / 2, up(t * l / 2, v) + 1.6, v, 10); cyl(.17, .17, .5, 0xd8412f, t * l / 2, up(t * l / 2, v) + 3.5, v, 10); } }
      line(0, -w / 2, 0, w / 2); done(x, y); }

    // ---- The Empire: the tall glass front of the lobby on the lagoon side, and the lagoon pool in steps
    { const x = 59437, y = -40177, w = 46, h = 44; at(x, y, 0); const b = 1; box(.5, h, w, 0, -.6, b + h / 2 + 5, 0, 0, 'glass'); for (let i = 0; i <= 8; i++) box(.9, h, .7, 0xe9dcbc, -.7, b + h / 2 + 5, -w / 2 + w * i / 8); for (const v of [5, 16, 27, 38, 49]) box(1, .6, w + 1, 0xb89a62, -.75, v + b, 0); box(2.2, 2, w + 5, 0xe9dcbc, -.6, h + 7, 0); for (const s of [-1, 1]) box(2.4, h + 6, 3, 0xe9dcbc, -.6, h / 2 + 3, s * (w / 2 + 1.8)); done(x, y); }
    { at(59458.8, -40095.2, 0); pic(34, 3.6, words('THE EMPIRE BRUNEI', '#e9dcbc', '#8a6420', '800'), 0, 19, 0, Math.PI / 4); done(59458.8, -40095.2); }
    { at(56754.4, -37728, 0); pic(40, 2.3, words('ROYAL BRUNEI POLO & RIDING CLUB', '#efe9da', '#1f5a3c', '800'), 0, 11.4, 0, 1.446); done(56754.4, -37728); }
    for (const q of K.pool) { const p = []; for (let i = 1; i < q.length; i += 2) p.push([q[i], q[i + 1]]); const cx = p.reduce((a, b) => a + b[0], 0) / p.length, cy = p.reduce((a, b) => a + b[1], 0) / p.length; at(cx, cy, 0); const z = q[0] - H(cx, cy); wallRing(p, z - 5, z + .35, 0xd9cdb2, 'solid', cx, cy); plate(p, 0, cx, cy, z + .12, 'water'); done(cx, cy); }

    // ---- rocks of the breakwaters and islets, in squares of 300 m
    { const cell = new Map(), g = new THREE.IcosahedronGeometry(1, 0), m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), mat = std(0x5f5a52, { roughness: .95, flatShading: true }); for (const r of K.rocks) { const k = Math.floor(r[0] / 300) + ',' + Math.floor(r[1] / 300); (cell.get(k) || cell.set(k, []).get(k)).push(r); }
      for (const [k, rs] of cell) { const [i, j] = k.split(',').map(Number), cx = (i + .5) * 300, cy = (j + .5) * 300, gg = g.clone(); gg.boundingSphere = new THREE.Sphere(V(cx, 0, cy), 220); const im = new THREE.InstancedMesh(gg, mat, rs.length); rs.forEach(([x, y, s], n) => { q.setFromEuler(e.set(x * .7, y * .9, x * .3)); m.compose(V(x, s * .12, y), q, V(s * .95, s * .3, s * .8)); im.setMatrixAt(n, m); }); im.receiveShadow = true; scene.add(im); chunks.push({ x: cx, y: cy, ims: [im] }); } }

    // ---- fishing boats in the small harbour, a guess at their places
    const boat = (x, y, a, c) => { at(x, y, a); const s = new THREE.Shape(); s.moveTo(-3.4, -1); s.lineTo(1.8, -1); s.quadraticCurveTo(3.4, -.6, 4.2, 0); s.quadraticCurveTo(3.4, .6, 1.8, 1); s.lineTo(-3.4, 1); s.closePath(); add('solid', new THREE.ExtrudeGeometry(s, { depth: .9, bevelEnabled: false }), c, 0, 1, 0, QP); box(4.6, .1, 1.6, 0x8a6f4c, -.8, .82, 0); box(1.6, 1.3, 1.4, 0xf0eee6, -1.6, 1.4, 0); box(2, .1, 1.8, c, -1.6, 2.1, 0); done(x, y); };
    for (const [x, y, a, c] of [[57905, -38860, .4, 0x2f6fa8], [57893, -38868, .7, 0x3f8f5a], [57880, -38874, .2, 0xc2472f], [57962, -38902, 1.1, 0x2f6fa8], [57952, -38914, .9, 0xe0b040]]) boat(x, y, a, c);

    // ---- names by the road: the park's stone at Bukit Shahbandar (there is a monument at the entrance; its look here is a guess)
    { const x = 58952, y = -38944; at(x, y, 0); at(x, y, -.82); box(7.6, .7, 2.2, 0x8d8578, 0, .3, 0); box(6.6, 2.4, .7, 0x6f675b, 0, 1.8, 0); const t = words('BUKIT SHAHBANDAR', '#6f675b', '#f3e6b8'); pic(6.2, .95, t, 0, 2.2, .37); pic(6.2, .95, t, 0, 2.2, -.37, Math.PI); const u = words('FOREST RECREATION PARK', '#6f675b', '#f3e6b8'); pic(6, .6, u, 0, 1.3, .37); pic(6, .6, u, 0, 1.3, -.37, Math.PI); done(x, y); }
  }); };
