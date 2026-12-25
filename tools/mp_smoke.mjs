// Two players on one road, each in its own browser (a page in the background stops drawing), against a local online server;
// then a third phone opens player 1's car with the code
import { chromium } from 'playwright';
const base = 'http://127.0.0.1:8000/index.html?mp=http://127.0.0.1:8787&muted=1&weather=clear&time=day';
const ARGS = { args: ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'] };
const open = async (name, at, car) => { const browser = await chromium.launch(ARGS), page = await browser.newPage({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
  const errs = []; page.on('pageerror', e => errs.push(e.message)); page.on('console', m => { if (m.type() === 'error') errs.push(m.text().slice(0, 200)); });
  await page.goto(base + '&at=' + at + '&car=' + car, { waitUntil: 'load', timeout: 120000 });
  try { await page.waitForFunction(() => window.__mp, null, { timeout: 90000 }); } catch (_) { console.log(name, 'game never got to the online part; errors:', errs.slice(0, 6)); }
  await page.waitForTimeout(3000);
  if (name) await page.evaluate(n => { const c = document.getElementById('onlOn'); c.checked = true; c.dispatchEvent(new Event('change')); document.getElementById('onlName').value = n; const g = document.getElementById('onlGrp'); if (g) { g.value = 'kawan'; g.dispatchEvent(new Event('change')); } }, name);
  return { browser, page, errs }; };
const info = async P => P.page.evaluate(() => ({ st: window.__mp.st(), online: !!(window.__mp.ws && window.__mp.ws.readyState === 1), others: [...window.__mp.R.values()].map(r => ({ name: r.name, vis: r.car.grp.visible, at: r.car.grp.position.toArray().map(v => Math.round(v)) })), badge: (document.getElementById('onlBadge') || {}).textContent, log: window.__mp.LOG.slice(-12), pos: [Math.round(window.__S ? 0 : 0)], msg: document.getElementById('onlMsg').textContent }));
const A = await open('Ajeem', '1418,1148,2.786', 'sedan'), B = await open('Hadi', '1413.1,1153.1,2.786', 'hatchback');
await A.page.evaluate(() => { const i = document.getElementById('plIn'); i.value = 'ajm 75'; i.dispatchEvent(new Event('input')); }); await A.page.waitForTimeout(800);
await A.page.evaluate(() => { document.getElementById('garage').dataset.step = '1'; }); await A.page.waitForTimeout(800); await A.page.screenshot({ path: 'shot-mp-news1.png', timeout: 90000 });
await A.page.evaluate(() => document.getElementById('newsB').click()); await A.page.waitForTimeout(800); await A.page.screenshot({ path: 'shot-mp-news2.png', timeout: 90000 });
await A.page.evaluate(() => { document.getElementById('newsX').click(); document.getElementById('garage').dataset.step = '3'; });
await B.page.evaluate(() => document.getElementById('go').click()); await A.page.evaluate(() => document.getElementById('go').click());
// the test machine draws three games in software, so wait until each player sees the other (up to 4 minutes)
for (let t = 0; t < 48; t++) { await A.page.waitForTimeout(5000); const a = await info(A), b = await info(B); if (t % 4 === 0) console.log('wait', t * 5, 's', a.badge, '|', b.badge); if (a.others.some(o => o.vis) && b.others.some(o => o.vis)) { console.log('both see each other after', t * 5, 's'); break; } }
await A.page.waitForTimeout(4000);
const ia = await info(A), ib = await info(B); console.log('A', JSON.stringify(ia)); console.log('B', JSON.stringify(ib)); console.log('A errors', A.errs.slice(0, 5)); console.log('B errors', B.errs.slice(0, 5));
// friends: player 1 adds player 2 by name, player 2 accepts, then they chat
await A.page.evaluate(() => { document.getElementById('frName').value = 'hadi'; document.getElementById('frAddB').click(); }); await A.page.waitForTimeout(3000);
console.log('A after adding:', await A.page.evaluate(() => document.getElementById('onlMsg').textContent));
await B.page.evaluate(() => window.__mp.FR.load()); await B.page.waitForTimeout(3000);
console.log('B request:', await B.page.evaluate(() => document.getElementById('frReqList').innerText.replace(/\n/g, ' | ')));
await B.page.evaluate(() => document.querySelector('#frReqList [data-acc]').click()); await B.page.waitForTimeout(12000);
console.log('A bubbles:', await A.page.evaluate(() => [...window.__mp.R.values()].map(r => r.name + (r.friend ? ' (friend)' : '')).join(', ')));
await A.page.evaluate(() => { const [id] = [...window.__mp.R.keys()]; window.__mp.CHAT.open(id); document.querySelector('#chatQuick button').click(); });
await B.page.waitForTimeout(4000); console.log('B pop-up:', await B.page.evaluate(() => { const t = document.getElementById('chatToast'); return t.hidden ? '(none)' : t.textContent; }));
await B.page.evaluate(() => { document.getElementById('chatToast').click(); const i = document.getElementById('chatIn'); i.value = 'Jom convoy ke KB!'; document.getElementById('chatSend').click(); });
await A.page.waitForTimeout(4000);
console.log('A chat:', await A.page.evaluate(() => [...document.querySelectorAll('#chatLog div')].map(d => d.className + ':' + d.textContent).join(' / ')));
// convoy: player 1 starts one and invites player 2, who joins; a group message reaches player 2; player 1 signals right
await A.page.evaluate(() => window.__mp.FR.open('cv')); await A.page.waitForTimeout(800);
await A.page.evaluate(() => document.querySelector('[data-cvstart]').click()); await A.page.waitForTimeout(3000);
await A.page.evaluate(() => document.querySelector('[data-cvinv]').click()); await A.page.waitForTimeout(3000);
await B.page.evaluate(() => window.__mp.FR.open('cv')); await B.page.waitForTimeout(3000);
console.log('B convoy tab:', await B.page.evaluate(() => document.getElementById('frCv').innerText.replace(/\n/g, ' | ')));
await B.page.evaluate(() => document.querySelector('[data-cvacc]').click()); await B.page.waitForTimeout(3000);
console.log('B in convoy:', await B.page.evaluate(() => document.getElementById('frCv').innerText.replace(/\n/g, ' | ')));
await B.page.screenshot({ path: 'shot-mp-convoy.png', timeout: 90000 }); await B.page.evaluate(() => window.__mp.FR.close());
await A.page.evaluate(() => { window.__mp.FR.close(); window.__mp.CHAT.open('g'); const i = document.getElementById('chatIn'); i.value = 'Convoy jalan ke KB!'; document.getElementById('chatSend').click(); document.getElementById('sigR').click(); });
await B.page.waitForTimeout(5000);
console.log('B convoy pop-up:', await B.page.evaluate(() => { const t = document.getElementById('chatToast'); return t.hidden ? '(none)' : t.textContent; }));
console.log('B sees A plate:', await B.page.evaluate(() => [...window.__mp.R.values()].map(r => r.name + ' plate ' + r.plate + ' meshes ' + (r.car.plates || []).length).join(', ')));
console.log('B sees A signal:', await B.page.evaluate(() => [...window.__mp.R.values()].map(r => r.name + ' sig ' + r.sig).join(', ')));
await B.page.evaluate(() => document.getElementById('chatToast').click()); await B.page.waitForTimeout(1500);
await Promise.all([A.page.screenshot({ path: 'shot-mp-signal1.png', timeout: 90000 }), B.page.screenshot({ path: 'shot-mp-signal2.png', timeout: 90000 })]);
await B.page.evaluate(() => window.__mp.CHAT.close());
// walkie-talkie: both turn it on, player 1 holds the button, player 2 should hear audio and see who's talking
for (const P of [A, B]) { await P.page.evaluate(() => window.__mp.FR.open('cv')); await P.page.waitForTimeout(1500); await P.page.evaluate(() => document.querySelector('[data-cvvoice]').click()); await P.page.waitForTimeout(1500); }
await B.page.screenshot({ path: 'shot-mp-voice-panel.png', timeout: 90000 });
for (const P of [A, B]) await P.page.evaluate(() => window.__mp.FR.close());
let vok = false; for (let t = 0; t < 12; t++) { await A.page.waitForTimeout(3000); const a = await A.page.evaluate(() => window.__mp.VOICE.state()), b = await B.page.evaluate(() => window.__mp.VOICE.state()); console.log('voice', t * 3, 's A:', JSON.stringify(a), '|| B:', JSON.stringify(b)); if (a.peers.some(p => p.st === 'connected') && b.peers.some(p => p.st === 'connected')) { vok = true; break; } }
console.log('voice connected:', vok);
// the backup path: player 1's voice goes through the server in clips, as when phones can't link directly
await A.page.evaluate(() => window.__mp.VOICE.relay(true)); await B.page.evaluate(() => window.__mp.VOICE.relay(true));
await A.page.evaluate(() => window.__mp.VOICE.talk(true)); await A.page.waitForTimeout(5000); await A.page.evaluate(() => window.__mp.VOICE.talk(false)); await B.page.waitForTimeout(4000);
console.log('relay clips: A sent', JSON.stringify(await A.page.evaluate(() => window.__mp.VOICE.relayStats())), 'B got', JSON.stringify(await B.page.evaluate(() => window.__mp.VOICE.relayStats())));
await A.page.evaluate(() => window.__mp.VOICE.relay(false)); await B.page.evaluate(() => window.__mp.VOICE.relay(false));
const bName = await B.page.evaluate(() => window.__mp.st().name), aName = await A.page.evaluate(() => window.__mp.st().name);
const rx0 = await B.page.evaluate(n => window.__mp.VOICE.stats(n), aName);
await A.page.evaluate(() => window.__mp.VOICE.talk(true)); await B.page.waitForTimeout(4000);
const rx1 = await B.page.evaluate(n => window.__mp.VOICE.stats(n), aName);
console.log('B hears A: bytes', rx0, '->', rx1, '| banner:', await B.page.evaluate(() => document.getElementById('talkWho').hidden ? '(none)' : document.getElementById('talkWho').textContent));
await Promise.all([A.page.screenshot({ path: 'shot-mp-voice1.png', timeout: 90000 }), B.page.screenshot({ path: 'shot-mp-voice2.png', timeout: 90000 })]);
await A.page.evaluate(() => window.__mp.VOICE.talk(false));
await A.page.evaluate(() => { document.getElementById('sigH').click(); }); await A.page.waitForTimeout(600); await A.page.screenshot({ path: 'shot-mp-hazard.png', timeout: 90000 }); await A.page.evaluate(() => document.getElementById('sigH').click()); await B.page.waitForTimeout(2500);
console.log('after release banner:', await B.page.evaluate(() => document.getElementById('talkWho').hidden ? '(none)' : document.getElementById('talkWho').textContent), '| B talk button shown:', await B.page.evaluate(() => !document.getElementById('talk').hidden), bName);
// the Names button: player 2 hides the name bubbles on their screen, then shows them again
await B.page.evaluate(() => { document.getElementById('bQs').click(); }); await B.page.waitForTimeout(600); await B.page.evaluate(() => document.getElementById('qNames').click()); await B.page.waitForTimeout(800);
console.log('names hidden: B labels visible', await B.page.evaluate(() => [...window.__mp.R.values()].map(r => r.car.nameLb && r.car.nameLb.visible).join(',')), '| button', await B.page.evaluate(() => document.getElementById('qNamesT').textContent));
await B.page.screenshot({ path: 'shot-mp-names-off.png', timeout: 90000 });
await B.page.evaluate(() => { document.getElementById('qNames').click(); document.getElementById('bQs').click(); }); await B.page.waitForTimeout(800);
console.log('names shown again:', await B.page.evaluate(() => [...window.__mp.R.values()].map(r => r.car.nameLb && r.car.nameLb.visible).join(',')));
const near = P => P.page.evaluate(() => [...window.__mp.R.values()].filter(r => r.near).map(r => r.name).join(',') + ' | ' + document.getElementById('onlBadge').textContent);
console.log('just before pictures: A sees', await near(A), '; B sees', await near(B));
await Promise.all([A.page.screenshot({ path: 'shot-mp-player1.png', timeout: 90000 }), B.page.screenshot({ path: 'shot-mp-player2.png', timeout: 90000 })]);
await A.page.waitForTimeout(8000); console.log('after pictures: A sees', await near(A), '; B sees', await near(B));
// a player who goes quiet for over 10 s (phone busy, app switched) is hidden, then shown again when they come back
await A.page.evaluate(() => { window.__mp.ws.__send = window.__mp.ws.send; window.__mp.ws.send = () => {}; }); await A.page.waitForTimeout(14000);
console.log('A quiet for 14 s: B sees', await near(B));
await A.page.evaluate(() => { window.__mp.ws.send = window.__mp.ws.__send; }); await A.page.waitForTimeout(8000);
console.log('A back: B sees', await near(B));
await B.page.evaluate(() => { window.__mp.CHAT.close(); window.__mp.FR.open('list'); }); await B.page.waitForTimeout(5000);
await B.page.screenshot({ path: 'shot-mp-friends.png', timeout: 90000 });
await A.page.evaluate(() => window.__mp.FR.open('add')); await A.page.waitForTimeout(1500); await A.page.screenshot({ path: 'shot-mp-friends-add.png', timeout: 90000 }); await A.page.evaluate(() => window.__mp.FR.close());
console.log('B friends list:', await B.page.evaluate(() => document.getElementById('frList').innerText.replace(/\n/g, ' | ')));
// drive player 1 away first, so joining really moves player 2
await B.page.evaluate(() => { const j = document.querySelector('#frList [data-join]'); if (j) j.click(); }); await B.page.waitForTimeout(12000);
console.log('A sees B after Join:', await A.page.evaluate(() => [...window.__mp.R.values()].map(r => r.name + ' at ' + r.car.grp.position.toArray().map(v => Math.round(v)).join(',')).join('; ')));
await Promise.all([A.page.screenshot({ path: 'shot-mp-join1.png', timeout: 90000 }), B.page.screenshot({ path: 'shot-mp-join2.png', timeout: 90000 })]);
// every car with every paint on player 1's own phone, then player 2 should see the car and paint player 1 picked
const carList = await A.page.evaluate(() => [...document.querySelectorAll('#cars [data-car]')].map(b => +b.dataset.car));
for (const k of carList) { await A.page.evaluate(k => document.querySelector('#cars [data-car="' + k + '"]').click(), k);
  for (let t = 0; t < 60; t++) { if (await A.page.evaluate(() => window.__me().loaded)) break; await A.page.waitForTimeout(1000); }
  const res = []; for (const c of [0, 2, 4, 6]) { await A.page.evaluate(c => document.querySelector('#cols [data-col="' + c + '"]').click(), c); await A.page.waitForTimeout(300); const me = await A.page.evaluate(() => window.__me()); res.push(c + ':' + JSON.stringify(me.paint)); }
  console.log('paint', k, await A.page.evaluate(() => window.__me().name), res.join(' ')); }
console.log('A errors after the cars', A.errs.slice(-6));
const pick = await A.page.evaluate(() => { const b = [...document.querySelectorAll('#cars [data-car]')].find(b => /Lowrider/.test(b.textContent)) || document.querySelector('#cars [data-car]'); b.click(); document.querySelector('#cols [data-col="4"]').click(); return window.__me(); });
console.log('A picked', JSON.stringify(pick));
for (let t = 0; t < 40; t++) { await B.page.waitForTimeout(1500); const seen = await B.page.evaluate(() => [...window.__mp.R.values()].map(r => ({ name: r.name, k: r.k, col: r.col, model: r.model, paint: window.__paintOf(r.car.grp) }))); if (t % 5 === 0 || seen.some(r => r.k === pick.car && r.model)) console.log('B sees', JSON.stringify(seen)); if (seen.some(r => r.k === pick.car && r.model)) break; }
await B.page.waitForTimeout(2000); await B.page.screenshot({ path: 'shot-mp-remote-car.png', timeout: 90000 });
await B.browser.close();
await A.page.waitForTimeout(13000); console.log('A after player 2 left', JSON.stringify(await info(A)));
await A.browser.close();
const C = await open(null, '1418,1148,2.786', 'compact');
const r = await C.page.evaluate(async code => { const c = document.getElementById('onlOn'); c.checked = true; c.dispatchEvent(new Event('change')); document.getElementById('onlIn').value = code; document.getElementById('onlOpen').click(); await new Promise(z => setTimeout(z, 3000)); return { name: document.getElementById('onlName').value, msg: document.getElementById('onlMsg').textContent }; }, ia.st.code);
console.log('C opened with code', JSON.stringify(r)); await C.page.screenshot({ path: 'shot-mp-code.png', timeout: 90000 }); await C.browser.close();
// the car and route pickers, on a phone held upright and on a wide screen
{ const P = await open('', '1418,1148,2.786', 'hatchback');
  for (const [w, h, tag] of [[412, 915, 'tall'], [1000, 460, 'wide']]) { await P.page.setViewportSize({ width: w, height: h }); await P.page.evaluate(() => { document.getElementById('garage').dataset.step = '1'; }); await P.page.waitForTimeout(1500); await P.page.screenshot({ path: `shot-mp-loading-${tag}.png`, timeout: 90000 }); }
  for (const [w, h, tag] of [[412, 915, 'tall'], [920, 1000, 'unfolded']]) { await P.page.setViewportSize({ width: w, height: h });
    await P.page.evaluate(() => { if (!document.body.classList.contains('ingarage')) document.getElementById('bCar').click(); else document.getElementById('garage').dataset.step = '2'; }); await P.page.waitForTimeout(4000); await P.page.screenshot({ path: `shot-mp-pick-car-${tag}.png`, timeout: 90000 });
    await P.page.evaluate(() => { document.getElementById('next2').click(); const b = document.querySelector('[data-route="kb-jer"]'); if (b) b.click(); }); await P.page.waitForTimeout(6000); await P.page.screenshot({ path: `shot-mp-pick-route-${tag}.png`, timeout: 90000 }); }
  await P.page.setViewportSize({ width: 920, height: 1000 }); await P.page.evaluate(() => { document.getElementById('garage').dataset.step = '2'; const i = document.getElementById('plIn'); i.value = 'BJR 1'; i.dispatchEvent(new Event('input')); }); await P.page.waitForTimeout(2500); await P.page.screenshot({ path: 'shot-mp-plate-picker.png', timeout: 90000 });
  // landscape driving with a friend button, and pinch zoom close to the plate
  await P.page.setViewportSize({ width: 1000, height: 460 }); await P.page.evaluate(() => { document.getElementById('go').click(); }); await P.page.waitForTimeout(4000);
  await P.page.evaluate(() => { const b = document.getElementById('frBtn'); if (b) b.hidden = false; }); await P.page.screenshot({ path: 'shot-mp-landscape.png', timeout: 90000 });
  for (const [w, h, tag] of [[915, 412, 'folded'], [1000, 920, 'unfolded']]) { await P.page.setViewportSize({ width: w, height: h }); await P.page.waitForTimeout(1500); await P.page.screenshot({ path: `shot-mp-land-${tag}.png`, timeout: 90000 }); console.log('signals', tag, await P.page.evaluate(() => ['sigL', 'sigH', 'sigR'].map(id => { const r = document.getElementById(id).getBoundingClientRect(); return Math.round(r.left + r.width / 2); }).join(',') + ' | pad ' + ['#lp .sl', '#lp .wheelB', '#lp .sr'].map(q => { const r = document.querySelector(q).getBoundingClientRect(); return Math.round(r.left + r.width / 2); }).join(','))); }
  await P.page.evaluate(() => { const c = document.getElementById('c'), ev = (t, id, x, y) => c.dispatchEvent(new PointerEvent(t, { pointerId: id, clientX: x, clientY: y, bubbles: true, isPrimary: id === 1 })); ev('pointerdown', 1, 400, 230); ev('pointerdown', 2, 600, 230); ev('pointermove', 1, 200, 230); ev('pointermove', 2, 800, 230); ev('pointerup', 1, 200, 230); ev('pointerup', 2, 800, 230); }); await P.page.waitForTimeout(2500);
  await P.page.screenshot({ path: 'shot-mp-zoom.png', timeout: 90000 });
  console.log('picker errors', P.errs.slice(0, 4)); await P.browser.close(); }
