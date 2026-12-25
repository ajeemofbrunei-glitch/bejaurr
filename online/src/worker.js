// Bejaurr online server for Cloudflare Workers: a lobby that hands out rooms by map zone, rooms that pass car positions on, and player accounts.
import { DurableObject } from 'cloudflare:workers';
import { zoneOf, ROOM_MAX, cleanName, cleanCar, cleanChat, cleanGroup, makeLimiter, allow, believable, nearest, newCode, splitCode, hashSecret } from './core.js';
const ORIGINS = ['https://ajeemofbrunei-glitch.github.io'];
const cors = (req, env) => { const o = req.headers.get('Origin') || ''; const ok = ORIGINS.includes(o) || (env.DEV === '1'); return { 'Access-Control-Allow-Origin': ok ? o || '*' : ORIGINS[0], 'Access-Control-Allow-Methods': 'POST, GET, OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type', 'Vary': 'Origin' }; };
const json = (req, env, o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'Content-Type': 'application/json', ...cors(req, env) } });

export default {
  async fetch(req, env) {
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
      return json(req, env, r, r.error ? 400 : 200);
    }
    if (u.pathname === '/health') return json(req, env, { ok: true });
    return new Response('Bejaurr online', { headers: cors(req, env) });
  }
};

// the lobby keeps how many players each room has, and fills the emptiest room of the player's zone first
export class Lobby extends DurableObject {
  constructor(ctx, env) { super(ctx, env); this.counts = new Map(); }
  async pick(zone) {
    let best = null; for (let k = 0; k < 50; k++) { const name = 'z' + zone + '-' + k, n = this.counts.get(name) || 0; if (n < ROOM_MAX) { best = name; break; } }
    this.counts.set(best, (this.counts.get(best) || 0) + 1); return best; // counted now so a burst of joins spreads out; the room corrects it
  }
  async report(room, n) { if (n > 0) this.counts.set(room, n); else this.counts.delete(room); }
}

