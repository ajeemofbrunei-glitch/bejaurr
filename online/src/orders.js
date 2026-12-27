// Orders for a house or car made from a photo: the player pays by BIBD with a code in the description, the owner looks for that code in the bank app and approves it on the admin page, and the player's phone picks it up.
// Kept in a lobby object of its own (named 'orders'). It holds the code, what was ordered, the price, the email for the receipt and the times. Never the photo, the house or car itself, a player name or an internet address.
// While the photo upload is hidden from players (gate), only the owner's test link can start an order.
// No bank is connected and nothing here can take money. Orders stay closed until the owner has filled in where players pay and opened them on the admin page.
import { addUse, useOf } from './admin.js';
export const PRICE = { house: 200, car: 200 }; // in cents of a Brunei dollar: set here, never taken from the phone
const DAY = 864e5, LETTERS = 'ACDEFHJKLMNPQRTUVWXY34679', rows = (sql, q, ...a) => [...sql.exec(q, ...a)];
const line = (v, n) => String(v == null ? '' : v).replace(/[\u0000-\u001f\u007f]+/g, ' ').replace(/\s+/g, ' ').trim().slice(0, n);
const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join(''), hash = async t => hex(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t)));
export const cleanMail = v => { const t = String(v || '').trim(); return t.length <= 120 && /^[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,24}$/.test(t) ? t : ''; };
export const cleanCode = v => { const m = /^BEJ ([A-Z0-9]{4})$/.exec(String(v || '').toUpperCase().trim()); return m ? 'BEJ ' + m[1] : ''; };

export class OrderStore {
  constructor(sql) { this.sql = sql; this.tries = new Map();
    // st: new (not paid yet), said (the player says it's paid), ok (approved), no (the payment wasn't found)
    sql.exec('CREATE TABLE IF NOT EXISTS ord (code TEXT PRIMARY KEY, key TEXT, kind TEXT, cents INTEGER, email TEXT, st TEXT, made INTEGER, said INTEGER, done INTEGER)');
    sql.exec('CREATE TABLE IF NOT EXISTS ord_kv (k TEXT PRIMARY KEY, v TEXT)'); addUse.table(sql); }
  use(dob) { addUse(this.sql, { req: 1, dob }); }
  pay() { const r = rows(this.sql, 'SELECT v FROM ord_kv WHERE k = ?', 'pay')[0]; try { return { name: '', acc: '', mob: '', open: false, ...(r ? JSON.parse(r.v) : {}) }; } catch (_) { return { name: '', acc: '', mob: '', open: false }; } }
  ready(p = this.pay()) { return !!(p.name && p.acc || p.mob); }
  // the photo upload is hidden until the owner shows it to players. Before that it answers only the owner's test link, whose key is made here and shown on the admin page alone
  gate(put) { const r = rows(this.sql, "SELECT v FROM ord_kv WHERE k = 'gate'")[0]; let g = null; try { g = r && JSON.parse(r.v); } catch (_) {} if (!g || put) { g = { show: false, key: hex(crypto.getRandomValues(new Uint8Array(16))), ...g, ...put }; this.sql.exec('INSERT OR REPLACE INTO ord_kv VALUES (?, ?)', 'gate', JSON.stringify(g)); } return g; }
  pass(t) { const g = this.gate(); return g.show || typeof t === 'string' && t.length === 32 && t === g.key; }
  // where players write about refunds and privacy: the owner types it on the admin page, and the photo upload can't be shown to players without it
  contact() { const r = rows(this.sql, "SELECT v FROM ord_kv WHERE k = 'contact'")[0]; return r ? r.v : ''; }
  // who: the connection, kept only in memory for ten minutes so that one person can't fill the list
  async handle(op, b, who, link) { this.use(2); const now = Date.now();
    if (op === 'info') return { mail: this.pass(link) ? this.contact() : '' };
    if (op === 'new') { const p = this.pay(); if (!this.pass(link) || !p.open || !this.ready(p)) return { error: 'closed' };
      const kind = Object.prototype.hasOwnProperty.call(PRICE, b.kind) ? b.kind : '', email = cleanMail(b.email); if (!kind) return { error: 'bad' }; if (!email) return { error: 'email' };
      const t = (this.tries.get(who) || []).filter(x => now - x < 600e3); if (t.length >= 6) return { error: 'busy' }; t.push(now); if (this.tries.size > 5000) this.tries.clear(); this.tries.set(who, t); this.tidy(now);
      if (rows(this.sql, "SELECT COUNT(*) AS n FROM ord WHERE st = 'new'")[0].n >= 500) return { error: 'busy' };
      const key = hex(crypto.getRandomValues(new Uint8Array(16))), h = await hash(key);
      for (let i = 0; i < 8; i++) { const code = 'BEJ ' + [...crypto.getRandomValues(new Uint8Array(4))].map(x => LETTERS[x % LETTERS.length]).join(''); if (rows(this.sql, 'SELECT 1 FROM ord WHERE code = ?', code).length) continue;
        this.sql.exec('INSERT INTO ord VALUES (?, ?, ?, ?, ?, ?, ?, 0, 0)', code, h, kind, PRICE[kind], email, 'new', now); return { code, key, cents: PRICE[kind], to: { name: p.name, acc: p.acc, mob: p.mob }, mail: this.contact() }; }
      return { error: 'busy' }; }
    const o = rows(this.sql, 'SELECT * FROM ord WHERE code = ?', cleanCode(b.code))[0]; if (!o || o.key !== await hash(String(b.key || '').slice(0, 64))) return { error: 'order' };
    if (op === 'said') { if (o.st === 'new' || o.st === 'no') { this.sql.exec("UPDATE ord SET st = 'said', said = ? WHERE code = ?", now, o.code); return { st: 'said' }; } return { st: o.st }; }
    if (op === 'state') return { st: o.st };
    return { error: 'bad' }; }
  // orders never paid go after 14 days, and the email is wiped 90 days after an order is settled
  tidy(now) { this.sql.exec("DELETE FROM ord WHERE st = 'new' AND made < ?", now - 14 * DAY); this.sql.exec("DELETE FROM ord WHERE st = 'no' AND done < ?", now - 90 * DAY); this.sql.exec("UPDATE ord SET email = '' WHERE st = 'ok' AND done < ?", now - 90 * DAY); }

