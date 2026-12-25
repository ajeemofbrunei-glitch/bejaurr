// Two players on one road, each in its own browser (a page in the background stops drawing), against a local online server;
// then a third phone opens player 1's car with the code
import { chromium } from 'playwright';
const base = 'http://127.0.0.1:8000/index.html?mp=http://127.0.0.1:8787&muted=1&weather=clear&time=day';
const ARGS = { args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'] };
const open = async (name, at, car) => { const browser = await chromium.launch(ARGS), page = await browser.newPage({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
  const errs = []; page.on('pageerror', e => errs.push(e.message)); page.on('console', m => { if (m.type() === 'error') errs.push(m.text().slice(0, 200)); });
  await page.goto(base + '&at=' + at + '&car=' + car, { waitUntil: 'load', timeout: 120000 });
  try { await page.waitForFunction(() => window.__mp, null, { timeout: 90000 }); } catch (_) { console.log(name, 'game never got to the online part; errors:', errs.slice(0, 6)); }
  await page.waitForTimeout(3000);
  if (name) await page.evaluate(n => { const c = document.getElementById('onlOn'); c.checked = true; c.dispatchEvent(new Event('change')); document.getElementById('onlName').value = n; const g = document.getElementById('onlGrp'); if (g) { g.value = 'kawan'; g.dispatchEvent(new Event('change')); } }, name);
  return { browser, page, errs }; };
const info = async P => P.page.evaluate(() => ({ st: window.__mp.st(), online: !!(window.__mp.ws && window.__mp.ws.readyState === 1), others: [...window.__mp.R.values()].map(r => ({ name: r.name, vis: r.car.grp.visible, at: r.car.grp.position.toArray().map(v => Math.round(v)) })), badge: (document.getElementById('onlBadge') || {}).textContent, log: window.__mp.LOG.slice(-12), pos: [Math.round(window.__S ? 0 : 0)], msg: document.getElementById('onlMsg').textContent }));
const A = await open('Ajeem', '1418,1148,2.786', 'sedan'), B = await open('Hadi', '1413.1,1153.1,2.786', 'hatchback');
await B.page.evaluate(() => document.getElementById('go').click()); await A.page.evaluate(() => document.getElementById('go').click());
// the test machine draws three games in software, so wait until each player sees the other (up to 4 minutes)
for (let t = 0; t < 48; t++) { await A.page.waitForTimeout(5000); const a = await info(A), b = await info(B); if (t % 4 === 0) console.log('wait', t * 5, 's', a.badge, '|', b.badge); if (a.others.some(o => o.vis) && b.others.some(o => o.vis)) { console.log('both see each other after', t * 5, 's'); break; } }
await A.page.waitForTimeout(4000);
const ia = await info(A), ib = await info(B); console.log('A', JSON.stringify(ia)); console.log('B', JSON.stringify(ib)); console.log('A errors', A.errs.slice(0, 5)); console.log('B errors', B.errs.slice(0, 5));
// friends chat: player 1 taps a quick line to player 2, player 2 sees it pop up, opens the chat and types back
await A.page.evaluate(() => { const [id] = [...window.__mp.R.keys()]; window.__mp.CHAT.open(id); document.querySelector('#chatQuick button').click(); });
await B.page.waitForTimeout(4000); console.log('B pop-up:', await B.page.evaluate(() => { const t = document.getElementById('chatToast'); return t.hidden ? '(none)' : t.textContent; }));
await B.page.evaluate(() => { document.getElementById('chatToast').click(); const i = document.getElementById('chatIn'); i.value = 'Jom ke McD Seria, bodoh!'; document.getElementById('chatSend').click(); });
await A.page.waitForTimeout(4000);
console.log('A chat:', await A.page.evaluate(() => [...document.querySelectorAll('#chatLog div')].map(d => d.className + ':' + d.textContent).join(' / ')));
console.log('B chat:', await B.page.evaluate(() => [...document.querySelectorAll('#chatLog div')].map(d => d.className + ':' + d.textContent).join(' / ')));
const near = P => P.page.evaluate(() => [...window.__mp.R.values()].filter(r => r.near).map(r => r.name).join(',') + ' | ' + document.getElementById('onlBadge').textContent);
console.log('just before pictures: A sees', await near(A), '; B sees', await near(B));
await Promise.all([A.page.screenshot({ path: 'shot-mp-player1.png', timeout: 90000 }), B.page.screenshot({ path: 'shot-mp-player2.png', timeout: 90000 })]);
await A.page.waitForTimeout(8000); console.log('after pictures: A sees', await near(A), '; B sees', await near(B));
// a player who goes quiet for over 10 s (phone busy, app switched) is hidden, then shown again when they come back
await A.page.evaluate(() => { window.__mp.ws.__send = window.__mp.ws.send; window.__mp.ws.send = () => {}; }); await A.page.waitForTimeout(14000);
console.log('A quiet for 14 s: B sees', await near(B));
await A.page.evaluate(() => { window.__mp.ws.send = window.__mp.ws.__send; }); await A.page.waitForTimeout(8000);
console.log('A back: B sees', await near(B));
await B.browser.close();
await A.page.waitForTimeout(13000); console.log('A after player 2 left', JSON.stringify(await info(A)));
await A.browser.close();
const C = await open(null, '1418,1148,2.786', 'compact');
const r = await C.page.evaluate(async code => { const c = document.getElementById('onlOn'); c.checked = true; c.dispatchEvent(new Event('change')); document.getElementById('onlIn').value = code; document.getElementById('onlOpen').click(); await new Promise(z => setTimeout(z, 3000)); return { name: document.getElementById('onlName').value, msg: document.getElementById('onlMsg').textContent }; }, ia.st.code);
console.log('C opened with code', JSON.stringify(r)); await C.page.screenshot({ path: 'shot-mp-code.png', timeout: 90000 }); await C.browser.close();
