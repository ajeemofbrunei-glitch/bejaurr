// Headless test of "Find a place" and the saved home (home-search.js): opens the big map, searches, picks a home, drives home, and checks the online hide rule.
import { chromium } from 'playwright';
const base = 'http://127.0.0.1:8000/index.html?at=-1793,2237,-0.31&time=day&muted=1&weather=clear&car=sedan';
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
for (const [tag, vp] of [['portrait', { width: 412, height: 915 }], ['landscape', { width: 915, height: 412 }], ['small', { width: 360, height: 640 }]]) {
  const page = await browser.newPage({ viewport: vp, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
  const errs = []; page.on('pageerror', e => errs.push('pageerror: ' + e.message)); page.on('console', m => { if (m.type() === 'error') errs.push('error: ' + m.text().slice(0, 300)); });
  const shot = n => page.screenshot({ path: `shot-home-${tag}-${n}.png` });
  await page.goto(base, { waitUntil: 'load', timeout: 120000 });
  await page.waitForFunction(() => !document.getElementById('mFree').disabled, null, { timeout: 120000 });
  await page.evaluate(() => document.getElementById('mFree').click()); await page.waitForTimeout(1200);
  await page.evaluate(() => document.getElementById('next2').click()); await page.waitForTimeout(1500);
  await page.waitForFunction(() => !document.getElementById('go').disabled, null, { timeout: 120000 });
  await page.evaluate(() => document.getElementById('go').click()); await page.waitForTimeout(8000);
  await page.waitForFunction(() => !!document.getElementById('hmFind'), null, { timeout: 60000 });
  await page.evaluate(() => document.getElementById('map').click()); await page.waitForTimeout(1500); await shot('1-bigmap');
  await page.evaluate(() => document.getElementById('hmFind').click()); await page.waitForTimeout(4000);
  await page.fill('#hmIn', 'lorong tengah'); await page.waitForTimeout(800); await shot('2-search-area');
  const q = await page.evaluate(() => { const D = window.BEJ_HOMES; const n = D.n.find(n => n[1] && D.a[n[2]] && D.a[n[2]][3] === 'Belait'); return n ? n[0] + ' ' + n[1] : 'simpang 35'; });
  await page.fill('#hmIn', q); await page.waitForTimeout(800);
  await page.evaluate(() => { const b = document.querySelector('#hmList button'); if (b) b.click(); }); await page.waitForTimeout(500); await shot('3-house-number');
  await page.fill('#hmIn', 'simpang 35'); await page.waitForTimeout(800); await shot('3b-search-road');
  await page.evaluate(() => { const b = document.querySelector('#hmList button'); if (b) b.click(); }); await page.waitForTimeout(400);
  await page.evaluate(() => [...document.querySelectorAll('#hmAct button')].find(b => /Pick my house/.test(b.textContent)).click()); await page.waitForTimeout(2500); await shot('4-pick');
  const r = await page.evaluate(() => { const m = document.getElementById('map').getBoundingClientRect(); return [m.left + m.width / 2 + 20, m.top + m.height / 2 - 10]; });
  await page.mouse.click(r[0], r[1]); await page.waitForTimeout(1500); await shot('5-home-saved');
  const home = await page.evaluate(() => ({ saved: localStorage.getItem('bejaurr.home'), hideThere: (() => { const h = window.BEJ_HOMEPT(); return h ? [window.BEJ_HIDE(h.x, h.y), window.BEJ_HIDE(h.x + 299, h.y), window.BEJ_HIDE(h.x + 301, h.y)] : null; })() }));
  await page.evaluate(() => document.getElementById('hmFind').click()); await page.waitForTimeout(600); await shot('6-sheet-home');
  await page.evaluate(() => [...document.querySelectorAll('#hmAct button')].find(b => /Drive home/.test(b.textContent)).click()); await page.waitForTimeout(3000);
  await page.evaluate(() => { if (document.body.classList.contains('bigmap')) document.getElementById('map').click(); }); await page.waitForTimeout(3000); await shot('7-driving-home');
  const nav = await page.evaluate(() => ({ nav: document.body.classList.contains('nav'), navName: (document.getElementById('navName') || {}).textContent }));
  console.log('RUN', tag, 'search for', q, JSON.stringify(home), JSON.stringify(nav));
  for (const e of errs.slice(0, 25)) console.log('  ', e);
  await page.close();
}
await browser.close();