// a room: players' sockets, each player's latest position, and who hears whom
export class Room extends DurableObject {
  constructor(ctx, env) { super(ctx, env); this.players = new Map(); this.room = null; this.nextId = 1;
    for (const ws of ctx.getWebSockets()) { const a = ws.deserializeAttachment(); if (a) { this.players.set(a.id, { ...a, ws, lim: makeLimiter(), hear: [], hearT: 0 }); this.nextId = Math.max(this.nextId, a.id + 1); this.room = a.room; } } }
  async fetch(req) {
    const u = new URL(req.url); this.room = u.searchParams.get('room');
    if (this.players.size >= 28) return new Response('room full', { status: 503 });
    const pair = new WebSocketPair(), [client, server] = Object.values(pair);
    this.ctx.acceptWebSocket(server);
    const id = this.nextId++; server.serializeAttachment({ id, room: this.room });
    this.players.set(id, { id, room: this.room, ws: server, lim: makeLimiter(), hear: [], hearT: 0, name: null });
    server.send(JSON.stringify({ t: 'w', id, room: this.room }));
    this.tellLobby();
    return new Response(null, { status: 101, webSocket: client });
  }
  tellLobby() { this.env.LOBBY.get(this.env.LOBBY.idFromName('lobby')).report(this.room, this.players.size).catch(() => {}); }
  async webSocketMessage(ws, msg) {
    const a = ws.deserializeAttachment(), P = this.players.get(a && a.id); if (!P) { ws.close(1008, 'unknown'); return; }
    if (typeof msg !== 'string' || msg.length > 300) return;
    const ok = allow(P.lim); if (ok === 'kick') { if (this.env.DEV === '1') console.log('kick', P.id); ws.close(1008, 'too many messages'); return; } if (ok === 'drop') return;
    let m; try { m = JSON.parse(msg); } catch (_) { return; }
    const now = Date.now();
    if (m.t === 'hi') { const name = cleanName(m.name); if (!name) { ws.send(JSON.stringify({ t: 'e', why: 'name' })); return; }
      Object.assign(P, { name, grp: cleanGroup(m.grp), ...cleanCar(m.car, m.col) }); ws.serializeAttachment({ id: P.id, room: this.room, name: P.name, car: P.car, col: P.col, grp: P.grp });
      // a player never learns another's friends code, only whether it matches theirs
      for (const o of this.players.values()) { if (o === P || !o.name) continue; const friend = !!P.grp && P.grp === o.grp;
        try { o.ws.send(JSON.stringify({ t: 'j', id: P.id, name: P.name, car: P.car, col: P.col, friend })); } catch (_) {}
        ws.send(JSON.stringify({ t: 'j', id: o.id, name: o.name, car: o.car, col: o.col, friend })); }
      return; }
    if (m.t === 'c' && P.name) { if (now - (P.chatT || 0) < 700) return; const to = this.players.get(m.to), text = cleanChat(m.text);
      if (!to || to === P || !to.name || !text || !P.grp || P.grp !== to.grp) return; P.chatT = now;
      try { to.ws.send(JSON.stringify({ t: 'c', from: P.id, name: P.name, text })); } catch (_) {} ws.send(JSON.stringify({ t: 'cs', to: to.id, text })); return; }
    if (m.t === 'p' && P.name) { const p = { x: +m.x, y: +m.y, h: +m.h, v: +m.v }, b = believable(P.p, p, now); if (!b) return;
      P.p = { ...p, t: now, jump: b === 'jump' ? now : (P.p && P.p.jump) || 0 };
      const out = JSON.stringify({ t: 'p', id: P.id, x: Math.round(p.x * 10) / 10, y: Math.round(p.y * 10) / 10, h: Math.round(p.h * 1000) / 1000, v: Math.round(p.v * 10) / 10 });
      for (const o of this.players.values()) { if (o === P || !o.p) continue; if (now - o.hearT > 2000) { o.hear = nearest(o, [...this.players.values()]); o.hearT = now; } if (o.hear.includes(P.id)) try { o.ws.send(out); } catch (_) {} }
    }
  }
  sendTo(P, pick, obj) { const s = JSON.stringify(obj); for (const o of this.players.values()) if (o !== P) try { o.ws.send(s); } catch (_) {} }
  async webSocketClose(ws) { this.drop(ws); }
  async webSocketError(ws) { this.drop(ws); }
  drop(ws) { const a = ws.deserializeAttachment(); if (this.env.DEV === '1') console.log('room', this.room, 'drop', JSON.stringify(a)); if (!a || !this.players.has(a.id)) return; this.players.delete(a.id); this.sendTo(null, null, { t: 'l', id: a.id }); this.tellLobby(); }
}

// accounts: a name and a car, opened anywhere with the private code; only a salted hash of the code's secret part is kept
export class Accounts extends DurableObject {
  constructor(ctx, env) { super(ctx, env); this.sql = ctx.storage.sql; this.sql.exec('CREATE TABLE IF NOT EXISTS acc (id TEXT PRIMARY KEY, salt TEXT, hash TEXT, name TEXT UNIQUE COLLATE NOCASE, car INTEGER, col INTEGER, made INTEGER, seen INTEGER)'); this.made = []; }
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
    const k = splitCode(b.code); if (!k) return { error: 'code' };
    const row = [...this.sql.exec('SELECT * FROM acc WHERE id = ?', k.id)][0]; if (!row || row.hash !== await hashSecret(subtle, row.salt, k.secret)) return { error: 'code' };
    if (op === 'open') { this.sql.exec('UPDATE acc SET seen = ? WHERE id = ?', now, k.id); return { name: row.name, car: row.car, col: row.col }; }
    if (op === 'save') { const c = cleanCar(b.car, b.col); this.sql.exec('UPDATE acc SET car = ?, col = ?, seen = ? WHERE id = ?', c.car, c.col, now, k.id); return { ok: true, ...c }; }
    if (op === 'delete') { this.sql.exec('DELETE FROM acc WHERE id = ?', k.id); return { ok: true }; }
    return { error: 'op' };
  }
}
