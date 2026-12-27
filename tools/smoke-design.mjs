// Headless pictures of the housing schemes whose look changed (data-roofs.js): Panaga 2000 terraces and semi-detached, Mengkubau, the Lambak Kanan flats
import { chromium } from 'playwright';
const spots = [['panaga-terrace', '-6376,1931,2.8'], ['panaga-terrace-b', '-4170,1500,0.3'], ['panaga-semid', '-6300,1700,1.9'], ['mengkubau-a', '77024,-42228,0']];
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
for (const [tag, at] of spots) {
  const page = await browser.newPage({ viewport: { width: 915, height: 412 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
  const errs = []; page.on('pageerror', e => errs.push('pageerror: ' + e.message)); page.on('console', m => { if (m.type() === 'error') errs.push('error: ' + m.text().slice(0, 300)); });
  await page.goto(`http://127.0.0.1:8000/index.html?at=${at}&packs=all&time=day&muted=1&weather=clear&car=sedan`, { waitUntil: 'load', timeout: 180000 });
  await page.waitForFunction(() => !document.getElementById('mFree').disabled, null, { timeout: 180000 });
  await page.evaluate(() => document.getElementById('mFree').click()); await page.waitForTimeout(1200);
  await page.evaluate(() => document.getElementById('next2').click()); await page.waitForTimeout(1500);
  await page.waitForFunction(() => !document.getElementById('go').disabled, null, { timeout: 120000 });
  await page.evaluate(() => document.getElementById('go').click()); await page.waitForTimeout(15000);
  await page.screenshot({ path: `shot-design-${tag}.png` });
  const n = await page.evaluate(() => [window.BEJ_ROOFN, window.BEJ_STPORCH]);
  console.log('RUN', tag, at, 'roof records', n); for (const e of errs.slice(0, 15)) console.log('  ', e);
  await page.close();
}
await browser.close();
