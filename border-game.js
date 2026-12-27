// The way over the border at Sungai Tujoh, to Miri and home again: stop at the booth, hand over the travel book, get the stamp, wait for the barrier; and the toll before the ASEAN Bridge, which cars from outside pay: $3 of Bejaurr money (the server takes it, online/src/rewards.js). Brunei's post asks for the toll both ways ($6) before a player leaves, and turns back whoever has less, so that nobody is stuck in Miri. Whoever runs short over there still gets home.
// Two posts, each with its own stamp: Brunei's and Malaysia's. The car stops right beside the booth, on the driver's side, not in the middle of the road.
// Stops ('st') come from posts/icqs.js and posts/mytoll.js (tools/miri); Brunei's own post is in SGT below, on the booths of posts/tujoh.js. Only loaded with the Miri area. Nothing here is a real document.
window.BejBorder = (() => {
  const KEY = 'bejaurr.border', TC = [-26286.6, 2233.6];
  // Brunei's side: id, what, where the stop line is, heading, road width, barriers (foot x, y, way the arm points, length); metres from TC
  const SGT = [['bo', 'out', 59.8, 23.4, -3.066, 11, [[58.54, 16.98, 1.654, 5.2], [57.6, 29.5, -1.488, 5.2]]], ['bi1', 'in', -68, -24.1, .076, 14.6, [[-66.5, -15.89, -1.496, 6.9], [-65.3, -31.9, 1.646, 6.9]]], ['bi2', 'in', -59.9, -46.3, .067, 6.5, [[-58.38, -42.17, -1.504, 6]]]];
  const WRONG = { my3: 1, mo1: 1 }; // the lanes for Malaysian cars (cars from outside queue apart, as at the real post since 2026)
  let D, ST = [], G = null, ui, cur = null, step = '', stepT = 0, hintT = 0, trip = '', queued = {}, B = { quick: false, stamps: [], trips: 0, n: 0 };
  const near = (a, b) => Math.abs(Math.atan2(Math.sin(a - b), Math.cos(a - b))), esc = s => String(s).replace(/[&<>"]/g, c => '&#' + c.charCodeAt(0) + ';');
  const load = () => { try { Object.assign(B, JSON.parse(localStorage.getItem(KEY) || '{}')); } catch (_) {} if (!B.n) B.n = 100000 + Math.floor(Math.random() * 899999); }, keep = () => { try { localStorage.setItem(KEY, JSON.stringify(B)); } catch (_) {} };
  const busy = () => { const d = new Date(), w = d.getDay(); return w === 0 || w === 6 || w === 5 && d.getHours() >= 15; }; // the weekend, when half of Belait goes shopping in Miri
  const land = s => s.id[0] === 'b' ? 'bn' : 'my', along = (s, x, y) => (x - s.x) * s.ux + (y - s.y) * s.uy, side = (s, x, y) => -(x - s.x) * s.uy + (y - s.y) * s.ux;
  const beside = s => s.w / 2 - 1.35, close = s => s.w / 2 - side(s, D.S.x, D.S.y) < 2.9; // how far right of the middle a car stands when it is beside the window; is the player's car there?
  const at = (x, y, h, back, fwd) => { for (const s of ST) { const a = along(s, x, y); if (a > -back && a < fwd && Math.abs(side(s, x, y)) < s.w / 2 + .6 && near(h, s.h) < .9) return s; } return null; };

  // ---------- the panel ----------
  const css = `#bdP{position:fixed;left:50%;top:calc(max(10px,env(safe-area-inset-top)) + 64px);transform:translateX(-50%);z-index:40;width:min(400px,calc(100vw - 24px));background:#0f2338;color:#fff;border:1px solid rgba(255,255,255,.18);border-radius:16px;box-shadow:0 10px 34px rgba(0,0,0,.45);padding:12px 14px;font:500 15px/1.35 "Barlow",Arial,sans-serif;pointer-events:auto}
#bdP[hidden],#bdBook[hidden]{display:none}#bdP .t{display:flex;align-items:center;gap:8px;font-weight:700;font-size:16px}#bdP .t i{width:26px;height:17px;border-radius:2px;flex:none;background-size:100% 100%}#bdP p{margin:6px 0 10px}#bdP .r{display:flex;gap:8px;flex-wrap:wrap}
#bdP button,#bdBook button{min-height:46px;border-radius:12px;border:0;padding:0 14px;font:700 15px "Barlow",Arial,sans-serif;color:#10263c;background:#ffb81c;flex:1}#bdP button.b,#bdBook button.b{background:rgba(255,255,255,.12);color:#fff}
.bdS{position:relative;display:inline-block;padding:7px 10px;border:3px solid;border-radius:8px;font:700 11px/1.25 "Barlow Semi Condensed",Arial,sans-serif;letter-spacing:.4px;text-align:center;text-transform:uppercase;background:transparent}.bdS b{display:block;font-size:17px;letter-spacing:1.5px}.bdS.in{border-radius:50%/42%;padding:9px 16px}
#bdP .pg{background:#f6efdc;border-radius:8px;height:96px;display:grid;place-items:center;margin:8px 0 4px;overflow:hidden}#bdP .pg .bdS{animation:bdK .32s cubic-bezier(.3,1.6,.5,1) both}@keyframes bdK{from{transform:scale(2.4) rotate(-24deg);opacity:0}to{transform:rotate(-7deg);opacity:.92}}
#bdBook{position:fixed;inset:0;z-index:60;background:rgba(4,12,22,.72);display:grid;place-items:center;padding:12px;pointer-events:auto}#bdBook .c{width:min(460px,100%);max-height:calc(100vh - 24px);overflow:auto;background:#10263c;color:#fff;border-radius:18px;padding:14px;font:500 15px/1.4 "Barlow",Arial,sans-serif}#bdBook .h{display:flex;align-items:center;margin-bottom:8px}#bdBook .h b{font-size:18px}#bdBook .h button{margin-left:auto;flex:none;width:44px;min-height:44px;padding:0;border-radius:50%}
#bdBook .id{background:#7c2f35;border-radius:10px;padding:12px;display:grid;gap:2px}#bdBook .id b{font-size:20px}#bdBook .id small{opacity:.85}#bdBook .pgs{background:#f6efdc;border-radius:10px;margin:10px 0;padding:12px;display:flex;flex-wrap:wrap;gap:12px;min-height:120px;align-content:flex-start;color:#6b5b45}#bdBook label{display:flex;gap:12px;align-items:center;min-height:48px}#bdBook input{width:24px;height:24px;flex:none}`;
  const FLAG = { bn: 'linear-gradient(161deg,transparent 0 30%,#fff 30% 47%,#111 47% 62%,transparent 62%),#f7e017', my: `url("data:image/svg+xml,${encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 28 14" preserveAspectRatio="none"><path fill="#fff" d="M0 0h28v14H0z"/><path stroke="#cc0001" d="M0 .5h28M0 2.5h28M0 4.5h28M0 6.5h28M0 8.5h28M0 10.5h28M0 12.5h28"/><path fill="#010066" d="M0 0h15v8H0z"/><path fill="#fc0" d="M8 1.3a3 3 0 1 0 0 5.4 2.6 2.6 0 1 1 0-5.4zM10.6 1.6l.6 1.5 1.6-.3-1 1.2 1 1.2-1.6-.3-.6 1.5-.6-1.5-1.6.3 1-1.2-1-1.2 1.6.3z"/></svg>').replace(/'/g, '%27')}")` };
  const day = t => new Date(t).toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' });
  const stamp = q => `<span class="bdS ${q.k}" style="color:${q.c === 'bn' ? '#1c4f8f' : q.k === 'in' ? '#1d6b3a' : '#a3262a'}">${q.c === 'bn' ? 'Brunei Darussalam' : 'Malaysia · Sarawak'}<b>${q.k === 'in' ? 'Masuk' : 'Keluar'}</b>Sungai Tujoh<br>${day(q.t)}</span>`;
  const show = (s, title, text, acts = [], extra = '') => { ui.innerHTML = `<div class="t"><i style='background:${FLAG[land(s)]};background-size:100% 100%'></i>${title}</div>${extra}<p>${text}</p><div class="r"></div>`; const r = ui.querySelector('.r'); for (const [t, f, c] of acts) { const b = document.createElement('button'); b.type = 'button'; b.textContent = t; if (c) b.className = 'b'; b.onclick = e => { e.stopPropagation(); f(); }; r.append(b); } if (!acts.length) r.remove(); ui.hidden = false; };
  const title = s => s.what === 'toll' ? 'Tol Batang Baram' : (land(s) === 'bn' ? 'Imigresen Brunei' : 'Imigresen Malaysia') + ` <small style="margin-left:auto;font-weight:500;opacity:.75">Stop ${s.what === 'out' ? 1 : 2} of 2</small>`;
  const go = (n, t = 0) => { step = n; stepT = t; };
  const hi = () => { const h = new Date().getHours(); return h < 12 ? 'Selamat pagi' : h < 14 ? 'Selamat tengah hari' : h < 19 ? 'Selamat petang' : 'Selamat malam'; };

  function ask(s) {
    if (!close(s)) { go('far'); show(s, title(s), 'You are too far from the window. Stop right beside the booth.', [['Move to the window', () => { if (D.traffic.some(c => { const a = along(s, c.x, c.y); return Math.abs(a - along(s, D.S.x, D.S.y)) < 6.5 && Math.abs(side(s, c.x, c.y) - beside(s)) < 2; })) { D.toast('Wait for the car at the window.'); return; } go('move'); ui.hidden = true; }]]); return; }
    if (poor(s)) { go('poor'); show(s, title(s), `You need $${need()} Bejaurr money for the toll, there and back. You have $${have()}. Tap Quests to earn some, then come again.`, [['Turn back', back]]); if (D.auto()) D.stop(); return; }
    if (s.what === 'toll') { go('ask'); const m = purse(); show(s, title(s), m ? `Cars from outside pay $${m.toll}. You have $${m.money} Bejaurr money.` : 'You don\'t have enough Bejaurr money left for the toll. Drive through, so that you get home.', [[m ? `Pay $${m.toll}` : 'Drive through', () => pay(s)], ['Quick crossing', quickOn, 1]]); }
    else { go('ask'); show(s, title(s), `${hi()}. ${WRONG[s.id] ? 'This lane is for Malaysian cars. We will take you this time; follow the green signs next time. ' : ''}Your passport, please.`, [['Hand over passport', () => hand(s)], ['Quick crossing', quickOn, 1]]); }
    if (D.auto()) stepT = 2; }
  const need = () => ((D.money() || {}).toll || 3) * 2, have = () => { const m = D.money(); return m && m.named ? m.money : 0; }, poor = s => s.id === 'bo' && have() < need(), quick = s => B.quick && !poor(s);
  const purse = () => { const m = D.money(); return m && m.named && m.money >= m.toll ? m : null; };
  // the toll: the barrier never waits for the network, and a trip through it is asked for once
  const charge = () => { const m = purse(); if (!m) return 0; m.payToll(); return m.toll; };
  const pay = s => { const n = charge(); go('open', 4); s.pass = true; show(s, title(s), n ? 'Terima kasih. Drive safely.' : 'No charge this time. Drive safely.', [], `<div class="pg" style="height:74px;color:#222;font:700 14px monospace;text-align:center"><span>PLAZA TOL BATANG BARAM<br>${n ? `BEJAURR MONEY &nbsp; $${n}.00` : 'FREE'}</span></div>`); };
  const hand = s => { go('check', 1.5 + Math.random()); show(s, title(s), 'One moment, checking…'); };
  const boot = s => { go('boot'); show(s, 'Kastam · Customs', 'A quick check. Please open the boot.', [['Open the boot', () => { go('booted', 1.8); show(s, 'Kastam · Customs', 'Looking in the boot…'); }]]); if (D.auto()) stepT = 2; };
  const mark = s => { B.stamps.push({ c: land(s), k: s.what, t: Date.now() }); if (s.id[0] === 'b' && s.what === 'in') B.trips++; B.stamps = B.stamps.slice(-60); keep(); return B.stamps[B.stamps.length - 1]; };
  const done = s => { const q = mark(s); s.pass = true; go('open', 4.5); show(s, title(s), { bo: 'Brunei exit stamp done. Next: the Malaysian post, about 700 m ahead.', my: 'Welcome to Sarawak. There is a toll in 1 km.', mo: 'Malaysian exit stamp done. Next: the Brunei post.', bi: 'Welcome home to Brunei.' }[s.id.slice(0, 2)], [], `<div class="pg">${stamp(q)}</div>`); };
  // turned back: the car stands on Brunei's side again, past the booths, facing home
  const back = () => { const s = ST.find(q => q.id === 'bi1'), o = beside(s) - 2; D.S.x = s.x + s.ux * 14 - s.uy * o; D.S.y = s.y + s.uy * 14 + s.ux * o; D.S.h = s.h; D.S.v = 0; ui.hidden = true; go(''); cur = null; D.home(); D.toast('Back in Brunei. Tap Quests to earn Bejaurr money.', 5); };
  function quickOn() { B.quick = true; keep(); if (cur) { cur.pass = true; if (cur.what !== 'toll') mark(cur); else charge(); } go('', 0); ui.hidden = true; D.toast('Quick crossing is on: the barriers open for you. Turn it off in My passport.', 5); }

  function book() { let b = document.getElementById('bdBook'); if (!b) { b = document.createElement('div'); b.id = 'bdBook'; document.body.append(b); b.onclick = e => { if (e.target === b) b.hidden = true; }; }
    b.innerHTML = `<div class="c" role="dialog" aria-label="My passport"><div class="h"><b>My passport</b><button type="button" class="b" aria-label="Close">&#10005;</button></div><div class="id"><small>BEJAURR TRAVEL BOOK</small><b>${esc(D.name() || 'Bejaurr driver')}</b><small>No. BJ ${B.n} · for this game only, not a real document</small></div><div class="pgs">${B.stamps.length ? B.stamps.slice().reverse().map(stamp).join('') : 'No stamps yet. Drive over the border at Sungai Tujoh to get your first one.'}</div><div>Trips to Miri and back: <b>${B.trips}</b></div><label><input type="checkbox" ${B.quick ? 'checked' : ''}>Quick crossing: barriers open without stopping</label></div>`;
    b.querySelector('.h button').onclick = () => { b.hidden = true; }; b.querySelector('input').onchange = e => { B.quick = e.target.checked; keep(); }; b.hidden = false; }

  // ---------- barriers ----------
  function arms() { const { THREE, scene, H, L } = D, M = c => new THREE.MeshStandardMaterial({ color: L(c), roughness: .6 }), red = M(0xc4271d), wh = M(0xf5f5f2), yel = M(0xd9a21b); G = new THREE.Group();
    for (const s of ST) for (const a of s.arms) { const y = H(a.x, a.y), post = new THREE.Mesh(new THREE.BoxGeometry(.42, 1.35, .42), yel), piv = new THREE.Group(), lift = new THREE.Group(); post.position.set(a.x, y + .38, a.y); post.castShadow = true; piv.position.set(a.x, y + .98, a.y); piv.rotation.y = -a.a; piv.add(lift);
      const n = 6; for (let i = 0; i < n; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(a.len / n, .11, .07), i % 2 ? red : wh); m.position.x = a.len / n * (i + .5); m.castShadow = true; lift.add(m); } a.lift = lift; G.add(post, piv); }
    // a yellow box on the road shows where to stop, beside the window
    for (const s of ST) for (const [u, v, l, w] of [[-3.2, -1.1, 5.6, .14], [-3.2, 1.1, 5.6, .14], [-6, 0, .14, 2.3], [-.4, 0, .14, 2.3]]) { const o = beside(s) + v, x = s.x + s.ux * u - s.uy * o, y = s.y + s.uy * u + s.ux * o, m = new THREE.Mesh(new THREE.BoxGeometry(l, .02, w), yel); m.position.set(x, H(x, y) + .17, y); m.rotation.y = -s.h; m.receiveShadow = true; G.add(m); }
    scene.add(G); }

  // cars waiting in front of the player, the way it is at a real post: more at the weekend
  function queue(s) { const w = D.where(s.x - s.ux * 6, s.y - s.uy * 6); if (!w) return; const want = (busy() ? 4 : 1) + Math.floor(Math.random() * 2), far = D.traffic.filter(c => Math.hypot(c.x - D.S.x, c.y - D.S.y) > 260 && !at(c.x, c.y, c.h, 80, 10)).slice(0, want); far.forEach((c, i) => { const p = w.s - i * 8.5; if (p > 4) { D.put(c, w.r, p, -beside(s)); c.bdLane = s.id; } }); }

  const P = { stamps: () => B.stamps, book,
    moves: (x, y) => SGT.some(q => q[6].some(a => Math.hypot(TC[0] + a[0] - x, TC[1] + a[1] - y) < 1)), // these barriers of posts/tujoh.js are moved here instead of standing open
    // how far a car may still go before it has to stop at a booth
    stopFor: (c, x, y, h, see) => { let best = Infinity; for (const s of ST) { if (c.bdOk === s.id) continue; const a = -along(s, x, y) - 2.6; if (a > -2.2 && a < Math.min(see, best) && Math.abs(side(s, x, y)) < s.w / 2 + .6 && near(h, s.h) < .9) best = Math.max(0, a); } return best; },
    // auto drive: the place across the road that is beside the window, or null
    window: () => { const s = at(D.S.x, D.S.y, D.S.h, 95, 2); return s && !quick(s) ? -beside(s) : null; },
    // auto drive slows down for the booth
    cap: () => { const s = at(D.S.x, D.S.y, D.S.h, 130, 3); if (!s || s.pass || quick(s)) return s && !s.pass ? 9 : Infinity; const d = -along(s, D.S.x, D.S.y) - D.half() - .7; return d < .25 ? 0 : Math.min(Math.sqrt(4.4 * d), 25); },
    // the barrier is solid while it is down
    hold: (x0, y0, x, y) => { const s = at(x0, y0, D.S.h, 9, 3); if (!s || s.pass) return false; const f = along(s, x, y) + D.half(), f0 = along(s, x0, y0) + D.half(); return f > 1.15 && f > f0 && f0 < 3; },
    start: o => { D = o; load(); const add = ([id, what, x, y, h, w, a], c) => ST.push({ id, what, x: c[0] + x, y: c[1] + y, h, ux: Math.cos(h), uy: Math.sin(h), w, arms: a.map(([p, q, g, len]) => ({ x: c[0] + p, y: c[1] + q, a: g, len, up: 0 })) });
      SGT.forEach(q => add(q, TC)); for (const k of ['icqs', 'mytoll']) { const X = (window.BEJ_POSTS || {})[k]; if (X && X.st) X.st.forEach(q => add(q, window.BEJ_PLACES['post_' + k].c)); }
      const st = document.createElement('style'); st.textContent = css; document.head.append(st); ui = document.createElement('div'); ui.id = 'bdP'; ui.hidden = true; ui.setAttribute('role', 'status'); document.body.append(ui); arms(); return P; },
    tick: dt => { const S = D.S, to = D.going(); if (to !== trip) { trip = to; if (to && S.x > -26250 && have() < need()) setTimeout(() => D.toast(`The way to Miri needs $${need()} Bejaurr money for the toll. You have $${have()}. Tap Quests to earn it.`, 6), 4000); }
      if (Math.min(Math.hypot(S.x + 26600, S.y - 2300), Math.hypot(S.x + 27016, S.y - 3583)) > 1600) { if (G.visible) { G.visible = false; ui.hidden = true; cur = null; } return; } G.visible = true;
      // other cars: each one is seen to at the booth, then drives on
      const open = new Set(), lift = (s, y) => open.add(s.arms[1] && y < 0 ? s.arms[1] : s.arms[0]); for (const c of D.traffic) { if (c.bdLane) { const s = ST.find(q => q.id === c.bdLane), a = along(s, c.x, c.y); if (a > 12 || a < -150) { const t = D.laneOf(c.r); c.lane += Math.max(-dt, Math.min(dt, t - c.lane)); if (Math.abs(c.lane - t) < .02) c.bdLane = null; } } if (c.bdOk) { const s = ST.find(q => q.id === c.bdOk), a = along(s, c.x, c.y); if (Math.abs(a) > 60) c.bdOk = null; else if (a > -9 && a < 7) lift(s, side(s, c.x, c.y)); continue; }
        const s = at(c.x, c.y, c.h, 5.2, 3); if (!s || c.v > .7) { c.bdT = 0; continue; } c.bdT = (c.bdT || 0) + dt; if (c.bdT > (s.what === 'toll' ? 1.6 : busy() ? 5 : 3) + (c.vt * 7 % 2)) { c.bdOk = s.id; c.bdT = 0; } }
      const f = D.half(), s = at(S.x, S.y, S.h, 260, 9);
      for (const q of ST) if (q.pass && q !== s && Math.abs(along(q, S.x, S.y)) > 12) q.pass = false;
      if (s !== cur) { if (cur && step !== 'open') { ui.hidden = true; go(''); } if (s) { if (!s.pass) go(''); hintT = 0; } cur = s; }
      if (s && s.pass) { const a = along(s, S.x, S.y); if (a > -14 && a < 9) lift(s, side(s, S.x, S.y)); }
      if (s && !s.pass) { const d = -along(s, S.x, S.y) - f;
        if (quick(s)) { if (d < 45) { s.pass = true; if (s.what !== 'toll') { mark(s); D.toast((land(s) === 'bn' ? 'Brunei' : 'Malaysia') + (s.what === 'in' ? ': entry stamp' : ': exit stamp') + '. Quick crossing', 3); } else { const n = charge(); D.toast(n ? `Toll paid: $${n} Bejaurr money. Quick crossing` : 'Toll: no charge this time. Quick crossing', 3); } } }
        else { if (!queued[s.id] && d < 230 && d > 90) { queued[s.id] = 1; queue(s); setTimeout(() => { queued[s.id] = 0; }, 240000); }
          if (!step && d < 6 && Math.abs(S.v) < .5) ask(s); else if (!step && d < 150 && !hintT) { hintT = 1; D.toast(s.what === 'toll' ? 'Toll ahead. Keep right and stop beside the window.' : (land(s) === 'bn' ? 'Brunei' : 'Malaysian') + ' immigration ahead. Keep right and stop beside the window.' + (new Date().getHours() < 6 || new Date().getHours() >= 22 ? ' The real post is closed from 10 pm to 6 am; here it stays open.' : ''), 5); } } }
      if (step === 'move') { if (!s) go(''); else { const o = beside(s) - side(s, S.x, S.y), m = Math.min(o, dt * 2.2); S.x -= s.uy * m; S.y += s.ux * m; S.h += Math.atan2(Math.sin(s.h - S.h), Math.cos(s.h - S.h)) * Math.min(1, dt * 3); S.v = 0; if (o < .05) go(''); } }
      if (step === 'far' && s && -along(s, S.x, S.y) - f > 6.5) { ui.hidden = true; go(''); }
      if (stepT > 0) { stepT -= dt; if (stepT <= 0) { stepT = 0; if (step === 'ask') { if (cur) cur.what === 'toll' ? pay(cur) : hand(cur); } else if (step === 'check') { if (cur) cur.id.startsWith('my') && Math.random() < .17 ? boot(cur) : done(cur); } else if (step === 'boot') { go('booted', 1.8); } else if (step === 'booted') { if (cur) done(cur); } else if (step === 'open') { ui.hidden = true; go(''); } } }
      for (const q of ST) for (const a of q.arms) { const t = open.has(a) ? 1 : 0; if (a.up !== t) { a.up += Math.max(-dt * .8, Math.min(dt * .9, t - a.up)); a.lift.rotation.z = a.up * 1.4; } } } };
  return P;
})();
