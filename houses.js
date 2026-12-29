// The real houses of the housing areas (STKRJ, RPN, perumahan and other estates): houses/<area>.bin, made by tools/houses/ (sources and rules in its README).
// Light on purpose: a house is 10 bytes to download and one box with a hipped roof to draw, and only the squares near the car are in the graphics memory.
// Roads, stores and landmarks are not touched. One switch for all, HOUSES_ON in index.html.
window.BejHouses = (() => {
  const P = { cells: [], live: 0, count: 0, replaced: 0 }, NEAR = 1700, FAR = 2200; let D = null;
  const read = (buf, light) => { const v = new DataView(buf); if (v.getUint32(0, false) !== 0x424a4831) throw new Error('not a house file'); const n = v.getUint16(4, true), C = v.getUint16(6, true); let o = 8 + n * 8;
    for (let k = 0; k < n; k++) { const i = v.getInt16(8 + k * 8, true) * C, j = v.getInt16(10 + k * 8, true) * C, m = v.getUint16(12 + k * 8, true), cell = { x: i + C / 2, y: j + C / 2, list: [], out: [], ims: null, light };
      for (let q = 0; q < m; q++, o += 10) { const x = i + v.getUint16(o, true) / 128, y = j + v.getUint16(o + 2, true) / 128; if (!v.getUint8(o + 4)) { cell.out.push([x, y]); continue; }
        const w = v.getUint8(o + 4) / 4, d = v.getUint8(o + 5) / 4, a = v.getUint8(o + 6) / 256 * Math.PI, f = v.getUint8(o + 7); cell.list.push({ x, y, hw: w / 2, hd: d / 2, a, c: Math.cos(a), s: Math.sin(a), w, d, nb: 'house', fl: f & 15, kd: f >> 4, rc: [v.getUint8(o + 8) >> 4, v.getUint8(o + 8) & 15, v.getUint8(o + 9) >> 4], sd: v.getUint8(o + 9) & 15 }); }
      P.cells.push(cell); } };
  P.load = async (areas, more, light) => { const one = async f => { for (let n = 0; ; n++) try { const r = await fetch('houses/' + f + '.bin'); if (!r.ok) throw new Error(f + ' did not load'); return await r.arrayBuffer(); } catch (e) { if (n >= 2) throw e; await new Promise(r => setTimeout(r, 500 * 3 ** n)); } }, rest = more ? Promise.all(areas.map(a => one(a + '-more').catch(() => null))) : []; // the other mapped buildings (tools/houses/build_more_houses.py): a file that does not come is left out, and the rest stays
    // on a weak signal each file is asked for again, twice; one that still does not come leaves only its own area without houses, not the whole country
    let bad = null; const got = await Promise.all(areas.map(a => one(a).catch(e => { bad = e; console.warn('left out:', e.message); return null; }))); if (got.every(b => !b)) throw bad; for (const b of got) if (b) read(b, light); for (const b of await rest) if (b) read(b); return P; };
  // put them among the game's buildings, so that they stop the car and no tree or lamp grows inside one.
  // places: the areas with their own full models (places/, posts/); there the houses stay out, so that no building stands twice
  P.join = ({ boxes, bgrid, places, blocked }) => {
    const inPlace = (x, y) => places.some(J => (x - J.c[0]) ** 2 + (y - J.c[1]) ** 2 < J.r * J.r), hit = (b, x, y) => { const dx = x - b.x, dy = y - b.y; return Math.abs(dx * b.c + dy * b.s) < b.hw + .5 && Math.abs(-dx * b.s + dy * b.c) < b.hd + .5; }, gone = new Set();
    // long flat blocks that the map shows as rows of houses give way to them
    for (const c of P.cells) for (const [x, y] of c.out) if (!inPlace(x, y)) for (const b of bgrid.near(x, y, 0)) if (!b.mcd && !b.lm && !b.nb && !b.site && Math.abs(b.x - x) < .1 && Math.abs(b.y - y) < .1) gone.add(b);
    if (gone.size) { let n = 0; for (const b of boxes) if (!gone.has(b)) boxes[n++] = b; boxes.length = n; for (const [k, a] of bgrid.m) if (a.some(b => gone.has(b))) bgrid.m.set(k, a.filter(b => !gone.has(b))); } P.replaced = gone.size;
    for (const c of P.cells) { c.list = c.list.filter(b => { if (inPlace(b.x, b.y) || blocked(b.x, b.y)) return false; for (const o of bgrid.near(b.x, b.y)) if (o.nb !== 'house' && (hit(o, b.x, b.y) || hit(b, o.x, o.y))) return false; return true; }).map(b => { boxes.push(b); const r = Math.hypot(b.w, b.d) / 2; bgrid.add(b, b.x - r, b.y - r, b.x + r, b.y + r); P.count++; return b; }); }
    P.cells = P.cells.filter(c => c.list.length); };
  P.start = o => { D = o; const { THREE } = o; // like: the game's own roof material, whose photo arrives a little later
    // a hipped roof whose ends slope as steeply as its sides, however long the house is: the ridge is moved in the shader
    const ridge = 'vec3 rs = vec3(length(instanceMatrix[0].xyz), 1., length(instanceMatrix[2].xyz)); transformed.x = sign(position.x) * (abs(position.x) < .4 ? max(.03, .5 - .42 * rs.z / rs.x) : .5);';
    const roof = D.roofMat = new THREE.MeshStandardMaterial({ map: D.like.map, roughness: .7, envMapIntensity: .7, flatShading: true });
    roof.onBeforeCompile = sh => { sh.vertexShader = sh.vertexShader.replace('#include <uv_vertex>', '#ifdef USE_UV\n vUv = (instanceMatrix * vec4(position, 1.)).xz / 2.6;\n#endif').replace('#include <begin_vertex>', '#include <begin_vertex>\n' + ridge); };
    // light: an estate whose real roofs are mostly white and pale green (RPN Meragang). The game's roof photo is orange and would turn them all brown, so there only its pattern is used, not its colour. Roofs that are red on the satellite picture stay as everywhere else
    const pale = D.paleMat = new THREE.MeshStandardMaterial({ map: D.like.map, roughness: .7, envMapIntensity: .7, flatShading: true }), tiles = roof.onBeforeCompile;
    pale.onBeforeCompile = sh => { tiles(sh); sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', '#if defined(USE_MAP) && defined(USE_COLOR)\n vec4 tc = mapTexelToLinear(texture2D(map, vUv)); if (vColor.r > vColor.b * 1.45) diffuseColor *= tc; else { const vec3 LU = vec3(.3, .6, .1); float ta = dot(mapTexelToLinear(texture2D(map, vUv, 12.)).rgb, LU); diffuseColor.rgb = sqrt(vColor / max(.01, dot(vColor, LU))) * mix(1., dot(tc.rgb, LU) / max(.01, ta), .6); }\n#endif'); };
    const dm = D.depthMat = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }); dm.onBeforeCompile = sh => { sh.vertexShader = sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n' + ridge); }; };
  // unit shapes: a wall box without top and floor, and a hipped roof with its underside open
  const shape = roof => { const p = [], n = [], quad = (a, b, c, d) => { for (const q of [a, b, c, a, c, d]) p.push(...q); }; if (roof) { const e = [[-.5, 0, -.5], [.5, 0, -.5], [.5, 0, .5], [-.5, 0, .5]], r = [[-.2, 1, 0], [.2, 1, 0]]; quad(e[0], r[0], r[1], e[1]); quad(e[2], r[1], r[0], e[3]); p.push(...e[1], ...r[1], ...e[2], ...e[3], ...r[0], ...e[0]); }
    else quad([.5, 0, .5], [.5, 0, -.5], [.5, 1, -.5], [.5, 1, .5]), quad([-.5, 0, -.5], [-.5, 0, .5], [-.5, 1, .5], [-.5, 1, -.5]), quad([-.5, 0, .5], [.5, 0, .5], [.5, 1, .5], [-.5, 1, .5]), quad([.5, 0, -.5], [-.5, 0, -.5], [-.5, 1, -.5], [.5, 1, -.5]);
    return p; };
  const WS = shape(false), RS = shape(true);
  const geo = (THREE, pos, c, r) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(pos.length / 3 * 2), 2)); g.computeVertexNormals(); g.boundingSphere = new THREE.Sphere(c, r); return g; };
  const WALL = [0xf4e3b5, 0xdcebcf, 0xd2e2ef, 0xf2d6c6, 0xf8f4ea, 0xf6e6a6, 0xf0efe8, 0xf7f3e8, 0xefe6cf];
  const make = c => { const { THREE, scene, H, L, wallMat } = D, n = c.list.length, gy = H(c.x, c.y), mid = new THREE.Vector3(c.x, gy, c.y), wg = geo(THREE, WS, mid, 420), rg = geo(THREE, RS, mid, 420), kind = new Float32Array(n);
    wg.setAttribute('iKind', new THREE.InstancedBufferAttribute(kind, 1)); wg.setAttribute('iFace', new THREE.InstancedBufferAttribute(new Int8Array(n * 4), 4));
    const walls = new THREE.InstancedMesh(wg, wallMat, n), roofs = new THREE.InstancedMesh(rg, c.light ? D.paleMat : D.roofMat, n), m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), V = (x, y, z) => new THREE.Vector3(x, y, z);
    c.list.forEach((b, i) => { if (b.hid) { m.makeScale(0, 0, 0); walls.setMatrixAt(i, m); roofs.setMatrixAt(i, m); return; } const at = (u, v) => H(b.x + u * b.hw * b.c - v * b.hd * b.s, b.y + u * b.hw * b.s + v * b.hd * b.c), g = [at(-1, -1), at(1, -1), at(1, 1), at(-1, 1)], lo = Math.min(...g), top = Math.max(H(b.x, b.y), (lo + Math.max(...g)) / 2) + (b.fl * 3.1 + .3), lw = b.w >= b.d, small = b.w * b.d < 45;
      const h = small ? top - .5 : top; kind[i] = b.kd ? 0 : 1; q.setFromEuler(e.set(0, -b.a, 0)); m.compose(V(b.x, lo - 1.2, b.y), q, V(b.w, h - lo + 1.2, b.d)); walls.setMatrixAt(i, m); walls.setColorAt(i, L(b.kd ? 0xf1ede2 : WALL[b.sd % WALL.length]));
      const L1 = Math.max(b.w, b.d) + 1.2, L2 = Math.min(b.w, b.d) + 1.2; q.setFromEuler(e.set(0, -b.a - (lw ? 0 : Math.PI / 2), 0)); m.compose(V(b.x, h - .05, b.y), q, V(L1, b.kd === 3 ? .15 : Math.min(L2 * (b.kd ? .2 : .3), 4.2), L2)); roofs.setMatrixAt(i, m); roofs.setColorAt(i, L((b.rc[0] << 16 | b.rc[1] << 8 | b.rc[2]) * 17)); });
    roofs.customDepthMaterial = D.depthMat; for (const im of [walls, roofs]) { im.castShadow = im.receiveShadow = true; im.matrixAutoUpdate = false; scene.add(im); } c.ims = [walls, roofs]; P.live++; };
  const drop = c => { for (const im of c.ims) { D.scene.remove(im); im.geometry.dispose(); im.dispose(); } c.ims = null; P.live--; };
  // mine.js: a player's own house stands here, so this one is left out, or comes back
  P.hide = (b, on) => { b.hid = on; const c = P.cells.find(c => c.ims && c.list.includes(b)); if (c) { drop(c); make(c); } };
  // called twice a second: at most two new squares each time, the nearest first, or all of them when the game starts or the car is moved
  P.follow = (x, y) => { if (!D) return; const M = D.roofMat, Q = D.like; if (M.map !== Q.map) { M.map = Q.map; M.color.copy(Q.color); M.needsUpdate = true; D.paleMat.map = Q.map; D.paleMat.color.copy(Q.color); D.paleMat.needsUpdate = true; } const want = []; let close = false; for (const c of P.cells) { const d = Math.hypot(c.x - x, c.y - y); if (c.ims) { if (d > FAR) drop(c); } else if (d < NEAR) { want.push([d, c]); if (d < 700) close = true; } }
    want.sort((a, b) => a[0] - b[0]); for (const [, c] of close ? want : want.slice(0, 2)) make(c); };
  return P;
})();
