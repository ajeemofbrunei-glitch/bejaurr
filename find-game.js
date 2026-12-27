// Bejaurr: find a place and drive to it. The list is data-search.js (built by tools/build_search.cjs); both load the first time the player opens the search.
// It only picks a place: the way there, the line on the map and auto drive are the game's own.
(function (root) {
  'use strict';
  const LABEL = { town: 'Town', village: 'Village', housing: 'Housing area', post: 'Border post', sight: 'Landmark', bank: 'Bank', fuel: 'Petrol station', hospital: 'Hospital or clinic', mall: 'Shops', market: 'Market', mosque: 'Mosque', park: 'Park or beach', public: 'Public building', school: 'School', worship: 'Place of worship', food: "McDonald's", hotel: 'Hotel', eat: 'Restaurant' };
  const CHIPS = [['town', 'Towns'], ['village', 'Villages'], ['housing', 'Housing areas'], ['sight', 'Landmarks'], ['park', 'Parks and beaches'], ['post', 'Border posts'], ['food', "McDonald's"], ['eat', 'Restaurants'], ['hotel', 'Hotels'], ['fuel', 'Petrol'], ['mall', 'Shops'], ['market', 'Markets'], ['mosque', 'Mosques'], ['hospital', 'Hospitals'], ['school', 'Schools'], ['bank', 'Banks'], ['public', 'Public buildings']];
  const WEIGHT = { town: 0, food: 1, sight: 1, post: 1, park: 2, village: 2, housing: 2, hospital: 3, mall: 3, market: 3, hotel: 3, eat: 3 };
  // one spelling for words people write in more than one way
  const SAME = { kg: 'kampong', kampung: 'kampong', kpg: 'kampong', kb: 'kuala belait', bsb: 'bandar seri begawan', jpmc: 'jerudong park medical centre', ripas: 'raja isteri pengiran anak saleha', tasik: 'tasek', beach: 'pantai', masjid: 'mosque', surau: 'mosque', hosp: 'hospital', tujuh: 'tujoh', ujung: 'ujong', pangkalan: 'pengkalan', tanjung: 'tanjong', sg: 'sungai', sungei: 'sungai', jln: 'jalan', bukit: 'bukit', bt: 'bukit', petrol: 'fuel', airport: 'airport', mcd: 'mcdonalds', macdonald: 'mcdonalds', macdonalds: 'mcdonalds', mcdonald: 'mcdonalds', palace: 'istana', museum: 'muzium', centre: 'center' };
  const plain = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/['’‘.]/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
  const words = s => plain(s).split(' ').filter(Boolean).flatMap(w => plain(SAME[w] || w).split(' ')).map(w => SAME[w] && !SAME[w].includes(' ') ? SAME[w] : w);
  // the government housing schemes under their short and long names
  const SCHEME = [[/^(stkrj|skim tanah)/, 'stkrj skim tanah kurnia rakyat jati landless housing kampong'], [/^(rpn|perumahan negara|rancangan perumahan)/, 'rpn rancangan perumahan negara national housing kampong'], [/perpindahan/, 'resettlement housing']];
  const scheme = n => SCHEME.filter(q => q[0].test(n)).map(q => q[1]).join(' ');
  // true when b is a, or starts with a, give or take one wrong, missing or extra letter
  function close(a, b) { if (a.length < 5) return false; const lim = Math.min(b.length, a.length + 1); for (let n = a.length - 1; n <= lim; n++) { const c = b.slice(0, n); let i = 0; while (i < a.length && i < n && a[i] === c[i]) i++; let j = 0; while (j < a.length - i && j < n - i && a[a.length - 1 - j] === c[n - 1 - j]) j++; if (Math.max(a.length, n) - i - j <= 1) return true; if (a.length === n && n - i - j === 2 && a[i] === c[i + 1] && a[i + 1] === c[i]) return true; } return false; }
  function read(text) { return text.trim().split('\n').map(l => { const r = l.split('|'), [x, y] = r[4].split(',').map(Number); return { k: r[0], name: r[1], also: r[2], at: r[3], x, y, gap: +r[5] }; }); }
  function ready(P) { for (const p of P) if (!p.w) { p.w = words(p.name); p.w2 = words((p.also || '') + ' ' + scheme(plain(p.name)) + ' ' + p.at + ' ' + (LABEL[p.k] || '') + ' ' + (p.k === 'fuel' ? 'petrol station' : '')); } return P; }
  // best first: whole name, start of the name, a word in the name, then other words and the district; nearer ones first among equals
  function search(P, text, at, kind, max = 40) {
    ready(P); const T = words(text), dist = p => at ? Math.hypot(p.x - at.x, p.y - at.y) : 0, out = [], all = T.join(' ');
    for (const p of P) { if (kind && p.k !== kind) continue; if (!T.length) { out.push({ p, s: 0, d: dist(p) }); continue; }
      let s = 0, ok = true; for (let i = 0; i < T.length; i++) { const t = T[i], last = i === T.length - 1; let b = 99; for (const w of p.w) { if (w === t) { b = 0; break; } if (w.startsWith(t)) b = Math.min(b, last ? 1 : 2); else if (close(t, w)) b = Math.min(b, 6); } if (b > 3) for (const w of p.w2) { if (w === t) b = Math.min(b, 4); else if (w.startsWith(t)) b = Math.min(b, 5); else if (close(t, w)) b = Math.min(b, 8); } if (b === 99) { ok = false; break; } s += b; }
      if (!ok) continue; const nm = p.w.join(' '), bare = nm.replace(/^(kampong|pekan) /, ''); s += nm === all || bare === all ? -6 : nm.startsWith(all) || bare.startsWith(all) ? -3 : 0; s += (WEIGHT[p.k] ?? 4) * .4 + Math.min(p.w.length, 10) * .1; out.push({ p, s, d: dist(p) }); }
    out.sort((a, b) => T.length ? (a.s - b.s) || (a.d - b.d) : a.d - b.d); return out.slice(0, max); }
  const km = m => m < 950 ? Math.max(10, Math.round(m / 10) * 10) + ' m' : (m / 1000).toFixed(m < 9950 ? 1 : 0) + ' km';
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  // g: what the game lends: { at(): {x, y}, stores: [places], shut(place): text or '', go(place), stop(), going(): name or '', hold(on) }
  function start(g) {
    const P = read(root.BEJ_SEARCH || '').concat(g.stores), css = document.createElement('style'), box = document.createElement('div'); let kind = '', L = [];
    css.textContent = `.fnS{position:fixed;inset:0;z-index:61;background:rgba(0,0,0,.55);display:flex;justify-content:center;padding:max(8px,env(safe-area-inset-top)) max(8px,env(safe-area-inset-right)) max(8px,env(safe-area-inset-bottom)) max(8px,env(safe-area-inset-left))}.fnS[hidden]{display:none}
.fnC{width:min(620px,100%);max-height:100%;height:max-content;display:flex;flex-direction:column;border-radius:18px;background:#10283a;color:#fff;overflow:hidden;box-shadow:0 10px 40px rgba(0,0,0,.5)}
.fnT{display:flex;gap:8px;padding:10px}.fnT input{flex:1;min-width:0;height:48px;border-radius:14px;border:2px solid rgba(255,255,255,.25);background:rgba(255,255,255,.1);color:#fff;font:inherit;font-size:17px;padding:0 14px}.fnT input:focus{outline:none;border-color:var(--acc)}.fnT input::placeholder{color:rgba(255,255,255,.65)}
.fnT button{width:48px;height:48px;flex:none;border-radius:14px;border:0;background:rgba(255,255,255,.12);color:#fff;font-size:18px}
.fnK{display:flex;gap:6px;overflow-x:auto;padding:0 10px 8px;flex:none;scrollbar-width:none}.fnK button{flex:none;height:36px;padding:0 13px;border-radius:18px;border:0;background:rgba(255,255,255,.12);color:#fff;font:inherit;font-size:14px;font-weight:600}.fnK button[aria-pressed=true]{background:var(--acc);color:#1d1400}
.fnL{overflow-y:auto;-webkit-overflow-scrolling:touch;padding:0 10px 10px;min-height:0}.fnL button{display:flex;align-items:center;gap:10px;width:100%;min-height:54px;padding:7px 12px;margin-top:6px;border-radius:12px;border:0;background:rgba(255,255,255,.07);color:#fff;font:inherit;text-align:start}.fnL button:disabled{opacity:.5}.fnL b{display:block;font-size:16px;line-height:1.2}.fnL i{display:block;font-style:normal;font-size:13px;opacity:.8;margin-top:2px}.fnL span{flex:1;min-width:0}.fnL em{font-style:normal;font-size:14px;font-weight:700;color:var(--acc);flex:none}.fnL p{margin:10px 4px;font-size:15px;opacity:.9;line-height:1.4}.fnL .fnX{background:rgba(255,110,100,.18)}`;
    document.head.appendChild(css); box.className = 'fnS'; box.hidden = true; box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', 'Find a place');
    box.innerHTML = `<div class="fnC"><div class="fnT"><input type="search" enterkeyhint="search" autocomplete="off" autocorrect="off" spellcheck="false" maxlength="60" placeholder="Town, village, landmark" aria-label="Where to?"><button type="button" aria-label="Close">&#10005;</button></div><div class="fnK">${CHIPS.map(c => `<button type="button" data-k="${c[0]}" aria-pressed="false">${c[1]}</button>`).join('')}</div><div class="fnL" role="group" aria-label="Places"></div></div>`; document.body.appendChild(box);
    const inp = box.querySelector('input'), list = box.querySelector('.fnL'), chips = box.querySelector('.fnK');
    const last = () => { try { return JSON.parse(localStorage.getItem('bejaurr.find') || '[]'); } catch (_) { return []; } };
    const row = (q, i) => { const c = g.shut(q.p); return `<button type="button" data-i="${i}"${c ? ' disabled' : ''}><span><b>${esc(q.p.name)}</b><i>${esc((LABEL[q.p.k] || 'Place') + ' · ' + q.p.at + (q.p.gap > 150 ? ' · the road ends ' + km(q.p.gap) + ' from it' : '') + (c ? ' · ' + c : ''))}</i></span><em>${km(q.d)}</em></button>`; };
    function draw() { const at = g.at(), text = inp.value, idle = !words(text).length && !kind, going = g.going(); let head = '';
      if (idle) { const R = last(), old = R.map(r => P.find(p => p.name === r[0] && p.x === r[1] && p.y === r[2])).filter(Boolean).map(p => ({ p, d: Math.hypot(p.x - at.x, p.y - at.y) })); L = old.length ? old : search(P, '', at, 'town'); head = '<p>' + (old.length ? 'Your last places' : 'Towns') + '</p>'; } else L = search(P, text, at, kind);
      list.innerHTML = (going && idle ? `<button type="button" class="fnX" data-stop="1"><span><b>Stop going to ${esc(going)}</b></span></button>` : '') + head + (L.length ? L.map(row).join('') : '<p>No place found. Try fewer letters or another spelling' + (kind ? ', or turn off the choice above' : '') + '.</p>'); list.scrollTop = 0;
      for (const b of chips.children) b.setAttribute('aria-pressed', b.dataset.k === kind); }
    const shut = () => { if (box.hidden) return; box.hidden = true; inp.blur(); g.hold(false); };
    function pick(q) { if (!q || g.shut(q.p)) return; try { localStorage.setItem('bejaurr.find', JSON.stringify([[q.p.name, q.p.x, q.p.y], ...last().filter(r => r[0] !== q.p.name || r[1] !== q.p.x)].slice(0, 6))); } catch (_) {} shut(); g.go(q.p); }
    inp.addEventListener('input', draw);
    // the game's own keys (steering, pause) stay out of this box
    for (const t of ['keydown', 'keyup', 'keypress']) box.addEventListener(t, e => { e.stopPropagation(); if (t !== 'keydown') return; if (e.key === 'Escape') { e.preventDefault(); shut(); } else if (e.key === 'Enter' && e.target === inp) { e.preventDefault(); if (words(inp.value).length) pick(L.find(q => !g.shut(q.p))); } });
    box.querySelector('.fnT button').onclick = shut; box.addEventListener('click', e => { if (e.target === box) shut(); });
    chips.onclick = e => { const b = e.target.closest('[data-k]'); if (b) { kind = kind === b.dataset.k ? '' : b.dataset.k; draw(); } };
    list.onclick = e => { const b = e.target.closest('button'); if (!b) return; if (b.dataset.stop) { shut(); g.stop(); return; } pick(L[+b.dataset.i]); };
    return { open() { if (!box.hidden) return; kind = ''; inp.value = ''; g.hold(true); box.hidden = false; draw(); inp.focus({ preventScroll: true }); }, shut, get list() { return P; }, get on() { return !box.hidden; } };
  }
  const api = { start, search, read, words, LABEL };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.BejFind = api;
})(typeof window !== 'undefined' ? window : globalThis);
