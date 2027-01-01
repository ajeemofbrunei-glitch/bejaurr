// Bejaurr online server for Cloudflare Workers: a lobby that hands out rooms by map zone, rooms that pass car positions on, and player accounts.
import { DurableObject } from 'cloudflare:workers';
import { zoneOf, ROOM_MAX, cleanName, cleanCar, cleanOwn, cleanChat, makeLimiter, allow, believable, nearest, paceFor, both, REST, OLD, newCode, splitCode, hashSecret, hornOf, HORN_M, HEARD_MS, AWAY_MS, LEFT_MS, FRONT_MS } from './core.js';
import { areaOf, AdminStore, adminWeb, errorsWeb, adminStub, addUse, useOf, utcDay, BUSY, phoneOf, TELL } from './admin.js';
import { OrderStore, orderStub } from './orders.js';
import { PhotoStore, photoWeb } from './photos.js';
import { RewardStore, FULL, cleanLook, cleanMods, hornsOf } from './rewards.js';
import adminPage from './admin.html';
// number plates: up to 8 capital letters, numbers and spaces; one with a rude word is left off
const cleanPlate = v => { const t = String(v || '').toUpperCase().replace(/[^A-Z0-9 ]/g, '').replace(/\s+/g, ' ').trim().slice(0, 8); return t && !cleanChat(t.toLowerCase()).includes('*') ? t : ''; };
const SITE = 'https://bejaurr.ajeemofbrunei-9eb.workers.dev/'; // the game's new address, set by tools/move.mjs
const ORIGINS = ['https://ajeemofbrunei-glitch.github.io', ...(SITE ? [new URL(SITE).origin] : [])];
const cors = (req, env) => { const o = req.headers.get('Origin') || ''; const ok = ORIGINS.includes(o) || (env.DEV === '1'); return { 'Access-Control-Allow-Origin': ok ? o || '*' : ORIGINS[0], 'Access-Control-Allow-Methods': 'POST, GET, OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type', 'Access-Control-Max-Age': '86400', 'Vary': 'Origin' }; };
const json = (req, env, o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'Content-Type': 'application/json', ...cors(req, env) } });

// closed areas, closed trips and the notice, kept for half a minute so that games asking don't each wake the store
let cfg = null, cfgT = 0, asks = 0, lone = 0; // lone: friend lists read without asking the lobby, counted with the next call to the store
// who is playing now: a random mark for each visit, passed on with the next call to the store, or within 20 seconds
let sits = new Set(), sitWait = false; const sitOf = v => typeof v === 'string' && /^[a-z0-9]{8}$/.test(v) ? v : 'x' + Math.random().toString(36).slice(2, 9).padEnd(7, '0'); // a game from before this sends none
const sitTake = () => { const L = [...sits]; sits = new Set(); return L; };
// visits to Miri and downloads of it, which phones pass on with what they ask anyway: they go to the store together with the marks above
let tells = []; const tellIn = v => { for (const t of (Array.isArray(v) ? v : String(v || '').split(',')).slice(0, 10)) if (typeof t === 'string' && tells.length < 500 && TELL.test(t)) tells.push(t); }, tellTake = () => { const L = tells; tells = []; return L; };
// the game's own counts come as plain text, so the phone needn't ask permission first (that would count as a second request)
async function gameCounts(req, env, path, u, ctx) {
  const o = req.headers.get('Origin') || ''; if (env.DEV !== '1' && !ORIGINS.includes(o)) return json(req, env, { error: 'not allowed' }, 403);
  const n = asks; asks = 0; const adm = adminStub(env), al = () => { const v = lone; lone = 0; return v; };
  if (path === '/config') { if (sits.size < 2000) sits.add(sitOf(u.searchParams.get('sit'))); tellIn(u.searchParams.get('t'));
    if (!cfg || Date.now() - cfgT > 30000) { cfg = await adm.adminPoll(n, sitTake(), al(), tellTake()); cfgT = Date.now(); }
    else { asks = n + 1; if (!sitWait && ctx && ctx.waitUntil) { sitWait = true; ctx.waitUntil(new Promise(r => setTimeout(r, 20000)).then(() => { sitWait = false; const L = sitTake(), T = tellTake(); return L.length || T.length ? adm.adminSits(L, T) : null; }).catch(() => { sitWait = false; })); } }
    return json(req, env, cfg); }
  const text = await req.text(); if (text.length > 700) return json(req, env, { error: 'too big' }, 413);
  let b; try { b = JSON.parse(text); } catch (_) { return json(req, env, { error: 'bad request' }, 400); } if (!b || typeof b !== 'object') return json(req, env, { error: 'bad request' }, 400);
  if (path === '/hello') { sits.add(sitOf(b.sit)); tellIn(b.tell); cfg = await adm.adminHello(b, n, sitTake(), al(), tellTake()); cfgT = Date.now(); return json(req, env, cfg); }
  asks = n; await adm.adminCount(b, phoneOf(req.headers.get('User-Agent'))); return json(req, env, { ok: true });
}

