// The rewards for the truck deliveries: game money, which stores were done on which day, and what was bought with it. Kept with the player's account.
// Game money is earned by driving only. It has nothing to do with BND or with orders.js: it can't be bought, sent to someone or changed into real money.
// The days are Brunei's (UTC+8), by the server's clock, so the date on a phone doesn't matter.
export const PLAN = [['mcdKB'], ['mcdSeria'], ['mcdGadong'], ['mcdJer'], ['mcdTilong'], ['mcdAirport', 'mcdLambak'], []]; // Monday to Sunday; Sunday is for one store missed that week
export const PAY = { mcdKB: 150, mcdSeria: 100, mcdGadong: 30, mcdJer: 15, mcdTilong: 35, mcdAirport: 30, mcdLambak: 30 }, SHARE = [0, .5, .75, 1]; // for one, two and three stars
// what can be bought: the plate, and each paint design of styles.js by its name there. A design that is not in this list can't be bought
export const PRICE = { plate: 900, stripes: 100, ombak: 100, kotak: 100, kilat: 100, api: 100, race: 200, carbon: 200, belukar: 200, rimba: 200, harimau: 200, songket: 300, senja: 300, batik: 300, simpur: 300, galaksi: 300 };
const KM = { mcdKB: 96, mcdSeria: 82, mcdGadong: 16, mcdJer: 3.1, mcdTilong: 23, mcdAirport: 19, mcdLambak: 18 }; // the way by road from Bandtree
const least = store => KM[store] * 1000 / 28 * .8 * 1000; // ms: the truck does 28 m/s at most, so a delivery much quicker than that was not driven
export const dayOf = t => Math.floor((t + 8 * 3600e3) / 864e5), weekday = d => (d + 3) % 7; // day 0, 1 January 1970, was a Thursday; 0 is Monday
const own = (o, k) => typeof k === 'string' && Object.hasOwn(o, k);

// what other players see of someone's car, in one short text: paint design, plate (1 or 0), number, truck (1 or 0), such as "senja.1.88.0".
// Only what the player has bought is passed on, whatever a game sends; all: the owner's own phone, which has everything. The truck is let through for everyone, because anybody may be out on a delivery
export function cleanLook(v, have, all) { const m = /^([a-z]{0,12})\.([01])\.(\d{0,4})\.([01])$/.exec(typeof v === 'string' ? v : ''); if (!m) return ''; const ok = x => own(PRICE, x) && (all || (have || []).includes(x)), skin = m[1] !== 'plate' && ok(m[1]) ? m[1] : '', plate = m[2] === '1' && ok('plate') ? 1 : 0;
  return skin || plate || m[4] === '1' ? [skin, plate, plate || skin === 'race' ? m[3] : '', m[4]].join('.') : ''; }

