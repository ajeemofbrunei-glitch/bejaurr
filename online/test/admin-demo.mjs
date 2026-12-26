// Makes the admin page with test numbers, for looking at without the server: node online/test/admin-demo.mjs out.html
import fs from 'fs'; import { AREAS, TRIPS, STORES } from '../src/admin.js';
const here = new URL('../src/admin.html', import.meta.url), demo = (AREAS, TRIPS, STORES) => {
  let s = 7; const rnd = () => (s = s * 16807 % 2147483647) / 2147483647, DAY = 864e5, now0 = Date.now(), days = [];
  const mix = [['free', 'seria', 9], ['tengah', 'seria', 5], ['kb-seria', 'seria', 7], ['seria-kb', 'kb', 4], ['bsbtown', 'bandar', 8], ['kb-bsb', 'bandar', 6], ['bridge-bangar', 'temburong', 5], ['bangartown', 'temburong', 2], ['tutong', 'tutong', 2], ['seria-jer', 'jerudong', 3], ['mcdSeria', 'seria', 3], ['mcdGadong', 'bandar', 2]];
  for (let i = 29; i >= 0; i--) { const players = Math.round((6 + (29 - i) * .7 + rnd() * 8) * (i ? 1 : .6)), d = { day: new Date(now0 + 8 * 3600e3 - i * DAY).toISOString().slice(0, 10), players, opens: Math.round(players * 1.7), drives: 0, errors: 0, trips: {}, areas: {} };
    for (const [t, a, w] of mix) { const n = Math.round(players * w / 26 * (.5 + rnd())); if (n) { d.trips[t] = n; d.areas[a] = (d.areas[a] || 0) + n; d.drives += n; } } days.push(d); }
  let errors = [['The phone stopped the 3D picture (white screen)', 'SM-F956B, Android 15, Chrome 143', '2026-12-26 22:40', 'tutong', 3, 25], ['The game closed by itself while open, maybe out of memory', 'iPhone, iOS 18, Chrome 143', '2026-12-26 22:40', '', 2, 190], ['A file did not load: road-engine.js', 'SM-A546E, Android 14, Samsung Internet 28', '2026-12-27 00:54', 'bandar', 1, 1500]].map(([msg, phone, ver, area, n, m]) => ({ id: msg, msg, phone, ver, area, n, first: now0 - 2 * DAY, last: now0 - m * 60000 }));
  for (const e of errors) { const d = days[e.last > now0 - DAY / 2 ? 29 : 28]; d.errors += e.n; }
  const closed = { areas: [], trips: [] }; let notice = null, out = false;
  return async (op, b) => { await new Promise(r => setTimeout(r, 120)); const now = Date.now();
    if (op === 'login') { out = false; return { ok: true }; } if (op === 'logout') { out = true; return { ok: true }; } if (out) return { error: 'signin' };
    if (op === 'set') { if (b.op === 'fixed') errors = errors.filter(e => e.id !== b.id); else if (b.op === 'notice') notice = b.text ? { id: now, text: b.text, until: b.hours ? now + b.hours * 3600e3 : 0 } : null; else { const k = b.op + 's'; closed[k] = closed[k].filter(x => x !== b.id); if (b.closed) closed[k].push(b.id); } return { ok: true }; }
    return { now, ms: 40, up: { rooms: true, accounts: true }, online: { n: 7, areas: { bandar: 4, seria: 2, temburong: 1 } }, use: { req: .06, dob: .11, sec: .23 }, days, errors, closed: { areas: [...closed.areas], trips: [...closed.trips] }, notice, areas: AREAS, trips: TRIPS, stores: STORES }; };
};
const js = `<script>window.BEJ_DEMO = (${demo})(${[AREAS, TRIPS, STORES].map(o => JSON.stringify(o)).join(', ')});</script>\n`;
const html = fs.readFileSync(here, 'utf8').replace('<title>Bejaurr control room</title>', '<title>Bejaurr control room</title>\n<meta name="claude:search" content="The Bejaurr admin page with test numbers. The owner sees players each day, trips and areas picked, errors and the free daily limit, and tries switches that close areas or trips and a notice to players. A phone page topped by a green Brunei highway sign.">');
const at = html.lastIndexOf('<script>'); fs.writeFileSync(process.argv[2], html.slice(0, at) + js + html.slice(at));