export default {
  async fetch(req, env, ctx) {
    const u = new URL(req.url);
    if (req.method === 'OPTIONS') return new Response(null, { headers: cors(req, env) });
    if (u.pathname === '/ws') {
      if (req.headers.get('Upgrade') !== 'websocket') return new Response('expected a websocket', { status: 426 });
      const o = req.headers.get('Origin') || ''; if (env.DEV !== '1' && !ORIGINS.includes(o)) return new Response('not allowed', { status: 403 });
      const zone = zoneOf(Number(u.searchParams.get('x')) || 0);
      const room = await env.LOBBY.get(env.LOBBY.idFromName('lobby')).pick(zone);
      return env.ROOM.get(env.ROOM.idFromName(room)).fetch(new Request(req.url + '&room=' + encodeURIComponent(room), req));
    }
    if (u.pathname.startsWith('/account/') && req.method === 'POST') {
      if (Number(req.headers.get('Content-Length') || 0) > 400) return json(req, env, { error: 'too big' }, 413);
      let body; try { body = await req.json(); } catch (_) { return json(req, env, { error: 'bad request' }, 400); }
      const r = await env.ACCOUNTS.get(env.ACCOUNTS.idFromName('accounts')).handle(u.pathname.slice(9), body);
      if (r.friends) { const me = r.me; delete r.me; // here: 1, a game with Online on that isn't on the road: on the front page, or its line is down
        const F = r.friends, C = (r.convoy ? r.convoy.members : []).filter(m => !m.waiting && m.name !== me && !F.some(f => f.name === m.name)), names = [...F, ...C].map(f => f.name); // C: in the convoy, but not friends
        if (!names.length) lone++; // nobody to look up
        else { const on = await env.LOBBY.get(env.LOBBY.idFromName('lobby')).presence(names, body.here === 1 ? me : ''); r.friends = F.map((f, i) => ({ ...f, ...(on[i] || {}) }));
          C.forEach((m, i) => { const v = on[F.length + i] || {}, st = v.online ? 'on' : v.st; if (st) m.st = st; }); } } // the convoy hears that they're online, and only friends hear where
      return json(req, env, r, r.error ? 400 : 200);
    }
    if (u.pathname === '/admin' || u.pathname.startsWith('/admin/')) { if (u.pathname === '/admin/set') cfg = null; return adminWeb(req, env, u, adminPage); }
    if (u.pathname.startsWith('/errors')) return errorsWeb(req, env, u.pathname);
    if ((u.pathname === '/config' && req.method === 'GET') || ((u.pathname === '/hello' || u.pathname === '/count') && req.method === 'POST')) return gameCounts(req, env, u.pathname, u, ctx);
    if (u.pathname.startsWith('/photo/') && req.method === 'POST') { const o = req.headers.get('Origin') || ''; if (env.DEV !== '1' && !ORIGINS.includes(o)) return json(req, env, { error: 'not allowed' }, 403); return photoWeb(req, env, u.pathname.slice(7), orderStub(env), u.searchParams.get('t') || '', (o, s) => json(req, env, o, s)); }
    if (u.pathname.startsWith('/order/') && req.method === 'POST') {
      const o = req.headers.get('Origin') || ''; if (env.DEV !== '1' && !ORIGINS.includes(o)) return json(req, env, { error: 'not allowed' }, 403);
      const text = await req.text(); if (text.length > 400) return json(req, env, { error: 'too big' }, 413); let b; try { b = JSON.parse(text); } catch (_) {} if (!b || typeof b !== 'object') return json(req, env, { error: 'bad' }, 400);
      const r = await orderStub(env).order(u.pathname.slice(7), b, req.headers.get('CF-Connecting-IP') || '', u.searchParams.get('t') || ''); return json(req, env, r, r.error ? 400 : 200);
    }
    if (u.pathname === '/health') return json(req, env, { ok: true });
    return new Response('Bejaurr online', { headers: cors(req, env) });
  }
};

