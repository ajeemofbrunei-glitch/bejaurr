// The streets of Bandar's built-up districts: kerbs, cut grass, no banana plants or bare earth at the roadside, and cars in the painted bays.
// One switch: STREETS_ON in index.html; ?streets=off shows the streets as they were. No road, route, sign or traffic is changed here.
// The shops themselves are places/kiulap.js, menglait.js, regent.js and matamata.js (tools/places/build_places.py). What is known and what is a guess: tools/streets/README.md
window.BejStreets = (() => {
  const P = { on: [], cars: [] };
  // each district as an outline, in the game's metres (x east, y south), drawn round what the free map shows as built up
  const ZONES = {
    gadong: [[65760, -34640], [66420, -34690], [66640, -34420], [67020, -34420], [67480, -34260], [67840, -33900], [68040, -33520], [68290, -33300], [68270, -33000], [68080, -32860], [68080, -32520], [67960, -32400], [67480, -32440], [67300, -32600], [66760, -32560], [66560, -32780], [66640, -33000], [66300, -33120], [66020, -33420], [65700, -33420], [65700, -33800]],
    ripas: [[67950, -32100], [68000, -31750], [68300, -31420], [68650, -31550], [69000, -31820], [69150, -32050], [69250, -32150], [69020, -32500], [69150, -32950], [69180, -33300], [68600, -33300], [68290, -33300], [68270, -33000], [68080, -32860], [68080, -32520], [68400, -32480], [68400, -32350]],
    mabohai: [[69000, -33300], [69180, -33300], [69430, -33620], [69400, -33800], [69250, -33760], [69050, -33480]],
    beribi: [[63200, -30350], [64000, -30350], [64200, -30600], [64700, -31300], [64750, -31600], [65500, -31600], [65600, -31500], [65900, -31500], [65900, -32350], [65000, -32300], [64900, -32500], [64900, -33100], [64550, -33100], [64550, -32300], [64150, -32100], [64250, -31500], [63900, -30850], [63200, -30650]],
    jangsak: [[60300, -30320], [60880, -30420], [61150, -30380], [61450, -30490], [61650, -30460], [61880, -30620], [62050, -30600], [62300, -30450], [63200, -30560], [63200, -30330], [62950, -30240], [62250, -30180], [61950, -30200], [61300, -30220], [61100, -30160], [60880, -30200], [60300, -30090]],
    batu: [[65150, -33450], [65700, -33420], [65700, -33800], [65745, -34300], [65650, -34200], [65350, -34150], [65150, -34050], [65250, -33700]],
    estate: [[65050, -34300], [65300, -34350], [65400, -34050], [65650, -33750], [65600, -33600], [65150, -33800]],
    gadongside: [[64550, -33050], [64700, -33350], [65150, -33800], [65180, -33440], [65050, -33350], [64900, -33050]],
    menglait: [[66960, -34280], [67000, -34560], [67500, -34480], [67900, -34350], [67840, -33900], [67480, -34255], [67020, -34415]],
    serusop: [[69350, -37200], [69380, -37680], [69900, -37780], [70350, -37760], [70350, -37480], [70050, -37330], [69500, -37130]],
    anggerek: [[69080, -36200], [69080, -37450], [69350, -37500], [69420, -37250], [69500, -36950], [69900, -36450], [70000, -36200], [69500, -36250]],
    manggis: [[71050, -37300], [71100, -37800], [71250, -38000], [71550, -38200], [72100, -38300], [72250, -37900], [71900, -37700], [71500, -37400]],
    lambak: [[70050, -40850], [70050, -41200], [70500, -41350], [70500, -41800], [70900, -42100], [71200, -42100], [71200, -41700], [70850, -41300], [70700, -40850]],
    salambigar: [[73250, -40350], [73350, -41000], [73350, -41350], [73650, -41450], [73950, -41300], [74400, -41700], [74600, -41650], [74200, -41050], [73850, -40800], [73500, -40350]],
    salamind: [[73550, -42000], [73550, -42400], [73850, -42700], [74450, -42700], [74650, -42000]],
  };
  const PLACES = { gadong: ['gadong', 'kiulap', 'menglait', 'regent', 'matamata', 'gadongw', 'kumbang'], ripas: ['ripas', 'mabohai', 'mabohaimall'], beribi: ['beribi', 'beribiw', 'thewalk', 'telanai', 'warisan'], jangsak: ['jangsak', 'jangsakw'], batu: ['estet'], menglait: ['penghubung'],
    serusop: ['serusop'], anggerek: ['anggerek'], manggis: ['manggis'], lambak: ['lambind', 'abraco'], salambigar: ['salam', 'onecity'], salamind: ['salamind'] };
  const hash = n => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); }, spot = (x, y) => hash(Math.round(x * 2) * .731 + Math.round(y * 2) * 1.373);

  // ---- is this place inside a district? asked for every tuft of grass, so the outlines are laid on a chequer of 10 m first
  const C = 10; let grid = null, gx = 0, gy = 0, gn = 0, gm = 0;
  const inside = (Z, x, y) => { let c = false; for (let i = 0, j = Z.length - 1; i < Z.length; j = i++) { const [ax, ay] = Z[i], [bx, by] = Z[j]; if ((ay > y) !== (by > y) && x < (bx - ax) * (y - ay) / (by - ay) + ax) c = !c; } return c; };
  P.start = () => { P.on = Object.keys(ZONES); const all = P.on.flatMap(k => ZONES[k]), xs = all.map(p => p[0]), ys = all.map(p => p[1]); gx = Math.min(...xs); gy = Math.min(...ys); gn = Math.ceil((Math.max(...xs) - gx) / C); gm = Math.ceil((Math.max(...ys) - gy) / C); grid = new Uint8Array(gn * gm);
    for (const k of P.on) { const Z = ZONES[k], x0 = Math.min(...Z.map(p => p[0])), x1 = Math.max(...Z.map(p => p[0])), y0 = Math.min(...Z.map(p => p[1])), y1 = Math.max(...Z.map(p => p[1])); for (let j = Math.floor((y0 - gy) / C); j < Math.min(gm, (y1 - gy) / C); j++) for (let i = Math.floor((x0 - gx) / C); i < Math.min(gn, (x1 - gx) / C); i++) if (inside(Z, gx + (i + .5) * C, gy + (j + .5) * C)) grid[j * gn + i] = 1; }
    return P; };
  P.in = (x, y) => { const i = Math.floor((x - gx) / C), j = Math.floor((y - gy) / C); return i >= 0 && j >= 0 && i < gn && j < gm && grid[j * gn + i] === 1; };

  // ---- kerbs where the game had none: small streets, dual carriageways and stretches with few houses. Open where another road joins and where a paved yard meets the road, so nobody seems to drive over a kerb
  P.kerbs = (w, { densify, edges, segs, segDist, H, RY, rw, isTrunk, townAt, raised, lift, paved }, A, I) => { if (w.sea || w.navAp || w.r3 && (w.r3.tunnel || /motorway|trunk/.test(w.r3.cls)) || !w.p.some(q => P.in(q[0], q[1]))) return; const plain = isTrunk || w.t === 'R', pts = densify(w.p, 6), n = pts.length, hw = rw / 2;
    const ok = pts.map(q => P.in(q[0], q[1]) && !raised(q[0], q[1]) && Math.abs(lift(q[0], q[1])) < .3 && (plain || !townAt(q[0], q[1])));
    for (const sd of [1, -1]) { let run = []; const flush = () => { if (run.length > 1) edges(run, rw, -.25, .4, (x, z) => H(x, z) + RY - .02 + lift(x, z), A, I, [sd]); run = []; };
      for (let i = 0; i < n; i++) { let good = ok[i]; if (good) { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / l * sd, ny = (b[0] - a[0]) / l * sd, x = pts[i][0] + nx * (hw + .3), y = pts[i][1] + ny * (hw + .3);
          for (const s of segs.near(x, y, 1)) if (s.wid !== w && segDist(s, x, y).d < s.w / 2 + .5) { good = false; break; } if (good) for (const s of segs.near(x, y, 1)) if (s.wid !== w && segDist(s, x + nx * 1.6, y + ny * 1.6).d < s.w / 2) { good = false; break; } /* no room for a strip of grass there */ if (good && paved(x + nx * 1.4, y + ny * 1.4)) good = false; }
        if (good) run.push(pts[i]); else flush(); } flush(); } };

  // ---- plants: at a town roadside no banana plants, bamboo, ferns or wild bushes; trees where the land cover map shows trees, and a few shade trees and palms elsewhere
  const WILD = /banana|bamboo|monstera|fern/, KEEP = { island_tree_03: .12, 'coconut-palm': .5 };
  P.plants = (id, list, forest) => { const o = list.filter(t => !P.in(t[0], t[1]) || !WILD.test(id) && (forest(t[0], t[1]) || spot(t[0], t[1]) < (KEEP[id] || .2))); P.cut = (P.cut || 0) + list.length - o.length; return o; };

  // ---- the shops' colours. Photos of Kiulap and Gadong show cream, peach and pale grey tiles and dark red tiled roofs. Where no photo shows a building, its wall takes one of those colours by lot; the roof keeps the colour seen from above, and a reddish one becomes a tiled hip roof
  const TILE = ['#ece4d2', '#e9d3b6', '#f0efe9', '#e8dcb4', '#dfe0dc', '#ead9cc', '#e3e6e2'];
  const look = (J, k) => { J.lean = true; J.far = 2400; if (k === 'gadong') return; for (const b of J.b) { if (!b.w && b.k !== 1 && b.k !== 8) b.w = TILE[Math.floor(spot(b.p[0], b.p[1]) * TILE.length)]; if (!b.r || b.roofType || b.k !== 2) continue; const v = [1, 3, 5].map(i => parseInt(b.r.slice(i, i + 2), 16)); if (v[0] - v[2] < 36 || b.x[1] > 4) continue; b.roofType = 'hip'; const m = (v[0] + v[1] + v[2]) / 3; b.r = '#' + v.map((q, i) => Math.max(0, Math.min(255, Math.round((m + (q - m) * 1.7) * .84))).toString(16).padStart(2, '0')).join(''); } };

  // ---- cars in the painted bays. Two bay lines side by side, 2.5 m apart, make one bay
  P.join = ({ boxes, bgrid, site }) => { const T = window.BEJ_PLACES || {}; for (const k of P.on.flatMap(z => PLACES[z] || [])) { const J = T[k]; if (!J) continue; look(J, k); const B = J.bays, X = v => J.c[0] + v / 10, Y = v => J.c[1] + v / 10;
      for (let i = 0; i + 7 < B.length; i += 4) { const a = [X(B[i]), Y(B[i + 1])], b = [X(B[i + 2]), Y(B[i + 3])], c = [X(B[i + 4]), Y(B[i + 5])], d = [X(B[i + 6]), Y(B[i + 7])], wa = Math.hypot(c[0] - a[0], c[1] - a[1]), wb = Math.hypot(d[0] - b[0], d[1] - b[1]); if (wa < 2.2 || wa > 2.8 || wb < 2.2 || wb > 2.8) continue;
        const x = (a[0] + b[0] + c[0] + d[0]) / 4, y = (a[1] + b[1] + c[1] + d[1]) / 4, r = spot(x, y); if (r > .58 || site(x, y) || [...bgrid.near(x, y, 1)].some(o => { const u = (x - o.x) * o.c + (y - o.y) * o.s, v = -(x - o.x) * o.s + (y - o.y) * o.c; return Math.abs(u) < o.hw + 1 && Math.abs(v) < o.hd + 1; })) continue; const h = Math.atan2(b[1] - a[1], b[0] - a[0]) + (hash(r * 91) < .7 ? 0 : Math.PI);
        P.cars.push([x, y, h, Math.floor(hash(r * 37 + 5) * 9), hash(r * 53) < .4 ? 1.16 : 1]); const o = { x, y, hw: 2.1, hd: .85, w: 4.2, d: 1.7, a: h, c: Math.cos(h), s: Math.sin(h), nb: true, car: true }; boxes.push(o); bgrid.add(o, x - 2.3, y - 2.3, x + 2.3, y + 2.3); } } };
  const carShape = (THREE, L) => { const p = [], c = [], WHITE = L(0xffffff), GLASS = L(0x20262b), DARK = L(0x15171a), quad = (k, a, b, d, e) => { p.push(...a, ...b, ...d, ...a, ...d, ...e); for (let i = 0; i < 6; i++) c.push(k.r, k.g, k.b); };
    const slab = (k, line, y0, w0, w1) => { for (let i = 1; i < line.length; i++) { const [ax, ay, at] = line[i - 1], [bx, by, bt] = line[i], u = at ? w1 : w0, v = bt ? w1 : w0; quad(k, [ax, ay, u], [ax, ay, -u], [bx, by, -v], [bx, by, v]); quad(k, [ax, y0, w0], [ax, ay, u], [bx, by, v], [bx, y0, w0]); quad(k, [bx, y0, -w0], [bx, by, -v], [ax, ay, -u], [ax, y0, -w0]); } };
    slab(WHITE, [[-2.05, .3], [-2.1, .66], [-2.03, .98, 1], [1.05, .97, 1], [1.9, .84, 1], [2.08, .6], [2.06, .3]], .28, .86, .81); slab(GLASS, [[-1.96, .97], [-1.62, 1.44, 1], [.3, 1.46, 1], [1.1, .96]], .96, .8, .67); slab(WHITE, [[-1.68, 1.44], [-1.5, 1.52, 1], [.15, 1.53, 1], [.36, 1.46]], 1.44, .69, .64);
    for (const u of [-1.3, 1.32]) for (const s of [-1, 1]) { const N = 8, R = i => [u + Math.cos(i / N * 6.2832) * .32, .32 + Math.sin(i / N * 6.2832) * .32]; for (let i = 0; i < N; i += 2) { const [A, B, D] = [R(i), R(i + 1), R(i + 2)], z = s * .87, E = [[u, .32, z], [...A, z], [...B, z], [...D, z]]; if (s > 0) quad(DARK, ...E); else quad(DARK, E[0], E[3], E[2], E[1]); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); g.computeVertexNormals(); return g; };
  // all parked cars are one set, filled with those near the player: one thing to draw, however many bays there are
  let set = null, at = [1e9, 1e9], cells = null, Hh = null, tint = null;
  P.draw = ({ THREE, scene, H, L, small }) => { if (!P.cars.length) return; Hh = H; P.most = small ? 90 : 160; P.reach = small ? 120 : 170; tint = [0xf1f1ee, 0xf1f1ee, 0x1b1e22, 0x9ba0a4, 0x7d1a20, 0x24406b, 0xc9ccce, 0x4a4f54, 0x2f4a45].map(L); cells = new Map(); for (const q of P.cars) { const k = Math.floor(q[0] / 100) * 100003 + Math.floor(q[1] / 100), a = cells.get(k); a ? a.push(q) : cells.set(k, [q]); }
    set = new THREE.InstancedMesh(carShape(THREE, L), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .42, metalness: .15, side: THREE.DoubleSide }), P.most); set.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(P.most * 3).fill(1), 3); set.instanceMatrix.setUsage(THREE.DynamicDrawUsage); set.count = 0; set.visible = false; set.frustumCulled = false; set.castShadow = !small; set.receiveShadow = true; set.matrixAutoUpdate = false; scene.add(set); };
  P.follow = (x, y) => { if (!set || Math.hypot(x - at[0], y - at[1]) < 20) return; at = [x, y]; const near = [], i0 = Math.floor(x / 100), j0 = Math.floor(y / 100); for (let i = i0 - 2; i <= i0 + 2; i++) for (let j = j0 - 2; j <= j0 + 2; j++) for (const q of cells.get(i * 100003 + j) || []) { const d = Math.hypot(q[0] - x, q[1] - y); if (d < P.reach) near.push([d, q]); }
    near.sort((a, b) => a[0] - b[0]); const n = Math.min(P.most, near.length), A = set.instanceMatrix.array, K = set.instanceColor.array; for (let i = 0; i < n; i++) { const [px, py, h, c, z] = near[i][1], o = i * 16, co = Math.cos(h), si = Math.sin(h); A[o] = co; A[o + 1] = 0; A[o + 2] = si; A[o + 4] = 0; A[o + 5] = z; A[o + 6] = 0; A[o + 8] = -si; A[o + 9] = 0; A[o + 10] = co; A[o + 12] = px; A[o + 13] = Hh(px, py) + .08; A[o + 14] = py; A[o + 15] = 1; K[i * 3] = tint[c].r; K[i * 3 + 1] = tint[c].g; K[i * 3 + 2] = tint[c].b; }
    set.count = n; set.visible = n > 0; set.instanceMatrix.needsUpdate = set.instanceColor.needsUpdate = true; };
  return P;
})();