  // ---------- the admin page's side ----------
  data() { this.use(4); const now = Date.now(), P = this.pay(), F = 'SELECT code, kind, cents, email, st, made, said, done FROM ord WHERE st = ', d = new Date(now + 8 * 3600e3), month = Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), 1) - 8 * 3600e3; this.tidy(now); // from the 1st, Brunei time
    return { wait: rows(this.sql, F + "'said' ORDER BY said LIMIT 100"), open: rows(this.sql, F + "'new' ORDER BY made DESC LIMIT 50"), done: rows(this.sql, "SELECT code, kind, cents, email, st, made, said, done FROM ord WHERE st IN ('ok', 'no') ORDER BY done DESC LIMIT 20"),
      month: rows(this.sql, "SELECT COUNT(*) AS n, COALESCE(SUM(cents), 0) AS cents FROM ord WHERE st = 'ok' AND done >= ?", month)[0], pay: P, ready: this.ready(P), show: this.gate().show, link: this.gate().key, contact: this.contact(), use: useOf(this.sql, now) }; }
  set(b) { const now = Date.now();
    if (b.op === 'order') { const o = rows(this.sql, 'SELECT st FROM ord WHERE code = ?', cleanCode(b.code))[0]; if (!o) return { error: 'gone' }; if (o.st === 'ok') return { error: 'done' }; if (b.to !== 'ok' && !(b.to === 'no' && o.st === 'said')) return { error: 'bad' };
      this.sql.exec('UPDATE ord SET st = ?, done = ? WHERE code = ?', b.to, now, cleanCode(b.code)); return { ok: true }; }
    if (b.op === 'contact') { const m = cleanMail(b.mail); if (!m && b.mail) return { error: 'email' }; if (!m && this.gate().show) return { error: 'nocontact' }; this.sql.exec('INSERT OR REPLACE INTO ord_kv VALUES (?, ?)', 'contact', m); return { ok: true }; }
    if (b.op === 'mine') { if (b.show && !this.contact()) return { error: 'nocontact' }; this.gate({ show: !!b.show }); return { ok: true }; }
    if (b.op === 'mineLink') { this.gate({ key: hex(crypto.getRandomValues(new Uint8Array(16))) }); return { ok: true }; } // the old link stops working
    const p = this.pay();
    if (b.op === 'pay') { p.name = line(b.name, 60); p.acc = String(b.acc || '').replace(/[^0-9]/g, '').slice(0, 20); p.mob = String(b.mob || '').replace(/[^0-9+ ]/g, '').replace(/\s+/g, ' ').trim().slice(0, 16); if (!this.ready(p)) p.open = false; }
    else if (b.op === 'orders') { if (b.open && !this.ready(p)) return { error: 'nopay' }; p.open = !!b.open; }
    else return { error: 'bad' };
    this.sql.exec('INSERT OR REPLACE INTO ord_kv VALUES (?, ?)', 'pay', JSON.stringify(p)); return { ok: true }; }
}
export const orderStub = env => env.LOBBY.get(env.LOBBY.idFromName('orders'));
