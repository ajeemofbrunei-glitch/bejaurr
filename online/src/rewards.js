// The rewards for the truck deliveries: game money, which stores were done on which day, and what was bought with it. Kept with the player's account.
// Game money is earned by driving. It has nothing to do with BND or with orders.js: it can't be bought or changed into real money.
// A player can give some of it to a friend, a pembarian (GIFT below). That makes no new money: what one gets, the other has given.
// The one other way: the game's owner can fill the money of their own player on the admin page (fill below), to try everything. Nothing in the game or at /account/ can do that.
// The days are Brunei's (UTC+8), by the server's clock, so the date on a phone doesn't matter.
export const PLAN = [['mcdKB'], ['mcdSeria'], ['mcdGadong'], ['mcdJer'], ['mcdTilong'], ['mcdAirport', 'mcdLambak'], []]; // Monday to Sunday; Sunday is for one store missed that week
export const PAY = { mcdKB: 150, mcdSeria: 100, mcdGadong: 30, mcdJer: 15, mcdTilong: 35, mcdAirport: 30, mcdLambak: 30 }, SHARE = [0, .5, .75, 1]; // for one, two and three stars
// what can be bought: the plate, each paint design of styles.js by its name there, from rfive on the car parts of mods.js, and from kapcai on the horns (horns.js; owner, 29 December 2026: "Just make it cheap $5 -$40, open only for standard"). A design that is not in this list can't be bought
export const PRICE = { plate: 900, stripes: 100, ombak: 100, kotak: 100, kilat: 100, api: 100, race: 200, carbon: 200, belukar: 200, rimba: 200, harimau: 200, songket: 300, senja: 300, batik: 300, simpur: 300, galaksi: 300, rfive: 100, rsteel: 100, rmulti: 150, rmesh: 150, rmag: 150, rsix: 150, rturbo: 200, rdish: 200, rwire: 200, rbead: 200, rgold: 300, rwireg: 300, slip: 100, sduck: 150, sroof: 150, sbar: 200, swing: 250, sgt: 400, tblue: 200, tpurple: 200, hslight: 100, hlow: 200, hlift: 300, fkit: 150, kkit: 100, bkit: 150, fbar: 150, kstep: 100, brear: 150, kapcai: 5, bulb: 10, classic: 15, cruiser: 20, lorry: 25, gmelody: 30, gtelolet: 35, gcuca: 40 };
// a whole body kit, for less than its three parts: what it gives, and the most it costs. Someone who has some of it already pays only for the rest
export const SETS = { kit: ['fkit', 'kkit', 'bkit'], steel: ['fbar', 'kstep', 'brear'] }, SET = { kit: 350, steel: 350 };
// ---- surprises on the way, easy to change: about one paid delivery in three has one, and never more than one. The numbers say how often each kind comes, against the others
export const EVENT = { odds: 1 / 3, kinds: { box: 1, tyre: 1, hot: 1, engine: 2 }, not: ['mcdJer'], // not: no surprises on this short trip
  less: .8, // the pay when the player goes on without the box that was left behind
  help: 10, helps: 3 }; // a friend who comes to a broken engine: both get this much; the helper at most this many times a day, and once a day for the same friend
