// The see-through wall where the map ends (owner, 28 December 2026): "miri can be drive until emart, beyond that cannot, you can block it like translucent wall".
// It stands on the edge line of an area (roads3-game.js, AREAS). Every road is cut there in the map data (tools/miri/roads/mkmiri.py), so trips and other cars never go to it. The player slides along it or stops: no crash, no damage.
// A car that is already outside (an old save) can drive in through it. Near = drawn: it fades in from FAR metres.
window.BejLimit = (() => {
  const TALL = 9, FAR = 260, R = 1.7;
  const within = (E, x, y) => { let c = false; for (let i = 0, j = E.length - 1; i < E.length; j = i++) if ((E[i][1] > y) !== (E[j][1] > y) && x < (E[j][0] - E[i][0]) * (y - E[i][1]) / (E[j][1] - E[i][1]) + E[i][0]) c = !c; return c; };
  // D: { edge: [[x, y]..] the area's outline, open: (x, y) => true where no wall stands (the neighbour area begins there), THREE, scene, H, half: () => half the car's length, say: () => a word to the player, signs: [[x, y, way it faces]..] }
  function start(D) {
    const E = D.edge, n = E.length, segs = [], cell = 200, grid = new Map(), hyp = Math.hypot, inside = (x, y) => within(E, x, y);
    // the wall's own line: the outline in pieces of at most 12 m, without the part where the next area begins
    for (let i = 0; i < n; i++) { const a = E[i], b = E[(i + 1) % n], l = hyp(b[0] - a[0], b[1] - a[1]), k = Math.max(1, Math.ceil(l / 12));
      for (let j = 0; j < k; j++) { const p = [a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k], q = [a[0] + (b[0] - a[0]) * (j + 1) / k, a[1] + (b[1] - a[1]) * (j + 1) / k]; if (D.open((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)) continue; segs.push([...p, ...q]); } }
    segs.forEach((s, i) => { for (let u = Math.floor(Math.min(s[0], s[2]) / cell); u <= Math.floor(Math.max(s[0], s[2]) / cell); u++) for (let v = Math.floor(Math.min(s[1], s[3]) / cell); v <= Math.floor(Math.max(s[1], s[3]) / cell); v++) { const k = u + ',' + v; grid.has(k) ? grid.get(k).push(i) : grid.set(k, [i]); } });
    // the nearest point of the wall: its distance (minus outside) and the way that leads inside, or null further than 40 m away
    const near = (x, y) => { let d = 40, o = null; const u = Math.floor(x / cell), v = Math.floor(y / cell);
      for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (const i of grid.get((u + a) + ',' + (v + b)) || []) { const s = segs[i], ex = s[2] - s[0], ey = s[3] - s[1], t = Math.max(0, Math.min(1, ((x - s[0]) * ex + (y - s[1]) * ey) / (ex * ex + ey * ey || 1))), px = s[0] + ex * t, py = s[1] + ey * t, q = hyp(x - px, y - py); if (q < d) { d = q; o = { px, py, ex, ey }; } }
      if (!o) return null; const inn = inside(x, y), l = hyp(o.ex, o.ey) || 1; let nx = -o.ey / l, ny = o.ex / l; if (!inside(o.px + nx * .5, o.py + ny * .5)) { nx = -nx; ny = -ny; } return { d: inn ? d : -d, nx, ny }; };
    // keeps the car, at x, y before this step and nx, ny after it, inside. Returns where it may stand and how straight it drove at the wall (0 to 1), or null
    let told = -1e9; const hold = (x, y, nx, ny, h, v) => { if (!near(nx, ny)) return null; const k = Math.max(.5, D.half() - R), fx = Math.cos(h) * k, fy = Math.sin(h) * k; let f = 0, hit = false;
      for (let r = 0; r < 2; r++) for (const s of [1, -1]) { const q = near(nx + fx * s, ny + fy * s), was = near(x + fx * s, y + fy * s); if (!q || q.d >= R || q.d < -6 || was && was.d < -3) continue; const p = R - q.d; nx += q.nx * p; ny += q.ny * p; hit = true; f = Math.max(f, Math.abs(Math.cos(h) * q.nx + Math.sin(h) * q.ny)); }
      if (!hit) return null; if (Math.abs(v) > .8 && f > .3 && performance.now() - told > 6000) { told = performance.now(); D.say(); } return { x: nx, y: ny, f }; };
    // drawn as one strip that follows the ground: a light grid with a bright foot and top line
    const T = D.THREE, G = new T.BufferGeometry(), pos = [], uv = []; let run = 0;
    for (const s of segs) { const l = hyp(s[2] - s[0], s[3] - s[1]), a = D.H(s[0], s[1]), b = D.H(s[2], s[3]), c = [[s[0], a - .6, s[1], run, 0], [s[2], b - .6, s[3], run + l, 0], [s[2], b + TALL, s[3], run + l, 1], [s[0], a + TALL, s[1], run, 1]]; run += l; for (const i of [0, 1, 2, 0, 2, 3]) { pos.push(c[i][0], c[i][1], c[i][2]); uv.push(c[i][3], c[i][4]); } }
    G.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); G.setAttribute('uv', new T.Float32BufferAttribute(uv, 2));
    const M = new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, uniforms: { t: { value: 0 }, me: { value: new T.Vector3() } },
      vertexShader: '#include <common>\n#include <logdepthbuf_pars_vertex>\nvarying vec2 u; varying vec3 w; void main() { u = uv; w = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); \n#include <logdepthbuf_vertex>\n}',
      fragmentShader: '#include <common>\n#include <logdepthbuf_pars_fragment>\nuniform float t; uniform vec3 me; varying vec2 u; varying vec3 w; void main() { \n#include <logdepthbuf_fragment>\n float d = distance(w.xz, me.xz), y = u.y * ' + TALL.toFixed(1) + ', near = 1. - smoothstep(60., ' + FAR.toFixed(1) + ', d); if (near <= 0.) discard; float gx = abs(fract(u.x / 3.) - .5) * 3., gy = abs(fract(y / 3.) - .5) * 3.; float grid = max(smoothstep(1.42, 1.48, gx), smoothstep(1.42, 1.48, gy)) * (1. - smoothstep(50., 130., d)); float wave = .5 + .5 * sin(u.x * .12 - t * 1.4); float ends = max(1. - smoothstep(0., 1.1, y), smoothstep(' + (TALL - .35).toFixed(2) + ', ' + (TALL - .1).toFixed(2) + ', y)); float a = (.25 + .07 * wave + .28 * grid + .42 * ends) * near * (1. - .3 * u.y); gl_FragColor = vec4(mix(vec3(.05, .62, .8), vec3(1., .72, .12), clamp(ends, 0., 1.)), a); }' });
    const wall = new T.Mesh(G, M); wall.frustumCulled = false; wall.renderOrder = 6; wall.visible = false; D.scene.add(wall);
    // a board on the wall where a main road meets it
    const S = new T.Group(); if ((D.signs || []).length) { const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 256; const g = cv.getContext('2d'); g.fillStyle = 'rgba(8,36,56,.88)'; g.fillRect(0, 0, 1024, 256); g.strokeStyle = '#ffb81c'; g.lineWidth = 12; g.strokeRect(10, 10, 1004, 236); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#fff'; g.font = '800 92px system-ui, sans-serif'; g.fillText('HUJUNG PETA', 512, 90); g.fillStyle = '#ffcf5a'; g.font = '600 58px system-ui, sans-serif'; g.fillText('The map ends here', 512, 180);
      const tx = new T.CanvasTexture(cv); tx.encoding = T.sRGBEncoding; const m = new T.MeshBasicMaterial({ map: tx, transparent: true, depthWrite: false }), p = new T.PlaneGeometry(14, 3.5); for (const [x, y, a] of D.signs) { const b = new T.Mesh(p, m); b.position.set(x, D.H(x, y) + 5.2, y); b.rotation.y = a; b.renderOrder = 7; S.add(b); } }
    S.visible = false; D.scene.add(S);
    const box = [Infinity, Infinity, -Infinity, -Infinity]; for (const s of segs) { box[0] = Math.min(box[0], s[0]); box[1] = Math.min(box[1], s[1]); box[2] = Math.max(box[2], s[0]); box[3] = Math.max(box[3], s[1]); }
    const tick = (x, y, time) => { const on = x > box[0] - FAR && x < box[2] + FAR && y > box[1] - FAR && y < box[3] + FAR; wall.visible = S.visible = on; if (!on) return; M.uniforms.me.value.set(x, 0, y); M.uniforms.t.value = time % 1000; for (const b of S.children) b.visible = hyp(b.position.x - x, b.position.z - y) < FAR; };
    return { hold, tick, near, inside, segs };
  }
  return { start, inside: within };
})();