// the lobby keeps how many players each room has, and fills the emptiest room of the player's zone first
export class Lobby extends DurableObject {
  constructor(ctx, env) { super(ctx, env); this.counts = new Map(); this.sql = ctx.storage.sql; this.sql.exec('CREATE TABLE IF NOT EXISTS spots (id INTEGER PRIMARY KEY, room TEXT, t INTEGER, list TEXT, day TEXT, req REAL, dob REAL, sec REAL)'); this.sql.exec('CREATE TABLE IF NOT EXISTS fronts (name TEXT PRIMARY KEY, t INTEGER) WITHOUT ROWID'); addUse.table(this.sql); this.use = { req: 0, dob: 0, sec: 0 }; } // kept on disk: the lobby can be unloaded between reports
  // the day's use of the free allowance: gathered here, and written with the rooms' 20-second reports. An object that only waits isn't charged for, so each call counts as BUSY
  note(req, dob, sec = 0) { const U = this.use; U.req += req; U.dob += dob; U.sec += sec + dob * BUSY; }
  async pick(zone) { this.note(1, 2);
    let best = null; for (let k = 0; k < 50; k++) { const name = 'z' + zone + '-' + k, n = this.counts.get(name) || 0; if (n < ROOM_MAX) { best = name; break; } }
    this.counts.set(best, (this.counts.get(best) || 0) + 1); return best; // counted now so a burst of joins spreads out; the room corrects it
  }
  async report(room, n) { if (n > 0) this.counts.set(room, n); else this.counts.delete(room); }
  // who is driving where, reported by each room every 20 s, so friends can see each other online
  // Each player's own entry says how long ago the room heard them (ago) and how they are (s): 0 on the road, 1 online with no place given, 2 away (phone locked, or another app in front). left: 1 and how many seconds ago their line closed. An old line that closes late thus never hides the new one, which was heard since
  // One line for each room (a number as its key, so no second line is written for an index), whoever is in it, with the day's use beside it: the free plan also counts the lines written
  async seen(room, list, use) { const [, z, k] = /^z(\d)-(\d+)$/.exec(room) || []; if (!z) return; const id = z * 1000 + +k, now = Date.now(), day = utcDay(now), old = [...this.sql.exec('SELECT day, req, dob, sec FROM spots WHERE id = ?', id)][0], was = old && old.day === day ? old : { req: 0, dob: 0, sec: 0 }; this.note(0, 1); const U = this.use; this.use = { req: 0, dob: 0, sec: 0 };
    this.sql.exec('INSERT OR REPLACE INTO spots VALUES (?, ?, ?, ?, ?, ?, ?, ?)', id, room, now, JSON.stringify(list.map(p => [p.name, ...(p.s ? [null, null, null] : [Math.round(p.x), Math.round(p.y), Math.round(p.h * 100) / 100]), p.s || 0, p.ago || 0, p.left || 0])), day, was.req + U.req, was.dob + U.dob + (use ? use.dob : 0), was.sec + U.sec + (use ? use.sec : 0)); }
  // everybody the rooms know about, by name in small letters: the room that heard them last counts, so a line that died without a word doesn't hide the new one
  people(now = Date.now()) { const M = new Map(); for (const r of this.sql.exec('SELECT room, t, list FROM spots WHERE t > ? ORDER BY t', now - AWAY_MS)) for (const [name, x, y, h, s = 0, ago = 0, left = 0] of JSON.parse(r.list)) {
      const k = name.toLowerCase(), t = r.t - ago * 1000, o = M.get(k); if (!o || t > o.t || t === o.t && !left) M.set(k, { room: r.room, x, y, h, s, t, left: left && r.t - left * 1000 + 1000 }); } return M; }
  // on the road (with a place) in the last so many milliseconds
  where(ms) { const now = Date.now(), M = this.people(now); for (const [k, v] of M) if (v.left || v.s || v.x === null || now - v.t > ms) M.delete(k); return M; }
  // the rooms where these players can be spoken to, also those whose place isn't given
  async roomsOf(names) { const out = {}, now = Date.now(), M = this.people(now); for (const n of names) { const v = M.get(String(n).toLowerCase()); if (v && !v.left && v.s < 2 && now - v.t < HEARD_MS) (out[v.room] = out[v.room] || []).push(n); } return out; }
  // How each of these players is, for their friends. online with a place, or st: 'on' (online, but not on the map) or 'away'. online stays false for those two, because a game from before this would look for their place.
  // 'on' says the same for the front page, for a game whose line is down and for the zone round a saved home, and a home's zone sends no place here at all, so nobody can learn from it who is at home
  async presence(names, here = '') { this.note(2, 2); const now = Date.now(), M = this.people(now); if (here) this.sql.exec('INSERT OR REPLACE INTO fronts VALUES (?, ?)', String(here).toLowerCase(), now);
    return names.map(n => { const k = String(n).toLowerCase(), v = M.get(k), ago = v ? now - v.t : 1e9, on = v && v.s < 2 && (v.left ? now - v.left < LEFT_MS : ago < HEARD_MS); // someone who left a moment ago is often only changing rooms
      if (on && !v.s && v.x !== null) return { online: true, x: v.x, y: v.y, h: v.h };
      if (on || [...this.sql.exec('SELECT 1 FROM fronts WHERE name = ? AND t > ?', k, now - FRONT_MS)].length) return { online: false, st: 'on' };
      return v && !v.left && ago < AWAY_MS ? { online: false, st: 'away' } : { online: false }; }); }
  // for the admin page: how many are driving online now and in which area (no names), and today's use
  async adminLive() { const now = Date.now(), areas = {}, M = this.where(60000), use = useOf(this.sql, now); for (const p of M.values()) { const a = areaOf(p.x, p.y); areas[a] = (areas[a] || 0) + 1; }
    for (const r of this.sql.exec('SELECT req, dob, sec FROM spots WHERE day = ?', utcDay(now))) for (const k in this.use) use[k] += r[k]; return { online: { n: M.size, areas }, use }; }
  // the admin page's own counts and switches: only ever called on the lobby object named 'admin', which holds no players
  get adm() { return this.admS || (this.admS = new AdminStore(this.sql)); }
  async adminHello(b, asks, sits, lone, tells) { return this.adm.hello(b, asks, sits, lone, tells); }
  async adminPoll(asks, sits, lone, tells) { return this.adm.poll(asks, sits, lone, tells); }
  async adminSits(sits, tells) { this.adm.sit(sits); this.adm.tell(tells); }
  async adminCount(b, phone) { this.adm.count(b, phone); }
  async adminMayTry(who) { return this.adm.mayTry(who); }
  async adminPassed(who) { this.adm.passed(who); }
  async adminNote(kind, what, phone) { this.adm.note(kind, what, phone); }
  async adminData() { return this.adm.data(); }
  async adminSet(b) { return this.adm.set(b); }
  async adminErrs(k) { return this.adm.errPage(k); }
  // orders for a house or car made from a photo: only ever called on the lobby object named 'orders', which holds no players
  get ords() { return this.ordS || (this.ordS = new OrderStore(this.sql)); }
  async order(op, b, who, t) { return this.ords.handle(op, b, who, t); }
  async ownerKey(t) { return typeof t === 'string' && t.length === 32 && t === this.ords.gate().key; } // the owner's test link
  async orderData() { return { ...this.ords.data(), photos: this.phos.data() }; }
  get phos() { return this.phoS || (this.phoS = new PhotoStore(this.sql)); }
  async photoLeft(phone, t) { return this.ords.pass(t) ? this.phos.left(phone) : { open: false, left: 0 }; }
  async photoTake(phone, line, t) { return this.ords.pass(t) ? this.phos.take(phone, line) : { error: 'closed' }; }
  async photoDone(t, cost, back) { this.phos.done(t, cost, back); }
  async orderSet(b) { return (b.op.startsWith('photo') ? this.phos : this.ords).set(b); }
}