// ---- nasi katok deliveries, in the player's own car: so much for three stars, and so many paid ones a day
export const KATOK = { pay: 5, day: 3 };
// ---- the toll before the ASEAN Bridge, on the way to Miri: taken once for each time through
export const TOLL = 3;
// ---- Brunei's EES at Sungai Tujoh, taken once, on the way out ($3, as for a real car one way; owner, 28 December 2026: "make it cheap")
export const EES = 3;
// ---- pembarian: money given to a friend, in whole dollars. So much a day for each friend, by Brunei's day; no limit on how many friends, or on what one player gets (owner, 1 January 2027)
export const GIFT = { each: 100 };
// what the owner's player is filled up to: more than all of PRICE together
export const FULL = 10000;
import { HORNS } from './core.js';
const TABLES = ['rwtoll', 'rwkjob', 'rwkday', 'rw', 'rwjob', 'rwday', 'rwhave', 'rwev', 'rwcall', 'rwhelp', 'rwgift'];
const KM = { mcdKB: 96, mcdSeria: 82, mcdGadong: 16, mcdJer: 3.1, mcdTilong: 23, mcdAirport: 19, mcdLambak: 18 }; // the way by road from Bandtree
const least = store => KM[store] * 1000 / 28 * .8 * 1000; // ms: the truck does 28 m/s at most, so a delivery much quicker than that was not driven
export const dayOf = t => Math.floor((t + 8 * 3600e3) / 864e5), weekday = d => (d + 3) % 7; // day 0, 1 January 1970, was a Thursday; 0 is Monday
const own = (o, k) => typeof k === 'string' && Object.hasOwn(o, k);

// what other players see of someone's car, in one short text: paint design, plate (1 or 0), number, truck (1 or 0), such as "senja.1.88.0".
// Only what the player has bought is passed on, whatever a game sends; all: the owner's own phone, which has everything. The truck is let through for everyone, because anybody may be out on a delivery
export function cleanLook(v, have, all) { const m = /^([a-z]{0,12})\.([01])\.(\d{0,4})\.([01])$/.exec(typeof v === 'string' ? v : ''); if (!m) return ''; const ok = x => own(PRICE, x) && (all || (have || []).includes(x)), skin = m[1] !== 'plate' && ok(m[1]) ? m[1] : '', plate = m[2] === '1' && ok('plate') ? 1 : 0;
  return skin || plate || m[4] === '1' ? [skin, plate, plate || skin === 'race' ? m[3] : '', m[4]].join('.') : ''; }

// the parts on their car, such as "rmesh.sduck.tblue.hlow": at most one of each kind (the first letter), and only what the player has bought
export function cleanMods(v, have, all) { if (typeof v !== 'string' || v.length > 64) return ''; const seen = new Set(); return v.split('.').filter(x => /^[rsthfkb][a-z]{2,11}$/.test(x) && MODS.has(x) && (all || (have || []).includes(x)) && !seen.has(x[0]) && seen.add(x[0])).join('.'); }
// the horns a player has bought, such as "classic.gcuca": the room lets only these through (all: the owner's own phone)
export const hornsOf = (have, all) => HORNS.paid.filter(h => all || (have || []).includes(h)).join('.');
const MODS = new Set(['rfive', 'rsteel', 'rmulti', 'rmesh', 'rmag', 'rsix', 'rturbo', 'rdish', 'rwire', 'rbead', 'rgold', 'rwireg', 'slip', 'sduck', 'sroof', 'sbar', 'swing', 'sgt', 'tblue', 'tpurple', 'hslight', 'hlow', 'hlift', ...Object.values(SETS).flat()]);

