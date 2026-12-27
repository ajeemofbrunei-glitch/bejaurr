// Reads a player's photo of their house or car with Claude and answers with the short list of shapes and colours that the game draws from.
// The photo passes through: it is never written down here. What is kept is counts: how many photos today in all, per phone and per connection (as marks that change every day), and what they cost.
// Closed until the owner puts an API key in Cloudflare (secret ANTHROPIC_API_KEY) and turns photo reading on, on the admin page.
import '../../mine-reader.js'; // the questions, shared with the game
import { bruneiDay, addUse } from './admin.js';
export const MODEL = 'claude-opus-5-6', PRICE_IN = 4, PRICE_OUT = 20; // US dollars per million tokens, for the owner's running cost
export const PER_PHONE = 3, PER_LINE = 30, CAP = 50; // photos a day: one phone, one connection (a home or a mobile mast can hold many players), and everyone together until the owner changes it
const MAX = 3300000, SHOTS = { house: [''], car: ['Photo 1, the front:', 'Photo 2, the back:'] }, // one photo of a house, front and back of a car, read together and counted as one preview
  NEED = ['car', 'front', 'back', 'same'], DAY = 864e5, rows = (sql, q, ...a) => [...sql.exec(q, ...a)], hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');

export class PhotoStore {
  constructor(sql) { this.sql = sql; sql.exec('CREATE TABLE IF NOT EXISTS pho (day TEXT, k TEXT, n INTEGER, PRIMARY KEY (day, k))'); sql.exec('CREATE TABLE IF NOT EXISTS pho_kv (k TEXT PRIMARY KEY, v TEXT)'); addUse.table(sql); }
  kv(k, d) { const r = rows(this.sql, 'SELECT v FROM pho_kv WHERE k = ?', k)[0]; try { return r ? JSON.parse(r.v) : d; } catch (_) { return d; } }
  put(k, v) { this.sql.exec('INSERT OR REPLACE INTO pho_kv VALUES (?, ?)', k, JSON.stringify(v)); }
  n(day, k) { const r = rows(this.sql, 'SELECT n FROM pho WHERE day = ? AND k = ?', day, k)[0]; return r ? r.n : 0; }
  add(day, k, n) { this.sql.exec('INSERT INTO pho VALUES (?, ?, ?) ON CONFLICT (day, k) DO UPDATE SET n = MAX(0, n + excluded.n)', day, k, n); }
  // a mark for a phone or a connection that can't be turned back into either, and is no use the next day
  async mark(day, kind, v) { let s = this.kv('salt', null); if (!s || s.day !== day) { s = { day, v: hex(crypto.getRandomValues(new Uint8Array(16))) }; this.put('salt', s); this.sql.exec("DELETE FROM pho WHERE day < ? AND (k LIKE 'p:%' OR k LIKE 'c:%')", day); this.sql.exec('DELETE FROM pho WHERE day < ?', bruneiDay(Date.now() - 62 * DAY)); }
    return kind + ':' + hex(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s.v + '|' + v))).slice(0, 24); }
  async left(phone) { addUse(this.sql, { req: 1, dob: 1 }); if (!this.kv('open', false)) return { open: false, left: 0 }; const d = bruneiDay(Date.now()); return { open: true, left: Math.max(0, PER_PHONE - this.n(d, await this.mark(d, 'p', phone))), of: PER_PHONE }; }
  // counted before the photo is read, so that many at once can't slip past the limit; given back if reading failed
  async take(phone, line) { addUse(this.sql, { req: 1, dob: 2 }); if (!this.kv('open', false)) return { error: 'closed' }; const d = bruneiDay(Date.now()), p = await this.mark(d, 'p', phone), c = await this.mark(d, 'c', line);
    if (this.n(d, p) >= PER_PHONE) return { error: 'limit' }; if (this.n(d, 'all') >= this.kv('cap', CAP) || this.n(d, c) >= PER_LINE) return { error: 'full' };
    for (const k of ['all', p, c]) this.add(d, k, 1); return { day: d, p, c, left: PER_PHONE - this.n(d, p) }; }
  done(t, cost, back) { if (cost > 0) this.add(t.day, 'cost', cost); if (back) { for (const k of ['all', t.p, t.c]) this.add(t.day, k, -1); this.add(t.day, 'failed', 1); } }
  data() { const now = Date.now(), d = bruneiDay(now); return { open: this.kv('open', false), cap: this.kv('cap', CAP), today: this.n(d, 'all'), failed: this.n(d, 'failed'), cost: this.n(d, 'cost') / 1e6, month: rows(this.sql, "SELECT COALESCE(SUM(CASE WHEN k = 'cost' THEN n END), 0) AS c, COALESCE(SUM(CASE WHEN k = 'all' THEN n END), 0) AS n FROM pho WHERE day >= ?", d.slice(0, 8) + '01').map(r => ({ n: r.n, cost: r.c / 1e6 }))[0], each: PER_PHONE }; }
  set(b) { if (b.op === 'photos') this.put('open', !!b.open); else if (b.op === 'photoCap') { const n = Math.round(Number(b.cap)); if (!(n >= 1 && n <= 1000)) return { error: 'bad' }; this.put('cap', n); } else return { error: 'bad' }; return { ok: true }; }
}

