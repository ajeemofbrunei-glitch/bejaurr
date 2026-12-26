// Pictures of the driving screen on many screen sizes with the quick settings panel open, then the cruise speed panel,
// and a check that no open panel sits on the speedometer, the pedals or the look-back button, or over the middle of the screen where the car and the road ahead are.
// Run with the page served on port 8000 (and the old version on 8001).
import { chromium } from 'playwright';
const sizes = [[864, 347, 'your phone, landscape'], [780, 360, 'small phone, landscape'], [915, 412, 'large phone, landscape'], [1280, 800, 'tablet, landscape'],
  [412, 915, 'phone, portrait'], [360, 740, 'small phone, portrait'], [800, 1280, 'tablet, portrait']];
const runs = [['after', 'http://127.0.0.1:8000/index.html', sizes], ['before', 'http://127.0.0.1:8001/index.html', sizes.slice(0, 1)]];
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
let bad = 0;
const check = page => page.evaluate(() => { const R = id => { const e = document.getElementById(id); if (!e) return null; const r = e.getBoundingClientRect(); return r.width && r.height && getComputedStyle(e).display !== 'none' ? r : null; };
  const out = [], W = innerWidth, H = innerHeight, mid = { left: W * .36, right: W * .64, top: H * .56, bottom: H * .9 };
  for (const p of ['roadBar', 'navCard', 'card', 'qs', 'cruiseBox']) { const a = R(p); if (!a) continue;
    for (const o of ['gauge', 'rp', 'lookB', 'sp']) { const b = R(o); if (b && a.right > b.left && a.left < b.right && a.bottom > b.top && a.top < b.bottom) out.push(p + ' covers ' + o); }
    if (a.bottom > H) out.push(p + ' runs off the screen');
    if (p !== 'roadBar' && p !== 'navCard' && a.right > mid.left && a.left < mid.right && a.bottom > mid.top && a.top < mid.bottom) out.push(p + ' covers the middle'); }
  { const l = R('lookB'); if (l) for (const e of document.querySelectorAll('#lp button, #rp button, #sig button')) { const o = e.getBoundingClientRect(); if (o.width && l.right > o.left && l.left < o.right && l.bottom > o.top && l.top < o.bottom) { out.push('look-back button covers ' + (e.getAttribute('aria-label') || e.id)); break; } } }
  { const a = R('btnRow'), g = R('gauge'); if (a && g && a.right > g.left && a.left < g.right && a.bottom > g.top) out.push('gauge covers top buttons'); }
  const cut = []; for (const b of document.querySelectorAll('#qs button i, #cruiseBox b, #bCru')) if (b.offsetParent && b.scrollWidth > b.clientWidth + 1) cut.push(b.textContent);
  return { out, cut }; });
for (const [tag, base, list] of runs) for (const [w, h, label] of list) {
  const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
  const errs = []; page.on('pageerror', e => errs.push(e.message));
  await page.goto(base + '?route=seria-kb&drive=1&muted=1&weather=clear&time=day&car=sedan', { waitUntil: 'load', timeout: 120000 });
  await page.waitForTimeout(12000); await page.waitForFunction(() => { const g = document.getElementById('gauge'); return g && g.getBoundingClientRect().width > 0 && !document.body.classList.contains('ingarage'); }, null, { timeout: 90000 }).catch(() => {}); await page.waitForTimeout(8000);
  await page.evaluate(() => document.getElementById('bQs').click()); await page.waitForTimeout(1200);
  const a = await check(page); await page.screenshot({ path: `hud-${tag}-${w}x${h}-qs.png`, timeout: 120000 }).catch(e => errs.push('picture: ' + e.message));
  await page.evaluate(() => document.getElementById('qCruise').click()); await page.waitForTimeout(1500);
  const b = await check(page); await page.screenshot({ path: `hud-${tag}-${w}x${h}-cruise.png`, timeout: 120000 }).catch(e => errs.push('picture: ' + e.message));
  await page.evaluate(() => document.getElementById('bQs').click()); await page.waitForTimeout(400);
  await page.evaluate(() => document.getElementById('roadBar').click()); await page.waitForTimeout(1500);
  const c = await check(page); await page.screenshot({ path: `hud-${tag}-${w}x${h}-card.png`, timeout: 120000 }).catch(e => errs.push('picture: ' + e.message));
  const all = [...new Set([...a.out, ...b.out, ...c.out])], cut = [...new Set([...a.cut, ...b.cut])];
  console.log(tag, w + 'x' + h, '(' + label + ')', all.length ? 'PROBLEM: ' + all.join(', ') : 'clear', cut.length ? 'cut labels: ' + cut.join(', ') : '', errs.slice(0, 3).join(' | '));
  if (tag === 'after' && all.length) bad++;
  await page.close();
}
await browser.close();
console.log(bad ? 'FAILED: ' + bad + ' screen sizes have a problem' : 'All screen sizes clear');
