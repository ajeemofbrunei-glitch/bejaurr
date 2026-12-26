// Pictures of the driving screen on phone-sized landscape screens with the quick settings and cruise speed panels open,
// and a check that no open panel sits on the speedometer, the pedals or the look-back button. Run with the page served on port 8000 (and the old version on 8001).
import { chromium } from 'playwright';
const sizes = [[864, 347], [864, 392], [780, 360], [915, 412]];
const sites = [['after', 'http://127.0.0.1:8000/index.html'], ['before', 'http://127.0.0.1:8001/index.html']];
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
let bad = 0;
for (const [tag, base] of sites) for (const [w, h] of sizes) {
  const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
  const errs = []; page.on('pageerror', e => errs.push(e.message));
  await page.goto(base + '?drive=1&muted=1&weather=clear&time=day&car=sedan', { waitUntil: 'load', timeout: 120000 });
  await page.waitForTimeout(12000);
  await page.evaluate(() => { const b = document.getElementById('go'); if (b) b.click(); });
  await page.waitForTimeout(6000);
  await page.evaluate(() => document.getElementById('bQs').click()); await page.waitForTimeout(600);
  await page.evaluate(() => document.getElementById('qCruise').click()); await page.waitForTimeout(2500);
  const rep = await page.evaluate(() => { const R = id => { const e = document.getElementById(id); if (!e) return null; const r = e.getBoundingClientRect(); return r.width && r.height ? r : null; };
    const out = []; for (const p of ['roadBar', 'qs', 'cruiseBox']) for (const o of ['gauge', 'rp', 'lookB', 'sp']) { const a = R(p), b = R(o); if (a && b && a.right > b.left && a.left < b.right && a.bottom > b.top && a.top < b.bottom) out.push(p + ' covers ' + o); }
    { const a = R('btnRow'), g = R('gauge'); if (a && g && a.right > g.left && a.bottom > g.top) out.push('gauge covers top buttons'); }
    for (const p of ['qs', 'cruiseBox']) { const a = R(p); if (a && a.bottom > innerHeight) out.push(p + ' runs off the screen'); }
    const cut = []; for (const b of document.querySelectorAll('#qs button i, #cruiseBox b, #bCru')) if (b.scrollWidth > b.clientWidth + 1) cut.push(b.textContent); return { out, cut }; });
  const name = `hud-${tag}-${w}x${h}.png`; await page.screenshot({ path: name });
  console.log(tag, w + 'x' + h, rep.out.length ? 'OVERLAP: ' + rep.out.join(', ') : 'no overlap', rep.cut.length ? 'cut labels: ' + rep.cut.join(', ') : '', errs.slice(0, 3).join(' | '));
  if (tag === 'after' && rep.out.length) bad++;
  await page.close();
}
await browser.close();
console.log(bad ? 'FAILED: ' + bad + ' screen sizes still overlap' : 'All fixed screen sizes clear');