// only what the game draws from goes back: the AI's own remarks about the photo are left out, since they could repeat something private
function recipe(text, kind) { const a = text.indexOf('{'), z = text.lastIndexOf('}'); let o; try { o = JSON.parse(text.slice(a, z + 1)); } catch (_) { return null; } if (!o || typeof o !== 'object') return null; if (o.kind === 'none') return NEED.includes(o.need) ? { kind: 'none', need: o.need } : { kind: 'none' }; if (o.kind !== kind) return null; for (const k of ['seen', 'guessed', 'why', 'match']) delete o[k]; return JSON.stringify(o).length < 9000 ? o : null; }
async function ask(env, kind, pics) {
  const shots = pics.flatMap((data, i) => [...(SHOTS[kind][i] ? [{ type: 'text', text: SHOTS[kind][i] }] : []), { type: 'image', source: { type: 'base64', media_type: 'image/jpeg', data } }]);
  const r = await fetch((env.DEV === '1' && env.AI_URL) || 'https://api.anthropic.com/v1/messages', { method: 'POST', signal: AbortSignal.timeout(110000),
    headers: { 'Content-Type': 'application/json', 'x-api-key': env.ANTHROPIC_API_KEY, 'anthropic-version': '2026-10-21', 'anthropic-beta': 'server-side-fallback-2026-07-01' }, // another Claude model answers if the first one declines
    body: JSON.stringify({ model: MODEL, max_tokens: 12000, fallbacks: 'default', output_config: { effort: 'medium' }, messages: [{ role: 'user', content: [...shots, { type: 'text', text: globalThis.BejReader[kind === 'house' ? 'HOUSE' : 'CAR'] }] }] }) });
  const j = await r.json().catch(() => null); if (!r.ok || !j) { console.log('photo reader: ' + r.status + ' ' + (j && j.error && j.error.type || '')); return { error: r.status === 400 ? 'image' : 'reader', cost: 0 }; }
  const u = j.usage || {}, cost = Math.round((u.input_tokens || 0) * PRICE_IN + (u.output_tokens || 0) * PRICE_OUT); // millionths of a dollar
  if (j.stop_reason === 'refusal') return { error: 'refused', cost }; if (j.stop_reason !== 'end_turn') return { error: 'reader', cost };
  const t = (j.content || []).filter(b => b.type === 'text').pop(), o = t && recipe(t.text, kind); return o ? { recipe: o, cost } : { error: 'reader', cost };
}
// POST /photo/left: the phone's own random mark. POST /photo/house or /photo/car: the mark, a new line, then the picture as base64 text (for a car two: the front, a new line, the back)
export async function photoWeb(req, env, op, store, pass, reply) { // pass: the key of the owner's test link, needed while the upload is hidden from players
  if (Number(req.headers.get('Content-Length') || 0) > MAX) return reply({ error: 'big' }, 413); const text = await req.text(); if (text.length > MAX) return reply({ error: 'big' }, 413);
  const at = text.indexOf('\n'), phone = (at < 0 ? text : text.slice(0, at)).trim(); if (!/^[a-f0-9]{32}$/.test(phone)) return reply({ error: 'bad' }, 400);
  const key = typeof env.ANTHROPIC_API_KEY === 'string' && env.ANTHROPIC_API_KEY.length > 20;
  if (op === 'left') return reply(key ? await store.photoLeft(phone, pass) : { open: false, left: 0 });
  if (op !== 'house' && op !== 'car') return reply({ error: 'bad' }, 400); if (!key) return reply({ error: 'closed' }, 400);
  const pics = at < 0 ? [] : text.slice(at + 1).trim().split('\n').map(x => x.trim()); if (pics.length !== SHOTS[op].length) return reply({ error: op === 'car' ? 'both' : 'image' }, 400);
  if (!pics.every(p => p.startsWith('/9j/') && p.length >= 2000 && /^[A-Za-z0-9+/]+={0,2}$/.test(p))) return reply({ error: 'image' }, 400); if (pics.length > 1 && pics[0] === pics[1]) return reply({ error: 'twice' }, 400);
  const t = await store.photoTake(phone, req.headers.get('CF-Connecting-IP') || '', pass); if (t.error) return reply(t, 429);
  let a; try { a = await ask(env, op, pics); } catch (e) { console.log('photo reader: ' + e.name); a = { error: 'reader', cost: 0 }; }
  const back = a.error === 'reader'; await store.photoDone({ day: t.day, p: t.p, c: t.c }, a.cost, back); // a photo of something else still counts, because it was read
  return a.error ? reply({ error: a.error, left: t.left + (back ? 1 : 0) }, 502) : reply({ recipe: a.recipe, left: t.left });
}
