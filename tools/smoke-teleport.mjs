// Test branch only: who sees the Teleport buttons, on main (old, port 8001) and with the fix (new, port 8000). The account server is stood in for here; the live one is never asked.
import { chromium } from 'playwright'; import fs from 'fs';
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const IDS = ['qTele', 'tBtn', 'bTele'], out = {};
for (const [ver, port] of [['new', 8000]]) for (const [who, name, boss] of [['owner', 'Ajeem', true]]) {
  if (ver === 'old' && (who === 'samename' || who === 'noname')) continue;
  const page = await browser.newPage({ viewport: { width: 412, height: 915 }, isMobile: true, hasTouch: true }), errs = [], asked = [];
  page.on('pageerror', e => errs.push(e.message));
  await page.route('http://127.0.0.1:8787/**', r => { const op = r.request().url().split('/').pop(); asked.push(op); if (op === 'rewards') return r.fulfill({ status: 200, headers: { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*' }, contentType: 'application/json', body: JSON.stringify({ money: 0, have: [], stores: [], truck: false, day: 1, open: [], paid: [], ...(boss ? { boss: true } : {}) }) }); return r.abort(); });
  if (name) await page.addInitScript(n => { localStorage.setItem('bejaurr.online', JSON.stringify({ code: 'TEST-TEST-TEST', name: n })); }, name);
  const R = out[ver + ' ' + who] = {};
  try {
    await page.goto(`http://127.0.0.1:${port}/index.html?at=-1793,2237,-0.31&time=day&muted=1&weather=clear&car=sedan&mp=http://127.0.0.1:8787`, { waitUntil: 'load', timeout: 120000 });
    await page.waitForFunction(() => !!window.__roads3 && !document.getElementById('go').disabled, null, { timeout: 150000 });
    await page.evaluate(() => document.getElementById('go').click()); await page.waitForTimeout(15000);
    const seen = () => page.evaluate(ids => { const q = document.getElementById('qs'), s = document.getElementById('sheet'), was = [q.className, s.className]; q.classList.add('show'); s.classList.add('show', 'on', 'open'); const r = Object.fromEntries(ids.map(i => { const e = document.getElementById(i); return [i, { hidden: e.hidden, shown: getComputedStyle(e).display !== 'none' }]; })); [q.className, s.className] = was; return r; }, IDS);
    R.seen = await seen();
    await page.evaluate(() => { document.getElementById('sheet').classList.remove('show', 'on', 'open'); if (!document.getElementById('qs').classList.contains('show')) document.getElementById('bQs').click(); }); await page.waitForTimeout(800);
    R.row = await page.evaluate(() => [...document.querySelectorAll('#qs button')].map(b => { const r = b.getBoundingClientRect(); return [b.id, Math.round(r.width * 10) / 10, Math.round(r.height)]; }));
    await page.screenshot({ path: `shots/tele-${ver}-${who}.png` });
    if (who === 'owner' && ver === 'new') for (const id of IDS) {
      const o = R['press ' + id] = {}; await page.evaluate(i => document.getElementById(i).click(), id);
      await page.waitForFunction(() => { const e = document.getElementById('tpS'); return e && !e.hidden; }, null, { timeout: 30000 }).then(() => o.opened = true, () => o.opened = false);
      await page.waitForTimeout(1500); if (id === 'qTele') await page.screenshot({ path: 'shots/tele-open.png' });
      Object.assign(o, await page.evaluate(k => { const b = [...document.querySelectorAll('#tpL button')], n = b[Math.min(b.length - 1, 2 + k * 3)]; const o_road = (document.getElementById('rname') || {}).textContent; window.__said = []; new MutationObserver(() => { const m = document.body.innerText.match(/(You are at|No road near)[^\n]*/); if (m && !window.__said.includes(m[0])) window.__said.push(m[0]); }).observe(document.body, { subtree: true, childList: true, characterData: true, attributes: true }); const from = o_road; if (n) n.click(); return { from, rows: b.length, place: n && n.textContent }; }, IDS.indexOf(id)));
      await page.waitForTimeout(9000); Object.assign(o, await page.evaluate(() => ({ said: window.__said, road: (document.getElementById('rname') || {}).textContent }))); await page.screenshot({ path: `shots/tele-jump-${id}.png` });
      await page.waitForTimeout(1500);
    }
    if (who !== 'owner') { await page.evaluate(() => document.getElementById('qTele').click()); await page.waitForTimeout(2500); R.opens = await page.evaluate(() => { const e = document.getElementById('tpS'); return !!e && !e.hidden; }); }
  } catch (e) { R.failed = e.message.slice(0, 300); await page.screenshot({ path: `shots/tele-${ver}-${who}-failed.png` }).catch(() => {}); }
  R.asked = [...new Set(asked)]; R.errors = errs.slice(0, 5); console.log(ver, who, JSON.stringify(R)); fs.writeFileSync('shots/teleport.json', JSON.stringify(out, null, 1)); await page.close();
}
await browser.close();