export class RewardStore {
  constructor(sql, boss = () => false) { this.sql = sql; this.boss = boss;
    sql.exec('CREATE TABLE IF NOT EXISTS rw (acc TEXT PRIMARY KEY, money INTEGER)');
    sql.exec('CREATE TABLE IF NOT EXISTS rwjob (acc TEXT PRIMARY KEY, id TEXT, store TEXT, day INTEGER, t INTEGER)'); // the paid delivery under way: one for each player
    sql.exec('CREATE TABLE IF NOT EXISTS rwday (acc TEXT, store TEXT, day INTEGER, pay INTEGER, stars INTEGER, job TEXT, PRIMARY KEY (acc, store, day))');
    sql.exec('CREATE TABLE IF NOT EXISTS rwhave (acc TEXT, item TEXT, price INTEGER, t INTEGER, PRIMARY KEY (acc, item))');
    sql.exec('CREATE TABLE IF NOT EXISTS rwtoll (acc TEXT PRIMARY KEY, id TEXT)'); // the last time through the toll, so that asking twice takes it once
    sql.exec('CREATE TABLE IF NOT EXISTS rwkjob (acc TEXT PRIMARY KEY, id TEXT, day INTEGER, t INTEGER)'); // nasi katok: the paid order under way, and those delivered
    sql.exec('CREATE TABLE IF NOT EXISTS rwkday (acc TEXT, job TEXT, day INTEGER, pay INTEGER, stars INTEGER, PRIMARY KEY (acc, job))');
    sql.exec('CREATE TABLE IF NOT EXISTS rwev (acc TEXT, store TEXT, day INTEGER, kind TEXT, helped INTEGER, PRIMARY KEY (acc, store, day))'); // the surprise of a day's delivery: starting again brings the same one, so nobody can pick
    sql.exec('CREATE TABLE IF NOT EXISTS rwcall (acc TEXT PRIMARY KEY, id TEXT, x REAL, y REAL, t INTEGER, store TEXT, day INTEGER, by TEXT)'); // who is waiting for a friend, and where. store is empty for a delivery without pay
    sql.exec('CREATE TABLE IF NOT EXISTS rwhelp (acc TEXT, friend TEXT, day INTEGER, PRIMARY KEY (acc, friend, day))');
    sql.exec('CREATE TABLE IF NOT EXISTS rwgift (k INTEGER PRIMARY KEY AUTOINCREMENT, acc TEXT, frm TEXT, who TEXT, id TEXT, pay INTEGER, day INTEGER, seen INTEGER, UNIQUE (frm, id))'); // pembarian: acc got it from frm, whose name was who. seen: 1 once their game has told them
    sql.exec('CREATE INDEX IF NOT EXISTS rwgiftnew ON rwgift (acc) WHERE seen = 0'); sql.exec('DROP INDEX IF EXISTS rwgiftday'); }
  // ---- pembarian. me: { id, name }, to: the friend's account (worker.js has checked that they are friends)
  gaveTo(acc, to, day) { return this.rows('SELECT SUM(pay) AS n FROM rwgift WHERE frm = ? AND acc = ? AND day = ?', acc, to, day)[0].n || 0; }
  gave(acc, day) { return Object.fromEntries(this.rows('SELECT acc.name AS name, SUM(g.pay) AS n FROM rwgift g JOIN acc ON acc.id = g.acc WHERE g.frm = ? AND g.day = ? GROUP BY g.acc', acc, day).map(r => [r.name, r.n])); } // { a friend's name now: what they have had from this player today }
  gift(me, to, b, now) { const id = String(b.id || '').slice(0, 20), n = b.n, day = dayOf(now), st = () => this.state(me.id, now); if (!id) return { error: 'id' };
    const old = this.rows('SELECT pay FROM rwgift WHERE frm = ? AND id = ?', me.id, id)[0]; if (old) return { gave: old.pay, again: true, state: st() }; // asked twice, on a weak signal: given once
    if (!Number.isInteger(n) || n < 1 || n > GIFT.each) return { error: 'amount' }; if (this.money(me.id) < n) return { error: 'money', state: st() };
    const left = Math.max(0, GIFT.each - this.gaveTo(me.id, to, day)); if (n > left) return { error: 'each', left, state: st() };
    this.sql.exec('INSERT INTO rwgift (acc, frm, who, id, pay, day, seen) VALUES (?, ?, ?, ?, ?, ?, 0)', to, me.id, me.name, id, n, day); this.add(me.id, -n); this.add(to, n); return { gave: n, state: st() }; }
  // what this player hasn't been told about yet; it goes out with the friends list
  gifts(acc) { return this.rows('SELECT k, who AS name, pay FROM rwgift WHERE acc = ? AND seen = 0 ORDER BY k LIMIT 20', acc); }
  // the surprise for this delivery: drawn once, then kept. want: only a test server passes it on
  event(acc, store, day, want) { if (want !== undefined) { this.sql.exec('INSERT OR REPLACE INTO rwev VALUES (?, ?, ?, ?, 0)', acc, store, day, own(EVENT.kinds, want) ? want : ''); }
    const r = this.rows('SELECT kind FROM rwev WHERE acc = ? AND store = ? AND day = ?', acc, store, day)[0]; if (r) return r.kind;
    let kind = ''; if (!EVENT.not.includes(store) && Math.random() < EVENT.odds) { const all = Object.entries(EVENT.kinds); let n = Math.random() * all.reduce((a, [, w]) => a + w, 0); for (const [k, w] of all) if ((n -= w) < 0) { kind = k; break; } }
    this.sql.exec('INSERT INTO rwev VALUES (?, ?, ?, ?, 0)', acc, store, day, kind); return kind; }
  // ---- help from a friend. The caller's place is kept until someone came, the call is taken back, or half an hour has passed
  call(acc, x, y, now) { const old = this.rows('SELECT t, by FROM rwcall WHERE acc = ?', acc)[0]; if (old && now - old.t < 20000) return null; const j = this.rows('SELECT store, day FROM rwjob WHERE acc = ?', acc)[0], e = j && this.rows("SELECT 1 FROM rwev WHERE acc = ? AND store = ? AND day = ? AND kind = 'engine' AND helped = 0", acc, j.store, j.day)[0];
    const id = [...crypto.getRandomValues(new Uint8Array(6))].map(v => v.toString(16).padStart(2, '0')).join(''); this.sql.exec("INSERT OR REPLACE INTO rwcall VALUES (?, ?, ?, ?, ?, ?, ?, '')", acc, id, x, y, now, e ? j.store : '', e ? j.day : 0); return id; }
  called(id, now) { const c = this.rows("SELECT * FROM rwcall WHERE id = ? AND by = ''", String(id || ''))[0]; return c && now - c.t < 30 * 60e3 ? c : null; }
  uncall(acc) { const c = this.rows("SELECT id FROM rwcall WHERE acc = ? AND by = ''", acc)[0]; this.sql.exec("UPDATE rwcall SET by = '-' WHERE acc = ? AND by = ''", acc); return c ? c.id : ''; }
  // the friend is there: { mine: the caller's bonus, theirs: the helper's }
  helped(c, by, now) { const day = dayOf(now); this.sql.exec('UPDATE rwcall SET by = ? WHERE acc = ?', by, c.acc); if (!c.store || !this.rows('SELECT 1 FROM rwev WHERE acc = ? AND store = ? AND day = ? AND helped = 0', c.acc, c.store, c.day).length) return { mine: 0, theirs: 0 };
    this.sql.exec('UPDATE rwev SET helped = 1 WHERE acc = ? AND store = ? AND day = ?', c.acc, c.store, c.day); this.add(c.acc, EVENT.help); const before = this.rows('SELECT friend FROM rwhelp WHERE acc = ? AND day = ?', by, day); if (before.length >= EVENT.helps || before.some(r => r.friend === c.acc)) return { mine: EVENT.help, theirs: 0 };
    this.sql.exec('INSERT INTO rwhelp VALUES (?, ?, ?)', by, c.acc, day); this.add(by, EVENT.help); return { mine: EVENT.help, theirs: EVENT.help }; }
  rows(q, ...a) { return [...this.sql.exec(q, ...a)]; }
  money(acc) { const r = this.rows('SELECT money FROM rw WHERE acc = ?', acc)[0]; return r ? r.money : 0; }
  add(acc, n) { this.sql.exec('INSERT INTO rw VALUES (?, ?) ON CONFLICT (acc) DO UPDATE SET money = money + excluded.money', acc, n); }
  // for the admin page only (ownerMoney in worker.js): up to FULL, and never less than there was, so pressing twice changes nothing
  fill(acc) { this.sql.exec('INSERT INTO rw VALUES (?, ?) ON CONFLICT (acc) DO UPDATE SET money = MAX(money, excluded.money)', acc, FULL); }
  // the stores that pay on this day: the day's own, once each; on Sunday one of those missed since Monday
  open(acc, day) { const wd = weekday(day), week = this.rows('SELECT store, day FROM rwday WHERE acc = ? AND day >= ? AND day <= ?', acc, day - wd, day), today = week.filter(r => r.day === day).map(r => r.store);
    if (wd < 6) return PLAN[wd].filter(s => !today.includes(s)); return today.length ? [] : Object.keys(PAY).filter(s => !week.some(r => r.store === s)); }
  state(acc, now) { const day = dayOf(now), stores = this.rows('SELECT DISTINCT store FROM rwday WHERE acc = ?', acc).map(r => r.store);
    return { money: this.money(acc), have: this.have(acc), stores, truck: stores.length >= Object.keys(PAY).length, day: weekday(day), open: this.open(acc, day), paid: this.rows('SELECT store FROM rwday WHERE acc = ? AND day = ?', acc, day).map(r => r.store), pay: PAY, price: PRICE, sets: SET, plan: PLAN, event: EVENT, ...(this.boss(acc) ? { boss: true } : {}), toll: TOLL, ees: EES, gift: { ...GIFT, gave: this.gave(acc, day) }, katok: { pay: KATOK.pay, left: this.left(acc, day) } }; }
  // how many nasi katok deliveries still pay on this day
  left(acc, day) { return Math.max(0, KATOK.day - this.rows('SELECT COUNT(*) AS n FROM rwkday WHERE acc = ? AND day = ?', acc, day)[0].n); }
  have(acc) { return this.rows('SELECT item FROM rwhave WHERE acc = ?', acc).map(r => r.item); }
  drop(acc) { for (const t of TABLES) this.sql.exec(`DELETE FROM ${t} WHERE acc = ?`, acc); }
  // everything goes over when a player takes a new name, which makes a new account
  move(from, to) { if (from === to || this.rows('SELECT 1 FROM rw WHERE acc = ? UNION SELECT 1 FROM rwhave WHERE acc = ?', to, to).length) return false; this.drop(to); for (const t of TABLES) this.sql.exec(`UPDATE ${t} SET acc = ? WHERE acc = ?`, to, from); this.sql.exec('UPDATE rwgift SET frm = ? WHERE frm = ?', to, from); return true; }
  handle(op, acc, b, now) {
    const st = () => this.state(acc, now);
    if (op === 'rewards') return st();
    if (op === 'rewardGiftSeen') { if (!Number.isInteger(b.k)) return { error: 'k' }; this.sql.exec('UPDATE rwgift SET seen = 1 WHERE acc = ? AND seen = 0 AND k <= ?', acc, b.k); return { ok: true, state: st() }; }
    if (op === 'rewardStart') { if (!own(PAY, b.store)) return { error: 'store' }; const day = dayOf(now); if (!this.open(acc, day).includes(b.store)) return { error: 'notoday', state: st() };
      const id = [...crypto.getRandomValues(new Uint8Array(8))].map(x => x.toString(16).padStart(2, '0')).join(''); this.sql.exec('INSERT OR REPLACE INTO rwjob VALUES (?, ?, ?, ?, ?)', acc, id, b.store, day, now); return { job: id, pay: PAY[b.store], ev: this.event(acc, b.store, day, b.ev) }; }
    if (op === 'rewardDone') { const id = String(b.job || ''), old = this.rows('SELECT pay FROM rwday WHERE acc = ? AND job = ?', acc, id)[0]; if (old) return { paid: old.pay, state: st() }; // asked twice, on a weak signal: paid once
      const j = this.rows('SELECT * FROM rwjob WHERE acc = ? AND id = ?', acc, id)[0]; if (!j) return { error: 'job', state: st() };
      if (!Number.isInteger(b.stars) || b.stars < 1 || b.stars > 3) return { error: 'stars' }; if (now - j.t < least(j.store)) return { error: 'fast' };
      this.sql.exec('DELETE FROM rwjob WHERE acc = ?', acc); if (now - j.t > 3 * 864e5 || !this.open(acc, j.day).includes(j.store)) return { error: 'late', state: st() };
      const pay = Math.round(PAY[j.store] * SHARE[b.stars] * (b.less === 1 ? EVENT.less : 1)); this.sql.exec('INSERT INTO rwday VALUES (?, ?, ?, ?, ?, ?)', acc, j.store, j.day, pay, b.stars, id); this.add(acc, pay); return { paid: pay, state: st() }; } // it counts for the day it was started on
    if (op === 'rewardKatok') { const day = dayOf(now); if (!this.left(acc, day)) return { error: 'enough', state: st() }; const id = [...crypto.getRandomValues(new Uint8Array(8))].map(x => x.toString(16).padStart(2, '0')).join(''); this.sql.exec('INSERT OR REPLACE INTO rwkjob VALUES (?, ?, ?, ?)', acc, id, day, now); return { job: id, pay: KATOK.pay }; }
    if (op === 'rewardKatokDone') { const id = String(b.job || ''), old = this.rows('SELECT pay FROM rwkday WHERE acc = ? AND job = ?', acc, id)[0]; if (old) return { paid: old.pay, state: st() };
      const j = this.rows('SELECT * FROM rwkjob WHERE acc = ? AND id = ?', acc, id)[0]; if (!j) return { error: 'job', state: st() }; if (!Number.isInteger(b.stars) || b.stars < 1 || b.stars > 3) return { error: 'stars' }; if (now - j.t < 40000) return { error: 'fast' }; // the homes are 2 km away or more
      this.sql.exec('DELETE FROM rwkjob WHERE acc = ?', acc); if (now - j.t > 864e5 || !this.left(acc, j.day)) return { error: 'late', state: st() }; const pay = Math.round(KATOK.pay * SHARE[b.stars]); this.sql.exec('INSERT INTO rwkday VALUES (?, ?, ?, ?, ?)', acc, id, j.day, pay, b.stars); this.add(acc, pay); return { paid: pay, state: st() }; }
    if (op === 'rewardToll' || op === 'rewardEes') { const n = op === 'rewardEes' ? EES : TOLL, id = String(b.id || '').slice(0, 20); if (!id) return { error: 'id' }; if (this.rows('SELECT 1 FROM rwtoll WHERE acc = ? AND id = ?', acc, id).length) return { paid: n, state: st() };
      if (this.money(acc) < n) return { paid: 0, state: st() }; this.sql.exec('INSERT OR REPLACE INTO rwtoll VALUES (?, ?)', acc, id); this.add(acc, -n); return { paid: n, state: st() }; } // Brunei's post asks for the EES and the toll both ways before anyone leaves; whoever has spent it since still gets home
    if (op === 'rewardBuy' && own(SETS, b.item)) { const have = this.have(acc), L = SETS[b.item].filter(x => !have.includes(x)); if (!L.length) return { ok: true, state: st() }; const sum = L.reduce((a, x) => a + PRICE[x], 0), p = Math.min(SET[b.item], sum); if (this.money(acc) < p) return { error: 'money', state: st() };
      this.add(acc, -p); for (const x of L) this.sql.exec('INSERT INTO rwhave VALUES (?, ?, ?, ?)', acc, x, Math.round(PRICE[x] * p / sum), now); return { ok: true, state: st() }; }
    if (op === 'rewardBuy') { if (!own(PRICE, b.item)) return { error: 'item' }; const p = PRICE[b.item]; if (this.rows('SELECT 1 FROM rwhave WHERE acc = ? AND item = ?', acc, b.item).length) return { ok: true, state: st() }; if (this.money(acc) < p) return { error: 'money', state: st() };
      this.add(acc, -p); this.sql.exec('INSERT INTO rwhave VALUES (?, ?, ?, ?)', acc, b.item, p, now); return { ok: true, state: st() }; }
    return { error: 'op' }; }
}
