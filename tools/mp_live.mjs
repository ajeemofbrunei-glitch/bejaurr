// live check 26 Dec evening: auto drive fix, bridge trips open again, walkie-talkie hint, name button hides only your own name
// Two players on the live game against the live server, then both test cars are forgotten so their names are free again
import { chromium } from 'playwright';
const base = 'https://ajeemofbrunei-glitch.github.io/bejaurr/index.html?muted=1&weather=clear&time=day&v=' + Date.now();
const ARGS = { args: ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'] };
const open = async (name, at, car) => { const browser = await chromium.launch(ARGS), page = await browser.newPage({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
  const errs = []; page.on('pageerror', e => errs.push(e.message)); page.on('dialog', d => d.accept());
  await page.goto(base + '&at=' + at + '&car=' + car, { waitUntil: 'load', timeout: 120000 });
  await page.waitForFunction(() => window.__mp, null, { timeout: 120000 }); await page.waitForTimeout(3000);
  await page.waitForFunction(() => !document.getElementById('mOnl').disabled, null, { timeout: 120000 });
  await page.evaluate(() => document.getElementById('mOnl').click()); await page.waitForTimeout(1000);
  const shown = await page.evaluate(() => !document.getElementById('onl').hidden && document.getElementById('onlOn').checked && document.getElementById('routesH').textContent);
  await page.evaluate(n => { const c = document.getElementById('onlOn'); if (!c.checked) { c.checked = true; c.dispatchEvent(new Event('change')); } document.getElementById('onlName').value = n; }, name);
  return { browser, page, errs, shown }; };
const near = P => P.page.evaluate(() => [...window.__mp.R.values()].filter(r => r.near).map(r => r.name).join(',') + ' | ' + document.getElementById('onlBadge').textContent + ' | ' + window.__mp.LOG.slice(-4).join('; '));
const tag = String(Date.now() % 10000);
const A = await open('Test A' + tag, '1418,1148,2.786', 'sedan'), B = await open('Test B' + tag, '1413.1,1153.1,2.786', 'hatchback');
console.log('Online card opens the name box:', A.shown, B.shown);
await A.page.evaluate(() => { document.getElementById('garage').dataset.step = '3'; }); await A.page.waitForTimeout(800); await A.page.screenshot({ path: 'shot-live-routes.png', timeout: 90000 });
await B.page.evaluate(() => document.getElementById('go').click()); await A.page.evaluate(() => document.getElementById('go').click());
let ok = false; for (let t = 0; t < 48; t++) { await A.page.waitForTimeout(5000); const a = await near(A), b = await near(B); if (t % 4 === 0) console.log('wait', t * 5, 's A:', a, '|| B:', b); if (a.startsWith('Test B') && b.startsWith('Test A')) { ok = true; console.log('both see each other after', t * 5, 's'); break; } }
await A.page.waitForTimeout(3000);
await A.page.evaluate(n => { document.getElementById('frName').value = n; document.getElementById('frAddB').click(); }, 'Test B' + tag); await A.page.waitForTimeout(4000);
console.log('A add:', await A.page.evaluate(() => document.getElementById('frAddMsg').textContent));
await B.page.evaluate(() => window.__mp.FR.load()); await B.page.waitForTimeout(4000);
await B.page.evaluate(() => document.querySelector('#frReqList [data-acc]').click()); await B.page.waitForTimeout(15000);
console.log('A bubbles:', await A.page.evaluate(() => [...window.__mp.R.values()].map(r => r.name + (r.friend ? ' (friend)' : '')).join(', ')));
await A.page.evaluate(() => { const [id] = [...window.__mp.R.keys()]; window.__mp.CHAT.open(id); document.querySelector('#chatQuick button').click(); });
await B.page.waitForTimeout(4000); console.log('B pop-up:', await B.page.evaluate(() => { const t = document.getElementById('chatToast'); return t.hidden ? '(none)' : t.textContent; }));
await B.page.evaluate(() => { document.getElementById('chatToast').click(); const i = document.getElementById('chatIn'); i.value = 'Jom ke McD Seria!'; document.getElementById('chatSend').click(); });
await A.page.waitForTimeout(4000); console.log('A chat:', await A.page.evaluate(() => [...document.querySelectorAll('#chatLog div')].map(d => d.className + ':' + d.textContent).join(' / ')));
console.log('A sees', await near(A)); console.log('B sees', await near(B)); console.log('errors', A.errs.slice(0, 4), B.errs.slice(0, 4));
await Promise.all([A.page.screenshot({ path: 'shot-live-player1.png', timeout: 90000 }), B.page.screenshot({ path: 'shot-live-player2.png', timeout: 90000 })]);
await B.page.evaluate(() => window.__mp.FR.load()); await B.page.waitForTimeout(4000); console.log('B friends:', await B.page.evaluate(() => document.getElementById('frList').innerText.replace(/\n/g, ' | ')));
await A.page.evaluate(() => window.__mp.CHAT.close()); await B.page.evaluate(() => window.__mp.CHAT.close());
await A.page.evaluate(() => window.__mp.FR.open('cv')); await A.page.waitForTimeout(2000);
await A.page.evaluate(() => document.querySelector('[data-cvstart]').click()); await A.page.waitForTimeout(4000);
await A.page.evaluate(() => document.querySelector('[data-cvinv]').click()); await A.page.waitForTimeout(4000);
await B.page.evaluate(() => window.__mp.FR.open('cv')); await B.page.waitForTimeout(4000);
await B.page.evaluate(() => document.querySelector('[data-cvacc]').click()); await B.page.waitForTimeout(4000);
console.log('B convoy:', await B.page.evaluate(() => document.getElementById('frCv').innerText.replace(/\n/g, ' | ')));
await A.page.evaluate(() => { window.__mp.FR.close(); window.__mp.CHAT.open('g'); document.getElementById('chatIn').value = 'Convoy test'; document.getElementById('chatSend').click(); document.getElementById('sigL').click(); });
await B.page.evaluate(() => window.__mp.FR.close()); await B.page.waitForTimeout(6000);
console.log('B convoy pop-up:', await B.page.evaluate(() => { const t = document.getElementById('chatToast'); return t.hidden ? '(none)' : t.textContent; }));
console.log('B sees signal:', await B.page.evaluate(() => [...window.__mp.R.values()].map(r => r.name + ' sig ' + r.sig).join(', ')));
for (const P of [A, B]) { await P.page.evaluate(() => { window.__mp.CHAT.close(); window.__mp.FR.open('cv'); }); await P.page.waitForTimeout(1500); await P.page.evaluate(() => document.querySelector('[data-cvvoice]').click()); await P.page.waitForTimeout(1500); await P.page.evaluate(() => window.__mp.FR.close()); }
let vok = false; for (let t = 0; t < 10; t++) { await A.page.waitForTimeout(3000); const a = await A.page.evaluate(() => window.__mp.VOICE.state()), b = await B.page.evaluate(() => window.__mp.VOICE.state()); if (a.peers.some(p => p.st === 'connected') && b.peers.some(p => p.st === 'connected')) { vok = true; break; } if (t % 3 === 0) console.log('voice', JSON.stringify(a), JSON.stringify(b)); }
const aN = await A.page.evaluate(() => window.__mp.st().name); const r0 = await B.page.evaluate(n => window.__mp.VOICE.stats(n), aN);
await A.page.evaluate(() => window.__mp.VOICE.talk(true)); await B.page.waitForTimeout(4000); const r1 = await B.page.evaluate(n => window.__mp.VOICE.stats(n), aN);
console.log('voice live: connected', vok, '| bytes', r0, '->', r1, '| banner:', await B.page.evaluate(() => document.getElementById('talkWho').textContent));
await A.page.evaluate(() => window.__mp.VOICE.talk(false));
await B.page.evaluate(() => window.__mp.VOICE.stop()); await B.page.waitForTimeout(2500);
await A.page.evaluate(() => window.__mp.VOICE.talk(true)); await B.page.waitForTimeout(3500);
console.log('walkie off on B, A talks -> B sees:', await B.page.evaluate(() => document.getElementById('toast').textContent), '|| A is told:', await A.page.evaluate(() => document.getElementById('toast').textContent));
await A.page.evaluate(() => window.__mp.VOICE.talk(false));
await A.page.evaluate(() => document.getElementById('qNames').click()); await A.page.waitForTimeout(1500);
console.log('name button off on A: other players\' bubbles visible', await A.page.evaluate(() => [...window.__mp.R.values()].map(r => r.name + ' ' + !!(r.car.nameLb && r.car.nameLb.visible)).join(', ')), '| button', await A.page.evaluate(() => document.getElementById('qNamesT').textContent), '| toast', await A.page.evaluate(() => document.getElementById('toast').textContent));
await A.page.evaluate(() => document.getElementById('qNames').click());
await A.page.evaluate(() => { window.__mp.CHAT.close(); document.getElementById('sigL').click(); window.__mp.FR.open('cv'); }); await A.page.waitForTimeout(1500);
await A.page.evaluate(() => { window.confirm = () => true; document.querySelector('[data-cvleave]').click(); }); await A.page.waitForTimeout(3000);
console.log('A after leave:', await A.page.evaluate(() => document.getElementById('frCv').innerText.slice(0, 60).replace(/\n/g, ' | ')));
await A.page.setViewportSize({ width: 1000, height: 460 }); await A.page.waitForTimeout(2500); await A.page.screenshot({ path: 'shot-live-landscape.png', timeout: 90000 });
await B.page.evaluate(() => { document.getElementById('garage').dataset.step = '1'; document.body.classList.add('ingarage'); }); await B.page.waitForTimeout(2000); await B.page.screenshot({ path: 'shot-live-loading.png', timeout: 90000 });
{ const before = await A.page.evaluate(() => { const s = window.__mp.st(); return JSON.stringify([s.name, s.key || s.code || s.secret || '', (d => [d.car, d.col])(JSON.parse(localStorage.getItem('bejaurr.save') || '{}'))]); });
  await A.page.reload({ waitUntil: 'load', timeout: 120000 }); await A.page.waitForFunction(() => window.__mp && !document.getElementById('mOnl').disabled, null, { timeout: 120000 }); await A.page.waitForTimeout(2000);
  const after = await A.page.evaluate(() => { const s = window.__mp.st(); return JSON.stringify([s.name, s.key || s.code || s.secret || '', (d => [d.car, d.col])(JSON.parse(localStorage.getItem('bejaurr.save') || '{}'))]); });
  const lastCard = await A.page.evaluate(() => (document.querySelector('.mode.last') || {}).id || '(none)');
  console.log('after reload: name, private code, car and colour kept', before === after, '| car,colour', JSON.parse(after)[2], '| last choice marked', lastCard); }
for (const P of [A, B]) { const r = await P.page.evaluate(async () => { const s = window.__mp.st(); const res = await fetch('https://bejaurr-online.ajeemofbrunei-9eb.workers.dev/account/delete', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ code: s.code }) }); return res.status + ' ' + (await res.text()).slice(0, 80); }); console.log('forgot test car:', r); await P.browser.close(); }
console.log(ok ? 'LIVE TEST PASSED' : 'LIVE TEST FAILED');
// downloads on the live game: Seria with none, Temburong (one area), Kuala Belait to Jerudong Park (three areas), Bandar trips still closed
{ const L = 'https://ajeemofbrunei-glitch.github.io/bejaurr/index.html?muted=1&weather=clear&time=day&v=' + Date.now();
  const br = await chromium.launch(ARGS), ctx = await br.newContext({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true }), pg = await ctx.newPage(); const errs = []; pg.on('pageerror', e => errs.push(e.message)); pg.on('dialog', d => d.accept());
  const ready = async () => { await pg.waitForFunction(() => document.getElementById('mFree') && !document.getElementById('mFree').disabled, null, { timeout: 180000 }); await pg.waitForTimeout(1500); };
  const toRoutes = async () => { await pg.evaluate(() => document.getElementById('mFree').click()); await pg.waitForTimeout(900); await pg.evaluate(() => document.getElementById('next2').click()); await pg.waitForTimeout(1200); };
  const state = () => pg.evaluate(() => JSON.stringify({ saved: localStorage.getItem('bejaurr.packs'), caches: null, locked: [...document.querySelectorAll('#routes [data-pack]')].map(b => b.dataset.route), closed: [...document.querySelectorAll('#routes [data-route][disabled]')].map(b => b.dataset.route) }));
  await pg.goto(L, { waitUntil: 'load', timeout: 120000 }); await ready(); await pg.screenshot({ path: 'shot-live-choose.png' });
  console.log('sw caches:', await pg.evaluate(async () => (await caches.keys()).join(',')));
  await toRoutes(); await pg.screenshot({ path: 'shot-live-routes.png' }); console.log('fresh phone:', await state());
  await pg.evaluate(() => document.querySelector('#routes [data-route="bangartown"]').click()); await pg.waitForTimeout(800); await pg.screenshot({ path: 'shot-live-sheet1.png' });
  await pg.evaluate(() => document.getElementById('pkGo').click()); await pg.waitForTimeout(20000); await ready(); await toRoutes(); console.log('after Temburong download:', await state());
  await pg.evaluate(() => document.querySelector('#routes [data-route="kb-jer"]').click()); await pg.waitForTimeout(800); console.log('two-area sheet:', await pg.evaluate(() => document.getElementById('pkT').textContent + ' | ' + document.getElementById('pkZ').textContent)); await pg.screenshot({ path: 'shot-live-sheet2.png' });
  await pg.evaluate(() => document.getElementById('pkGo').click()); await pg.waitForTimeout(20000); await ready(); await toRoutes(); console.log('after three-area download:', await state());
  console.log('pack caches:', await pg.evaluate(async () => { const c = await caches.open('bejaurr-packs-v1'); return (await c.keys()).map(r => r.url.split('/').pop()).join(','); }));
  for (const [rt, n] of [['tengah', 'Seria'], ['bangartown', 'Bangar town drive'], ['kb-jer', 'KB to Jerudong trip'], ['tutong', 'Tutong town drive'], ['bridge-bangar', 'Temburong Bridge trip'], ['bangar-bridge', 'Bangar to the bridge trip'], ['bsb-kb', 'closed Bandar trip']]) {
    await pg.goto(L + '&route=' + rt + '&drive=1&auto=1', { waitUntil: 'load', timeout: 120000 }); await pg.waitForTimeout(rt.includes('bridge') ? 150000 : 60000);
    console.log(n + ':', await pg.evaluate(() => [document.getElementById('rname').textContent, document.getElementById('kmh') && document.getElementById('kmh').textContent, window.__pv && JSON.stringify(window.__pv())].join(' | ')));
    if (rt === 'bridge-bangar') await pg.screenshot({ path: 'shot-live-trip.png' }); if (rt === 'bangar-bridge') await pg.screenshot({ path: 'shot-live-trip2.png' }); }
  console.log('download test errors', errs.slice(0, 6)); await br.close(); }
