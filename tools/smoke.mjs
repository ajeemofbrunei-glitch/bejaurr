// Load the game in headless Chrome and report page errors, for a few start points
import { chromium } from 'playwright';
const base = 'http://127.0.0.1:8000/index.html';
const runs = (process.env.RUNS || 'at=-13927,2234,0.3').split('|');
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
for (const q of runs) {
  const page = await browser.newPage({ viewport: q.includes('square') ? { width: 960, height: 900 } : { width: 412, height: 915 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
  const errs = [];
  page.on('pageerror', e => errs.push('pageerror: ' + e.message + ' ' + (e.stack || '').split('\n').slice(0, 3).join(' | ')));
  page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') errs.push(m.type() + ': ' + m.text().slice(0, 300)); });
  const t0 = Date.now();
  await page.goto(base + '?' + q + (q.includes('time=') ? '' : '&time=day') + '&muted=1&weather=clear&car=sedan', { waitUntil: 'load', timeout: 120000 });
  await page.waitForTimeout(q.includes('slow') ? 50000 : 20000);
  if (q.includes('front')) {
    for (const [n, id] of [[1, 'next1'], [2, 'next2'], [3, null]]) {
      await page.screenshot({ path: 'shot-front' + n + '.png' });
      if (id) { await page.evaluate(i => document.getElementById(i).click(), id); await page.waitForTimeout(800); }
    }
  }
  await page.evaluate(() => { const b = document.getElementById('go'); if (b) b.click(); });
  if (q.includes('spin')) { await page.waitForTimeout(4000); await page.mouse.move(395, 500); await page.mouse.down(); for (let k = 1; k <= 12; k++) await page.mouse.move(395 - k * 32, 500); await page.mouse.up(); }
  if (q.includes('bigmap')) { await page.waitForTimeout(3000); await page.evaluate(() => document.getElementById('map').click()); await page.waitForTimeout(1500); }
  if (q.includes('mapdrag')) { const b = await page.evaluate(() => { const r = document.getElementById('map').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }); await page.mouse.move(b[0], b[1]); await page.mouse.down(); for (let k = 1; k <= 10; k++) await page.mouse.move(b[0] - k * 14, b[1] + k * 9); await page.mouse.up(); await page.waitForTimeout(1500); }
  if (q.includes('radio')) await page.evaluate(() => document.getElementById('qRadio').click());
  if (q.includes('rtbmin')) { await page.evaluate(() => { document.getElementById('bRadio').click(); const b = document.querySelector('#rlItems [data-st="0"]'); if (b) b.click(); }); await page.waitForTimeout(2500); await page.screenshot({ path: 'shot-rtb-open.png' }); await page.evaluate(() => document.getElementById('rtbMin').click()); await page.waitForTimeout(800); }
  if (q.includes('auto')) { await page.evaluate(() => document.getElementById('bAuto').click()); if (q.includes('seq')) { for (let k = 1; k <= 8; k++) { await page.waitForTimeout(6000); const st = await page.evaluate(() => window.__apDbg ? window.__apDbg() : null); console.log('SEQ', k, JSON.stringify(st)); await page.screenshot({ path: 'shot-seq' + k + '.png' }); } } else await page.waitForTimeout(20000); }
  if (q.includes('pednear')) { await page.waitForTimeout(3000); await page.evaluate(() => window.__pedNear && window.__pedNear()); }
  await page.waitForTimeout(8000);
  if (q.includes('home')) { await page.screenshot({ path: 'shot-home-hud.png' }); await page.evaluate(() => document.getElementById('bHome').click()); await page.waitForTimeout(1500); }
  const info = await page.evaluate(() => ({ title: document.title, rname: (document.getElementById('rname') || {}).textContent, kmh: (document.getElementById('kmh') || {}).textContent, pv: window.__pv && window.__pv() }));
  await page.screenshot({ path: 'shot-' + q.replace(/[^a-z0-9]+/gi, '_') + '.png' });
  console.log('RUN', q, 'ms', Date.now() - t0, JSON.stringify(info));
  for (const e of errs.slice(0, 25)) console.log('  ', e);
  await page.close();
}
await browser.close();
