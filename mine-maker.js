// Bejaurr photo maker (prototype): turns a short description of a house or a car into a light 3D model.
// The description ("recipe") is what the AI writes after looking at a photo. No photo is needed to draw the model.
(function (root) {
  'use strict';
  const clamp = (v, a, b, d) => { v = +v; return Number.isFinite(v) ? Math.min(b, Math.max(a, v)) : d; };
  const hex = (v, d) => /^#[0-9a-f]{6}$/i.test(String(v || '')) ? String(v).toLowerCase() : d;
  const pick = (v, list, d) => list.includes(v) ? v : d;
  const words = (v, n) => (Array.isArray(v) ? v : []).filter(s => typeof s === 'string').slice(0, n).map(s => s.slice(0, 90));
  const SIDES = ['front', 'left', 'right', 'back'];
  const ITEMS = ['window', 'arched', 'louvre', 'door', 'sliding', 'balcony', 'garage_door', 'ac'];

  // every value is checked and limited here, so a wrong or silly answer can never break the game
  function cleanHouse(r) {
    r = r && typeof r === 'object' ? r : {};
    const o = { kind: 'house' }, w = r.walls || {}, rf = r.roof || {}, g = r.ground_extension || {}, p = r.recess || null;
    o.storeys = Math.round(clamp(r.storeys, 1, 3, 2));
    o.width = clamp(r.width, 5, 26, 11); o.depth = clamp(r.depth, 5, 26, 10); o.stilts = clamp(r.stilts, 0, 3.2, 0);
    o.walls = { lower: hex(w.lower, '#f0e8d2'), upper: hex(w.upper, hex(w.lower, '#f0e8d2')), trim: hex(w.trim, '#ffffff'), base: hex(w.base, hex(w.lower, '#f0e8d2')) };
    o.bands = Math.round(clamp(r.bands, 0, 3, 0));
    o.roof = { shape: pick(rf.shape, ['hip', 'gable', 'flat'], 'hip'), ridge: pick(rf.ridge, ['along_front', 'front_to_back'], o.width >= o.depth ? 'along_front' : 'front_to_back'), pitch: clamp(rf.pitch, 8, 45, 24), colour: hex(rf.colour, '#8c3a32'), material: pick(rf.material, ['tile', 'metal'], 'tile'), eave: clamp(rf.eave, 0, 1.6, .8), fascia: hex(rf.fascia, '#f4f1ea') };
    o.ground_extension = { front: clamp(g.front, 0, 8, 0), left: clamp(g.left, 0, 8, 0), right: clamp(g.right, 0, 8, 0), back: clamp(g.back, 0, 8, 0), roof: hex(g.roof, o.roof.colour), material: pick(g.material, ['tile', 'metal'], 'metal'), fascia: hex(g.fascia, o.roof.fascia) };
    if (o.storeys === 1) for (const s of SIDES) o.ground_extension[s] = 0;
    o.recess = p && typeof p === 'object' ? { side: pick(p.side, ['front', 'left', 'right'], 'front'), at: pick(p.at, ['left', 'middle', 'right'], 'left'), width: clamp(p.width, 1.2, 8, 2.5), depth: clamp(p.depth, .8, 4, 1.8), railing: !!p.railing, pillar: hex(p.pillar, o.walls.trim) } : null;
    o.wings = (Array.isArray(r.wings) ? r.wings : []).slice(0, 2).map(q => ({ side: pick(q.side, ['front', 'left', 'right'], 'front'), at: clamp(q.at, 0, 1, .25), width: clamp(q.width, 2, 10, 4), depth: clamp(q.depth, .4, 5, 1.4), storeys: Math.round(clamp(q.storeys, 1, o.storeys, o.storeys)), roof: pick(q.roof, ['gable', 'hip', 'flat'], 'gable') }));
    o.porches = (Array.isArray(r.porches) ? r.porches : []).slice(0, 2).map(q => ({ type: pick(q.type, ['carport', 'entry'], 'carport'), side: pick(q.side, ['front', 'left', 'right'], 'front'), at: clamp(q.at, 0, 1, .5), width: clamp(q.width, 1.6, 12, 5.5), depth: clamp(q.depth, 1.2, 9, 5), height: clamp(q.height, 2.2, 5, 2.9), roof: pick(q.roof, ['flat', 'gable', 'hip'], 'flat'), colour: hex(q.colour, o.roof.colour), pillar: hex(q.pillar, o.walls.trim), material: pick(q.material, ['tile', 'metal'], 'metal') }));
    o.frame = hex(r.frame, '#e9e9e6'); o.glass = hex(r.glass, '#1f2c36'); o.sill = r.sill ? hex(r.sill, null) : null; o.door = hex(r.door, '#5a3524'); o.railing = hex(r.railing, '#b9b9b4');
    o.openings = (Array.isArray(r.openings) ? r.openings : []).slice(0, 48).map(q => q && ({ side: pick(q.side, SIDES, 'front'), floor: Math.round(clamp(q.floor, 1, o.storeys, 1)), type: pick(q.type, ITEMS, 'window'), x: clamp(q.x, .02, .98, .5), w: clamp(q.w, .3, 6, 1.4), h: clamp(q.h, .3, 2.8, 1.3), sill: q.sill === undefined || q.sill === null ? null : clamp(q.sill, 0, 2.4, null) })).filter(Boolean);
    const f = r.fence || {}; o.fence = { type: pick(f.type, ['none', 'brick', 'wall', 'grille'], 'none'), height: clamp(f.height, .3, 2.2, 1.2), colour: hex(f.colour, '#d9d2c2') };
    o.extras = (Array.isArray(r.extras) ? r.extras : []).filter(e => ['water_tank', 'plants', 'aerial'].includes(e));
    o.seen = words(r.seen, 6); o.guessed = words(r.guessed, 8); o.notes = String(r.notes || '').slice(0, 240); o.match = Math.round(clamp(r.match, 0, 100, 60));
    return o;
  }
  const BODIES = ['compact', 'hatchback', 'sedan', 'wagon', 'coupe', 'sports', 'mpv', 'suv', 'offroader', 'pickup'];
  const CAR_X = ['roof_rails', 'side_steps', 'spoiler', 'roof_rack', 'bed_bar', 'bed_cover', 'bull_bar'];
  function cleanCar(r) {
    r = r && typeof r === 'object' ? r : {};
    const D = { compact: [3.6, 1.6, 1.5], hatchback: [4.0, 1.7, 1.5], sedan: [4.6, 1.78, 1.46], wagon: [4.6, 1.78, 1.5], coupe: [4.4, 1.8, 1.36], sports: [4.3, 1.85, 1.24], mpv: [4.6, 1.75, 1.75], suv: [4.6, 1.85, 1.72], offroader: [4.5, 1.9, 1.85], pickup: [5.3, 1.85, 1.8] };
    const o = { kind: 'car' }; o.body = pick(r.body, BODIES, 'sedan'); const d = D[o.body], w = r.wheels || {};
    o.length = clamp(r.length, d[0] * .85, d[0] * 1.15, d[0]); o.width = clamp(r.width, d[1] * .9, d[1] * 1.12, d[1]); o.height = clamp(r.height, d[2] * .85, d[2] * 1.18, d[2]);
    o.colour = hex(r.colour, '#9aa1a8'); o.finish = pick(r.finish, ['metallic', 'solid', 'matt'], 'metallic'); o.lower_colour = r.lower_colour ? hex(r.lower_colour, null) : null;
    o.wheels = { size: clamp(w.size, .5, .95, .66), colour: hex(w.colour, '#b9bdc1') }; o.glass = pick(r.glass, ['clear', 'tinted'], 'tinted');
    o.extras = (Array.isArray(r.extras) ? r.extras : []).filter(e => CAR_X.includes(e));
    o.seen = words(r.seen, 6); o.guessed = words(r.guessed, 8); o.notes = String(r.notes || '').slice(0, 240); o.match = Math.round(clamp(r.match, 0, 100, 60));
    return o;
  }

  // ---------- a small mesh builder: every surface goes into one of a few buckets, so a whole house is about five draw calls ----------
  function Mesher(THREE) {
    const B = {}, col = c => { const k = new THREE.Color(c); return k.convertSRGBToLinear(); }, cache = {};
    const C = c => cache[c] || (cache[c] = col(c));
    const buf = n => B[n] || (B[n] = { p: [], n: [], u: [], c: [] });
    const M = { B,
      // a, b, c, d counter-clockwise seen from outside; uv in metres unless given
      quad(bk, a, b, c, d, color, uv, shade) { M.tri(bk, a, b, c, color, uv && [uv[0], uv[1], uv[2]], shade); M.tri(bk, a, c, d, color, uv && [uv[0], uv[2], uv[3]], shade); },
      tri(bk, a, b, c, color, uv, shade) { const q = buf(bk), e = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], f = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], n = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]], l = Math.hypot(...n) || 1, k = C(color), s = shade || 1;
        [a, b, c].forEach((v, i) => { q.p.push(...v); q.n.push(n[0] / l, n[1] / l, n[2] / l); q.c.push(k.r * s, k.g * s, k.b * s); if (uv) q.u.push(...uv[i]); else { const ax = Math.abs(n[1]) > Math.max(Math.abs(n[0]), Math.abs(n[2])) ? [v[0], v[2]] : Math.abs(n[0]) > Math.abs(n[2]) ? [v[2], v[1]] : [v[0], v[1]]; q.u.push(ax[0], ax[1]); } }); },
      // an upright box in a frame F (origin, along, out): u0..u1 along the wall, v0..v1 up, w0..w1 outwards
      box(bk, F, u0, u1, v0, v1, w0, w1, color, faces) { const P = (u, v, w) => F.at(u, v, w), a = [P(u0, v0, w1), P(u1, v0, w1), P(u1, v1, w1), P(u0, v1, w1)], b = [P(u0, v0, w0), P(u1, v0, w0), P(u1, v1, w0), P(u0, v1, w0)], X = faces || 'fblrtd';
        const q = (p1, p2, p3, p4) => F.flip ? M.quad(bk, p4, p3, p2, p1, color) : M.quad(bk, p1, p2, p3, p4, color);
        if (X.includes('f')) q(a[0], a[1], a[2], a[3]); if (X.includes('b')) q(b[1], b[0], b[3], b[2]); if (X.includes('l')) q(b[0], a[0], a[3], b[3]); if (X.includes('r')) q(a[1], b[1], b[2], a[2]); if (X.includes('t')) q(a[3], a[2], b[2], b[3]); if (X.includes('d')) q(b[0], b[1], a[1], a[0]); },
      meshes(mats) { const g = new THREE.Group(); let tris = 0; for (const k in B) { const q = B[k], geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(q.p, 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(q.n, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(q.u, 2)); geo.setAttribute('color', new THREE.Float32BufferAttribute(q.c, 3)); const m = new THREE.Mesh(geo, mats[k]); m.castShadow = k !== 'glass'; m.receiveShadow = true; g.add(m); tris += q.p.length / 9; } g.userData.tris = tris; g.userData.draws = Object.keys(B).length; return g; } };
    return M;
  }
  // a wall's own frame: origin at its left end seen from outside, u to the right, v up, w outwards
  const frame = (ox, oz, ux, uz, len) => ({ len, at: (u, v, w) => [ox + ux * u - uz * w, v, oz + uz * u + ux * w], flip: false, ox, oz, ux, uz });

  function buildHouse(THREE, recipe, mats) {
    const R = cleanHouse(recipe), M = Mesher(THREE), FH = 3.1, S = R.stilts, W = R.width, D = R.depth, E = R.ground_extension;
    // upper block, centred; ground block with the extensions
    const U = { x0: -W / 2, x1: W / 2, z0: -D / 2, z1: D / 2 }, G = { x0: U.x0 - E.left, x1: U.x1 + E.right, z0: U.z0 - E.back, z1: U.z1 + E.front };
    const sideFrame = (b, s) => s === 'front' ? frame(b.x0, b.z1, 1, 0, b.x1 - b.x0) : s === 'back' ? frame(b.x1, b.z0, -1, 0, b.x1 - b.x0) : s === 'right' ? frame(b.x1, b.z1, 0, -1, b.z1 - b.z0) : frame(b.x0, b.z0, 0, 1, b.z1 - b.z0);
    const ext = E.front + E.left + E.right + E.back > .05, rise = clamp(Math.max(E.front, E.left, E.right, E.back) * .22, .4, 1, .6), y1 = ext ? S + 2.85 : S + FH, y2 = ext ? y1 + rise : y1, topY = y2 + FH * (R.storeys - 1);
    const wall = (F, u0, u1, v0, v1, w, color) => { const a = F.at(u0, v0, w), b = F.at(u1, v0, w), c = F.at(u1, v1, w), d = F.at(u0, v1, w), ao = .82; // a touch darker near the ground
      const q = M; q.quad('wall', a, b, c, d, color, [[u0, v0], [u1, v0], [u1, v1], [u0, v1]], v0 <= S + .01 && S < .1 ? 1 : 1); };
    // ---- ground storey with an optional recessed porch
    const rc = R.recess, GB = R.storeys > 1 ? G : U; let notch = null;
    for (const s of SIDES) { const F = sideFrame(GB, s); let cuts = null;
      if (rc && rc.side === s) { const w = Math.min(rc.width, F.len - 1.5), a = rc.at === 'left' ? 0 : rc.at === 'right' ? F.len - w : (F.len - w) / 2; cuts = [a, a + w]; notch = { s, F, a, b: a + w, d: rc.depth }; }
      const lo = S, hi = y1;
      if (!cuts) { wall(F, 0, F.len, lo, hi, 0, R.walls.lower); continue; }
      if (cuts[0] > .05) wall(F, 0, cuts[0], lo, hi, 0, R.walls.lower); if (cuts[1] < F.len - .05) wall(F, cuts[1], F.len, lo, hi, 0, R.walls.lower);
      wall(F, cuts[0], cuts[1], lo, hi, -rc.depth, R.walls.lower); }
    if (notch) { const { F, a, b, d } = notch, col = R.walls.lower, P = (u, v, w) => F.at(u, v, w);
      if (a > .05) M.quad('wall', P(a, S, 0), P(a, S, -d), P(a, y1, -d), P(a, y1, 0), col, [[0, S], [d, S], [d, y1], [0, y1]]);
      if (b < F.len - .05) M.quad('wall', P(b, S, -d), P(b, S, 0), P(b, y1, 0), P(b, y1, -d), col, [[0, S], [d, S], [d, y1], [0, y1]]);
      M.box('trim', F, a, b, S, S + .14, -d, 0, '#c9c2b4', 'ftlr');
      for (const u of [a + .16, b - .16]) M.box('trim', F, u - .16, u + .16, S, y1, -.32, 0, R.recess.pillar);
      if (R.recess.railing) { const n = Math.max(2, Math.round((b - a) / .13)); M.box('trim', F, a, b, S + 1.0, S + 1.06, -.19, -.13, R.railing); M.box('trim', F, a, b, S + .22, S + .27, -.18, -.14, R.railing); for (let i = 0; i <= n; i++) { const u = a + (b - a) * i / n; M.box('trim', F, u - .012, u + .012, S + .22, S + 1.0, -.175, -.15, R.railing, 'flr'); } } }
    // on a corner recess the side wall next to it is open too
    // ---- upper storeys
    if (R.storeys > 1) for (const s of SIDES) { const F = sideFrame(U, s); wall(F, 0, F.len, y1, topY, 0, R.walls.upper); }
    // ---- white bands and the base line
    for (const s of SIDES) { const F = sideFrame(GB, s), skip = notch && notch.s === s ? notch : null; const segs = skip ? [[0, skip.a], [skip.b, F.len]] : [[0, F.len]];
      for (const [a, b] of segs) if (b - a > .1) { for (let i = 1; i <= R.bands; i++) { const v = S + FH * (i / (R.bands + 1)) * .95; M.box('trim', F, a, b, v - .035, v + .035, 0, .02, R.walls.trim, 'ftd'); } if (S < .1) M.box('trim', F, a, b, S, S + .28, 0, .03, R.walls.base, 'ft'); } }
    if (S > .1) { for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) { const x = U.x0 + .3 + (W - .6) * i / 3, z = U.z0 + .3 + (D - .6) * j / 2; M.box('trim', frame(x, z, 1, 0, 1), -.13, .13, 0, S, -.13, .13, R.walls.trim, 'fblr'); } const a = [U.x0, S, U.z0], b = [U.x1, S, U.z0], c = [U.x1, S, U.z1], d = [U.x0, S, U.z1]; M.quad('trim', a, b, c, d, '#7d6a55');
      const F = sideFrame(U, 'front'), n = Math.ceil(S / .19); for (let i = 0; i < n; i++) M.box('trim', F, W / 2 - .7, W / 2 + .7, 0, S - i * S / n, i * .27, (i + 1) * .27, '#b9b1a2', 'ftlr'); }

    // ---------- roofs ----------
    const tan = Math.tan(R.roof.pitch * Math.PI / 180);
    const slope = (bk, a, b, c, d, color) => { // a,b along the eave, c,d at the top; uv: along the eave and up the slope
      const ex = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], L = Math.hypot(...ex), t = ex.map(v => v / L), uv = p => { const q = [p[0] - a[0], p[1] - a[1], p[2] - a[2]], u = q[0] * t[0] + q[1] * t[1] + q[2] * t[2]; return [u, Math.sqrt(Math.max(0, q[0] * q[0] + q[1] * q[1] + q[2] * q[2] - u * u))]; };
      M.tri(bk, a, b, c, color, [uv(a), uv(b), uv(c)]); if (d) M.tri(bk, a, c, d, color, [uv(a), uv(c), uv(d)]); };
    const ridgeCap = (p, q, color) => { const dx = q[0] - p[0], dy = q[1] - p[1], dz = q[2] - p[2], L = Math.hypot(dx, dz) || 1, nx = -dz / L * .13, nz = dx / L * .13, up = .07; const a = [p[0] + nx, p[1] - .02, p[2] + nz], b = [q[0] + nx, q[1] - .02, q[2] + nz], c = [q[0], q[1] + up, q[2]], d = [p[0], p[1] + up, p[2]], e = [p[0] - nx, p[1] - .02, p[2] - nz], f = [q[0] - nx, q[1] - .02, q[2] - nz]; M.quad('trim', a, b, c, d, color, null, .92); M.quad('trim', d, c, f, e, color, null, .92); M.quad('trim', d, c, b, a, color, null, .92); M.quad('trim', e, f, c, d, color, null, .92); };
    const eaves = (b, y, color, soffit, on) => { const h = .2, c = [[b.x0, b.z1], [b.x1, b.z1], [b.x1, b.z0], [b.x0, b.z0]]; for (let i = 0; i < 4; i++) { if (on && !on[i]) continue; const p = c[i], q = c[(i + 1) % 4]; M.quad('trim', [p[0], y - h, p[1]], [q[0], y - h, q[1]], [q[0], y, q[1]], [p[0], y, p[1]], color); } M.quad('trim', [b.x0, y - h, b.z0], [b.x1, y - h, b.z0], [b.x1, y - h, b.z1], [b.x0, y - h, b.z1], soffit || '#e6e2d8', null, .8); };
    function roofOn(b0, y, shape, ridge, tn, color, mat, eave, fascia, wallCol) {
      const b = { x0: b0.x0 - eave, x1: b0.x1 + eave, z0: b0.z0 - eave, z1: b0.z1 + eave }, w = b.x1 - b.x0, d = b.z1 - b.z0, bk = mat === 'metal' ? 'metal' : 'tile', yb = y + .02;
      if (shape === 'flat') { eaves(b, y + .22, fascia); M.quad('trim', [b.x0, y + .22, b.z1], [b.x1, y + .22, b.z1], [b.x1, y + .22, b.z0], [b.x0, y + .22, b.z0], color); return y + .22; }
      eaves(b, yb, fascia); const cap = '#' + new THREE.Color(color).multiplyScalar(.86).getHexString();
      const A = [b.x0, yb, b.z1], B1 = [b.x1, yb, b.z1], C1 = [b.x1, yb, b.z0], D1 = [b.x0, yb, b.z0], along = ridge === 'along_front', half = (along ? d : w) / 2, ht = half * tn, xm = (b.x0 + b.x1) / 2, zm = (b.z0 + b.z1) / 2;
      if (shape === 'gable') { if (along) { const p = [b.x0, yb + ht, zm], q = [b.x1, yb + ht, zm]; slope(bk, A, B1, q, p, color); slope(bk, C1, D1, p, q, color); M.tri('wall', D1, A, p, wallCol); M.tri('wall', B1, C1, q, wallCol); ridgeCap(p, q, cap); }
        else { const p = [xm, yb + ht, b.z1], q = [xm, yb + ht, b.z0]; slope(bk, B1, C1, q, p, color); slope(bk, D1, A, p, q, color); M.tri('wall', A, B1, p, wallCol); M.tri('wall', C1, D1, q, wallCol); ridgeCap(p, q, cap); } return yb + ht; }
      const inset = Math.min(half, (along ? w : d) / 2 - .01);
      if (along) { const p = [b.x0 + inset, yb + ht, zm], q = [b.x1 - inset, yb + ht, zm]; slope(bk, A, B1, q, p, color); slope(bk, C1, D1, p, q, color); slope(bk, B1, C1, q, null, color); slope(bk, D1, A, p, null, color); ridgeCap(p, q, cap); [[A, p], [D1, p], [B1, q], [C1, q]].forEach(e => ridgeCap(e[0], e[1], cap)); }
      else { const p = [xm, yb + ht, b.z1 - inset], q = [xm, yb + ht, b.z0 + inset]; slope(bk, B1, C1, q, p, color); slope(bk, D1, A, p, q, color); slope(bk, A, B1, p, null, color); slope(bk, C1, D1, q, null, color); ridgeCap(p, q, cap); [[A, p], [B1, p], [C1, q], [D1, q]].forEach(e => ridgeCap(e[0], e[1], cap)); }
      return yb + ht; }
    const peak = roofOn(U, topY, R.roof.shape, R.roof.ridge, tan, R.roof.colour, R.roof.material, R.roof.eave, R.roof.fascia, R.walls.upper);
    // the lean-to roof round the wider ground floor
    if (R.storeys > 1 && ext) { const ev = .7, o = { x0: G.x0 - (E.left ? ev : 0), x1: G.x1 + (E.right ? ev : 0), z0: G.z0 - (E.back ? ev : 0), z1: G.z1 + (E.front ? ev : 0) }, y = y1 + .02, bk = E.material === 'metal' ? 'metal' : 'tile';
      const a = [o.x0, y, o.z1], b = [o.x1, y, o.z1], c = [o.x1, y, o.z0], d = [o.x0, y, o.z0], h = y + rise, A = [U.x0, h, U.z1], B1 = [U.x1, h, U.z1], C1 = [U.x1, h, U.z0], D1 = [U.x0, h, U.z0]; const cap = '#' + new THREE.Color(E.roof).multiplyScalar(.85).getHexString();
      const flat = p => [p[0], h, p[2]];
      if (E.front) slope(bk, a, b, B1, A, E.roof); if (E.right) slope(bk, b, c, C1, B1, E.roof); if (E.back) slope(bk, c, d, D1, C1, E.roof); if (E.left) slope(bk, d, a, A, D1, E.roof);
      if (E.front && E.left) ridgeCap(a, A, cap); if (E.front && E.right) ridgeCap(b, B1, cap); if (E.back && E.right) ridgeCap(c, C1, cap); if (E.back && E.left) ridgeCap(d, D1, cap);
      eaves(o, y, E.fascia, '#cfc8ba', [E.front, E.right, E.back, E.left]);
      if (E.front && !E.right) M.tri('wall', b, [U.x1, y, U.z1], B1, R.walls.lower); if (E.front && !E.left) M.tri('wall', [U.x0, y, U.z1], a, A, R.walls.lower); if (E.left && !E.back) M.tri('wall', d, [U.x0, y, U.z0], D1, R.walls.lower); if (E.right && !E.back) M.tri('wall', [U.x1, y, U.z0], c, C1, R.walls.lower); if (E.left && !E.front) M.tri('wall', [U.x0, y, U.z1], a, A, R.walls.lower); if (E.right && !E.front) M.tri('wall', b, [U.x1, y, U.z1], B1, R.walls.lower); }
    // projecting wings with their own small roof
    const wingAt = {};
    for (const q of R.wings) { const base = q.storeys > 1 ? U : GB, F = sideFrame(base, q.side), w = Math.min(q.width, F.len), a = clamp(q.at * F.len - w / 2, 0, F.len - w, 0), hi = q.storeys > 1 ? y2 + FH * (q.storeys - 1) : y1; const p0 = F.at(a, 0, 0), p1 = F.at(a + w, 0, q.depth), b = { x0: Math.min(p0[0], p1[0]), x1: Math.max(p0[0], p1[0]), z0: Math.min(p0[2], p1[2]), z1: Math.max(p0[2], p1[2]) };
      for (const s of SIDES) { const f = sideFrame(b, s); if (q.storeys > 1) { wall(f, 0, f.len, S, y1, 0, R.walls.lower); wall(f, 0, f.len, y1, hi, 0, R.walls.upper); } else wall(f, 0, f.len, S, hi, 0, R.walls.lower); }
      // the wing's roof runs back into the main roof
      const back = q.roof === 'flat' ? 0 : Math.min(3, (q.side === 'front' ? D : W) / 2), bb = Object.assign({}, b); if (q.side === 'front') bb.z0 -= back; if (q.side === 'left') bb.x1 += back; if (q.side === 'right') bb.x0 -= back;
      roofOn(bb, hi, q.roof, q.side === 'front' ? 'front_to_back' : 'along_front', tan, R.roof.colour, R.roof.material, Math.min(.5, R.roof.eave), R.roof.fascia, R.walls.upper);
      wingAt[q.side] = { F, a, b: a + w, d: q.depth, st: q.storeys }; }
    // car porches and entry roofs
    for (const q of R.porches) { const F = sideFrame(GB, q.side), w = Math.min(q.width, F.len + 6), a = q.at * F.len - w / 2, out = q.depth, wg = wingAt[q.side], w0 = wg && a + w / 2 > wg.a && a + w / 2 < wg.b ? wg.d : 0; const p0 = F.at(a, 0, w0), p1 = F.at(a + w, 0, w0 + out), b = { x0: Math.min(p0[0], p1[0]), x1: Math.max(p0[0], p1[0]), z0: Math.min(p0[2], p1[2]), z1: Math.max(p0[2], p1[2]) };
      for (const u of w > 7 ? [a + .2, a + w / 2, a + w - .2] : [a + .2, a + w - .2]) { M.box('trim', F, u - .15, u + .15, 0, q.height, w0 + out - .35, w0 + out - .05, q.pillar); }
      roofOn(b, q.height, q.roof, q.side === 'front' ? 'front_to_back' : 'along_front', .32, q.colour, q.material, .3, R.roof.fascia, R.walls.upper);
      M.quad('trim', [b.x0, .03, b.z1], [b.x1, .03, b.z1], [b.x1, .03, b.z0], [b.x0, .03, b.z0], '#b7b2a8'); }

    // ---------- windows, doors and the rest on the walls ----------
    const put = q => { const up = q.floor > 1, b = up ? U : GB, F = sideFrame(b, q.side), fl = up ? y2 + FH * (q.floor - 2) : S, w = Math.min(q.w, F.len - .3), cu = clamp(q.x * F.len, w / 2 + .1, F.len - w / 2 - .1, F.len / 2); let off = 0;
      if (!up && notch && notch.s === q.side && cu > notch.a && cu < notch.b) off = -notch.d; const wg = wingAt[q.side]; if (wg && cu > wg.a && cu < wg.b && q.floor <= wg.st) off = wg.d;
      const door = ['door', 'sliding', 'balcony', 'garage_door'].includes(q.type), h = Math.min(q.h, FH - .35), v0 = fl + (q.sill !== null ? q.sill : door ? .05 : q.type === 'ac' ? 1.9 : clamp(2.35 - h, .3, 1.6, .9)), v1 = Math.min(v0 + h, fl + FH - .2), a = cu - w / 2, z = off, FR = R.frame, pane = (u0, u1, y0, y1) => { const P = (u, v) => F.at(u, v, z + .035); M.quad('glass', P(u0, y0), P(u1, y0), P(u1, y1), P(u0, y1), R.glass, null, 1); };
      const bar = (u0, u1, y0, y1, c, t) => M.box('trim', F, u0, u1, y0, y1, z, z + (t || .07), c || FR, 'flrtd');
      if (q.type === 'ac') { M.box('trim', F, a, a + .85, v0, v0 + .6, z + .08, z + .4, '#e8e6e0'); const n = 12, P = (r, i) => F.at(a + .32 + Math.cos(i / n * 6.2832) * r, v0 + .3 + Math.sin(i / n * 6.2832) * r, z + .405); for (let i = 0; i < n; i++) M.tri('trim', F.at(a + .32, v0 + .3, z + .405), P(.23, i), P(.23, i + 1), '#5c6166'); return; }
      if (q.type === 'garage_door') { bar(a, a + w, v0, v1, R.walls.trim, .04); const n = 6; for (let i = 0; i < n; i++) bar(a + .08, a + w - .08, v0 + (v1 - v0 - .08) * i / n + .02, v0 + (v1 - v0 - .08) * (i + 1) / n - .02, R.door, .075); return; }
      if (q.type === 'door') { bar(a - .08, a + w + .08, v0 - .05, v1 + .08, R.walls.trim, .04); const n = w > 1.3 ? 2 : 1; for (let i = 0; i < n; i++) { const u = a + w * i / n; bar(u + .02, u + w / n - .02, v0 - .05, v1, R.door, .07); bar(u + .14, u + w / n - .14, v0 + .2, v0 + (v1 - v0) * .45, R.door, .095); bar(u + .14, u + w / n - .14, v0 + (v1 - v0) * .55, v1 - .15, R.door, .095); } return; }
      const n = Math.max(1, Math.round(w / (q.type === 'balcony' || q.type === 'sliding' ? .95 : .72))), t = .055, arch = q.type === 'arched' ? Math.min(w / 2, .85) : 0, vr = v1 - arch;
      pane(a, a + w, v0, vr); bar(a - .02, a + t, v0, vr); bar(a + w - t, a + w + .02, v0, vr); bar(a, a + w, v0, v0 + t); bar(a, a + w, vr - t, vr); for (let i = 1; i < n; i++) { const u = a + w * i / n; bar(u - .022, u + .022, v0, vr); }
      if (q.type === 'louvre') for (let v = v0 + .16; v < vr - .1; v += .14) bar(a + t, a + w - t, v, v + .018, FR, .06);
      if (arch) { const k = 10, sx = w / 2, P = (r, i, o) => F.at(cu - Math.cos(i / k * Math.PI) * sx * r, vr + Math.sin(i / k * Math.PI) * arch * r, z + o); for (let i = 0; i < k; i++) { M.tri('glass', F.at(cu, vr, z + .035), P(1, i + 1, .035), P(1, i, .035), R.glass); M.quad('trim', P(1.04, i, .07), P(.93, i, .07), P(.93, i + 1, .07), P(1.04, i + 1, .07), FR); M.quad('trim', P(.5, i, .06), P(.45, i, .06), P(.45, i + 1, .06), P(.5, i + 1, .06), FR); } for (const i of [2.5, 5, 7.5]) { const g = .02, c = Math.cos(i / k * Math.PI), s = Math.sin(i / k * Math.PI); const q1 = F.at(cu - c * .1 - g * s, vr + s * .1 - g * c, z + .062), q2 = F.at(cu - c * .1 + g * s, vr + s * .1 + g * c, z + .062), q3 = F.at(cu - c * sx + g * s, vr + s * arch + g * c, z + .062), q4 = F.at(cu - c * sx - g * s, vr + s * arch - g * c, z + .062); M.quad('trim', q1, q2, q3, q4, FR); M.quad('trim', q4, q3, q2, q1, FR); } }
      if (R.sill && !door) M.box('trim', F, a - .15, a + w + .15, v0 - .12, v0 - .02, z, z + .14, R.sill, 'flrtd');
      if (q.type === 'balcony') { const bw = w + .7, u0 = clamp(cu - bw / 2, 0, F.len - bw, 0), dp = .95; M.box('trim', F, u0, u0 + bw, fl - .16, fl, z, z + dp, R.walls.upper); const rail = (p, l, sidew) => { const m = Math.max(2, Math.round(l / .12)); for (let i = 0; i <= m; i++) { const s = l * i / m; if (sidew === null) M.box('trim', F, u0 + s - .01, u0 + s + .01, fl, fl + .95, z + dp - .04, z + dp - .02, R.railing, 'flr'); else M.box('trim', F, sidew - .012, sidew + .012, fl, fl + .95, z + s - .01, z + s + .01, R.railing, 'flr'); } }; rail(0, bw, null); rail(0, dp, u0 + .02); rail(0, dp, u0 + bw - .02); M.box('trim', F, u0, u0 + bw, fl + .93, fl + .99, z + dp - .06, z + dp, R.railing); M.box('trim', F, u0, u0 + .05, fl + .93, fl + .99, z, z + dp, R.railing); M.box('trim', F, u0 + bw - .05, u0 + bw, fl + .93, fl + .99, z, z + dp, R.railing); } };
    R.openings.forEach(put);
    // ---------- outside ----------
    const pad = 3.2, Y = { x0: GB.x0 - pad, x1: GB.x1 + pad, z0: GB.z0 - pad, z1: GB.z1 + pad + (R.porches.length ? 3.5 : 0) };
    if (R.fence.type !== 'none') for (const s of SIDES) { const F = sideFrame(Y, s), h = R.fence.height, L = F.len, gate = s === 'front' ? [L * .56, L * .56 + 4.2] : null, segs = gate ? [[0, gate[0]], [gate[1], L]] : [[0, L]]; for (const [a, b] of segs) { if (R.fence.type === 'grille') { M.box('trim', F, a, b, 0, .45, -.09, .09, R.fence.colour); const n = Math.round((b - a) / .16); for (let i = 0; i <= n; i++) { const u = a + (b - a) * i / n; M.box('trim', F, u - .012, u + .012, .45, h, -.012, .012, R.railing, 'fblr'); } M.box('trim', F, a, b, h - .05, h, -.02, .02, R.railing); } else { if (R.fence.type === 'brick') { M.box('trim', F, a, b, 0, h * .62, -.1, .1, '#c4bba6'); const n = Math.round((b - a) / .24); for (let r = 0; r < 3; r++) for (let i = 0; i < n; i++) { const u = a + (b - a) * (i + (r % 2) * .5) / n, c = ['#6d4438', '#5f3c33', '#7a5546', '#573a33'][(i * 7 + r * 3) % 4]; M.box('trim', F, u, Math.min(b, u + (b - a) / n - .015), h * .62 + r * h * .13, h * .62 + (r + 1) * h * .13 - .012, -.1, .1, c, 'fbt'); } } else M.box('trim', F, a, b, 0, h, -.08, .08, R.fence.colour); } } }
    if (R.extras.includes('water_tank')) { const F = frame(GB.x0 - 1.6, U.z0 + 1.2, 1, 0, 1); for (const u of [-.55, .55]) for (const w of [-.55, .55]) M.box('trim', F, u - .05, u + .05, 0, 2, w - .05, w + .05, '#8a8f94'); M.box('trim', F, -.7, .7, 2, 2.08, -.7, .7, '#8a8f94'); M.box('trim', F, -.6, .6, 2.08, 3.4, -.6, .6, '#2f5f8f'); }
    if (R.extras.includes('aerial')) { const F = frame(U.x1 - 1.2, U.z0 + 1.2, 1, 0, 1); M.box('trim', F, -.02, .02, topY, peak + 1.4, -.02, .02, '#8a8f94'); for (let i = 0; i < 4; i++) M.box('trim', F, -.45 + i * .05, .45 - i * .05, peak + .7 + i * .2, peak + .72 + i * .2, -.01, .01, '#8a8f94'); }
    const g = M.meshes(mats); g.userData.recipe = R; g.userData.yard = Y; g.userData.peak = peak; g.userData.box = GB; return g;
  }

  // ---------- cars: the game's own bodies, painted, stretched to the real size, with add-ons ----------
  function decodeCar(THREE, info, ab) {
    return info.parts.map(p => { const q = new Uint16Array(ab, p.p, p.n * 3), P = new Float32Array(p.n * 3), N = new Float32Array(p.n * 3), n8 = new Int8Array(ab, p.nm, p.n * 3), u = new Int16Array(ab, p.u, p.n * 2), U = new Float32Array(p.n * 2); for (let i = 0; i < p.n; i++) { for (let k = 0; k < 3; k++) { P[i * 3 + k] = p.min[k] + q[i * 3 + k] / 65535 * p.size[k]; N[i * 3 + k] = n8[i * 3 + k] / 127; } U[i * 2] = u[i * 2] / 16383; U[i * 2 + 1] = u[i * 2 + 1] / 16383; }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.BufferAttribute(U, 2)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(ab, p.i, p.f), 1)); return { g, kind: p.kind, grp: p.grp, tex: p.tex }; }); }
  function buildCar(THREE, recipe, model, texOf) { // model: { info, parts }
    const R = cleanCar(recipe), I = model.info, L0 = I.max[0] - I.min[0], W0 = I.max[2] - I.min[2], H0 = I.max[1], sx = R.length / L0, sz = R.width / W0; const grp = new THREE.Group(), body = new THREE.Group(), lin = c => new THREE.Color(c).convertSRGBToLinear();
    const r1 = R.wheels.size / 2, ws = r1 / I.r, lift = (r1 - I.r * sx) * .85, sy = (R.height - lift) / H0;
    const metal = R.finish === 'metallic', paint = new THREE.MeshPhysicalMaterial({ color: lin(R.colour).multiplyScalar(.8), metalness: metal ? .45 : .05, roughness: R.finish === 'matt' ? .75 : metal ? .38 : .42, clearcoat: R.finish === 'matt' ? 0 : 1, clearcoatRoughness: .06, envMapIntensity: 1.15 });
    const glass = new THREE.MeshStandardMaterial({ color: lin(R.glass === 'clear' ? '#33424a' : '#0e1820'), metalness: .85, roughness: .06, envMapIntensity: R.glass === 'clear' ? 1.9 : 1.3 }), chrome = new THREE.MeshStandardMaterial({ color: lin('#c2c5c7'), metalness: .45, roughness: .4 }), black = new THREE.MeshStandardMaterial({ color: lin('#1a1c1f'), roughness: .7 }), rim = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .5, metalness: .3 });
    let tris = 0;
    const wheelParts = [];
    for (const p of model.parts) { tris += p.g.index.count / 3 * (p.grp === 'wheel' ? 4 : 1); if (p.grp === 'wheel') { wheelParts.push(p); continue; } let m = p.kind === 'glass' ? glass : p.kind === 'optics' ? new THREE.MeshStandardMaterial({ map: texOf(p.tex), roughness: .15, metalness: .1, envMapIntensity: 1.2 }) : paint; if (p.kind === 'body') paint.map = texOf(p.tex); const o = new THREE.Mesh(p.g, m); o.castShadow = p.kind !== 'glass'; o.receiveShadow = false; body.add(o); }
    body.scale.set(sx, sy, sz); body.position.y = lift; const cx = -(I.max[0] + I.min[0]) / 2 * sx; body.position.x = cx; grp.add(body);
    for (const x of [I.ax, I.rx]) for (const s of [1, -1]) { const w = new THREE.Group(); for (const p of wheelParts) { const m = new THREE.Mesh(p.g, new THREE.MeshStandardMaterial({ map: texOf(p.tex), color: lin(R.wheels.colour).multiplyScalar(1.7), roughness: .5, metalness: .25 })); m.castShadow = true; w.add(m); } w.scale.setScalar(ws); if (s < 0) w.rotation.y = Math.PI; w.position.set(x * sx + cx, r1, s * I.track / 2 * sz * 1.01); grp.add(w); }
    // add-ons
    const M = Mesher(THREE), F = frame(0, 0, 1, 0, 1), hl = R.length / 2, hw = R.width / 2, y = v => v * sy + lift, X = e => R.extras.includes(e), top = R.height, ax = I.ax * sx + cx, rx = I.rx * sx + cx;
    if (X('side_steps')) for (const s of [1, -1]) M.box('chrome', F, rx + r1 * 1.25, ax - r1 * 1.25, r1 * .92, r1 * .92 + .06, s > 0 ? hw - .16 : -hw - .1, s > 0 ? hw + .1 : -hw + .16, '#c4c8cb');
    if (X('roof_rails')) for (const s of [1, -1]) M.box('chrome', F, -hl * .62, hl * .12, top + .02, top + .06, s * hw * .7 - .02, s * hw * .7 + .02, '#c4c8cb');
    if (X('roof_rack')) { for (const u of [-.9, -.35, .2]) M.box('black', F, u, u + .05, top + .08, top + .12, -hw * .72, hw * .72, '#1b1c1e'); for (const s of [1, -1]) M.box('black', F, -1, .35, top + .08, top + .13, s * hw * .72 - .02, s * hw * .72 + .02, '#1b1c1e'); }
    if (X('spoiler')) { M.box('body', F, -hl + .02, -hl + .3, y(I.max[1] * .82), y(I.max[1] * .82) + .035, -hw * .78, hw * .78, '#ffffff'); }
    if (X('bed_cover') && R.body === 'pickup') M.box('black', F, -hl + .12, -hl * .3, y(1.12), y(1.17), -hw * .86, hw * .86, '#17181a');
    if (X('bed_bar') && R.body === 'pickup') { for (const s of [1, -1]) M.box('chrome', F, -hl * .32, -hl * .29, y(1.1), y(1.55), s * hw * .72 - .03, s * hw * .72 + .03, '#c4c8cb'); M.box('chrome', F, -hl * .32, -hl * .29, y(1.52), y(1.57), -hw * .74, hw * .74, '#c4c8cb'); }
    if (X('bull_bar')) { M.box('chrome', F, hl + .02, hl + .08, .45, .5, -hw * .6, hw * .6, '#c4c8cb'); M.box('chrome', F, hl + .02, hl + .08, .85, .9, -hw * .5, hw * .5, '#c4c8cb'); for (const s of [1, -1]) M.box('chrome', F, hl + .02, hl + .08, .45, .9, s * hw * .45 - .03, s * hw * .45 + .03, '#c4c8cb'); }
    const am = { chrome, black, body: paint }; const add = M.meshes(am); for (const c of add.children) { if (c.material === paint) { c.material = paint.clone(); c.material.map = null; } grp.add(c); } tris += add.userData.tris;
    grp.userData = { recipe: R, tris, tyre: r1 }; return grp;
  }
  // the shared house materials
  function houseMats(THREE, texOf) { const rep = (t, m) => { if (t) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1 / m, 1 / m); t.anisotropy = 8; } return t; }, B = { vertexColors: true };
    return { wall: new THREE.MeshStandardMaterial(Object.assign({ map: rep(texOf('plaster.jpg'), 3.5), roughness: .9, envMapIntensity: .8 }, B)), tile: new THREE.MeshStandardMaterial(Object.assign({ map: rep(texOf('tiles.jpg'), 2.4), roughness: .7, envMapIntensity: .8 }, B)), metal: new THREE.MeshStandardMaterial(Object.assign({ map: rep(texOf('metal.jpg'), 2.2), roughness: .45, metalness: .15, envMapIntensity: .9 }, B)), trim: new THREE.MeshStandardMaterial(Object.assign({ roughness: .7, envMapIntensity: .8 }, B)), glass: new THREE.MeshStandardMaterial(Object.assign({ roughness: .05, metalness: .75, envMapIntensity: 1.3 }, B)) }; }
  root.BejMaker = { cleanHouse, cleanCar, buildHouse, buildCar, decodeCar, houseMats, BODIES };
})(typeof window !== 'undefined' ? window : globalThis);
