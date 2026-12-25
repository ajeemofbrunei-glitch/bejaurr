// Two players on one road: each opens the game against a local online server, picks a name and starts driving; then a third phone opens player 1's car with the code
import { chromium } from 'playwright';
const base = 'http://127.0.0.1:8000/index.html?mp=http://127.0.0.1:8787&muted=1&weather=clear&time=day';
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const open = async (name, at, car) => { const page = await browser.newPage({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
  const errs = []; page.on('pageerror', e => errs.push(e.message)); page.on('console', m => { if (m.type() === 'error') errs.push(m.text().slice(0, 200)); });
  await page.goto(base + '&at=' + at + '&car=' + car, { waitUntil: 'load', timeout: 120000 });
  try { await page.waitForFunction(() => window.__mp, null, { timeout: 90000 }); } catch (_) { console.log(name, 'game never got to the online part; errors:', errs.slice(0, 6)); }
  await page.waitForTimeout(3000);
  if (name) await page.evaluate(n => { const c = document.getElementById('onlOn'); c.checked = true; c.dispatchEvent(new Event('change')); document.getElementById('onlName').value = n; }, name);
  return { page, errs }; };
const A = await open('Ajeem', '1418,1148,2.786', 'sedan'), B = await open('Hadi', '1394.5,1156.7,2.786', 'hatchback');
for (const P of [B, A]) await P.page.evaluate(() => document.getElementById('go').click());
await A.page.waitForTimeout(12000);
const info = async P => P.page.evaluate(() => ({ st: window.__mp.st(), online: !!(window.__mp.ws && window.__mp.ws.readyState === 1), others: [...window.__mp.R.values()].map(r => ({ name: r.name, vis: r.car.grp.visible, at: r.car.grp.position.toArray().map(v => Math.round(v)) })), badge: (document.getElementById('onlBadge') || {}).textContent, msg: document.getElementById('onlMsg').textContent }));
const ia = await info(A), ib = await info(B); console.log('A', JSON.stringify(ia)); console.log('B', JSON.stringify(ib)); console.log('A errors', A.errs.slice(0, 5)); console.log('B errors', B.errs.slice(0, 5));
await A.page.screenshot({ path: 'shot-mp-player1.png' }); await B.page.screenshot({ path: 'shot-mp-player2.png' });
// player 1's car opened on another phone with the code
const C = await open(null, '1418,1148,2.786', 'compact');
const r = await C.page.evaluate(async code => { const c = document.getElementById('onlOn'); c.checked = true; c.dispatchEvent(new Event('change')); document.getElementById('onlIn').value = code; document.getElementById('onlOpen').click(); await new Promise(z => setTimeout(z, 3000)); return { name: document.getElementById('onlName').value, msg: document.getElementById('onlMsg').textContent }; }, ia.st.code);
console.log('C opened with code', JSON.stringify(r));
await C.page.screenshot({ path: 'shot-mp-code.png' });
// the server goes away: the game keeps running
console.log('stop server now'); await new Promise(z => setTimeout(z, 1000));
await browser.close();
