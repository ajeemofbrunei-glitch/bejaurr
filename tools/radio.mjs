// Check whether the RTB radio player makes sound, on its own and inside a page on the game's address
import { chromium } from 'playwright';
const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
const ids = [6, 7, 4];
for (const mode of ['direct', 'embed']) for (const id of ids) {
  const page = await browser.newPage({ viewport: { width: 412, height: 300 } });
  const net = [];
  page.on('response', r => { const u = r.url(); if (/glueapi|cloudfront|m3u8|\.ts|\.aac/.test(u)) net.push(r.status() + ' ' + u.slice(0, 140)); });
  page.on('requestfailed', r => net.push('FAIL ' + (r.failure() || {}).errorText + ' ' + r.url().slice(0, 140)));
  page.on('console', m => net.push('console ' + m.type() + ': ' + m.text().slice(0, 200)));
  const src = 'https://rtb-player.glueapi.io/latest/p/' + id + '?skin=title';
  let frame;
  if (mode === 'direct') { await page.goto(src, { waitUntil: 'load', timeout: 60000 }); frame = page.mainFrame(); }
  else {
    const url = 'https://ajeemofbrunei-glitch.github.io/bejaurr/radiotest.html';
    await page.route(url, r => r.fulfill({ contentType: 'text/html', body: '<!doctype html><iframe id="f" style="width:400px;height:96px;border:0" allow="autoplay; encrypted-media" src="' + src + '"></iframe>' }));
    await page.goto(url, { waitUntil: 'load', timeout: 60000 }); await page.waitForTimeout(3000); frame = page.frames().find(f => f.url().includes('rtb-player'));
  }
  await page.waitForTimeout(3000);
  try { await frame.click('.plyr__control--overlaid', { timeout: 5000 }); } catch (e) { try { await frame.click('button[data-plyr=play]', { timeout: 5000 }); } catch (e2) { net.push('click failed ' + e2.message.slice(0, 100)); } }
  await page.waitForTimeout(12000);
  const st = await frame.evaluate(() => { const a = document.querySelector('audio'); return a ? { t: a.currentTime, rs: a.readyState, paused: a.paused, muted: a.muted, vol: a.volume, err: a.error && a.error.code, src: a.currentSrc.slice(0, 80) } : null; }).catch(e => 'eval ' + e.message);
  console.log('RADIO', mode, id, JSON.stringify(st));
  for (const n of net.slice(0, 14)) console.log('   ', n);
  await page.close();
}
await browser.close();