export class RewardStore {
  constructor(sql) { this.sql = sql;
    sql.exec('CREATE TABLE IF NOT EXISTS rw (acc TEXT PRIMARY KEY, money INTEGER)');
    sql.exec('CREATE TABLE IF NOT EXISTS rwjob (acc TEXT PRIMARY KEY, id TEXT, store TEXT, day INTEGER, t INTEGER)'); // the paid delivery under way: one for each player
    sql.exec('CREATE TABLE IF NOT EXISTS rwday (acc TEXT, store TEXT, day INTEGER, pay INTEGER, stars INTEGER, job TEXT, PRIMARY KEY (acc, store, day))');
    sql.exec('CREATE TABLE IF NOT EXISTS rwhave (acc TEXT, item TEXT, price INTEGER, t INTEGER, PRIMARY KEY (acc, item))'); }
  rows(q, ...a) { return [...this.sql.exec(q, ...a)]; }
  money(acc) { const r = this.rows('SELECT money FROM rw WHERE acc = ?', acc)[0]; return r ? r.money : 0; }
  add(acc, n) { this.sql.exec('INSERT INTO rw VALUES (?, ?) ON CONFLICT (acc) DO UPDATE SET money = money + excluded.money', acc, n); }
  // the stores that pay on this day: the day's own, once each; on Sunday one of those missed since Monday
  open(acc, day) { const wd = weekday(day), week = this.rows('SELECT store, day FROM rwday WHERE acc = ? AND day >= ? AND day <= ?', acc, day - wd, day), today = week.filter(r => r.day === day).map(r => r.store);
    if (wd < 6) return PLAN[wd].filter(s => !today.includes(s)); return today.length ? [] : Object.keys(PAY).filter(s => !week.some(r => r.store === s)); }
  state(acc, now) { const day = dayOf(now), stores = this.rows('SELECT DISTINCT store FROM rwday WHERE acc = ?', acc).map(r => r.store);
    return { money: this.money(acc), have: this.have(acc), stores, truck: stores.length >= Object.keys(PAY).length, day: weekday(day), open: this.open(acc, day), paid: this.rows('SELECT store FROM rwday WHERE acc = ? AND day = ?', acc, day).map(r => r.store), pay: PAY, price: PRICE, plan: PLAN }; }
  have(acc) { return this.rows('SELECT item FROM rwhave WHERE acc = ?', acc).map(r => r.item); }
  drop(acc) { for (const t of ['rw', 'rwjob', 'rwday', 'rwhave']) this.sql.exec(`DELETE FROM ${t} WHERE acc = ?`, acc); }
  // everything goes over when a player takes a new name, which makes a new account
  move(from, to) { if (from === to || this.rows('SELECT 1 FROM rw WHERE acc = ? UNION SELECT 1 FROM rwhave WHERE acc = ?', to, to).length) return false; this.drop(to); for (const t of ['rw', 'rwjob', 'rwday', 'rwhave']) this.sql.exec(`UPDATE ${t} SET acc = ? WHERE acc = ?`, to, from); return true; }
  handle(op, acc, b, now) {
    const st = () => this.state(acc, now);
    if (op === 'rewards') return st();
    if (op === 'rewardStart') { if (!own(PAY, b.store)) return { error: 'store' }; const day = dayOf(now); if (!this.open(acc, day).includes(b.store)) return { error: 'notoday', state: st() };
      const id = [...crypto.getRandomValues(new Uint8Array(8))].map(x => x.toString(16).padStart(2, '0')).join(''); this.sql.exec('INSERT OR REPLACE INTO rwjob VALUES (?, ?, ?, ?, ?)', acc, id, b.store, day, now); return { job: id, pay: PAY[b.store] }; }
    if (op === 'rewardDone') { const id = String(b.job || ''), old = this.rows('SELECT pay FROM rwday WHERE acc = ? AND job = ?', acc, id)[0]; if (old) return { paid: old.pay, state: st() }; // asked twice, on a weak signal: paid once
      const j = this.rows('SELECT * FROM rwjob WHERE acc = ? AND id = ?', acc, id)[0]; if (!j) return { error: 'job', state: st() };
      if (!Number.isInteger(b.stars) || b.stars < 1 || b.stars > 3) return { error: 'stars' }; if (now - j.t < least(j.store)) return { error: 'fast' };
      this.sql.exec('DELETE FROM rwjob WHERE acc = ?', acc); if (now - j.t > 3 * 864e5 || !this.open(acc, j.day).includes(j.store)) return { error: 'late', state: st() };
      const pay = Math.round(PAY[j.store] * SHARE[b.stars]); this.sql.exec('INSERT INTO rwday VALUES (?, ?, ?, ?, ?, ?)', acc, j.store, j.day, pay, b.stars, id); this.add(acc, pay); return { paid: pay, state: st() }; } // it counts for the day it was started on
    if (op === 'rewardBuy') { if (!own(PRICE, b.item)) return { error: 'item' }; const p = PRICE[b.item]; if (this.rows('SELECT 1 FROM rwhave WHERE acc = ? AND item = ?', acc, b.item).length) return { ok: true, state: st() }; if (this.money(acc) < p) return { error: 'money', state: st() };
      this.add(acc, -p); this.sql.exec('INSERT INTO rwhave VALUES (?, ?, ?, ?)', acc, b.item, p, now); return { ok: true, state: st() }; }
    return { error: 'op' }; }
}
