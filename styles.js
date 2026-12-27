// Looks for the car: three paint designs and a black and gold plate. For the owner only so far: index.html loads this on the owner's own phone and in the private copy, and no order goes to the server.
// Tapping one shows it on the car in the picture above, for free. It stays for driving once it is kept.
// The designs are pictures laid over the body from the side and from above, by the shape of the car, so they fit every body. Windows, lights and wheels keep their own look.
(function start() {
  const G = window.BEJ_GAME; if (!G || !G.own || !document.getElementById('cars')) { setTimeout(start, 200); return; }
  const O = G.own, { THREE, S } = O, KEY = 'bejaurr.style', PRICE = '1.50', $ = id => document.getElementById(id);
  let D = { skin: '', plate: '', no: '7', have: [] }; try { D = Object.assign(D, JSON.parse(localStorage.getItem(KEY) || '{}')); } catch (_) {} if (!Array.isArray(D.have)) D.have = [];
  if (D.v !== 3) { D.v = 3; D.plate = 'plate'; D.have = D.have.filter(x => x !== 'weave'); if (!D.have.includes('plate')) D.have.push('plate'); } // only the owner's phone and the private copy load this file: the plate is the owner's, and their car starts with Jubli Emas and 7
  const cleanNo = v => String(v || '').replace(/[^0-9]/g, '').slice(0, 4); D.no = cleanNo(D.no); // the player's own number on the plate: 1 to 4 digits
  const keep = () => { try { localStorage.setItem(KEY, JSON.stringify(D)); } catch (_) {} };
  const GOLD = '#d9b13b', cnv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
  const tex = c => { const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.anisotropy = Math.min(8, O.aniso || 4); return t; };

  // ---------- the designs: [side, top], the front of the car on the right. Clear parts let the car's own paint through ----------
  const W = 2048, H = 512; // side: about 3 to 1, like a car
  // songket: the diamonds and bamboo-shoot points of Malay woven cloth, drawn here from plain shapes
  function songket(g, x0, x1, y0, y1) { const h = y1 - y0, s = h / 2.6, my = (y0 + y1) / 2, dia = (x, y, r, fill) => { g.beginPath(); g.moveTo(x, y - r); g.lineTo(x + r * .8, y); g.lineTo(x, y + r); g.lineTo(x - r * .8, y); g.closePath(); fill ? g.fill() : g.stroke(); };
    g.save(); g.beginPath(); g.rect(x0, y0 - h * .42, x1 - x0, h * 1.5); g.clip(); g.fillStyle = 'rgba(30,8,14,.72)'; g.fillRect(x0, y0, x1 - x0, h); g.fillStyle = g.strokeStyle = GOLD; g.fillRect(x0, y0, x1 - x0, h * .05); g.fillRect(x0, y1 - h * .05, x1 - x0, h * .05); g.lineWidth = h * .032;
    for (let x = x0; x < x1 + s; x += s * 1.7) { dia(x, my, s, false); dia(x, my, s * .66, false); dia(x, my, s * .32, true); for (const e of [-1, 1]) { dia(x + s * .85, my + e * h * .27, s * .24, true); } dia(x + s * .85, my, s * .15, true);
      for (let k = 0; k < 2; k++) { const a = x + k * s * .85, b = s * .85; g.beginPath(); g.moveTo(a, y0 - h * .03); g.lineTo(a + b / 2, y0 - h * .36); g.lineTo(a + b, y0 - h * .03); g.closePath(); g.stroke(); g.beginPath(); g.moveTo(a + b * .3, y0 - h * .03); g.lineTo(a + b / 2, y0 - h * .18); g.lineTo(a + b * .7, y0 - h * .03); g.fill(); } } g.restore(); }
  const ART = {
    stripes: { name: 'Twin stripes', sub: 'Two racing stripes, front to back', draw(dark) { const [a] = cnv(8, 8), [b, g] = cnv(256, H), c = dark ? '#f4f1e8' : '#16181c', m = H / 2; g.fillStyle = c; for (const e of [-1, 1]) { const u = m + e * H * .125; g.fillRect(0, u - H * .058, 256, H * .116); g.fillRect(0, u + e * H * .078 - H * .008, 256, H * .016); } return [a, b]; } },
    songket: { name: 'Songket gold', sub: 'Woven gold pattern along the sides', draw() { const [a, g] = cnv(W, H), [b] = cnv(8, 8); songket(g, 0, W, H * .5, H * .69); return [a, b]; } },
    senja: { name: 'Senja', sub: 'A Brunei sunset over the water village', draw() { const [a, g] = cnv(W, H), [b, q] = cnv(W, H), sky = (x, h) => { const l = x.createLinearGradient(0, 0, W, 0); for (const [p, c] of [[0, '#2b1450'], [.3, '#7a1f6b'], [.55, '#d8395a'], [.78, '#f5803e'], [1, '#ffc24d']]) l.addColorStop(p, c); x.fillStyle = l; x.fillRect(0, 0, W, h); }; sky(g, H); sky(q, H);
        g.fillStyle = '#ffe9a8'; g.beginPath(); g.arc(W * .52, H * .62, H * .15, 0, 7); g.fill(); // the sun, on the doors
        g.fillStyle = 'rgba(255,233,168,.35)'; for (let i = 0; i < 26; i++) { const y = H * (.8 + .16 * (i % 7) / 7), x = (i * 397) % W; g.fillRect(x, y, 90 + i * 13 % 120, 4); }
        g.fillStyle = '#1d0f33'; g.fillRect(0, H * .735, W, H * .012); // houses on stilts, the walkway and the water below
        for (let i = 0, x = W * .03; x < W * .97; i++) { const w = 92 + i * 53 % 62, h = H * (.055 + (i * 31 % 5) * .008), y = H * .735 - h; if (Math.abs(x + w / 2 - W * .52) > 110 || i % 2) { g.fillRect(x, y, w, h); g.beginPath(); g.moveTo(x - 9, y); g.lineTo(x + w * .3, y - H * .045); g.lineTo(x + w * .7, y - H * .045); g.lineTo(x + w + 9, y); g.fill(); for (let k = 0; k < 4; k++) g.fillRect(x + 6 + k * (w - 16) / 3, H * .735, 5, H * .06); g.save(); g.fillStyle = '#ffd77a'; g.fillRect(x + w * .3, y + h * .3, 11, h * .42); g.fillRect(x + w * .62, y + h * .3, 11, h * .42); g.restore(); } x += w + 30; }
        return [a, b]; } } };
  const art = {}, artOf = (id, dark) => { const k = id + (id === 'stripes' ? +dark : ''); return art[k] = art[k] || ART[id].draw(dark).map(tex); };

  // the picture is laid on in the paint itself, so light, shine and the dark lines between the doors stay
  function skinMat(base, id, box) { const m = base.clone(), c = base.color, [side, top] = artOf(id, c.r * .3 + c.g * .59 + c.b * .11 < .3); m.userData = Object.assign({}, base.userData, { skin: id });
    const U = { skSide: { value: side }, skTop: { value: top }, skMin: { value: box.min.clone() }, skSize: { value: box.getSize(new THREE.Vector3()) } };
    m.onBeforeCompile = s => { Object.assign(s.uniforms, U);
      s.vertexShader = 'uniform vec3 skMin,skSize;varying vec3 vSkP,vSkN;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvSkP=(position-skMin)/skSize;vSkN=normal;');
      s.fragmentShader = 'uniform sampler2D skSide,skTop;varying vec3 vSkP,vSkN;\n' + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
{ vec3 skn=normalize(vSkN); vec4 a=texture2D(skSide,vSkP.xy), b=texture2D(skTop,vSkP.xz); vec4 sk=mix(b,a,smoothstep(.45,.7,abs(skn.z))); vec3 skc=pow(sk.rgb,vec3(2.2));
#ifdef USE_MAP
skc*=clamp(texelColor.rgb*1.15,vec3(.6*smoothstep(.45,.7,abs(skn.z))),vec3(1.)); // some bodies have nearly black doors: the design shows there too
#endif
diffuseColor.rgb=mix(diffuseColor.rgb,skc,sk.a); }`); };
    m.customProgramCacheKey = () => 'bejskin'; return m; }
  const made = new Map(); // one painted material for each paint, design and body
  function dress(car) { const id = shown.skin; if (!car || !ART[id]) return; const L = []; (car.body || car.grp).traverse(o => { const m = o.isMesh && o.material; if (m && !Array.isArray(m) && (m.userData.paint !== undefined || o.userData.mine && m.isMeshPhysicalMaterial && m.map)) L.push(o); }); if (!L.length) return;
    const box = new THREE.Box3(); for (const o of L) { if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); box.union(o.geometry.boundingBox); }
    for (const o of L) { const k = [o.material.uuid, id, box.min.x.toFixed(2), box.max.x.toFixed(2)].join('|'); let m = made.get(k); if (!m) { if (made.size > 30) { const [f, x] = made.entries().next().value; x.dispose(); made.delete(f); } made.set(k, m = skinMat(o.material, id, box)); } o.material = m; } }

  // ---------- plates, with a number the player chooses. Jubli Emas: gold on black, and a number the player chooses, as the owner asked. The lettering and the layout are our own, not the official plate's ----------
  let plateM = null, fontOk = false; const font = (async () => { try { const f = new FontFace('BejScript', 'url(assets/style/great-vibes.woff2)'); await f.load(); document.fonts.add(f); fontOk = true; } catch (_) {} })();
  function plateArt() { const [c, g] = cnv(1024, 256), rr = (x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }, F = fontOk ? 'BejScript, cursive' : 'cursive';
    g.fillStyle = '#0c0c0e'; g.fillRect(0, 0, 1024, 256); const l = g.createLinearGradient(0, 0, 0, 256); l.addColorStop(0, '#f3dc84'); l.addColorStop(.55, '#d4aa35'); l.addColorStop(1, '#b98b1e'); g.strokeStyle = g.fillStyle = l; g.lineWidth = 9; rr(12, 12, 1000, 232, 26); g.stroke();
    const dia = (x, y, r) => { g.beginPath(); g.moveTo(x, y - r); g.lineTo(x + r * .7, y); g.lineTo(x, y + r); g.lineTo(x - r * .7, y); g.fill(); }; g.textBaseline = 'alphabetic'; g.textAlign = 'center'; g.lineWidth = 3; g.lineJoin = 'round'; const put = (t, x, y, fs, w) => { g.font = fs + 'px ' + F; while (g.measureText(t).width > w && fs > 40) g.font = (fs -= 4) + 'px ' + F; g.fillText(t, x, y); g.strokeText(t, x, y); };
    const n = D.no, wide = [0, 170, 250, 330, 400][n.length], X = n ? 1024 - 44 - wide : 0; put('Jubli Emas', n ? (X - 40) / 2 + 22 : 512, 168, 186, n ? X - 150 : 700); for (const x of n ? [X - 6] : [92, 932]) for (const [y, r] of [[74, 9], [128, 16], [182, 9]]) dia(x, y, r); if (n) put(n, X + 14 + wide / 2, 190, 206, wide - 30); return c; }
  const plate = () => { if (!shown.plate) return null; if (!plateM || plateM.userData.font !== fontOk || plateM.userData.id !== shown.plate || plateM.userData.no !== D.no) { if (plateM) { plateM.map.dispose(); plateM.dispose(); } const t = new THREE.CanvasTexture(plateArt(shown.plate)); t.anisotropy = 8; t.encoding = THREE.sRGBEncoding; plateM = new THREE.MeshBasicMaterial({ map: t, color: 0xf2f2f2, toneMapped: false, side: THREE.DoubleSide }); Object.assign(plateM.userData, { font: fontOk, id: shown.plate, no: D.no }); } return plateM; };

  // ---------- choosing: on the Choose your car screen, under the number plate ----------
  const PLATES = { plate: { name: 'Jubli Emas plate', sub: 'Gold on black, with your own number' } };
  const shown = { skin: D.have.includes(D.skin) ? D.skin : '', plate: PLATES[D.plate] && D.have.includes(D.plate) ? D.plate : '' };
  window.BEJ_STYLE = { dress, plate, shown, plateArt, ART, now: () => D };
  const css = document.createElement('style'); css.textContent = `#syBox{margin:0 0 14px}#syBox .syL{display:grid;gap:8px}#syBox button{min-height:56px;width:100%;display:flex;align-items:center;gap:12px;padding:8px 12px;border-radius:14px;border:2px solid transparent;background:rgba(255,255,255,.1);color:#fff;font:700 16px system-ui,sans-serif;text-align:left}#syBox button[aria-pressed=true]{border-color:#ffb81c;background:rgba(255,184,28,.16)}
#syBox canvas{width:92px;height:34px;border-radius:7px;flex:none;object-fit:cover;background:#8d2230}#syBox small{display:block;font-weight:500;font-size:13.5px;opacity:.85}#syBox .syP{margin-left:auto;white-space:nowrap;font-size:14px;font-weight:700;color:#ffd77a}#syNoL{display:flex;align-items:center;gap:12px;margin-top:9px;color:#fff;font:600 16px system-ui,sans-serif}#syNoL input{flex:1;min-width:0;min-height:46px;padding:0 14px;border-radius:12px;border:1px solid rgba(255,255,255,.3);background:rgba(0,0,0,.35);color:#fff;font:700 19px system-ui,sans-serif;letter-spacing:.06em}#syBar{padding:12px 14px;border-radius:14px;background:#1f2937;color:#fff;font:15px/1.45 system-ui,sans-serif;display:grid;gap:9px;margin-top:9px}#syBar[hidden]{display:none}#syBar b{font-size:16px}#syBar .row{display:flex;gap:8px;flex-wrap:wrap}#syBar .row button{width:auto;flex:1 1 130px;justify-content:center;min-height:46px}#syBar .gold{background:#ffb81c!important;color:#241a08!important}#syBar ul{margin:0;padding-left:18px}#syBox :focus-visible{outline:3px solid #ffb81c;outline-offset:2px}`; document.head.appendChild(css);
  const box = document.createElement('div'); box.id = 'syBox'; $('cars').previousElementSibling.before(box);
  const lh = t => { const d = document.createElement('div'); d.className = 'lh'; d.textContent = t; return d; }, el = (tag, o, ...k) => { const e = Object.assign(document.createElement(tag), o); e.append(...k); return e; };
  const small = id => { const [c, g] = cnv(276, 102); if (PLATES[id]) { g.fillStyle = '#0c0c0e'; g.fillRect(0, 0, 276, 102); g.drawImage(plateArt(id), 0, 0, 1024, 256, 0, 16, 276, 69); } else { g.fillStyle = id === 'stripes' ? '#1f4d96' : '#8d2230'; g.fillRect(0, 0, 276, 102); const [s, t] = ART[id].draw(true); if (id === 'stripes') g.drawImage(t, 0, 0, 256, 512, 0, 0, 276, 102); else g.drawImage(s, 560, 180, 900, 250, 0, 0, 276, 102); } return c; };
  let ask = ''; // what is being looked at and not kept yet
  const NAME = id => (PLATES[id] || ART[id]).name;
  const unpaid = () => [shown.skin, shown.plate].find(x => x && !D.have.includes(x)) || '';
  function wear() { O.setPlayerCar(); draw(); }
  function pick(id) { const k = PLATES[id] ? 'plate' : 'skin'; shown[k] = shown[k] === id ? '' : id; const on = shown[k] === id; ask = on && !D.have.includes(id) ? id : ''; if (!ask) ask = unpaid(); save(); wear(); }
  function save() { D.skin = D.have.includes(shown.skin) ? shown.skin : ''; D.plate = D.have.includes(shown.plate) ? shown.plate : ''; keep(); }
  // driving off with something that isn't kept puts it back
  function settle() { const s = shown.skin && !D.have.includes(shown.skin), p = shown.plate && !D.have.includes(shown.plate); if (!s && !p) return; if (s) shown.skin = D.skin; if (p) shown.plate = D.plate; ask = ''; wear(); }
  function draw() { box.textContent = ''; const L = el('div', { className: 'syL' }); for (const id of [...Object.keys(ART), ...Object.keys(PLATES)]) { if (id === 'plate') L.append(lh('Special plate')); const on = id === shown.plate || id === shown.skin, b = el('button', { type: 'button', id: 'sy-' + id }, small(id), el('span', {}, NAME(id), el('small', { textContent: (PLATES[id] || ART[id]).sub })), el('span', { className: 'syP', textContent: D.have.includes(id) ? 'Yours' : 'BND ' + PRICE })); b.setAttribute('aria-pressed', String(on)); b.onclick = () => pick(id); L.append(b); }
    box.append(lh('Paint designs'), L); if (shown.plate) { const i = el('input', { id: 'syNo', inputMode: 'numeric', maxLength: 4, autocomplete: 'off', value: D.no, placeholder: 'e.g. 88' }); let t = 0;
      i.addEventListener('input', () => { const v = cleanNo(i.value); if (v !== i.value) i.value = v; D.no = v; keep(); clearTimeout(t); t = setTimeout(() => { O.setPlayerCar(); for (const p in PLATES) { const c = box.querySelector('#sy-' + p + ' canvas'); if (c) c.replaceWith(small(p)); } }, 300); }); box.append(el('label', { id: 'syNoL' }, el('span', { textContent: 'Your number' }), i)); }
    const bar = el('div', { id: 'syBar', hidden: !ask }); bar.setAttribute('role', 'status'); if (ask) { const id = ask; bar.append(el('b', { textContent: NAME(id) + ' · BND ' + PRICE }), el('ul', {}, ...['It\'s on your car above. Looking is free, so we don\'t refund a change of mind.', PLATES[id] ? 'Choose your own number, 1 to 4 digits, and change it any time. Other players can pick the same number.' : 'It fits every car, and you can take it off any time.', 'Looks only: your car drives the same.', 'If it doesn\'t unlock within 3 days of us finding your payment, you get the full BND ' + PRICE + ' back.'].map(t => el('li', { textContent: t }))),
        el('div', { className: 'row' }, el('button', { type: 'button', textContent: 'Not now', onclick: () => pick(id) }), el('button', { type: 'button', className: 'gold', textContent: 'Pretend it\'s paid', onclick: () => { D.have.push(id); ask = unpaid(); save(); draw(); G.toast(NAME(id) + ' is yours. This is a trial, so nothing was paid.', 4); } })), el('small', { textContent: 'This is a private trial. In the real game this button starts the BIBD steps.' })); }
    box.append(bar); }
  $('next2').addEventListener('click', settle); draw(); font.then(() => { draw(); if (shown.plate) wear(); }); if (shown.skin || shown.plate) O.setPlayerCar();
})();
