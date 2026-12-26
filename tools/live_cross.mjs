// Live check: drive a whole Temburong Bridge trip on the live game on auto, end to end, and watch the far end of the bridge.
import { chromium } from 'playwright';
const rt = process.argv[2] || 'bridge-bangar', MIN = +(process.argv[3] || 45);
const L = 'https://ajeemofbrunei-glitch.github.io/bejaurr/index.html?muted=1&weather=clear&time=day&packs=all&v=' + Date.now();
const br = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] }); const pg = await br.newPage({ viewport: { width: 412, height: 915 } });
const errs = []; pg.on('pageerror', e => errs.push(String(e.message).slice(0, 160)));
await pg.goto(L + '&route=' + rt + '&drive=1&auto=1', { waitUntil: 'load', timeout: 180000 });
const t0 = Date.now(); let last = null, shotEnd = false, maxV = 0, accidents = [], done = false, endSeen = false;
while (Date.now() - t0 < MIN * 60000) {
  await pg.waitForTimeout(15000);
  const s = await pg.evaluate(() => { let d = {}; try { d = window.__apDbg ? window.__apDbg() : {}; } catch (_) { d = { pos: [Math.round(window.__S ? window.__S.x : 0), 0] }; } const acc = document.getElementById('acc'); return { ...d, road: document.getElementById('rname') && document.getElementById('rname').textContent, nav: document.getElementById('navName') && document.getElementById('navName').textContent, acc: acc && acc.classList.contains('show') ? document.getElementById('accT').textContent : '', auto: document.body.innerText.includes('AUTO') }; });
  const min = ((Date.now() - t0) / 60000).toFixed(1); maxV = Math.max(maxV, s.v || 0);
  console.log(min, 'min', JSON.stringify(s.pos), (s.v || 0) + ' km/h', '|', s.road, '|', s.nav, s.acc ? '| ACCIDENT: ' + s.acc : '');
  if (s.acc && !accidents.includes(s.acc)) accidents.push(s.acc);
  const [x, y] = s.pos || [0, 0];
  if (!shotEnd && ((rt === 'bridge-bangar' && x > 94200) || (rt === 'bangar-bridge' && x < 77700 && y < -35200 && min > 3))) { shotEnd = true; await pg.screenshot({ path: 'shot-cross-' + rt + '-end.png' }); }
  if (rt === 'bridge-bangar' && x > 94650 && y > -17000) endSeen = true; if (rt === 'bangar-bridge' && x < 77460 && y < -35440) endSeen = true;
  if (/reached|Parked/i.test(await pg.evaluate(() => document.body.innerText))) { done = true; console.log('arrived at', min, 'min'); await pg.screenshot({ path: 'shot-cross-' + rt + '-done.png' }); break; }
  if (last && Math.hypot(x - last[0], y - last[1]) < 3 && min > 2) { console.log('car not moving'); }
  last = [x, y];
}
console.log('RESULT', rt, JSON.stringify({ crossedBridgeEnd: endSeen, arrived: done, accidents, maxKmh: maxV, errors: errs.slice(0, 4) }));
await br.close();
