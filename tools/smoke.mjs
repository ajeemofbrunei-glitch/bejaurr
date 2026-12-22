// Load the game in headless Chrome and report page errors, for a few start points
import { chromium } from 'playwright';
const base = 'http://127.0.0.1:8000/index.html';
const runs = (process.env.RUNS || 'at=-7500,2708,0.02|at=-3000,2625,-0.31|at=1500,1102,-0.36|at=6000,77,-0.42|at=10500,-2089,-0.49|at=15000,-4403,-0.41|at=19500,-5052,0.06|at=24000,-7762,-0.52|at=28500,-10997,-0.74|at=33000,-15736,-0.23|at=37500,-23545,-0.74|at=42000,-24868,0.13|at=46500,-24999,-0.15|at=51000,-26591,-0.95|at=55500,-35987,-0.67|at=200,-700,0.3|at=37100,-22300,1.0').split('|');
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
for (const q of runs) {
  const page = await browser.newPage({ viewport: q.includes('square') ? { width: 960, height: 900 } : { width: 412, height: 915 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
  const errs = [];
  page.on('pageerror', e => errs.push('pageerror: ' + e.message + ' ' + (e.stack || '').split('\n').slice(0, 3).join(' | ')));
  page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') errs.push(m.type() + ': ' + m.text().slice(0, 300)); });
  const t0 = Date.now();
  await page.goto(base + '?' + q + (q.includes('time=') ? '' : '&time=day') + '&muted=1&weather=clear&car=sedan', { waitUntil: 'load', timeout: 120000 });
  await page.waitForTimeout(12000);
  if (q.includes('front')) {
    for (const [n, id] of [[1, 'next1'], [2, 'next2'], [3, null]]) {
      await page.screenshot({ path: 'shot-front' + n + '.png' });
      if (id) { await page.evaluate(i => document.getElementById(i).click(), id); await page.waitForTimeout(800); }
    }
  }
  await page.evaluate(() => { const b = document.getElementById('go'); if (b) b.click(); });
  if (q.includes('spin')) { await page.waitForTimeout(4000); await page.mouse.move(395, 500); await page.mouse.down(); for (let k = 1; k <= 12; k++) await page.mouse.move(395 - k * 32, 500); await page.mouse.up(); }
  if (q.includes('radio')) await page.evaluate(() => document.getElementById('qRadio').click());
  if (q.includes('auto')) { await page.evaluate(() => document.getElementById('bAuto').click()); await page.waitForTimeout(20000); }
  await page.waitForTimeout(8000);
  if (q.includes('home')) { await page.screenshot({ path: 'shot-home-hud.png' }); await page.evaluate(() => document.getElementById('bHome').click()); await page.waitForTimeout(1500); }
  const info = await page.evaluate(() => ({ title: document.title, rname: (document.getElementById('rname') || {}).textContent, kmh: (document.getElementById('kmh') || {}).textContent }));
  await page.screenshot({ path: 'shot-' + q.replace(/[^a-z0-9]+/gi, '_') + '.png' });
  console.log('RUN', q, 'ms', Date.now() - t0, JSON.stringify(info));
  for (const e of errs.slice(0, 25)) console.log('  ', e);
  await page.close();
}
await browser.close();
