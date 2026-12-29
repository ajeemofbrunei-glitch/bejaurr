// Game controllers (owner, 29 December 2026): "Xbox", "Build also for playstation controller", "Just create a game detection for the controller and automatically knows the controller button".
// The controller is found by itself: its maker and product number (or its name) say which button names to show. Browsers hand out the buttons of known controllers in one fixed order (the "standard" layout of the
// Gamepad API), so the driving is the same on all of them. One with an unknown order is set by pressing each button once. No button is called by its number outside this file.
// index.html gives it the car and the menus (start(D)), asks poll() once a frame, and reads PAD.gas, .brake, .steer, .hand and .look.
window.BejPad = (() => {
  const A = 0, B = 1, X = 2, Y = 3, LB = 4, RB = 5, LT = 6, RT = 7, VIEW = 8, MENU = 9, L3 = 10, R3 = 11, UP = 12, DOWN = 13, LEFT = 14, RIGHT = 15, SX = 100; // SX: the left stick
  const XBOX = ['A', 'B', 'X', 'Y', 'LB', 'RB', 'LT', 'RT', 'View', 'Menu', 'L3', 'R3', '▲', '▼', '◀', '▶'], names = o => Object.assign(XBOX.slice(), o);
  const PSX = { 0: '✕', 1: '○', 2: '□', 3: '△', 4: 'L1', 5: 'R1', 6: 'L2', 7: 'R2', 8: 'Share', 9: 'Options' };
  const KINDS = { xbox: { name: 'Xbox controller', b: XBOX }, ps5: { name: 'PlayStation 5 controller', b: names({ ...PSX, 8: 'Create' }) }, ps4: { name: 'PlayStation 4 controller', b: names(PSX) }, ps: { name: 'PlayStation controller', b: names(PSX) },
    nin: { name: 'Nintendo controller', b: names({ 0: 'B', 1: 'A', 2: 'Y', 3: 'X', 4: 'L', 5: 'R', 6: 'ZL', 7: 'ZR', 8: '−', 9: '+' }) }, other: { name: 'Controller', b: XBOX }, both: { name: 'Controller', b: XBOX.map((n, i) => PSX[i] ? n + ' / ' + PSX[i] : n) } };
  // which controller it is. Chrome writes "... Vendor: 054c Product: 0ce6)", Firefox "054c-0ce6-...", Safari only the name
  function kindOf(id) { const s = String(id || '').toLowerCase(), m = /vendor:?\s*([0-9a-f]{4}).*?product:?\s*([0-9a-f]{4})/.exec(s) || /^([0-9a-f]{3,4})-([0-9a-f]{3,4})-/.exec(s), v = m ? m[1].padStart(4, '0') : '', p = m ? m[2].padStart(4, '0') : '';
    if (v === '054c' || !v && /dualsense|dualshock|playstation|^wireless controller/.test(s)) return /0ce6|0df2/.test(p) || /dualsense/.test(s) ? 'ps5' : /05c4|09cc|0ba0/.test(p) || /dualshock 4|^wireless controller/.test(s) ? 'ps4' : 'ps';
    if (v === '045e' || /xbox|x-box|xinput/.test(s)) return 'xbox'; if (v === '057e' || /joy-con|pro controller/.test(s)) return 'nin'; return 'other'; }
  const isWheel = id => /wheel|racing|driving force|\bg(25|27|29|920|923)\b|t(80|150|248|300)\b/i.test(id || '');
  const clamp = (x, a, b) => Math.min(b, Math.max(a, x)), on = v => v > .5;
  // the stick: a dead middle, so a worn stick doesn't pull the car aside, then finer near the middle and full at the edge
  const DEAD = .12, stick = (x, dead = DEAD) => { const a = Math.abs(x); if (!(a > dead)) return 0; const t = Math.min(1, (a - dead) / (.96 - dead)); return Math.sign(x) * (.55 * t + .45 * t * t * t); };
  const trig = x => x > .05 ? clamp((x - .05) / .9, 0, 1) : 0;

  function start(D) {
    const $ = i => document.getElementById(i), KEY = 'bejaurr.padKeys', P = { gas: 0, brake: 0, steer: 0, hand: false, look: 0, g: null, kind: 'other', used: false };
    let keys = {}; try { keys = JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (_) {}
    let idx = -1, id = '', seenT = -1e9, away = false, menu = false, hud = false, at = null, checkT = 0, over = null, repT = 0, repD = '', told = '';
    const was = [], mine = [], armed = [false, false]; // was: held at the last look; mine: that press began while driving, so it drives. One that began in a menu does nothing to the car until it is let go
    // Android phones: unknown controllers come in the same order as known ones, only without the word "standard"
    const android = /Android/.test(navigator.userAgent), sure = g => g.mapping === 'standard' || !!keys[g.id] || android;
    const raw = (g, i) => { const k = keys[g.id]; if (!k) { if (i === SX) return g.axes[0] || 0; const b = g.buttons[i]; return b ? Math.max(b.value || 0, b.pressed && !(b.value > 0) ? 1 : 0) : 0; }
      const m = k[i]; if (!m) return 0; if (m.b !== undefined) { const b = g.buttons[m.b]; return b ? b.value || (b.pressed ? 1 : 0) : 0; }
      const v = g.axes[m.a] || 0; if (i === SX) return clamp((v - m.r) / ((m.v - m.r) || 1), -1, 1); return i === LT || i === RT ? clamp((v - m.r) / ((m.v - m.r) || 1), 0, 1) : Math.abs(v - m.v) < .25 ? 1 : 0; };
    const pads = () => { let l = []; try { l = navigator.getGamepads ? navigator.getGamepads() : []; } catch (_) {} return [...l].filter(g => g && g.connected !== false && (g.buttons.length || g.axes.length)); };
    const busy = g => g.buttons.some(b => b.pressed || b.value > .5) || Math.abs(g.axes[0] || 0) > .5 || Math.abs(g.axes[1] || 0) > .5;
    const stop = () => { P.gas = P.brake = P.steer = P.look = 0; P.hand = false; D.horn(false); };
    const label = i => KINDS[P.kind].b[i];

    // ---------- found and lost ----------
    function pick() { const L = pads(), cur = L.find(g => g.index === idx && g.id === id), hot = L.find(g => g !== cur && busy(g)); // the one that is being pressed drives: a phone can list things that are no controller
      const g = cur && !(hot && !busy(cur)) ? cur : hot || cur || (idx < 0 || !L.length ? L[0] : null) || null;
      if (!g) { if (idx >= 0) lost(); return null; }
      if (g.index !== idx || g.id !== id) { const first = idx < 0 || g.id !== id; idx = g.index; id = g.id; P.g = g; P.kind = kindOf(id); was.length = mine.length = 0; armed[0] = armed[1] = false; stop(); for (let i = 0; i < 16; i++) was[i] = true; // what is already held counts only after it was let go
        document.body.classList.add('haspad'); labels(); if (first && told !== id) { told = id; hello(g); } }
      return g; }
    function hello(g) { if (isWheel(id)) return; const n = KINDS[P.kind].name;
      if (!sure(g)) D.toast('Controller found, but its buttons are not known. Open Settings, Controller and press each button once.', 6);
      else D.toast(n + ' connected. ' + label(MENU) + ' pauses, ' + label(VIEW) + ' opens the menus.', 5); }
    function lost() { const n = KINDS[P.kind].name; idx = -1; id = told = ''; P.g = null; P.used = false; stop(); hud = false; ring(null); document.body.classList.remove('haspad'); labels(); if (wiz) wizStop();
      const s = D.state(); if (s.live && !s.auto && performance.now() - seenT < 30000) { D.pause(true); D.toast(n + ' disconnected, so the game is paused.', 5); } else D.toast(n + ' disconnected.', 4); }
    // another window or the phone's own panel in front: hands off the car until the player is back
    addEventListener('blur', () => { if (!document.hasFocus()) { away = true; stop(); } }); for (const e of ['focus', 'pointerdown', 'keydown']) addEventListener(e, () => { away = false; }, true);
    addEventListener('gamepadconnected', () => {}); addEventListener('gamepaddisconnected', () => {}); // asked for, so the browser keeps the controller for the page (on Android B would otherwise be the phone's Back)
    addEventListener('pointerdown', () => { P.used = false; ring(null); hud = false; }, true); // a finger on the glass: the ring goes until the controller is used again

    // ---------- menus: a yellow ring goes from button to button ----------
    const CAN = 'button,input,select,summary,[role="button"],#map', PANELS = ['sheet', 'cruiseBox', 'qs', 'card'], NOT = '.pad,#sig,#lookB,#hornB,#talk,#rtbCard iframe,#hudBtn'; // the pedals and signals have their own buttons on the controller. No links: one press would leave the game
    const OPEN = '[role="dialog"],[role="alertdialog"],.pkS,#newsSheet,#frSheet,#chat', CLOSE = { pause: 'pResume', acc: 'accGo', wheel: 'wheelX', fitS: 'fitD', gAsk: 'gAskN', moveSheet: 'mvOk', icSheet: 'icNo', about: 'aboutX', padSheet: 'padX' };
    const seen = e => { if (!e || e.hidden || !e.isConnected) return false; const r = e.getBoundingClientRect(); return r.width > 1 && r.height > 1 && getComputedStyle(e).visibility !== 'hidden'; };
    const zOf = e => { let z = 0; for (let n = e; n && n !== document.body; n = n.parentElement) { const c = getComputedStyle(n); if (c.position !== 'static' && c.zIndex !== 'auto') z = +c.zIndex || 0; } return z; };
    function top() { let best = null, bz = -1; for (const e of document.querySelectorAll(OPEN)) { if (!seen(e)) continue; const z = zOf(e); if (z >= bz) { best = e; bz = z; } } return best; }
    const scroller = e => { for (let n = e && e.parentElement; n && n !== document.body; n = n.parentElement) { const c = getComputedStyle(n); if (/(auto|scroll)/.test(c.overflowY) && n.scrollHeight > n.clientHeight + 2 || /(auto|scroll)/.test(c.overflowX) && n.scrollWidth > n.clientWidth + 2) return n; } return null; };
    const hits = (e, x, y) => { if (x < 0 || y < 0 || x >= innerWidth || y >= innerHeight) return false; const h = document.elementFromPoint(x, y); return !!h && (e === h || e.contains(h) || h.contains(e) && h.tagName === 'LABEL'); };
    function reach(e) { const r = e.getBoundingClientRect(); if (hits(e, r.left + r.width / 2, r.top + r.height / 2)) return true; // on the screen with nothing over it
      const s = scroller(e); if (!s) return false; const q = s.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height / 2; if (cx > q.left && cx < q.right && cy > q.top && cy < q.bottom && cy < innerHeight && cy > 0) return false; // inside the list's window, yet covered
      return hits(s, clamp(q.left + q.width / 2, 1, innerWidth - 1), clamp(q.top + Math.min(q.height / 2, 60), 1, innerHeight - 1)) || hits(s, q.left + 6, q.top + 6); }
    const list = root => [...(root || document).querySelectorAll(CAN)].filter(e => !e.disabled && !e.closest(NOT) && seen(e) && reach(e));
    function ring(e) { if (at === e) return; if (at) at.classList.remove('padF'); at = e || null; if (at) { at.classList.add('padF'); const s = scroller(at); if (s) { const r = at.getBoundingClientRect(), q = s.getBoundingClientRect(), m = 14; // brought into view inside its own list only, never by moving the page
        if (r.top < q.top + m) s.scrollTop -= q.top + m - r.top; else if (r.bottom > q.bottom - m) s.scrollTop += r.bottom - q.bottom + m; if (r.left < q.left + m) s.scrollLeft -= q.left + m - r.left; else if (r.right > q.right - m) s.scrollLeft += r.right - q.right + m; } } hint(); }
    function first() { const t = over && over.id !== 'chat' ? over : null; let L = t ? list(t) : []; if (!L.length && hud) { const q = panel || PANELS.find(q => $(q).classList.contains('show')); if (q) L = list($(q)); } if (!L.length) L = list();
      const go = L.find(e => e.id === 'mFree' || e.id === 'padX') || L.find(e => e.classList.contains('big') && !/^(gTake)$/.test(e.id)) || L.find(e => !/close|later/i.test(e.getAttribute('aria-label') || '')) || L[0]; ring(go); }
    function move(d) { if (!at || !seen(at) || !reach(at)) return first(); if (at.tagName === 'INPUT' && at.type === 'range' && (d === 'l' || d === 'r')) { const s = (+at.step || 1) * (d === 'r' ? 1 : -1); at.value = clamp(+at.value + s, +at.min, +at.max); at.dispatchEvent(new Event('input', { bubbles: true })); at.dispatchEvent(new Event('change', { bubbles: true })); return; }
      const a = at.getBoundingClientRect(), v = d === 'u' || d === 'd', s = d === 'd' || d === 'r' ? 1 : -1; let best = null, bs = 1e9;
      for (const e of list()) { if (e === at || at.contains(e)) continue; const r = e.getBoundingClientRect(); // the nearest one that lies that way: its near edge past the middle, sideways distance counted more
        const ac = v ? a.top + a.height / 2 : a.left + a.width / 2, rc = v ? r.top + r.height / 2 : r.left + r.width / 2; if ((rc - ac) * s < 3) continue;
        const gap = Math.max(0, v ? s > 0 ? r.top - a.bottom : a.top - r.bottom : s > 0 ? r.left - a.right : a.left - r.right), side = v ? Math.max(0, r.left - a.right, a.left - r.right) : Math.max(0, r.top - a.bottom, a.top - r.bottom), mid = v ? Math.abs(r.left + r.width / 2 - a.left - a.width / 2) : Math.abs(r.top + r.height / 2 - a.top - a.height / 2);
        const sc = gap + (rc - ac) * s * .2 + side * 3 + mid * .25; if (sc < bs) { bs = sc; best = e; } }
      if (best) ring(best); }
    function press() { if (!at || !seen(at) || !reach(at)) return first(); const e = at; if (e.tagName === 'INPUT' && !/^(checkbox|radio|button|submit|range)$/.test(e.type)) { e.focus(); return; } if (e.type !== 'range') e.click(); setTimeout(look, 60); }
    function back() { const t = over = top(); if (t) { let own = null; for (let n = t; n && !own; n = n.parentElement) own = CLOSE[n.id] && $(CLOSE[n.id]); const c = own || t.querySelector('button[aria-label^="Close"],button[aria-label="Later"],button[id$="X"]') || [...t.querySelectorAll('button')].find(b => /^(close|cancel|not now|no\b|later|keep|back)/i.test(b.textContent.trim())); if (c && !c.hidden) c.click(); }
      else if (document.body.classList.contains('bigmap')) $('map').click(); else if (D.state().garage) { const c = ['back3', 'gBack'].map($).find(seen); if (c) c.click(); }
      else if ($('sheet').classList.contains('show')) D.closeSheet(); else { for (const [b, q] of [['bQs', 'qs'], ['bQs', 'cruiseBox'], ['roadBar', 'card']]) if ($(q).classList.contains('show')) { $(b).click(); break; } hud = false; }
      setTimeout(look, 60); }
    // is there anything open that needs the buttons? Looked at a few times a second, and after each press
    let panel = '', shown = ''; function look() { checkT = 0; const s = D.state(), t = top(), now = PANELS.filter(q => $(q).classList.contains('show')); panel = now.find(q => !shown.includes(q)) || ''; shown = now.join(); // a panel that has just opened gets the ring
      const nu = t !== over || !!(hud && panel); over = t; menu = s.garage || s.paused || hud || !!t && t.id !== 'chat'; if (!menu) ring(null); else if (P.used && (nu || !at || !seen(at) || !reach(at))) { at && at.classList.remove('padF'); at = null; first(); } hint(); }
    let bar = null, barT = ''; function hint() { const show = menu && P.used && at && !wiz; if (!bar) { if (!show) return; bar = document.createElement('div'); bar.id = 'padBar'; bar.setAttribute('aria-hidden', 'true'); document.body.append(bar); }
      bar.hidden = !show; const t = show ? `<b>✥</b> Move <b>${label(A)}</b> Select <b>${label(B)}</b> Back` : barT; if (t !== barT) bar.innerHTML = barT = t; }
    const dirNow = (g, stickToo) => { const u = keys[g.id] ? 0 : g.axes[1] || 0, x = raw(g, SX); return on(raw(g, UP)) ? 'u' : on(raw(g, DOWN)) ? 'd' : on(raw(g, LEFT)) ? 'l' : on(raw(g, RIGHT)) ? 'r' : !stickToo ? '' : Math.abs(u) > .6 && Math.abs(u) > Math.abs(x) ? (u < 0 ? 'u' : 'd') : Math.abs(x) > .6 ? (x < 0 ? 'l' : 'r') : ''; };

    // ---------- once a frame ----------
    let lastT = 0; function poll() { const nw = performance.now(), dt = Math.min(.5, (nw - lastT) / 1000); lastT = nw; // real time: a slow phone waits no longer for its menus
      const g = P.g = pick(); if (!g) return; if (away) return stop(); if (wiz) { stop(); wizTick(g, dt); return; }
      const s = D.state(), wheel = D.wheel(g.id) || isWheel(id); if (busy(g)) { seenT = performance.now(); if (!P.used) { P.used = true; look(); } }
      if ((checkT += dt) > .25) look(); lights(g);
      const now = [], down = i => now[i] && !was[i]; for (let i = 0; i < 16; i++) { now[i] = on(raw(g, i)); if (down(i)) mine[i] = !menu && s.live; if (!now[i]) mine[i] = false; }
      if (wheel) { if (down(RB)) D.shift(1); if (down(LB)) D.shift(-1); if (down(Y) && s.live) D.auto(); if (down(MENU)) D.pause(); }
      else if (down(MENU) && !s.garage) { hud = false; if (s.live || seen($('pause'))) D.pause(); look(); }
      else if (menu) {
        if (down(A)) press(); else if (down(B)) back(); else if (down(VIEW) && hud) { hud = false; for (const q of ['sheet', 'qs']) if ($(q).classList.contains('show')) q === 'qs' ? $('bQs').click() : D.closeSheet(); look(); }
        const d = dirNow(g, !s.live); if (d !== repD) { repD = d; repT = .38; if (d) move(d); } else if (d && (repT -= dt) < 0) { repT = .11; move(d); } // held: it goes on by itself
        const ry = keys[g.id] ? 0 : stick(g.axes[3] || 0, .2); if (ry && !s.live) { const q = scroller(at) || over && [...over.querySelectorAll('*')].find(n => n.scrollHeight > n.clientHeight + 2 && /(auto|scroll)/.test(getComputedStyle(n).overflowY)); if (q) q.scrollTop += ry * dt * 900; }
      } else if (s.live) { repD = '';
        if (down(X)) D.camera(); if (down(Y)) D.auto(); if (down(UP)) D.cruise(); if (down(LEFT)) D.signal(-1); if (down(RIGHT)) D.signal(1); if (down(DOWN)) D.signal(2);
        if (down(LB)) s.manual ? D.shift(-1) : 0; if (down(RB)) s.manual ? D.shift(1) : 0;
        if (down(VIEW)) { hud = true; if (!$('qs').classList.contains('show')) $('bQs').click(); if ($('cruiseBox').classList.contains('show')) $('bQs').click(); look(); } }
      for (let i = 0; i < 16; i++) was[i] = now[i];
      if (!s.live) return stop();
      // some controllers show half-pressed triggers until they are first touched: a trigger counts once it has been seen let go
      const t = [LT, RT].map((i, k) => { const v = raw(g, i); if (v < .2) armed[k] = true; return armed[k] ? trig(v) : 0; }); P.brake = t[0]; P.gas = t[1];
      P.steer = wheel ? (Math.abs(raw(g, SX)) < .06 ? 0 : raw(g, SX)) : stick(raw(g, SX)); if (wheel) return;
      P.hand = !!(mine[A] && now[A]); D.horn(!!(mine[B] && now[B])); P.look = mine[R3] && now[R3] ? Math.PI : keys[g.id] ? 0 : stick(g.axes[2] || 0, .2) * 2.4; }

    // ---------- the list of buttons (Settings, Controller) ----------
    const ROWS = [['Driving'], [SX, 'Steer'], [RT, 'Gas, by how hard you press'], [LT, 'Brake, then reverse'], [A, 'Handbrake'], [B, 'Horn'], [X, 'Camera'], [Y, 'Auto drive on or off'], [UP, 'Cruise on or off'], [LEFT, 'Left signal'], [RIGHT, 'Right signal'], [DOWN, 'Hazard lights'], ['rs', 'Look around'], [R3, 'Look back, press the right stick'], [LB, 'Gear down (manual gears)'], [RB, 'Gear up (manual gears)'],
      ['Menus'], [MENU, 'Pause and carry on'], [VIEW, 'Open the menus while driving'], ['dp', 'Move the yellow ring'], [A, 'Select', 'm'], [B, 'Back', 'm']];
    let sh = null; const chip = i => i === SX ? 'Left stick' : i === 'rs' ? 'Right stick' : i === 'dp' ? '▲▼◀▶' : KINDS[P.g ? P.kind : 'both'].b[i];
    function sheet() { D.closeSheet(); if (!sh) { sh = document.createElement('div'); sh.id = 'padSheet'; sh.className = 'pkS'; sh.hidden = true;
        sh.innerHTML = '<div class="frCard pkC" role="dialog" aria-labelledby="padT"><div class="frTop"><b id="padT">Controller</b><button id="padX" type="button" aria-label="Close the controller list">✕</button></div><div class="pkB"><p id="padS" role="status"></p><div id="padL"></div><div class="pkA"><button id="padSet" type="button" class="big">Buttons wrong? Set them</button><button id="padWh" type="button" class="pkMgr">Set up a steering wheel</button></div></div></div>'; document.body.append(sh);
        $('padX').onclick = () => { sh.hidden = true; D.hold(false); look(); }; $('padSet').onclick = wizStart; $('padWh').onclick = () => { $('padX').click(); D.wheelSetup(); }; }
      const o = sh.hidden; sh.hidden = false; labels(); if (o) D.hold(true); look(); }
    function labels() { const p = $('pPad'); if (p) p.hidden = idx < 0; if (!sh) return; const g = P.g || pads()[0]; $('padT').textContent = g ? KINDS[P.kind].name : 'Controller';
      $('padS').textContent = !g ? 'Pair an Xbox or PlayStation controller by Bluetooth in your phone\'s settings, or plug it in. Then press any button on it. The game finds it by itself.' : sure(g) ? 'Connected. Press a button to see it light up here.' : 'Connected, but its buttons are not known yet. Press Set them, then each button once.';
      $('padSet').hidden = !g; $('padSet').className = g && !sure(g) ? 'big' : 'pkMgr'; // only one with an unknown order asks for it loudly
       $('padSet').textContent = g && !sure(g) ? 'Set the buttons' : 'Buttons wrong? Set them';
      $('padL').innerHTML = ROWS.map(r => r.length === 1 ? `<h3>${r[0]}</h3>` : `<div data-p="${r[2] ? '' : r[0]}"><i>${chip(r[0])}</i><span>${r[1]}</span></div>`).join(''); }
    function lights(g) { if (!sh || sh.hidden) return; for (const e of $('padL').children) { const p = e.dataset.p; if (!p) continue; const v = p === 'rs' ? !keys[g.id] && Math.max(Math.abs(g.axes[2] || 0), Math.abs(g.axes[3] || 0)) > .3 : p === 'dp' ? [UP, DOWN, LEFT, RIGHT].some(i => on(raw(g, i))) : +p === SX ? Math.abs(raw(g, SX)) > .3 : raw(g, +p) > .3; e.classList.toggle('on', !!v); } }

    // ---------- a controller with an unknown order: press each button once ----------
    const ASK = [[SX, 'Push the left stick all the way to the right'], [RT, 'Press the right trigger (gas) all the way'], [LT, 'Press the left trigger (brake) all the way'], [A, 'Press the bottom button of the four'], [B, 'Press the right button of the four'], [X, 'Press the left button of the four'], [Y, 'Press the top button of the four'], [LB, 'Press the small left shoulder button'], [RB, 'Press the small right shoulder button'], [VIEW, 'Press the small button left of the middle'], [MENU, 'Press the small button right of the middle'], [UP, 'Press up on the cross'], [DOWN, 'Press down on the cross'], [LEFT, 'Press left on the cross'], [RIGHT, 'Press right on the cross']];
    let wiz = null;
    function wizStart() { const g = P.g; if (!g) return; wiz = { n: 0, id: g.id, map: {}, rest: null, calm: 0, hit: null, t: 0, used: [] }; ring(null); if (!$('padAsk')) { const e = document.createElement('div'); e.id = 'padAsk'; e.className = 'pkS'; e.innerHTML = '<div class="frCard pkC" role="dialog" aria-labelledby="padQ"><div class="pkB"><p id="padN" class="pkm"></p><p id="padQ" role="status"></p><div class="pkA"><button id="padSkip" type="button" class="big">My controller doesn\'t have it</button><button id="padEnd" type="button" class="pkMgr">Stop, change nothing</button></div></div></div>'; document.body.append(e); $('padSkip').onclick = () => wiz && next(null); $('padEnd').onclick = wizStop; }
      $('padAsk').hidden = false; hint(); say('Let go of everything'); }
    const say = t => { $('padN').textContent = 'Button ' + (wiz.n + 1) + ' of ' + ASK.length; $('padQ').textContent = t; };
    function wizStop() { wiz = null; if ($('padAsk')) $('padAsk').hidden = true; for (let i = 0; i < 16; i++) was[i] = true; labels(); look(); }
    function next(m) { if (m) { wiz.map[ASK[wiz.n][0]] = m; wiz.used.push(m); } wiz.n++; wiz.hit = null; wiz.calm = 0; if (wiz.n < ASK.length) return say('Let go');
      if (wiz.map[SX] && Object.keys(wiz.map).length > 3) { keys[wiz.id] = wiz.map; try { localStorage.setItem(KEY, JSON.stringify(keys)); } catch (_) {} D.toast('The buttons are set. This controller is remembered here.', 4); } else D.toast('Nothing was changed: too few buttons were pressed.', 4); armed[0] = armed[1] = false; wizStop(); }
    function wizTick(g, dt) { if (g.id !== wiz.id) return wizStop(); const W = wiz, B0 = g.buttons.map(b => b.value || (b.pressed ? 1 : 0)), a = g.axes;
      if (!W.rest || W.calm < .25) { const quiet = B0.every((v, i) => v < .3 || W.rest && W.rest.b[i] >= .3) && (!W.rest || a.every((v, i) => Math.abs(v - W.rest.a[i]) < .2)); const same = W.last && a.every((v, i) => Math.abs(v - W.last[i]) < .05); W.last = a.slice(); W.still = same && B0.every((v, i) => v < .3 || W.rest && W.rest.b[i] >= .3) ? (W.still || 0) + dt : 0; if (W.rest && W.still > .9) W.rest.a = a.slice(); /* some triggers rest elsewhere once they have been touched */ W.calm = quiet && same ? W.calm + dt : 0; if (W.calm >= .25) { if (!W.rest) W.rest = { a: a.slice(), b: B0 }; say(ASK[W.n][1]); } return; }
      const i = ASK[W.n][0], soft = i === SX || i === LT || i === RT, taken = m => W.used.some(u => m.b !== undefined ? u.b === m.b : u.a === m.a && Math.abs(u.v - m.v) < .25); let bi = -1, ai = -1, av = .45; B0.forEach((v, k) => { if (v > .5 && !(W.rest.b[k] >= .3) && !taken({ b: k })) bi = k; }); a.forEach((v, k) => { const d = Math.abs(v - W.rest.a[k]); if (d > av && !taken({ a: k, v })) { av = d; ai = k; } });
      if (bi < 0 && ai < 0) return; W.hit = W.hit || { t: 0, d: 0 }; const H = W.hit; H.t += dt; if (bi >= 0) H.b = bi; if (ai >= 0 && av > H.d) { H.d = av; H.a = ai; H.v = a[ai]; } if (H.t < .3) return; // a moment, so the whole way of a trigger is seen
      if (soft ? H.a !== undefined : H.b === undefined) { if (H.a === undefined) return; next({ a: H.a, r: W.rest.a[H.a], v: H.v }); } else if (i !== SX) next({ b: H.b }); }

    P.poll = poll; P.sheet = sheet; P.label = label; P.kindOf = kindOf; P.dbg = () => ({ idx, id, kind: P.kind, menu, hud, over: over && (over.id || over.className), at: at && (at.id || at.textContent.trim().slice(0, 30)), gas: P.gas, brake: P.brake, steer: P.steer, hand: P.hand, look: P.look, away });
    return P; }
  return { start, kindOf, stick, trig };
})();