const isFriend = (A, B) => !!((A.fr && B.name && A.fr.includes(B.name.toLowerCase())) || (B.fr && A.name && B.fr.includes(A.name.toLowerCase()))); // friendship is two-way
// a room: players' sockets, each player's latest position, and who hears whom
// a room's voice clips may use about this many of the 100,000 free requests a day (two rooms: under a third in all)
const VOICE_BUDGET = 15000;
const REPORT_MS = 18000; // how often a room tells the lobby who is there. Less than REST (core.js), so a lone driver's every message is passed on, also one that comes early
export class Room extends DurableObject {
  constructor(ctx, env) { super(ctx, env); this.players = new Map(); this.room = null; this.nextId = 1; this.useN = 0; let at = 0; this.gone = []; // useN: this room's own share of the free allowance since its last report. gone: who left in the last moments
    if (ctx.setWebSocketAutoResponse) ctx.setWebSocketAutoResponse(new WebSocketRequestResponsePair('ping', 'pong')); // a game asks this to learn that its line still works; Cloudflare answers without waking the room
    for (const ws of ctx.getWebSockets()) { const a = ws.deserializeAttachment(); if (!a) continue; const { rm, ...P } = a; this.players.set(a.id, { ...P, ws, lim: makeLimiter(), hear: [], hearT: 0 }); this.nextId = Math.max(this.nextId, a.id + 1); this.room = a.room;
      if (rm && rm.at > at) { at = rm.at; [this.useN, this.repT, this.vDay, this.vCost] = rm.v; } } }
  // when nobody says anything for 10 seconds, Cloudflare puts the room to sleep and only what is kept with each line is there when it wakes: who it is, where their car was, and the room's own counts
  keep(P) { const now = P.kept = Date.now(), { id, name, car, col, fr, aid, plate, own, look, mods, horns, nw, p, pc, sid, st, hb, told } = P, a = { id, room: this.room, name, car, col, fr, aid, plate, own, look, mods, horns, nw, p, pc, sid, st, hb, told, rm: { at: now, v: [this.useN, this.repT || 0, this.vDay, this.vCost || 0] } };
    try { P.ws.serializeAttachment(a); } catch (_) { delete a.p; delete a.pc; delete a.rm; P.ws.serializeAttachment(a); } } // there is little room beside a line
  async fetch(req) {
    const u = new URL(req.url); this.room = u.searchParams.get('room');
    if (this.players.size >= 28) return new Response('room full', { status: 503 });
    const pair = new WebSocketPair(), [client, server] = Object.values(pair);
    this.ctx.acceptWebSocket(server);
    const id = this.nextId++, s = u.searchParams.get('s') || '', sid = /^[a-z0-9]{8}$/.test(s) ? s : ''; server.serializeAttachment({ id, room: this.room, sid }); // sid: a random mark for one opened game, so that its old line is known when it comes back on a new one
    this.players.set(id, { id, sid, room: this.room, ws: server, lim: makeLimiter(), hear: [], hearT: 0, name: null });
    server.send(JSON.stringify({ t: 'w', id, room: this.room, ka: 1 }));
    this.tellLobby();
    return new Response(null, { status: 101, webSocket: client });
  }
  // tells the lobby who is here and how they are. If that doesn't get through, the next message after 5 seconds tries again
  tellWhere() { const now = Date.now(), B = new Map(); this.gone = this.gone.filter(g => now - g.at < LEFT_MS);
    for (const o of this.players.values()) if (o.name) { const t = o.hb || now, k = o.name.toLowerCase(), e = B.get(k); if (now - t < AWAY_MS && (!e || t > e.t)) B.set(k, { name: o.name, ...(o.p ? { x: o.p.x, y: o.p.y, h: o.p.h } : {}), s: o.st || (o.p ? 0 : 1), t }); }
    for (const g of this.gone) { const k = g.name.toLowerCase(), e = B.get(k); if (!e || g.t > e.t) B.set(k, g); }
    const list = [...B.values()].map(({ t, at, ...e }) => ({ ...e, ago: Math.round((now - t) / 1000), left: at ? 1 + Math.round((now - at) / 1000) : 0 })), use = { dob: Math.round(this.useN * 100) / 100, sec: this.useN * 20 * BUSY }; this.useN = 0;
    this.env.LOBBY.get(this.env.LOBBY.idFromName('lobby')).seen(this.room, list, use).catch(() => { this.repT = Math.min(this.repT || 0, Date.now() - REPORT_MS + 5000); }); }
  // P has just been heard. Told to the lobby at most every REPORT_MS, but at once when how P is has changed (no more than once in 1.5 seconds for each player; the next message makes up for it)
  heardFrom(P, st, now) { P.hb = now; P.st = st; const how = st || (P.p ? 0 : 1), news = P.told !== how; if (news && now - (P.newsT || 0) > 1500) P.newsT = now; else if (now - (this.repT || 0) < REPORT_MS) return; P.told = how; this.repT = now; this.tellWhere(); }
  tellLobby() { this.useN++; this.env.LOBBY.get(this.env.LOBBY.idFromName('lobby')).report(this.room, this.players.size).catch(() => {}); }
  async webSocketMessage(ws, msg) {
    const a = ws.deserializeAttachment(), P = this.players.get(a && a.id); if (!P) { ws.close(1008, 'unknown'); return; } this.useN += .05; // Cloudflare counts 20 messages as one request
    if (typeof msg !== 'string' || (msg.length > 300 && !(msg.length <= 12000 && msg.startsWith('{"t":"v"')))) return; // walkie-talkie set-up notes are longer
    const ok = allow(P.lim); if (ok === 'kick') { if (this.env.DEV === '1') console.log('kick', P.id); ws.close(1008, 'too many messages'); return; } if (ok === 'drop') return;
    let m; try { m = JSON.parse(msg); } catch (_) { return; }
    const now = Date.now();
    if (m.t === 'hi') { // the private code proves who is driving; the name shown is the account's own
      this.useN++;
      const acc = await this.env.ACCOUNTS.get(this.env.ACCOUNTS.idFromName('accounts')).who(m.code); if (!acc) { ws.send(JSON.stringify({ t: 'e', why: 'code' })); return; }
      if (m.key && !P.boss) { this.useN++; P.boss = await orderStub(this.env).ownerKey(m.key).catch(() => false); }
      if (!this.players.has(P.id)) return;
      if (P.sid && !P.name) for (const o of [...this.players.values()]) if (o !== P && o.sid === P.sid && o.aid === acc.id) { this.players.delete(o.id); this.sendTo(P, null, { t: 'l', id: o.id }); try { o.ws.close(1000, 'moved'); } catch (_) {} } // the same game on a new line: the old one is dead
      P.hb = now;
      Object.assign(P, { name: acc.name, fr: acc.friends, aid: acc.id, ...cleanCar(m.car, m.col), plate: cleanPlate(m.plate), own: cleanOwn(m.own), look: cleanLook(m.look, acc.have, P.boss), mods: cleanMods(m.mods, acc.have, P.boss), horns: hornsOf(acc.have, P.boss) }); P.nw = m.r === 1; this.keep(P);
      for (const o of this.players.values()) { if (o === P || !o.name) continue; const friend = isFriend(P, o);
        try { o.ws.send(JSON.stringify({ t: 'j', id: P.id, name: P.name, car: P.car, col: P.col, plate: P.plate || '', ...(P.own ? { own: P.own } : {}), ...(P.look ? { look: P.look } : {}), ...(P.mods ? { mods: P.mods } : {}), friend })); } catch (_) {}
        ws.send(JSON.stringify({ t: 'j', id: o.id, name: o.name, car: o.car, col: o.col, plate: o.plate || '', ...(o.own ? { own: o.own } : {}), ...(o.look ? { look: o.look } : {}), ...(o.mods ? { mods: o.mods } : {}), friend })); }
      if (P.sid) ws.send(JSON.stringify({ t: 'y' })); return; } // the game knows now that the others can see it
    // how a player is when no place comes: 1 online with no place given, 2 away, 0 back
    if (m.t === 's' && P.name) { const st = m.s === 1 || m.s === 2 ? m.s : 0; if (st === 1) P.p = null; this.heardFrom(P, st, now); this.keep(P); return; }
    if (m.t === 'c' && P.name) { if (now - (P.chatT || 0) < 700) return; const to = this.players.get(m.to), text = cleanChat(m.text);
      if (!to || to === P || !to.name || !text || !isFriend(P, to)) return; P.chatT = now;
      try { to.ws.send(JSON.stringify({ t: 'c', from: P.id, name: P.name, text })); } catch (_) {} ws.send(JSON.stringify({ t: 'cs', to: to.id, text })); return; }
    if (m.t === 'g' && P.name) { if (now - (P.chatT || 0) < 700) return; const text = cleanChat(m.text); if (!text) return; P.chatT = now; this.useN += 2;
      const r = await this.env.ACCOUNTS.get(this.env.ACCOUNTS.idFromName('accounts')).convoySay(P.aid); if (!r) { ws.send(JSON.stringify({ t: 'e', why: 'noconvoy' })); return; }
      const rooms = await this.env.LOBBY.get(this.env.LOBBY.idFromName('lobby')).roomsOf(r.to), msg = { t: 'gm', name: r.name, text };
      for (const [room, names] of Object.entries(rooms)) { if (room === this.room) this.deliver(names, msg); else this.env.ROOM.get(this.env.ROOM.idFromName(room)).deliver(names, msg).catch(() => {}); }
      return; }
    if (m.t === 'v' && P.name) { // walkie-talkie set-up notes, passed only between members of one convoy
      P.vq = (P.vq || []).filter(t => now - t < 10000); if (P.vq.length >= 150) return; P.vq.push(now);
      const d = m.d; if (!d || typeof d !== 'object' || JSON.stringify(d).length > 12000) return;
      if (!P.cv || now - P.cv.t > 15000) { const r = await this.env.ACCOUNTS.get(this.env.ACCOUNTS.idFromName('accounts')).convoySay(P.aid); P.cv = r ? { t: now, name: r.name, to: r.to } : { t: now, to: [] }; }
      const want = String(m.to || '').toLowerCase(), to = (P.cv.to || []).filter(n => m.to === '*' || n.toLowerCase() === want); if (!to.length) return;
      // voice clips (the backup path when phones can't link directly) keep to a daily share of the free allowance, so driving and chat never run out
      const clip = typeof d.a === 'string', day = new Date(now).toISOString().slice(0, 10);
      if (clip) { if (this.vDay !== day) { this.vDay = day; this.vCost = 0; } if (this.vCost > VOICE_BUDGET) { if (!P.vCapT || now - P.vCapT > 60000) { P.vCapT = now; ws.send(JSON.stringify({ t: 'e', why: 'voicecap' })); } return; } this.vCost += .05; if (now - (P.kept || 0) > 2000) this.keep(P); }
      let rooms; if (clip && m.to === '*' && P.vr && now - P.vr.t < 15000) rooms = P.vr.rooms;
      else { rooms = await this.env.LOBBY.get(this.env.LOBBY.idFromName('lobby')).roomsOf(to); this.useN++; if (clip) { this.vCost += 1; if (m.to === '*') P.vr = { t: now, rooms }; } }
      const msg = { t: 'vm', from: P.cv.name, d };
      for (const [room, names] of Object.entries(rooms)) { if (room === this.room) this.deliver(names, msg); else { this.useN++; if (clip) this.vCost += 1; this.env.ROOM.get(this.env.ROOM.idFromName(room)).deliver(names, msg).catch(() => {}); } }
      return; }
    // the horn, for whoever is near enough to hear it: at most about six blasts a second, and letting go always gets through
    if (m.t === 'b' && P.name && P.p) { const h = hornOf(m.h, P.horns); if (h === null || h && now - (P.hornT || 0) < 150) return; if (h) P.hornT = now; const out = JSON.stringify({ t: 'b', id: P.id, h }); for (const o of this.players.values()) if (o !== P && o.p && Math.hypot(o.p.x - P.p.x, o.p.y - P.p.y) < HORN_M) try { o.ws.send(out); } catch (_) {} return; }
    if (m.t === 'p' && P.name) { const p = { x: +m.x, y: +m.y, h: +m.h, v: +m.v }, b = believable(P.p, p, now); if (!b) { this.pace(P, { i: 500, e: 0 }); return; } // a jump too soon after the last one: the game tries again
      P.p = { ...p, t: now, jump: b === 'jump' ? now : (P.p && P.p.jump) || 0 };
      this.heardFrom(P, 0, now); // a new driver shows as online at once
      // how often this car needs to be heard from now on, and whether somebody near it should speak up
      let pc = { i: REST, e: 0 }; for (const o of this.players.values()) if (o !== P && o.p) { pc = both(pc, paceFor(P, o, now)); if (o.nw) this.pace(o, both(o.pc || OLD, paceFor(o, P, now))); } if (P.nw) this.pace(P, pc);
      if (now - (P.kept || 0) > 2000) this.keep(P);
      const out = JSON.stringify({ t: 'p', id: P.id, x: Math.round(p.x * 10) / 10, y: Math.round(p.y * 10) / 10, h: Math.round(p.h * 1000) / 1000, v: Math.round(p.v * 10) / 10, ...(m.s === 1 || m.s === -1 || m.s === 2 ? { s: m.s } : {}),
        ...(Number.isFinite(m.k) && Math.abs(m.k) < 1e10 && Math.abs(m.w) < 9 && Math.abs(m.a) < 99 ? { k: Math.round(m.k), w: Math.round(m.w * 1000) / 1000, a: Math.round(m.a * 10) / 10 } : {}) }); // s: turn signal, -1 left, 1 right, 2 hazard. k: the sender's clock, w: how fast it turns, a: how fast it speeds up
      for (const o of this.players.values()) { if (o === P || !o.p) continue; if (now - o.hearT > (o.hear.includes(P.id) ? 2000 : 250) || b === 'jump') { o.hear = nearest(o, [...this.players.values()]); o.hearT = now; } if (o.hear.includes(P.id)) try { o.ws.send(out); } catch (_) {} }
    }
  }
  pace(o, pc) { if (!o.nw || (o.pc && o.pc.i === pc.i && o.pc.e === pc.e)) return; o.pc = pc; try { o.ws.send(JSON.stringify({ t: 'r', ...pc })); } catch (_) {} }
  async deliver(names, msg) { const want = names.map(n => n.toLowerCase()), s = JSON.stringify(msg); for (const o of this.players.values()) if (o.name && want.includes(o.name.toLowerCase())) try { o.ws.send(s); } catch (_) {} }
  sendTo(P, pick, obj) { const s = JSON.stringify(obj); for (const o of this.players.values()) if (o !== P) try { o.ws.send(s); } catch (_) {} }
  async webSocketClose(ws) { this.drop(ws); }
  async webSocketError(ws) { this.drop(ws); }
  drop(ws) { const a = ws.deserializeAttachment(); if (this.env.DEV === '1') console.log('room', this.room, 'drop', JSON.stringify(a)); const P = a && this.players.get(a.id); if (!P) return; this.players.delete(a.id); if (P.told !== undefined) this.gone.push({ name: P.name, ...(P.p ? { x: P.p.x, y: P.p.y, h: P.p.h } : {}), s: P.st || (P.p ? 0 : 1), at: Date.now(), t: P.hb || 0 }); this.sendTo(null, null, { t: 'l', id: a.id }); this.tellLobby(); this.tellWhere(); }
}

