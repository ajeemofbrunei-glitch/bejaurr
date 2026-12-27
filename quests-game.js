// Bejaurr: truck deliveries. The truck is loaded at Bandtree in Jerudong and brings the supplies to one of the McDonald's; every hit on the way loses a star.
// Loaded the first time the player opens Truck deliveries (or comes back in the middle of one). The way there, the line on the map and auto drive are the game's own.
// Nobody has to be drawn for it: the stop is a tall light and a floating box. The yard: data-depot-topology.js and places/bandtree.js, made by tools/depot/.
window.BejQuests = (() => {
  'use strict';
  const STARS = 3, KEY = 'bejaurr.quests', hyp = Math.hypot;
  const DEPOT = { name: 'Bandtree', x: 58068.8, y: -38285, h: Math.atan2(-62.5, 74.5) }; // in the left lane beside the warehouse, facing the way out
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])), km = m => (m / 1000).toFixed(m < 9950 ? 1 : 0) + ' km', star = n => '★'.repeat(n) + '☆'.repeat(STARS - n);
  const read = () => { try { const d = JSON.parse(localStorage.getItem(KEY) || '{}'); return d && typeof d === 'object' ? d : {}; } catch (_) { return {}; } };

  // the truck, in the form of the game's own cars (nose along +x). A plain red box with a yellow line, like the stores' red panels: no logos are copied
  function truck({ THREE, L, M4, mergeGeos, extrude, glassMat, trimMat, tyreMat, chromeMat, headMat, tailMat, blobMat }) {
    const box = (w, h, d, x, y, z, rz = 0) => [new THREE.BoxGeometry(w, h, d), M4(x, y, z, 0, 0, rz)], both = f => [f(1), f(-1)], paint = (c, o) => new THREE.MeshStandardMaterial(Object.assign({ color: L(c), roughness: .45, metalness: .1, envMapIntensity: .9 }, o)); let G = null;
    const make = () => { const tyre = new THREE.CylinderGeometry(.42, .42, .26, 20), dual = new THREE.CylinderGeometry(.42, .42, .5, 20), rim = new THREE.CylinderGeometry(.24, .24, .28, 14), rim2 = new THREE.CylinderGeometry(.24, .24, .52, 14); for (const g of [tyre, dual, rim, rim2]) g.rotateX(Math.PI / 2);
      return { tyre, dual, rim, rim2,
        cab: mergeGeos([[extrude([[1.75, .62], [3.18, .62], [3.27, .8], [3.25, 1.45], [3.0, 2.32], [2.8, 2.42], [1.75, 2.42]], 2, .06)], ...both(z => box(.1, .92, .06, 3.1, 1.88, z * .97, .28))]),
        glass: mergeGeos([[extrude([[2.98, 1.46], [3.29, 1.46], [3.06, 2.25], [2.8, 2.25]], 1.86, .02)], ...both(z => box(.85, .68, .03, 2.45, 1.85, z * 1.005))]),
        load: mergeGeos([box(4.95, 2.1, 2.1, -.83, 2.05, 0)]), line: mergeGeos([box(4.96, .26, 2.12, -.83, 1.5, 0)]),
        grey: mergeGeos([box(.03, 1.96, .98, -3.32, 2.05, .51), box(.03, 1.96, .98, -3.32, 2.05, -.51), ...both(z => box(.05, 1.9, .04, -3.35, 2.05, z * .3))]),
        dark: mergeGeos([box(6.3, .22, .9, -.05, .82, 0), box(.16, .3, 2.02, 3.25, .6, 0), box(.05, .2, 1.3, 3.29, 1.18, 0), box(.1, .12, 1.9, -3.25, .6, 0), box(.7, .4, .3, .5, .62, .85), box(.7, .4, .3, .5, .62, -.85), ...both(z => box(1, .06, .54, -1.65, .93, z * .8)), ...both(z => box(.1, .42, .2, 2.98, 1.95, z * 1.18))]),
        head: mergeGeos(both(z => box(.06, .17, .34, 3.29, .92, z * .74))), tail: mergeGeos(both(z => box(.05, .16, .34, -3.31, .72, z * .78))) }; };
    const M = { cab: paint(0xf2f2ee), load: paint(0xb0141c, { roughness: .6 }), line: paint(0xf2b51d, { roughness: .6 }), grey: paint(0xc3c7cb, { metalness: .4 }) };
    // steer and W: close to the cars', so that auto drive can take it round the drive-thrus. acc: with less than about 4 it cannot pull away on the stores' sloping ground
    const spec = { name: 'Delivery truck', sub: 'For the supply runs', L: 6.6, W: 1.9, r: .42, ax: 2.45, rx: -1.65, ly: .92, acc: 4.6, vmax: 28, steer: .8, body: [[-3.3, .6], [3.25, .6], [3.25, 1.45]], glass: [[3.1, 1.46], [2.85, 2.3], [1.85, 2.36], [1.8, 1.46]], roof: [[2.8, 2.36], [1.8, 2.36], [1.8, 2.42], [2.8, 2.42]] };
    spec.build = hero => { G = G || make(); const grp = new THREE.Group(), body = new THREE.Group(), wheels = []; grp.add(body); const add = (g, m) => { const o = new THREE.Mesh(g, m); o.castShadow = !!hero; body.add(o); return o; };
      for (const k of ['cab', 'load', 'line', 'grey']) add(G[k], M[k]); add(G.glass, glassMat); add(G.dark, trimMat); add(G.head, headMat); const tail = add(G.tail, hero ? tailMat.clone() : tailMat);
      for (const [x, z, d] of [[2.45, .86, 0], [2.45, -.86, 0], [-1.65, .78, 1], [-1.65, -.78, 1]]) { const w = new THREE.Group(), spin = new THREE.Group(); w.position.set(x, .42, z); spin.add(new THREE.Mesh(d ? G.dual : G.tyre, tyreMat), new THREE.Mesh(d ? G.rim2 : G.rim, chromeMat)); spin.children[0].castShadow = !!hero; w.add(spin); grp.add(w); wheels.push(w); }
      const blob = new THREE.Mesh(new THREE.PlaneGeometry(8, 3.3), blobMat); blob.rotation.x = -Math.PI / 2; blob.position.y = .02; grp.add(blob); return { grp, body, wheels, spec, tail }; };
    return spec; }

  // g: what the game lends: { S, H, THREE, scene, toast, stores: [{ key, name, at }], spot(key): where the truck stops, way(from, key): metres by road or null, truck(on): swap the car, inTruck(), put({ x, y, h }), go(key), going(): on the way to this delivery's store?, arrived(), stop(), hold(on) }
  function start(g) {
    const S = g.S; let D = read(), Q = null, wait = 0, hits = 0, shown = '', spin = 0; const far = {};
    const save = () => { D.now = Q; try { localStorage.setItem(KEY, JSON.stringify(D)); } catch (_) {} };

    // ---- the list and the result, in one box
    const css = document.createElement('style'), box = document.createElement('div'), bar = document.getElementById('questBar');
    css.textContent = `.qsS{position:fixed;inset:0;z-index:61;background:rgba(0,0,0,.55);display:flex;justify-content:center;align-items:center;padding:max(8px,env(safe-area-inset-top)) max(8px,env(safe-area-inset-right)) max(8px,env(safe-area-inset-bottom)) max(8px,env(safe-area-inset-left))}.qsS[hidden]{display:none}
.qsC{width:min(560px,100%);max-height:100%;overflow-y:auto;border-radius:18px;background:#10283a;color:#fff;padding:14px;box-shadow:0 10px 40px rgba(0,0,0,.5);box-sizing:border-box}
.qsT{display:flex;align-items:center;gap:10px}.qsT h2{flex:1;margin:0;font-size:21px}.qsT button{width:44px;height:44px;flex:none;border-radius:14px;border:0;background:rgba(255,255,255,.12);color:#fff;font-size:18px}
.qsC p{margin:6px 0 10px;font-size:15px;line-height:1.35;opacity:.9}
.qsC .qsO,.qsC .qsB{display:flex;align-items:center;gap:10px;width:100%;min-height:52px;padding:7px 14px;margin-top:7px;border-radius:14px;border:0;background:rgba(255,255,255,.09);color:#fff;font:inherit;text-align:start}.qsO b{display:block;font-size:16px;line-height:1.2}.qsO i{display:block;font-style:normal;font-size:13px;opacity:.8;margin-top:2px}.qsO span{flex:1;min-width:0}.qsO em{font-style:normal;font-weight:800;color:var(--acc);white-space:nowrap}
.qsC .qsB{min-height:50px;justify-content:center;font-weight:800;font-size:16px}.qsC .qsB.main{background:var(--acc);color:#1d1400}.qsBig{font-size:40px;color:var(--acc);text-align:center;letter-spacing:.1em}`;
    document.head.appendChild(css); box.className = 'qsS'; box.hidden = true; box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', 'Truck deliveries'); document.body.appendChild(box);
    const shut = () => { if (box.hidden) return; box.hidden = true; g.hold(false); };
    const show = (title, html) => { box.innerHTML = `<div class="qsC"><div class="qsT"><h2>${esc(title)}</h2><button type="button" data-do="shut" aria-label="Close">&#10005;</button></div>${html}</div>`; if (box.hidden) { g.hold(true); box.hidden = false; } };
    const total = () => D.done ? `<p>Delivered so far: ${D.done} · Stars: ${D.stars}</p>` : '';
    for (const t of ['keydown', 'keyup', 'keypress']) box.addEventListener(t, e => { e.stopPropagation(); if (t === 'keydown' && e.key === 'Escape') { e.preventDefault(); shut(); } });
    box.addEventListener('click', e => { if (e.target === box) return shut(); const b = e.target.closest('button'); if (!b) return; const o = b.dataset; if (o.key) { shut(); take(o.key); } else if (o.do === 'next') list(); else if (o.do === 'way') { shut(); guide(); } else if (o.do === 'drop') { shut(); end(); g.toast('Delivery stopped. You are back in your own car.', 3); } else shut(); });
    const store = k => g.stores.find(s => s.key === k);
    function list() { for (const s of g.stores) if (far[s.key] === undefined) far[s.key] = g.way(DEPOT, s.key);
      const L = g.stores.filter(s => far[s.key]).sort((a, b) => far[a.key] - far[b.key]), best = D.best || {};
      show('Truck deliveries', `<p>You start in the truck at Bandtree in Jerudong, loaded with supplies. Bring them to the store. You have ${STARS} stars, and every hit loses one.</p>${total()}` + (L.length ? L.map(s => `<button type="button" class="qsO" data-key="${s.key}"><span><b>${esc(s.name)}</b><i>${esc(s.at)}${best[s.key] ? ' · best ' + star(best[s.key]) : ''}</i></span><em>${km(far[s.key])}</em></button>`).join('') : '<p>No store can be reached right now. Download more areas and try again.</p>')); }
    function open() { if (!box.hidden) return; if (Q) show('Truck deliveries', `<p>Bring the ${Q.n} boxes to <b>${esc(store(Q.key).name)}</b>.</p><button type="button" class="qsB main" data-do="way">Show the way</button><button type="button" class="qsB" data-do="drop">Stop this delivery</button>`); else list(); }

    // ---- the delivery itself
    function guide() { wait = 0; g.go(Q.key); mark(); paint(); }
    function take(key) { Q = { key, n: 20 + Math.floor(Math.random() * 21), stars: STARS }; hits = S.hits; g.truck(true); g.put(DEPOT); save(); guide(); g.toast(Q.n + ' boxes loaded. Bring them to ' + store(key).name + ', ' + km(far[key] || g.way(DEPOT, key) || 0), 4); }
    function end() { const mine = g.going(); Q = null; save(); mark(); paint(); if (mine) g.stop(); g.truck(false); }
    function reach() { const q = Q; D.done = (D.done || 0) + 1; D.stars = (D.stars || 0) + q.stars; D.best = D.best || {}; D.best[q.key] = Math.max(D.best[q.key] || 0, q.stars); end();
      show('Delivered!', `<div class="qsBig" role="img" aria-label="${q.stars} of ${STARS} stars">${star(q.stars)}</div><p>${q.n} boxes to ${esc(store(q.key).name)}. ${q.stars === STARS ? 'Not one hit on the way.' : 'Drive without a hit for all ' + STARS + ' stars.'}</p>${total()}<button type="button" class="qsB main" data-do="next">Next delivery</button><button type="button" class="qsB" data-do="shut">Keep driving in my own car</button>`); }
    // every frame while driving
    function tick(dt) {
      if (!Q) return; spin += dt; sign.position.y = signY + Math.sin(spin * 2) * .25; sign.rotation.y = spin;
      if (!g.inTruck()) { const mine = g.going(); Q = null; save(); mark(); paint(); if (mine) g.stop(); g.toast('You left the truck, so the delivery has stopped', 4); return; }
      if (S.hits < hits) hits = S.hits;
      if (S.hits > hits) { const k = S.hits - hits; hits = S.hits; Q.stars = Math.max(0, Q.stars - k); if (!Q.stars) { end(); g.toast('Too many hits: the supplies are damaged. Open Truck deliveries to try again.', 5); return; } save(); g.toast('Careful! ' + Q.stars + (Q.stars > 1 ? ' stars' : ' star') + ' left', 2.5); }
      // the trip has ended at the store: the truck has to stand still for a moment, and driving on past it brings the directions back
      if (g.going() && g.arrived()) { const p = g.spot(Q.key), d = hyp(p.x - S.x, p.y - S.y); if (d > 130) guide(); else if (Math.abs(S.v) < 1) { wait += dt; if (wait > 1.2) { wait = 0; reach(); return; } } else wait = 0; }
      paint();
    }
    function paint() { const t = Q ? (g.going() ? (g.arrived() ? 'Stop to unload' : 'Supplies to ' + store(Q.key).name.replace("McDonald's ", '')) : 'Tap to go on with your delivery') + '|' + star(Q.stars) : '';
      if (t === shown) return; shown = t; bar.hidden = !t; if (t) { const [a, b] = t.split('|'); bar.innerHTML = `<span>${esc(a)}</span><b>${b}</b>`; } }
    bar.onclick = () => { if (!Q) return; if (g.going()) open(); else guide(); };

    // ---- the stop: a tall light and a floating box in front of the store
    const T = g.THREE, sign = new T.Group(), beam = new T.Mesh(new T.CylinderGeometry(.9, .9, 120, 12, 1, true), new T.MeshBasicMaterial({ color: 0xffb81c, transparent: true, opacity: .28, depthWrite: false, toneMapped: false, side: T.DoubleSide })); let signY = 0; beam.visible = sign.visible = false; g.scene.add(sign, beam);
    { const c = document.createElement('canvas'); c.width = 256; c.height = 192; const k = c.getContext('2d'); k.fillStyle = '#c9a06a'; k.fillRect(0, 0, 256, 192); k.fillStyle = 'rgba(255,240,205,.5)'; k.fillRect(112, 0, 32, 192); k.fillStyle = '#5a1e10'; k.textAlign = 'center'; k.textBaseline = 'middle'; k.font = '800 46px system-ui, sans-serif'; k.fillText('SUPPLIES', 128, 98, 236);
      const map = new T.CanvasTexture(c); map.encoding = T.sRGBEncoding; const side = new T.MeshBasicMaterial({ map, toneMapped: false }), top = new T.MeshBasicMaterial({ color: new T.Color('#c9a06a').convertSRGBToLinear(), toneMapped: false }); sign.add(new T.Mesh(new T.BoxGeometry(2.4, 1.8, 2.4), [side, side, top, top, side, side])); }
    function mark() { beam.visible = sign.visible = !!Q; if (!Q) return; const p = g.spot(Q.key), y = g.H(p.x, p.y); signY = y + 5.5; sign.position.set(p.x, signY, p.y); beam.position.set(p.x, y + 60, p.y); }

    // a delivery that was under way when the page was closed goes on, in the truck
    { const n = D.now; if (n && store(n.key) && n.stars > 0) { Q = { key: n.key, n: +n.n || 20, stars: Math.min(STARS, n.stars | 0) }; hits = S.hits; g.truck(true); mark(); paint(); } else if (n) save(); }
    return { open, shut, tick, guide, take, list, get now() { return Q; }, far, DEPOT };
  }
  return { start, truck };
})();
