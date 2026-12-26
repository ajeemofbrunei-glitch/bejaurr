// walkie-talkie delay test: the test copy's page, served at the live address so the live game server accepts it, two players in a convoy, voice forced through the server
// Two players on the live game against the live server, then both test cars are forgotten so their names are free again
import { chromium } from 'playwright';
const base = 'https://ajeemofbrunei-glitch.github.io/bejaurr/index.html?muted=1&weather=clear&time=day&v=' + Date.now();
const ARGS = { args: ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'] };
import { readFileSync } from 'fs'; const PAGE = readFileSync('index.html', 'utf8');
const open = async (name, at, car) => { const browser = await chromium.launch(ARGS), page = await browser.newPage({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
  await page.route(/github\.io\/bejaurr\/index\.html/, r => r.fulfill({ status: 200, contentType: 'text/html', body: PAGE }));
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
await A.page.waitForTimeout(3000);
for (const P of [A, B]) await P.page.evaluate(() => window.__mp.VOICE.relay(true));
const aN = await A.page.evaluate(() => window.__mp.st().name);
const measure = async (label, secs) => { const r0 = await B.page.evaluate(() => window.__mp.VOICE.relayStats()); const t0 = await A.page.evaluate(() => { const t = Date.now(); window.__mp.VOICE.talk(true); return t; });
  await B.page.waitForTimeout(secs * 1000); await A.page.evaluate(() => window.__mp.VOICE.talk(false)); await B.page.waitForTimeout(2500); const r1 = await B.page.evaluate(() => window.__mp.VOICE.relayStats());
  const got = r1.rxT.slice(r0.rxT.length), first = got.length ? (got[0] - t0) / 1000 : null;
  console.log(label + ': first sound plays', first === null ? 'never' : first.toFixed(2) + ' s after the talker pressed', '| pieces', got.length, '| pieces sent', (await A.page.evaluate(() => window.__mp.VOICE.relayStats())).tx, '| furthest ahead', r1.aheadMax && r1.aheadMax.toFixed(2), 's | streaming', (await A.page.evaluate(() => window.__mp.VOICE.relayStats())).stream, '| banner', await B.page.evaluate(() => document.getElementById('talkWho').textContent));
  return got.map(t => (t - t0) / 1000); };
await A.page.evaluate(() => window.__mp.VOICE.clipsOnly(true)); const old = await measure('OLD 1.5 s clips', 8);
await A.page.evaluate(() => window.__mp.VOICE.clipsOnly(false)); const nw = await measure('NEW streamed pieces', 30);
// a long talk must not fall behind: the last piece should play about as soon after it was spoken as the first
if (nw.length > 10) { const spoken = i => .2 * (i + 1); const lagFirst = nw[0] - spoken(0), lagLast = nw[nw.length - 1] - spoken(nw.length - 1); console.log('NEW delay at the start', lagFirst.toFixed(2), 's, at the end of 30 s', lagLast.toFixed(2), 's, pieces', nw.length); }
console.log('errors', A.errs.slice(0, 4), B.errs.slice(0, 4));
for (const P of [A, B]) { const r = await P.page.evaluate(async () => { const s = window.__mp.st(); const res = await fetch('https://bejaurr-online.ajeemofbrunei-9eb.workers.dev/account/delete', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ code: s.code }) }); return res.status + ' ' + (await res.text()).slice(0, 80); }); console.log('forgot test car:', r); await P.browser.close(); }
await A.browser.close(); await B.browser.close();
