// Checks how often the server asks each game for its place, against a local server, never the live one: the same set-up as rewards-api.mjs, then  node online/test/moves-api.mjs [http://127.0.0.1:8787]
import { paceFor, both, REST, OLD } from '../src/core.js';
const B = process.argv[2] || 'http://127.0.0.1:8787'; let bad = 0; const ok = (n, c, x) => { console.log(c ? 'ok  ' : 'FAIL', n, c ? '' : JSON.stringify(x)); if (!c) bad++; }, wait = ms => new Promise(r => setTimeout(r, ms));
// the rule by itself: two cars at a distance d, both heard from just now
const t = 1e6, car = (x, o = {}) => ({ p: { x, y: 0, t }, nw: true, ...o }), at = (d, o) => paceFor(car(0), car(d, o), t);
ok('far away: rests', at(9000).i === REST && !at(9000).e, at(9000)); ok('out of sight, further is never more often', [1700, 2000, 2600, 3500, 5000, 9000].every((d, i, L) => !i || at(d).i >= at(L[i - 1]).i));
for (const d of [1700, 2000, 2600, 3500, 5000]) { const i = at(d).i; ok('from ' + d + ' m, two of the fastest are heard again before they are in sight', i <= 500 || d - 2 * 85 * i / 1000 >= 1500, i); }
ok('close by: only when the car is not where the others draw it', at(30).i === 1000 && at(30).e === .15 && at(1200).e > 1, [at(30), at(1200)]);
ok('a game from before this, close by, still gets 10 a second', at(200, { nw: false }).i === OLD.i && at(900, { nw: false }).i === 1000); ok('a paused game keeps nobody busy', paceFor(car(0), { p: { x: 10, y: 0, t: t - 60e3 }, nw: true, pc: { i: 1000, e: .15 } }, t).i === REST);
ok('the closest one decides', JSON.stringify([both(at(30), at(9000)), both(at(9000), OLD)]) === JSON.stringify([{ i: 1000, e: .15 }, { i: 100, e: 0 }]), both(at(9000), OLD));
// with real lines
const post = async (op, b) => (await fetch(B + '/account/' + op, { method: 'POST', body: JSON.stringify(b) })).json();
const join = async (x, r) => { const a = await post('new', { name: 'Mov' + Math.random().toString(36).slice(2, 9), car: 1, col: 2 }), w = new WebSocket(B.replace('http', 'ws') + '/ws?x=60000'), got = []; w.onmessage = e => got.push(JSON.parse(e.data)); await new Promise((y, n) => { w.onopen = y; w.onerror = n; }); w.send(JSON.stringify({ t: 'hi', ...(r ? { r } : {}), code: a.code, car: 1, col: 2, plate: '' })); await wait(300); const o = { a, w, got, of: t => got.filter(m => m.t === t), move: async (x, more = {}) => { w.send(JSON.stringify({ t: 'p', x, y: 0, h: 0, v: 0, ...more })); await wait(150); } }; await o.move(x); return o; };
const a = await join(57000, 1); ok('alone: the game may rest', a.of('r').at(-1)?.i === REST, a.of('r'));
const b = await join(66000, 1); ok('9 km away: both rest', a.of('r').at(-1).i === REST && b.of('r').at(-1)?.i === REST); const n = a.of('p').length;
await b.move(57040); ok('it jumps next to the first: both are told to speak up, and the first one hears it', a.of('r').at(-1).i === 1000 && b.of('r').at(-1).i === 1000 && a.of('p').length > n, [a.of('r'), b.of('r')]);
await a.move(57000, { k: 12345, w: .1, a: 2, s: 1 }); let p = b.of('p').at(-1); ok('turning, speeding up and the signal are passed on', p && p.k === 12345 && p.w === .1 && p.a === 2 && p.s === 1, p); await a.move(57000, { k: 'x', w: 1e9, a: null }); p = b.of('p').at(-1); ok('nonsense is left out', p && !('k' in p) && !('w' in p) && !('a' in p), p);
await b.move(66000); ok('a second jump at once is refused, and the game is asked to try again soon', b.of('r').at(-1).i <= 1000, b.of('r').at(-1));
const c = await join(57020, 0); await a.move(57001); ok('a game from before this is asked for nothing, and the others send it 10 a second', !c.of('r').length && a.of('r').at(-1).i === 100 && c.of('p').length > 0, a.of('r').at(-1));
c.w.close(); await wait(200); await a.move(57002); ok('and once it has gone, they need not any more', a.of('r').at(-1).i === 1000, a.of('r').at(-1));
const f = await post('friends', { code: a.a.code }); ok('an empty friends list still comes whole', Array.isArray(f.friends) && !f.friends.length && Array.isArray(f.incoming) && f.convoy === null, f);
console.log(bad ? bad + ' FAILED' : 'all fine'); process.exit(bad ? 1 : 0);