const OWNER = 'ajeem', OWNER_SINCE = Date.UTC(2026, 11, 28, 7, 40);
// accounts: a name and a car, opened anywhere with the private code; only a salted hash of the code's secret part is kept
export class Accounts extends DurableObject {
  constructor(ctx, env) { super(ctx, env); this.sql = ctx.storage.sql; this.sql.exec('CREATE TABLE IF NOT EXISTS acc (id TEXT PRIMARY KEY, salt TEXT, hash TEXT, name TEXT UNIQUE COLLATE NOCASE, car INTEGER, col INTEGER, made INTEGER, seen INTEGER)');
    // friends: one row per pair, a asked b; ok = 1 once b accepted
    this.sql.exec('CREATE TABLE IF NOT EXISTS fr (a TEXT, b TEXT, ok INTEGER, made INTEGER, PRIMARY KEY (a, b))');
    // convoys: a group of up to 8 friends with one shared chat; in = 1 once a player accepted the invite
    this.sql.exec('CREATE TABLE IF NOT EXISTS cv (id TEXT PRIMARY KEY, leader TEXT, made INTEGER)'); this.sql.exec('CREATE TABLE IF NOT EXISTS cvm (cv TEXT, acc TEXT, inv TEXT, joined INTEGER, PRIMARY KEY (cv, acc))'); this.made = []; this.rw = new RewardStore(this.sql, id => this.isOwner(id)); }
  // the owner's own player, who may teleport in the game. The name alone isn't enough: an account made later under a freed name is somebody else's
  isOwner(id) { const r = [...this.sql.exec('SELECT name, made FROM acc WHERE id = ?', id)][0]; return !!r && r.name.toLowerCase() === OWNER && (r.made < OWNER_SINCE || this.env.DEV === '1'); }
  convoyOf(id) { const r = [...this.sql.exec('SELECT cv FROM cvm WHERE acc = ? AND joined = 1', id)][0]; return r ? r.cv : null; }
  convoyInfo(id) { const cid = this.convoyOf(id);
    const invites = [...this.sql.exec('SELECT cvm.cv AS id, acc.name AS by FROM cvm JOIN acc ON acc.id = cvm.inv WHERE cvm.acc = ? AND cvm.joined = 0', id)];
    if (!cid) return { convoy: null, invites };
    const c = [...this.sql.exec('SELECT * FROM cv WHERE id = ?', cid)][0], members = [...this.sql.exec('SELECT acc.name AS name, cvm.joined AS joined, cvm.acc AS aid FROM cvm JOIN acc ON acc.id = cvm.acc WHERE cvm.cv = ?', cid)];
    return { convoy: { id: cid, members: members.map(m => ({ name: m.name, leader: m.aid === c.leader, waiting: !m.joined })) }, invites }; }
  async convoySay(aid) { const row = [...this.sql.exec('SELECT id, name FROM acc WHERE id = ?', String(aid))][0]; if (!row) return null; const cid = this.convoyOf(row.id); if (!cid) return null;
    return { name: row.name, to: [...this.sql.exec('SELECT acc.name AS name FROM cvm JOIN acc ON acc.id = cvm.acc WHERE cvm.cv = ? AND cvm.joined = 1', cid)].map(r => r.name) }; }
  async check(code) { const k = splitCode(code); if (!k) return null; const row = [...this.sql.exec('SELECT * FROM acc WHERE id = ?', k.id)][0]; return row && row.hash === await hashSecret(crypto.subtle, row.salt, k.secret) ? row : null; }
  friendNames(id) { return [...this.sql.exec('SELECT acc.name AS name FROM fr JOIN acc ON acc.id = (CASE WHEN fr.a = ? THEN fr.b ELSE fr.a END) WHERE (fr.a = ? OR fr.b = ?) AND fr.ok = 1', id, id, id)].map(r => r.name); }
  async who(code) { const row = await this.check(code); return row ? { id: row.id, name: row.name, friends: this.friendNames(row.id).map(n => n.toLowerCase()), have: this.rw.have(row.id) } : null; }
  // the owner's own game money: only adminWeb calls this, after the sign-in. The whole name must be right, and nobody but that player is touched
  async ownerMoney(name, fill) { const row = [...this.sql.exec('SELECT id, name FROM acc WHERE name = ?', String(name || '').trim().slice(0, 16))][0]; if (!row) return { error: 'noplayer' }; if (fill) this.rw.fill(row.id);
    return { name: row.name, money: this.rw.money(row.id), have: this.rw.have(row.id).length, full: FULL }; }
  async handle(op, b) {
    const subtle = crypto.subtle, now = Date.now();
    if (op === 'new') { const name = cleanName(b.name); if (!name) return { error: 'name' };
      this.made = this.made.filter(t => now - t < 3600e3); if (this.made.length > 300) return { error: 'busy' }; this.made.push(now);
      if ([...this.sql.exec('SELECT 1 FROM acc WHERE name = ?', name)].length) return { error: 'taken' };
      for (let tries = 0; tries < 5; tries++) { const code = newCode(n => crypto.getRandomValues(new Uint8Array(n))), { id, secret } = splitCode(code);
        if ([...this.sql.exec('SELECT 1 FROM acc WHERE id = ?', id)].length) continue;
        const salt = [...crypto.getRandomValues(new Uint8Array(12))].map(x => x.toString(16).padStart(2, '0')).join(''), c = cleanCar(b.car, b.col);
        this.sql.exec('INSERT INTO acc VALUES (?, ?, ?, ?, ?, ?, ?, ?)', id, salt, await hashSecret(subtle, salt, secret), name, c.car, c.col, now, now);
        return { code, name, ...c }; }
      return { error: 'busy' }; }
    const row = await this.check(b.code); if (!row) return { error: 'code' }; const k = { id: row.id };
    if (op.startsWith('friend')) return this.friendOp(op, row, b, now);
    if (op.startsWith('convoy')) return this.convoyOp(op, row, b, now);
    if (op.startsWith('help')) return this.helpOp(op, row, b, now);
    if (op.startsWith('reward')) { const t = this.env.DEV === '1' ? Number(b.now) || now + (Number(this.env.CLOCK) || 0) * 3600e3 : now; // on a test server the clock can be set
      if (op === 'rewardMove') { const from = await this.check(b.from); if (from) this.rw.move(from.id, k.id); return this.rw.state(k.id, t); }
      // a pembarian, for a friend only. Their game is told at once if they are on the road, and otherwise hears it with its next friends list
      if (op === 'rewardGift') { const them = [...this.sql.exec('SELECT id, name FROM acc WHERE name = ?', String(b.name || ''))][0]; if (!them || them.id === k.id || !this.friendNames(k.id).includes(them.name)) return { error: 'notfriend' };
        const r = this.rw.gift(row, them.id, b, t); if (r.gave && !r.again) await this.tell([them.name], { t: 'gf' }).catch(() => {}); return r; }
      if (this.env.DEV !== '1') delete b.ev; return this.rw.handle(op, k.id, b, t); }
    if (op === 'open') { this.sql.exec('UPDATE acc SET seen = ? WHERE id = ?', now, k.id); return { name: row.name, car: row.car, col: row.col }; }
    if (op === 'save') { const c = cleanCar(b.car, b.col); this.sql.exec('UPDATE acc SET car = ?, col = ?, seen = ? WHERE id = ?', c.car, c.col, now, k.id); return { ok: true, ...c }; }
    if (op === 'delete') { this.leave(k.id); this.sql.exec('DELETE FROM acc WHERE id = ?', k.id); this.sql.exec('DELETE FROM fr WHERE a = ? OR b = ?', k.id, k.id); this.sql.exec('DELETE FROM cvm WHERE acc = ?', k.id); this.rw.drop(k.id); return { ok: true }; }
    return { error: 'op' };
  }
  // a truck that broke down on a delivery: its driver calls the friends who are online, and one of them drives there. The rules and the bonus are in rewards.js
  async tell(names, msg) { if (!names.length) return 0; const rooms = await this.env.LOBBY.get(this.env.LOBBY.idFromName('lobby')).roomsOf(names); let n = 0; for (const [room, who] of Object.entries(rooms)) { n += who.length; await this.env.ROOM.get(this.env.ROOM.idFromName(room)).deliver(who, msg).catch(() => {}); } return n; }
  async helpOp(op, me, b, now) { const T = this.env.DEV === '1' ? now + (Number(this.env.CLOCK) || 0) * 3600e3 : now, nameOf = id => ([...this.sql.exec('SELECT name FROM acc WHERE id = ?', id)][0] || {}).name;
    if (op === 'helpCall') { const x = Math.round(+b.x), y = Math.round(+b.y); if (!(Math.abs(x) < 2e5 && Math.abs(y) < 2e5)) return { error: 'place' }; const id = this.rw.call(me.id, x, y, T); if (!id) return { error: 'soon' }; return { id, sent: await this.tell(this.friendNames(me.id), { t: 'hp', id, name: me.name, x, y }) }; }
    if (op === 'helpOff') { const id = this.rw.uncall(me.id); if (id) await this.tell(this.friendNames(me.id), { t: 'hx', id, name: me.name }); return { ok: true }; }
    const c = this.rw.called(b.id, T), who = c && c.acc !== me.id && nameOf(c.acc); if (!who || !this.friendNames(me.id).includes(who)) return { error: 'over' };
    if (op === 'helpComing') { await this.tell([who], { t: 'ha', id: c.id, name: me.name }); return { ok: true }; }
    if (op === 'helpDone') { const [p] = await this.env.LOBBY.get(this.env.LOBBY.idFromName('lobby')).presence([me.name]); if (!p.online || Math.hypot(p.x - c.x, p.y - c.y) > 300) return { error: 'far' }; // the room tells the lobby where everybody is every 20 s, so the game asks again
      if (!this.rw.called(b.id, T)) return { error: 'over' }; const r = this.rw.helped(c, me.id, T); await this.tell([who], { t: 'hk', id: c.id, name: me.name, pay: r.mine }); return { ok: true, name: who, paid: r.theirs, state: this.rw.state(me.id, T) }; }
    return { error: 'op' }; }
  friendOp(op, me, b, now) {
    const list = () => ({ me: me.name, friends: this.friendNames(me.id).map(name => ({ name })),
      incoming: [...this.sql.exec('SELECT acc.name AS name FROM fr JOIN acc ON acc.id = fr.a WHERE fr.b = ? AND fr.ok = 0', me.id)].map(r => r.name),
      outgoing: [...this.sql.exec('SELECT acc.name AS name FROM fr JOIN acc ON acc.id = fr.b WHERE fr.a = ? AND fr.ok = 0', me.id)].map(r => r.name), ...this.convoyInfo(me.id), gifts: this.rw.gifts(me.id) });
    if (op === 'friends') return list();
    const them = [...this.sql.exec('SELECT id, name FROM acc WHERE name = ?', String(b.name || '').trim())][0];
    if (!them) return { error: 'noplayer' }; if (them.id === me.id) return { error: 'self' };
    const ab = [...this.sql.exec('SELECT * FROM fr WHERE a = ? AND b = ?', me.id, them.id)][0], ba = [...this.sql.exec('SELECT * FROM fr WHERE a = ? AND b = ?', them.id, me.id)][0];
    if (op === 'friendAdd') {
      if (ba) { this.sql.exec('UPDATE fr SET ok = 1 WHERE a = ? AND b = ?', them.id, me.id); return list(); } // they asked first: now friends
      if (!ab) { const n = [...this.sql.exec('SELECT COUNT(*) AS n FROM fr WHERE a = ? OR b = ?', me.id, me.id)][0].n, recent = [...this.sql.exec('SELECT COUNT(*) AS n FROM fr WHERE a = ? AND ok = 0 AND made > ?', me.id, now - 3600e3)][0].n;
        if (n >= 60) return { error: 'full' }; if (recent >= 20) return { error: 'busy' };
        this.sql.exec('INSERT INTO fr VALUES (?, ?, 0, ?)', me.id, them.id, now); }
      return list(); }
    if (op === 'friendAccept') { if (ba) this.sql.exec('UPDATE fr SET ok = 1 WHERE a = ? AND b = ?', them.id, me.id); return list(); }
    if (op === 'friendRemove') { this.sql.exec('DELETE FROM fr WHERE (a = ? AND b = ?) OR (a = ? AND b = ?)', me.id, them.id, them.id, me.id); return list(); }
    return { error: 'op' };
  }
  leave(id) { const cid = this.convoyOf(id); if (!cid) return; this.sql.exec('DELETE FROM cvm WHERE cv = ? AND acc = ?', cid, id);
    const left = [...this.sql.exec('SELECT acc FROM cvm WHERE cv = ? AND joined = 1', cid)];
    if (!left.length) { this.sql.exec('DELETE FROM cvm WHERE cv = ?', cid); this.sql.exec('DELETE FROM cv WHERE id = ?', cid); } // the last one out ends the convoy
    else if ([...this.sql.exec('SELECT 1 FROM cv WHERE id = ? AND leader = ?', cid, id)].length) this.sql.exec('UPDATE cv SET leader = ? WHERE id = ?', left[0].acc, cid); }
  convoyOp(op, me, b, now) {
    const list = () => this.friendOp('friends', me, b, now);
    if (op === 'convoyStart') { if (this.convoyOf(me.id)) return list(); const cid = [...crypto.getRandomValues(new Uint8Array(8))].map(x => x.toString(16).padStart(2, '0')).join('');
      this.sql.exec('INSERT INTO cv VALUES (?, ?, ?)', cid, me.id, now); this.sql.exec('DELETE FROM cvm WHERE acc = ? AND joined = 0', me.id); this.sql.exec('INSERT INTO cvm VALUES (?, ?, ?, 1)', cid, me.id, me.id); return list(); }
    if (op === 'convoyLeave') { this.leave(me.id); return list(); }
    if (op === 'convoyInvite') { const cid = this.convoyOf(me.id); if (!cid) return { error: 'noconvoy' };
      const them = [...this.sql.exec('SELECT id FROM acc WHERE name = ?', String(b.name || ''))][0]; if (!them || !this.friendNames(me.id).some(n => n.toLowerCase() === String(b.name).toLowerCase())) return { error: 'notfriend' };
      if ([...this.sql.exec('SELECT COUNT(*) AS n FROM cvm WHERE cv = ?', cid)][0].n >= 8) return { error: 'full' };
      this.sql.exec('INSERT OR IGNORE INTO cvm VALUES (?, ?, ?, 0)', cid, them.id, me.id); return list(); }
    if (op === 'convoyAccept') { const inv = [...this.sql.exec('SELECT * FROM cvm WHERE cv = ? AND acc = ? AND joined = 0', String(b.id || ''), me.id)][0]; if (!inv) return list();
      if ([...this.sql.exec('SELECT COUNT(*) AS n FROM cvm WHERE cv = ? AND joined = 1', inv.cv)][0].n >= 8) return { error: 'full' };
      this.leave(me.id); this.sql.exec('UPDATE cvm SET joined = 1 WHERE cv = ? AND acc = ?', inv.cv, me.id); this.sql.exec('DELETE FROM cvm WHERE acc = ? AND joined = 0', me.id); return list(); }
    if (op === 'convoyDecline') { this.sql.exec('DELETE FROM cvm WHERE cv = ? AND acc = ? AND joined = 0', String(b.id || ''), me.id); return list(); }
    return { error: 'op' };
  }
}
