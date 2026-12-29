// Bejaurr online: the parts that do not depend on Cloudflare, so a plain Node test server can run the same rules.
export const ZONES = [[-1e9, 12000], [12000, 34000], [34000, 56000], [56000, 1e9]]; // Kuala Belait and Seria, Seria to Tutong, Tutong to Jerudong, Jerudong and Bandar
export const ROOM_MAX = 24, SEND_MAX = 12, NEAR_M = 2500;
export const zoneOf = x => Math.max(0, ZONES.findIndex(([a, b]) => x >= a && x < b));
const BADW = 'fuck|shit|bitch|cunt|dick|pussy|nigg|babi|pukima|puki|bodoh|sial|lanchau|pantat|kontol|anjing';
const BAD = /(fuck|shit|bitch|cunt|dick|pussy|nigg|babi|pukima|puki|bodoh|sial|lanchau|pantat|kontol|anjing)/i;
export function cleanName(n) {
  n = String(n || '').replace(/\s+/g, ' ').trim();
  if (!/^[A-Za-z0-9 _.-]{3,16}$/.test(n)) return null;
  if (BAD.test(n.replace(/[^A-Za-z]/g, ''))) return null;
  return n;
}
export const cleanCar = (k, col) => ({ car: Number.isInteger(k) && k >= 0 && k < 64 ? k : 0, col: Number.isInteger(col) && col >= 0 && col < 64 ? col : 0 });
// a car a player made from a photo: one short line of numbers and colours in a fixed shape (mine.js writes it). Anything else is dropped, so it can't carry words or links
export const cleanOwn = v => typeof v === 'string' && /^\d\.[0-9a-f]{6}\.[0-2]\.([0-9a-f]{6}|-)\.\d\d\.[0-9a-f]{6}\.[01]\.\d{1,3}\.\d{3}\.\d{3}\.\d{3}$/.test(v) ? v : '';
// one player's messages: a bucket of 20 a second; a player who floods far past it is dropped
export function makeLimiter() { return { tokens: 20, last: Date.now(), over: 0 }; }
export function allow(L) {
  const now = Date.now(); L.tokens = Math.min(20, L.tokens + (now - L.last) / 1000 * 20); L.last = now;
  if (L.tokens >= 1) { L.tokens -= 1; L.over = Math.max(0, L.over - .05); return 'ok'; }
  L.over += 1; return L.over > 60 ? 'kick' : 'drop';
}
// a move is believed if it is no faster than about 300 km/h since the last one; bigger jumps (a teleport to a place) only every 3 s
export function believable(prev, p, now) {
  if (![p.x, p.y, p.h, p.v].every(Number.isFinite) || Math.abs(p.x) > 2e5 || Math.abs(p.y) > 2e5 || Math.abs(p.v) > 90) return false;
  if (!prev) return true;
  const dt = Math.max(.05, (now - prev.t) / 1000), d = Math.hypot(p.x - prev.x, p.y - prev.y);
  if (d <= 85 * dt + 5) return true;
  return now - (prev.jump || 0) > 3000 ? 'jump' : false;
}
// the cars each player hears about: the 12 nearest within 2.5 km, worked out again every 2 s, and sooner for somebody new
export function nearest(me, others) {
  return others.filter(o => o.id !== me.id && o.p && Math.hypot(o.p.x - me.p.x, o.p.y - me.p.y) < NEAR_M)
    .sort((a, b) => Math.hypot(a.p.x - me.p.x, a.p.y - me.p.y) - Math.hypot(b.p.x - me.p.x, b.p.y - me.p.y)).slice(0, SEND_MAX).map(o => o.id);
}
// how often a player's game needs to tell its place. i: at least every so many milliseconds. e: sooner when the car is more than so many metres from where the others work it out to be (0: no need).
// A car is drawn within 1,500 m, so a car further off only has to be heard again before the two could meet, both at FAST, the most that believable() lets through.
export const REST = 20500, SEEN_M = 1600, FAST = 85, OLD = { i: 100, e: 0 };
const EVERY = [500, 1000, 2000, 4000, 7000, 10000, 14000, REST], CLOSE = [.15, .3, .6, 1.2, 2.4];
const under = (L, v) => { let r = L[0]; for (const x of L) if (x <= v) r = x; return r; };
// silent: a paused game, or a phone without a signal. Nobody sees its car, and it asks again with its next message
const silent = (o, now) => now - o.p.t > Math.max(4000, (o.pc || OLD).i) + 3000;
export function paceFor(me, o, now) { // what one other player, o, asks of me
  if (!o.p || !me.p || silent(o, now)) return { i: REST, e: 0 };
  const gap = Math.hypot(o.p.x - me.p.x, o.p.y - me.p.y) - FAST * (now - o.p.t + now - me.p.t) / 1000; // the nearest the two can be by now
  if (gap > SEEN_M) return { i: under(EVERY, (gap - SEEN_M) / (2 * FAST) * 1000), e: 0 };
  return !o.nw && gap < 400 ? OLD : { i: 1000, e: under(CLOSE, gap / 400) }; // a game from before this draws cars from many messages a second, so it still gets them
}
export const both = (a, b) => { const i = Math.min(a.i, b.i); return { i, e: i <= OLD.i ? 0 : a.e && b.e ? Math.min(a.e, b.e) : a.e || b.e }; };
// who is online, for friends. A game is heard from at least every REST. After HEARD_MS without a word it counts as away, and after AWAY_MS as offline. Someone whose line closed is offline after LEFT_MS, unless they came back.
// FRONT_MS: a game on the front page asks for its friends every 20 s
export const HEARD_MS = 70000, AWAY_MS = 600000, LEFT_MS = 12000, FRONT_MS = 50000;
// private codes: AAAA-BBBBBBBBBBBB. The first part finds the account, the second is checked against a salted hash
const ABC = '23456789ABCDEFGHJKLMNPQRSTUVWXYZ';
export function newCode(rand) { const b = rand(16); let s = ''; for (let i = 0; i < 16; i++) s += ABC[b[i] % 32]; return s.slice(0, 4) + '-' + s.slice(4); }
export function splitCode(c) { const m = /^([2-9A-HJ-NP-Z]{4})-([2-9A-HJ-NP-Z]{12})$/.exec(String(c || '').toUpperCase().trim()); return m ? { id: m[1], secret: m[2] } : null; }
export async function hashSecret(subtle, salt, secret) { const d = await subtle.digest('SHA-256', new TextEncoder().encode(salt + ':' + secret)); return [...new Uint8Array(d)].map(b => b.toString(16).padStart(2, '0')).join(''); }
// chat: one line of up to 120 characters, rude words hidden with stars
const BADG = new RegExp(BADW, 'gi');
export function cleanChat(t) { t = String(t || '').replace(/[\u0000-\u001f\u007f]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, 120); return t ? t.replace(BADG, m => '*'.repeat(m.length)) : null; }
// friends code: players who typed the same code can chat; others only see each other's cars and names
export const cleanGroup = g => { g = String(g || '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 12); return g.length >= 4 ? g : ''; };
// horns: h is one of these, or '' when it is let go. Anything else is dropped. One for game money that isn't among the player's own (mine, from hornsOf) goes on as the plain one
export const HORN_M = 600, HORNS = { free: ['std'], paid: ['classic', 'cruiser', 'bulb', 'kapcai', 'lorry', 'gmelody', 'gtelolet', 'gcuca'] };
export const hornOf = (h, mine) => h === '' || HORNS.free.includes(h) ? h : HORNS.paid.includes(h) ? String(mine || '').split('.').includes(h) ? h : 'std' : null;
