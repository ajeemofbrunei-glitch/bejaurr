// Find a place, and a saved home. Opens from the "Find" button on the big map (tap the small map to open it).
// Data: data-homes.js (housing areas, kampongs, named roads in them, and the house numbers OpenStreetMap has), loaded only when the search first opens.
// The saved home stays on this phone (localStorage 'bejaurr.home'). In online play the car's position is not sent in a zone round the saved home (HOMEZONE in index.html), so other players can't see where a player lives.
(function start() {
  const G = window.BEJ_GAME; if (!G) { setTimeout(start, 300); return; } // the game sets BEJ_GAME once it has loaded
  const KEY = 'bejaurr.home', $ = id => document.getElementById(id);
  let home = null; try { home = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (_) {}
  const keep = () => { try { home ? localStorage.setItem(KEY, JSON.stringify(home)) : localStorage.removeItem(KEY); } catch (_) {} };
  window.BEJ_HOMEPT = () => home;
  const KIND = { g: 'Government housing', p: 'Resettlement village', e: 'Housing estate', h: 'Housing area', s: 'Staff housing', k: 'Kampong' };
  const css = document.createElement('style');
  css.textContent = `#hmFind{display:none;position:fixed;z-index:9;left:50%;transform:translateX(-50%);bottom:calc(50% - min(88vw,80vh)/2 + 10px);padding:9px 16px;border-radius:20px;border:1px solid rgba(255,255,255,.55);background:rgba(20,24,30,.78);color:#fff;font:700 14px system-ui,sans-serif}
body.bigmap #hmFind{display:block}body.hmPick #hmFind{background:#1e88e5}
#hmSheet{position:fixed;inset:0;z-index:60;background:rgba(0,0,0,.45);display:grid;place-items:center;padding:12px}#hmSheet[hidden]{display:none}
#hmBox{width:min(440px,100%);max-height:min(560px,calc(100dvh - 24px));display:flex;flex-direction:column;gap:8px;padding:14px;border-radius:18px;color:#fff;background:rgba(24,28,34,.94);font:14px system-ui,sans-serif}
#hmHead{display:flex;align-items:center;gap:8px}#hmHead b{font-size:17px}#hmX{margin-left:auto;width:38px;height:38px;border-radius:50%;border:0;background:rgba(255,255,255,.12);color:#fff;font-size:18px}
#hmIn{width:100%;box-sizing:border-box;padding:10px 12px;border-radius:12px;border:1px solid rgba(255,255,255,.3);background:rgba(255,255,255,.08);color:#fff;font-size:16px}
#hmList{overflow:auto;display:flex;flex-direction:column;gap:6px;min-height:0}#hmList button{text-align:left;padding:9px 11px;border-radius:12px;border:0;background:rgba(255,255,255,.08);color:#fff;font-size:14px}#hmList em{display:block;font-style:normal;opacity:.7;font-size:12px;margin-top:2px}
#hmAct{display:flex;flex-wrap:wrap;gap:6px}#hmAct button{flex:1 1 auto;padding:10px 12px;border-radius:12px;border:0;background:#1e88e5;color:#fff;font-weight:700;font-size:14px}#hmAct button.q{background:rgba(255,255,255,.14)}
#hmNote{font-size:12px;opacity:.75;line-height:1.35}`;
  document.head.appendChild(css);
  const btn = document.createElement('button'); btn.id = 'hmFind'; btn.type = 'button'; btn.textContent = 'Find a place'; document.body.appendChild(btn);
  const sh = document.createElement('div'); sh.id = 'hmSheet'; sh.hidden = true;
  sh.innerHTML = '<div id="hmBox" role="dialog" aria-labelledby="hmT"><div id="hmHead"><b id="hmT">Find a place</b><button id="hmX" type="button" aria-label="Close">&#10005;</button></div>'
    + '<input id="hmIn" type="search" autocomplete="off" enterkeyhint="search" placeholder="Kampong, perumahan, road, or house number and road">'
    + '<div id="hmAct"></div><div id="hmList"></div>'
    + '<div id="hmNote">Your home is kept only on this phone. When you play online, your car is hidden near your home: always within 300 m of it, and a little further on some sides. House numbers come from OpenStreetMap, which has about 1 in 16 houses.</div></div>';
  document.body.appendChild(sh);
  let D = null, loading = null, sel = null;
  const load = () => loading || (loading = new Promise((ok, no) => { const s = document.createElement('script'); s.src = 'data-homes.js'; s.onload = () => { D = window.BEJ_HOMES; ok(); }; s.onerror = () => { loading = null; no(new Error('data-homes.js did not load')); }; document.head.appendChild(s); }));
  const norm = s => String(s).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/kampung/g, 'kampong').replace(/\bkg\b\.?/g, 'kampong').replace(/\bspg\b\.?/g, 'simpang').replace(/\bjln\b\.?/g, 'jalan').replace(/\b(rpn|rancangan perumahan( negara)?)\b/g, 'perumahan negara').replace(/\bstrkj\b|\bskim tanah kurnia( rakyat( jati)?)?\b/g, 'stkrj').replace(/['’`]/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
  const ALSO = { 'Perumahan Negara Tanah Jambu': 'perpindahan' }; // what people there also call it
  let IA = null, IR = null, IN = null;
  const index = () => { if (IA) return; IA = D.a.map(a => norm(a[0] + ' ' + a[2] + ('kgp'.includes(a[1]) ? ' kampong' : '') + (ALSO[a[0]] ? ' ' + ALSO[a[0]] : ''))); IR = D.r.map(r => norm(r[0] + ' ' + (D.a[r[1]] ? D.a[r[1]][0] : ''))); IN = D.n.map(n => norm(n[1] + ' ' + (D.a[n[2]] ? D.a[n[2]][0] : ''))); };
  const area = i => D.a[i] || null, areaTxt = i => { const a = area(i); return a ? a[0] + (a[3] ? ', ' + a[3] : '') : ''; };
  const hits = (text, toks) => toks.every(t => text.includes(t));
  function search(q) {
    index(); const qn = norm(q); if (qn.length < 2) return [];
    let toks = qn.split(' '); if (/^(no|nombor|nbr|rumah)$/.test(toks[0]) && toks.length > 1) toks = toks.slice(1);
    const out = [];
    // a house number only when the search starts with it, like "35 simpang 41"; the rest must match its road or area
    if (toks.length > 1 && /\d/.test(toks[0])) for (let i = 0; i < D.n.length && out.length < 40; i++) { const nn = norm(D.n[i][0]); if (nn !== toks[0] && !nn.startsWith(toks[0] + ' ')) continue; if (hits(IN[i], toks.slice(1))) out.push({ t: 'n', i, s: 2 }); }
    for (let i = 0; i < D.a.length; i++) if (hits(IA[i], toks)) out.push({ t: 'a', i, s: IA[i].startsWith(qn) ? 1 : 3 });
    for (let i = 0; i < D.r.length && out.length < 160; i++) if (hits(IR[i], toks)) out.push({ t: 'r', i, s: norm(D.r[i][0]) === toks.join(' ') ? 0 : 4 });
    const seen = new Set(); return out.sort((p, q) => p.s - q.s).filter(h => { const l = label(h), k = l.b + '|' + l.e; if (seen.has(k)) return false; seen.add(k); return true; }).slice(0, 60);
  }
  const label = h => h.t === 'a' ? { b: D.a[h.i][0], e: KIND[D.a[h.i][1]] + (D.a[h.i][2] ? ' · ' + D.a[h.i][2] : '') + (D.a[h.i][3] ? ' · ' + D.a[h.i][3] : ''), x: D.a[h.i][4], y: D.a[h.i][5] }
    : h.t === 'r' ? { b: D.r[h.i][0], e: areaTxt(D.r[h.i][1]), x: D.r[h.i][2], y: D.r[h.i][3] }
    : { b: 'No. ' + D.n[h.i][0] + (D.n[h.i][1] ? ', ' + D.n[h.i][1] : ''), e: areaTxt(D.n[h.i][2]), x: D.n[h.i][3], y: D.n[h.i][4], house: true };
  const act = () => { const A = $('hmAct'); A.innerHTML = ''; const add = (t, f, q) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = t; if (q) b.className = 'q'; b.onclick = f; A.appendChild(b); };
    if (sel) { add('Drive here', () => go(sel)); if (sel.house) add('This is my home', () => setHome(sel)); add('Pick my house on the map', () => pick(sel), true); }
    else if (home) { add('Drive home', () => go(home)); add('Forget my home', () => { home = null; keep(); toast('Your home is forgotten on this phone.'); act(); }, true); } };
  const toast = (m, s) => G.toast(m, s);
  function list(q) { const L = $('hmList'); L.innerHTML = ''; if (!D) return; const H = search(q);
    if (!H.length && norm(q).length >= 2) { L.innerHTML = '<em style="opacity:.75;padding:6px">Nothing found. Try the kampong or perumahan name, or the Simpang.</em>'; return; }
    for (const h of H) { const l = label(h), b = document.createElement('button'); b.type = 'button'; b.innerHTML = '<b></b><em></em>'; b.firstChild.textContent = l.b; b.lastChild.textContent = l.e; b.onclick = () => { sel = l; act(); for (const o of L.children) o.style.outline = ''; b.style.outline = '2px solid #1e88e5'; }; L.appendChild(b); } }
  function go(p) { if (!G.inMap(p.x, p.y)) { toast('That place is not on the map yet.', 3); return; } G.PLACES.hmGo = { name: p.b || p.label || 'Home', x: p.x, y: p.y, inMap: true }; close(); G.driveTo('hmGo'); }
  function setHome(p) { home = { x: Math.round(p.x), y: Math.round(p.y), label: p.b || 'My home' }; keep(); act(); toast('Saved as your home, on this phone only.', 3); if (window.BEJ_HOMESET) window.BEJ_HOMESET(); } // mine.js: a player's own house moves here
  function pick(p) { close(); document.body.classList.add('hmPick'); btn.textContent = 'Tap your house'; G.showMap(p.x, p.y); toast('Tap your house on the map.', 3); }
  window.BEJ_PICK = (x, y) => { if (!document.body.classList.contains('hmPick')) return false; document.body.classList.remove('hmPick'); btn.textContent = 'Find a place'; setHome({ x, y, b: sel ? sel.b : 'My home' }); return true; };
  const open = () => { sh.hidden = false; sel = null; act(); const i = $('hmIn'); setTimeout(() => i.focus(), 50); if (!D) { $('hmList').innerHTML = '<em style="opacity:.75;padding:6px">Loading places…</em>'; load().then(() => list(i.value)).catch(() => { $('hmList').innerHTML = '<em style="opacity:.75;padding:6px">Places could not load. Check the connection and try again.</em>'; }); } };
  const close = () => { sh.hidden = true; };
  btn.onclick = e => { e.stopPropagation(); if (document.body.classList.contains('hmPick')) { document.body.classList.remove('hmPick'); btn.textContent = 'Find a place'; return; } open(); };
  $('hmX').onclick = close; sh.addEventListener('click', e => { if (e.target === sh) close(); });
  let tq = 0; $('hmIn').addEventListener('input', e => { clearTimeout(tq); sel = null; act(); tq = setTimeout(() => list(e.target.value), 120); });
})();
