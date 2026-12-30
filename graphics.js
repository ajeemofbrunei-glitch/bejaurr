// Graphics that fit each phone. Runs before the game: looks at the graphics chip, the memory and the processor, and says which level suits this phone. 0 High, 1 Medium, 2 Low.
// The game uses it while Settings, Graphics is on Auto, and goes one level down by itself when the picture stays jerky (adaptRes in index.html). What the player picks is always kept.
// Nothing about the phone leaves the phone.
window.BEJ_GFX = (() => {
  const get = k => { try { return JSON.parse(localStorage.getItem(k) || 'null'); } catch (_) { return null; } }, put = (k, v) => { try { v === null ? localStorage.removeItem(k) : localStorage.setItem(k, JSON.stringify(v)); } catch (_) {} };
  const nav = navigator, ua = nav.userAgent, apple = /iP(hone|ad|od)/.test(ua) || /Mac/.test(ua) && nav.maxTouchPoints > 1, touch = matchMedia('(hover:none),(pointer:coarse)').matches, ask = new URLSearchParams(location.search);
  let gpu = ''; try { const c = document.createElement('canvas'), gl = c.getContext('webgl2') || c.getContext('webgl'), x = gl && gl.getExtension('WEBGL_debug_renderer_info'); gpu = gl ? String(gl.getParameter(x ? x.UNMASKED_RENDERER_WEBGL : gl.RENDERER) || '') : ''; const l = gl && gl.getExtension('WEBGL_lose_context'); if (l) l.loseContext(); } catch (_) {}
  // level(chip, memory in GB as the browser says it (8 at most, 0 unknown), processor cores, a phone or tablet, Apple's)
  const level = (g, mem, cores, phone, ios) => { let m, n; const few = mem && mem <= 3;
    if (/swiftshader|llvmpipe|basic render|software/i.test(g)) return 2; // no graphics chip at all
    if (ios) return 1; // Safari closes a page that takes much memory, and never says which chip it is
    if ((m = /adreno\D*(\d{3})/i.exec(g))) { n = +m[1]; const v = n >= 800 || n >= 730 && n < 800 || n >= 650 && n < 700 ? 0 : n >= 612 && n !== 702 ? 1 : 2; return few ? Math.max(v, 2) : mem && mem <= 4 ? Math.max(v, 1) : v; }
    if (/immortalis/i.test(g)) return 0;
    if ((m = /mali[- ]?([gt])(\d{2,3})(?:[^\d]*mc(\d+))?/i.exec(g))) { n = +m[2]; const c = +m[3] || 0; let v = 2; if (/t/i.test(m[1])) v = 2; else if ([78, 710, 715, 720, 725, 925].includes(n)) v = 0; else if ([68, 72, 76, 77, 610, 615, 620, 625].includes(n)) v = 1; else if (n === 57) v = !c || c >= 2 ? 1 : 2; else if (n > 725) v = 0; return few ? 2 : mem && mem <= 4 ? Math.max(v, 1) : v; }
    if (/xclipse/i.test(g)) return /xclipse\D*5\d\d/i.test(g) ? 1 : 0;
    if (/powervr|sgx|rogue|videocore|vivante|tegra/i.test(g)) return /dxt|bxm/i.test(g) && !few ? 1 : 2;
    if (!phone) return /intel/i.test(g) && !/arc|iris/i.test(g) ? 1 : few ? 1 : 0;
    return few || cores && cores <= 4 ? 2 : mem >= 8 && cores >= 8 ? 0 : 1; };
  const mem = +ask.get('gfxmem') || nav.deviceMemory || 0, cores = nav.hardwareConcurrency || 0; if (ask.get('gfxchip')) gpu = ask.get('gfxchip'); // for tests
  const P = { NAMES: ['High', 'Medium', 'Low'], level, gpu, mem, cores, device: level(gpu, mem, cores, touch, apple), model: '' };
  // what this phone showed while driving: it was too slow on a level, so it starts lower for two weeks
  const learnt = () => { const f = get('bejaurr.fast'); return f && Date.now() - f.t < 12096e5 ? f.l || 1 : 0; };
  P.auto = () => Math.max(P.device, learnt()); P.slow = l => put('bejaurr.fast', { t: Date.now(), l }); P.forget = () => put('bejaurr.fast', null);
  const own = get('bejaurr.save'); P.own = own && own.gfx >= 0 ? own.gfx : -1; const now = P.own >= 0 ? P.own : P.auto();
  P.light = now === 2 && ask.get('lite') !== 'off'; // Low also takes smaller pictures and fewer trees, people and cars, which is decided while the game loads
  // the name people know their phone by, where the browser tells it
  const m = /Android[^;)]*;\s*([^;)]+?)(?:\s+Build|\)|;)/.exec(ua); if (m && m[1].length > 2 && !/^(K|wv|Mobile|Tablet)$/.test(m[1])) P.model = m[1]; else if (apple) P.model = /iPhone/.test(ua) ? 'iPhone' : 'iPad'; try { if (nav.userAgentData && nav.userAgentData.getHighEntropyValues) nav.userAgentData.getHighEntropyValues(['model']).then(v => { if (v.model) P.model = v.model; }).catch(() => {}); } catch (_) {}
  P.chip = () => { const g = gpu.replace(/\(TM\)|\(R\)/g, ''), m = /(adreno\s*\d+|mali[- ]?[gt]\d+|immortalis[- ]?g?\d+|xclipse\s*\d+|powervr[\w\s-]*|apple [am]\d+[\w ]*|geforce[\w ]+|radeon[\w ]*|intel[^,(]*(?:uhd|iris|hd|arc)[\w ]*)/i.exec(g); return m ? m[1].replace(/\s+/g, ' ').trim() : ''; };
  // ---------- the choice, in Settings ----------
  const TXT = [['Low', 'The smoothest. A softer picture, with the haze closer and less grass.', 2], ['Medium', 'A clear picture with all the scenery.', 1], ['High', 'The sharpest, with a glow on lights. For strong phones.', 0]];
  P.sheet = (cur, set, pick) => { let e = document.getElementById('gfxSheet'); if (!e) { const st = document.createElement('style'); st.textContent = '#gfxSheet .gfB{display:flex;flex-direction:column;gap:2px;width:100%;box-sizing:border-box;padding:12px 14px;border-radius:14px;border:1px solid rgba(255,255,255,.2);background:rgba(0,0,0,.25);color:#fff;font:inherit;text-align:start}#gfxSheet .gfB b{font-size:17px}#gfxSheet .gfB span{opacity:.85;font-size:14px;line-height:1.35}#gfxSheet .gfB[aria-checked=true]{border-color:#ffb81c;background:rgba(255,184,28,.22)}#gfxSheet .gfB[aria-checked=true] b::after{content:" \\2713";color:#ffd166}#gfxX{margin-left:auto;width:40px;height:40px;border-radius:50%;border:0;background:rgba(0,0,0,.3);color:#fff;font-size:18px}'; document.head.appendChild(st);
      e = document.createElement('div'); e.id = 'gfxSheet'; e.className = 'pkS'; e.innerHTML = '<div class="frCard pkC" role="dialog" aria-modal="true" aria-labelledby="gfxT"><div class="frTop"><b id="gfxT">Graphics</b><button id="gfxX" type="button" aria-label="Close">&#10005;</button></div><div class="pkB"><p id="gfxP" class="pkm"></p><div class="pkA" role="radiogroup" aria-labelledby="gfxT" id="gfxL"></div></div></div>'; document.body.appendChild(e); const shut = () => { e.hidden = true; }; e.onclick = v => { if (v.target === e) shut(); }; document.getElementById('gfxX').onclick = shut; e.addEventListener('keydown', v => { if (v.key === 'Escape') { v.stopPropagation(); shut(); } }); }
    const who = [P.model, P.chip()].filter(Boolean).join(' · '); document.getElementById('gfxP').textContent = who ? 'Your device: ' + who : ''; const L = document.getElementById('gfxL'); L.textContent = '';
    for (const [name, text, l] of [['Auto', 'Best for most players. Picks ' + P.NAMES[P.auto()] + ' for this device now, and goes lighter by itself if the picture gets jerky.', -1], ...TXT]) { const b = document.createElement('button'), t = document.createElement('b'), s = document.createElement('span'); b.type = 'button'; b.className = 'gfB'; b.setAttribute('role', 'radio'); b.setAttribute('aria-checked', String(set ? l === cur : l === -1)); b.dataset.l = l; t.textContent = name; s.textContent = text; b.append(t, s); b.onclick = () => { e.hidden = true; pick(l); }; L.append(b); }
    e.hidden = false; const c = L.querySelector('[aria-checked=true]'); if (c) c.focus({ preventScroll: true }); };
  return P; })();
