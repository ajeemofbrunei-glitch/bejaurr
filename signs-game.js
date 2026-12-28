// The road signs of the whole map: direction boards before junctions, distance boards, highway names, speed limits and billboards, and the paint at the junctions.
// What stands where is in data-signs.js (built by tools/signs/build_signs.mjs from the road map). This file only draws it.
// Brunei's boards are drawn after photos of the real ones (green, white letters, black and white posts, the AH 150 plate; Jawi above the Rumi on highway names). Miri's are blue, as on Malaysia's roads.
// A sign is made when the car comes near and put away again when it is far, so the whole country's signs cost a phone no more than the few it can see.
window.BejSigns = (() => {
  const hyp = Math.hypot, FONT = '"Barlow Semi Condensed",Arial,sans-serif', JFONT = '"Noto Naskh Arabic","Noto Sans Arabic","Amiri","Geeza Pro","Tahoma",serif', GREEN = '#0d7a4e', BLUE = '#1450a0';
  // spellings copied from photos of the real highway signs, and from Wikipedia and Wikidata
  const JAWI = { 'Lebuhraya': 'لبوهراي', 'Kuala Belait': 'کوالا بلاءيت', 'Belait': 'بلاءيت', 'Seria': 'سريا', 'Lumut': 'لوموت', 'Telisai': 'تليساي', 'Tutong': 'توتوڠ', 'Muara': 'موارا', 'Tungku': 'توڠكو', 'Jerudong': 'جرودوڠ' };
  const jawi = t => { const w = t.split(/[\s–-]+/), o = []; for (let i = 0; i < w.length; i++) { const two = w[i] + ' ' + (w[i + 1] || ''); if (JAWI[two]) { o.push(JAWI[two]); i++; } else if (JAWI[w[i]]) o.push(JAWI[w[i]]); else return null; } return o.join(' '); };
  const miri = x => x < -26790;

  const CELL = 400, key = (x, y) => Math.floor(x / CELL) * 100003 + Math.floor(y / CELL), WIDE = { D: 2.7, J: 2.7, N: 1.8, S: .5, A: 4.5 };
  // the list of signs. seen(x, y, how) = nothing may grow at this point, or it would hide a board from the cars that come: 't' trees, 'b' bushes, 'g' tall grass
  function load(D) { const G = new Map(), list = [];
    for (const line of (window.BEJ_SIGNS || '').split('\n')) { const p = line.split('|'); if (p.length < 5) continue; const x = p[1] / 10, y = p[2] / 10; if (miri(x) && !D.miri) continue; const s = { k: p[0][0], big: p[0][1] === '1', x, y, h: p[3] / 100, t: p.slice(4).join('|'), g: null, bad: null }; s.c = Math.cos(s.h); s.n = Math.sin(s.h); list.push(s); const q = key(x, y); G.has(q) ? G.get(q).push(s) : G.set(q, [s]); }
    const BACK = { t: 48, b: 30, g: 16 }, SIDE = { t: 3.4, b: 1.4, g: .4 };
    const seen = (x, y, how) => { for (let i = Math.floor((x - 60) / CELL); i <= Math.floor((x + 60) / CELL); i++) for (let j = Math.floor((y - 60) / CELL); j <= Math.floor((y + 60) / CELL); j++) for (const s of G.get(i * 100003 + j) || []) { const dx = s.x - x, dy = s.y - y, u = dx * s.c + dy * s.n; if (u < -2.5 || u > BACK[how] * (s.k === 'A' ? 1.4 : s.k === 'S' ? .6 : 1)) continue; const v = dx * s.n - dy * s.c; /* metres from the point out to the sign, away from the road */ if (v > -(WIDE[s.k] + SIDE[how]) && v < WIDE[s.k] + SIDE[how] + u * .12) return true; } return false; };
    return { list, G, seen }; }

  // D: { THREE, scene, H, L, aniso, all: what load gave, ok(x, y, room) => nothing stands there, meshFrom, markMat, RY, miri: is Miri on the phone }
  function start(D) {
    const { THREE, scene, H, L } = D, { G, list } = D.all, live = new Set();

    const fit = (g, txt, wt, size, room, fam = FONT) => { let fs = size; g.font = `${wt} ${fs}px ${fam}`; while (g.measureText(txt).width > room && fs > 18) { fs -= 2; g.font = `${wt} ${fs}px ${fam}`; } };
    // a board W units wide and h high, drawn on a canvas whose sides are powers of two
    const face = (h, draw, W = 512) => { const c = document.createElement('canvas'); c.width = 512; c.height = h <= 140 ? 128 : h <= 300 ? 256 : 512; const g = c.getContext('2d'); g.scale(c.width / W, c.height / h); draw(g, W, h); const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; t.anisotropy = D.aniso; return { t, r: h / W }; };
    const plate = (g, w, h, col, ink = '#fff') => { g.fillStyle = col; g.fillRect(0, 0, w, h); g.strokeStyle = ink; g.lineWidth = 6; g.strokeRect(9, 9, w - 18, h - 18); g.fillStyle = ink; g.textBaseline = 'middle'; };
    const arrow = (g, x, y, d, s) => { g.save(); g.translate(x, y); g.rotate(d === 'l' ? -Math.PI / 2 : d === 'r' ? Math.PI / 2 : 0); g.scale(s, s); g.beginPath(); g.moveTo(0, -30); g.lineTo(24, -4); g.lineTo(8, -4); g.lineTo(8, 30); g.lineTo(-8, 30); g.lineTo(-8, -4); g.lineTo(-24, -4); g.closePath(); g.fill(); g.restore(); };
    const make = { // each: what stands on it -> { t: picture, r: height by width, w: metres wide, y: metres to its lower edge }
      D(s) { const ah = s.t[0] === '!', rows = s.t.slice(ah ? 1 : 0).split('~').map(r => r.split('^')), top = ah ? 66 : 0, h = top + 34 + rows.length * 66;
        return { ...face(h, (g, w) => { g.clearRect(0, 0, w, h); if (ah) { g.fillStyle = '#1d6fb8'; g.fillRect(w - 168, 2, 164, 60); g.strokeStyle = '#fff'; g.lineWidth = 4; g.strokeRect(w - 164, 6, 156, 52); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '700 42px ' + FONT; g.fillText('AH 150', w - 86, 34); } g.translate(0, top); plate(g, w, h - top, miri(s.x) ? BLUE : GREEN);
          rows.forEach(([n, d], i) => { const y = 17 + 66 * (i + .5) + 2; g.textAlign = 'right'; g.font = '600 46px ' + FONT; g.fillText(d, w - 26, y); const dw = g.measureText(d).width; g.textAlign = 'left'; fit(g, n, '600', 46, w - 76 - dw); g.fillText(n, 28, y); }); }), clear: ah, w: s.big ? 5.4 : 4.2, y: 2.3 }; },
      J(s) { const rows = s.t.split('~').map(r => ({ d: r[0], n: r.slice(1).split('^') })), n = rows.reduce((a, r) => a + r.n.length, 0), h = 30 + n * 60 + (rows.length - 1) * 8;
        return { ...face(h, (g, w) => { plate(g, w, h, miri(s.x) ? BLUE : GREEN); let y = 15; rows.forEach((r, i) => { const H1 = r.n.length * 60, rt = r.d === 'r', x = rt ? w - 58 : 58; if (i) { g.fillStyle = 'rgba(255,255,255,.85)'; g.fillRect(12, y, w - 24, 4); g.fillStyle = '#fff'; y += 8; } arrow(g, x, y + H1 / 2, r.d, r.n.length > 1 ? 1.35 : .85); r.n.forEach((t, k) => { g.textAlign = rt ? 'right' : 'left'; fit(g, t, '600', 46, w - 142); g.fillText(t, rt ? w - 112 : 112, y + 60 * (k + .5) + 2); }); y += H1; }); }), w: s.big ? 5.4 : 4.2, y: 2.3 }; },
      N(s) { const j = miri(s.x) ? null : jawi(s.t), w0 = s.t.split(' '), two = s.t.length > 28, cut = Math.ceil(w0.length / 2), L2 = two ? [w0.slice(0, cut).join(' '), w0.slice(cut).join(' ')] : [s.t], h = j ? 190 : two ? 180 : 120; // a long name goes on two lines
        return { ...face(h, (g, w) => { plate(g, w, h, miri(s.x) ? BLUE : GREEN); g.textAlign = 'center'; if (j) { g.direction = 'rtl'; fit(g, j, '700', 64, w - 60, JFONT); g.fillText(j, w / 2, h * .33); g.direction = 'ltr'; } L2.forEach((t, i) => { fit(g, t, '600', 58, w - 50); g.fillText(t, w / 2, j ? h * .72 : two ? h * (.33 + .36 * i) : h / 2 + 2); }); }), w: 3.6, y: 1.8 }; },
      S(s) { return { ...face(512, (g, w, h) => { g.clearRect(0, 0, w, h); g.fillStyle = '#fff'; g.beginPath(); g.arc(256, 256, 250, 0, 7); g.fill(); g.strokeStyle = '#d0202a'; g.lineWidth = 56; g.beginPath(); g.arc(256, 256, 218, 0, 7); g.stroke(); g.fillStyle = '#111'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `700 ${s.t.length > 2 ? 216 : 270}px ` + FONT; g.fillText(s.t, 256, 272); }), clear: true, one: true, w: s.big ? 1.05 : .8, y: 1.9 }; },
      A(s) { const [a, b, col] = s.t.split('|'), ink = col === '#f2c230' ? '#1d1400' : '#fff'; return { ...face(256, (g, w, h) => { plate(g, w, h, col, ink); g.textAlign = 'center'; fit(g, a, '800', 88, w - 60); g.fillText(a, w / 2, h * .4); fit(g, b, '600', 48, w - 80); g.fillText(b, w / 2, h * .73); }, 768), w: 9, y: 4.6 }; } };

    // the pictures, shared by signs that say the same, and thrown away when nothing uses them any more
    const pics = new Map(), glow = { v: .06 }, back = new THREE.MeshStandardMaterial({ color: L(0x8d9297), metalness: .4, roughness: .6 }), steel = new THREE.MeshStandardMaterial({ color: L(0x8d9297), metalness: .6, roughness: .5 });
    const stripes = (() => { const c = document.createElement('canvas'); c.width = 8; c.height = 64; const g = c.getContext('2d'); g.fillStyle = '#f2f2ee'; g.fillRect(0, 0, 8, 64); g.fillStyle = '#17181a'; g.fillRect(0, 0, 8, 32); const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; t.wrapT = THREE.RepeatWrapping; return new THREE.MeshStandardMaterial({ map: t, roughness: .6 }); })();
    const pic = s => { const id = s.k + (s.big ? 1 : 0) + (miri(s.x) ? 'm' : '') + s.t; let p = pics.get(id); if (!p) { p = make[s.k](s); p.id = id; p.n = 0; p.m = new THREE.MeshStandardMaterial({ map: p.t, emissiveMap: p.t, emissive: new THREE.Color(1, 1, 1), emissiveIntensity: glow.v, roughness: .55, alphaTest: p.clear ? .5 : 0 }); pics.set(id, p); } p.n++; return p; };
    const post = (x, h, r, z) => { const g = new THREE.CylinderGeometry(r, r, h, 8), u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setY(i, u.getY(i) * h / 1.1); g.translate(x, h / 2 - .4, z); return g; };
    function build(s) { const p = pic(s), g = new THREE.Group(), w = p.w, h = w * p.r, y = p.y + h / 2; g.position.set(s.x, H(s.x, s.y), s.y); g.rotation.y = Math.atan2(-Math.cos(s.h), -Math.sin(s.h)); // its face looks back along the road, to the cars that come
      const geos = [], put = (geo, m) => { const o = new THREE.Mesh(geo, m); o.castShadow = m !== back; o.receiveShadow = true; geos.push(geo); g.add(o); }; const mat = s.k === 'A' ? steel : stripes;
      if (p.one) { const c = new THREE.CircleGeometry(w / 2, 28); c.translate(0, y, .05); put(c, p.m); const b = new THREE.CircleGeometry(w / 2, 20); b.rotateY(Math.PI); b.translate(0, y, .03); put(b, back); put(post(0, y + .5, .05, 0), mat); }
      else { const f = new THREE.PlaneGeometry(w, h); f.translate(0, y, .08); put(f, p.m); const cut = p.clear ? h * 66 / (p.r * 512) : 0, b = new THREE.PlaneGeometry(w, h - cut); b.rotateY(Math.PI); b.translate(0, y - cut / 2, .06); put(b, back); for (const k of [-1, 1]) put(post(k * w * .32, y + h * .3, s.k === 'A' ? .16 : .07, s.k === 'A' ? -.14 : -.04), mat); }
      s.g = g; s.p = p; s.geos = geos; scene.add(g); live.add(s); }
    function drop(s) { scene.remove(s.g); for (const q of s.geos) q.dispose(); if (!--s.p.n) { s.p.t.dispose(); s.p.m.dispose(); pics.delete(s.p.id); } s.g = s.p = s.geos = null; live.delete(s); }
    const blocked = s => !D.ok(s.x, s.y, s.k === 'A' ? 4.5 : s.k === 'S' ? .5 : 1.5); // a building, water or a name board stands there
    const FAR = { D: 420, J: 420, N: 300, S: 260, A: 700 }; let t = 0;
    // called at every picture: a look round a few times a second, and never more than two new signs at once
    function tick(dt, x, y) { t -= dt; if (t > 0) return; t = .2; paintNear(x, y); for (const s of live) if (hyp(s.x - x, s.y - y) > FAR[s.k] + 120) drop(s); let n = 0; const want = [];
      for (let i = Math.floor((x - 700) / CELL); i <= Math.floor((x + 700) / CELL); i++) for (let j = Math.floor((y - 700) / CELL); j <= Math.floor((y + 700) / CELL); j++) for (const s of G.get(i * 100003 + j) || []) { if (s.g || s.bad) continue; const d = hyp(s.x - x, s.y - y); if (d < FAR[s.k]) want.push([d, s]); }
      want.sort((a, b) => a[0] - b[0]); for (const [, s] of want) { if (n === 2) break; if (s.bad === null && (s.bad = blocked(s))) continue; build(s); n++; } }
    const night = on => { glow.v = on ? .1 : .06; for (const p of pics.values()) p.m.emissiveIntensity = glow.v; };

    // ---- the paint: small flat shapes that lie on the road, made square by square near the car and put away again behind it
    const LIFT = .048, SQ = 600, squares = new Map();
    const HEAD = (u, v, a, s = 1) => { const c = Math.cos(a), n = Math.sin(a), q = (f, l) => [u + (f * c - l * n) * s, v + (f * n + l * c) * s]; return [[q(1.5, 0), q(0, .48), q(0, -.48)]]; }, bar = (u0, v0, u1, v1, w) => { const l = hyp(u1 - u0, v1 - v0) || 1, a = -(v1 - v0) / l * w / 2, b = (u1 - u0) / l * w / 2; return [[[u0 + a, v0 + b], [u0 - a, v0 - b], [u1 + a, v1 + b]], [[u1 + a, v1 + b], [u0 - a, v0 - b], [u1 - a, v1 - b]]]; };
    const SHAPE = code => { const T = []; const side = /[lrb]/.test(code); T.push(...bar(-2.2, 0, code.includes('u') ? .9 : side ? .35 : .9, 0, .2)); if (code.includes('u')) T.push(...HEAD(.8, 0, 0)); for (const [c, d] of [['l', 1], ['r', -1]]) if (code.includes(c)) { const u = code.includes('u') ? -.7 : .25; T.push(...bar(u, 0, u + .25, d * .62, .2), ...HEAD(u + .22, d * .55, d * Math.PI / 2, .62)); } if (code.includes('b')) T.push(...bar(.35, 0, .35, -.72, .2), ...bar(.35, -.72, -.2, -.72, .2), ...HEAD(-.15, -.72, Math.PI, .8)); return T; }, shapes = new Map();
    let nm = 0; for (const line of (window.BEJ_MARKS || '').split('\n')) { const p = line.split('|'); if (p.length < 5) continue; const x = p[1] / 10, y = p[2] / 10; if (miri(x) && !D.miri) continue; nm++; const k = Math.floor(x / SQ) * 100003 + Math.floor(y / SQ); let q = squares.get(k); if (!q) squares.set(k, q = { x: (Math.floor(x / SQ) + .5) * SQ, y: (Math.floor(y / SQ) + .5) * SQ, m: [], g: null }); q.m.push(line); }
    function paint(q) { const P = [], I = []; for (const line of q.m) { const p = line.split('|'), k = p[0][0], x = p[1] / 10, y = p[2] / 10, h = p[3] / 100, ry = D.RY[p[0][1]] + LIFT, c = Math.cos(h), n = Math.sin(h);
      // u = metres on along the road, v = metres to the left (the driver's left is (sin h, -cos h) here)
      const tri = T => { for (const t of T) { const b = P.length / 3; for (const [u, v] of t) { const X = x + c * u + n * v, Y = y + n * u - c * v; P.push(X, H(X, Y) + ry, Y); } const q = (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0]); q > 0 ? I.push(b, b + 1, b + 2) : I.push(b, b + 2, b + 1); } };
      if (k === 'A') { let s = shapes.get(p[4]); if (!s) shapes.set(p[4], s = SHAPE(p[4])); tri(s); } else { const w = p[4] / 10; if (k === 'X') { const m = Math.max(1, Math.round(w / 1.5)); for (let i = 0; i < m; i++) tri(bar(0, -w / 2 + w * i / m, 0, -w / 2 + w * (i + 1) / m, .32)); } else { const m = Math.max(2, Math.round(w / .95)); for (let i = 0; i < m; i++) tri(bar(0, -w / 2 + w * (i + .18) / m, 0, -w / 2 + w * (i + .82) / m, .22)); } } }
      q.g = D.meshFrom(P, I, D.markMat, 2.2); }
    // one square at a look: those whose middle lies within 1,000 m are made, those past 1,500 m are put away
    function paintNear(x, y) { let best = null, bd = 1000; for (let i = Math.floor(x / SQ) - 2; i <= Math.floor(x / SQ) + 2; i++) for (let j = Math.floor(y / SQ) - 2; j <= Math.floor(y / SQ) + 2; j++) { const q = squares.get(i * 100003 + j); if (q && !q.g) { const d = hyp(q.x - x, q.y - y); if (d < bd) { bd = d; best = q; } } } if (best) { paint(best); drawn.add(best); } for (const q of drawn) if (hyp(q.x - x, q.y - y) > 1500) { scene.remove(q.g); q.g.geometry.dispose(); q.g = null; drawn.delete(q); } }
    const drawn = new Set();
    return { tick, night, list, live, blocked, marks: nm };
  }
  return { load, start, jawi };
})();
