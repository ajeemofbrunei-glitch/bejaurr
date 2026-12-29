// A stand-in for Cloudflare, so that the real server (online/src/worker.js) runs in plain Node with nothing installed: objects that fall asleep after 10 quiet seconds and wake with only what they kept,
// their SQLite (node:sqlite), and sockets. Used by presence.mjs (made-up players and a made-up clock) and local.mjs (a server for real browsers). Node 22.15 or newer
import { readFileSync } from 'node:fs'; import { registerHooks } from 'node:module'; import { DatabaseSync } from 'node:sqlite';
registerHooks({ resolve: (s, c, n) => s === 'cloudflare:workers' ? { url: 'data:text/javascript,export class DurableObject { constructor(ctx, env) { this.ctx = ctx; this.env = env; } }', shortCircuit: true } : n(s, c), load: (u, c, n) => u.endsWith('.html') ? { format: 'module', shortCircuit: true, source: 'export default ' + JSON.stringify(readFileSync(new URL(u), 'utf8')) } : n(u, c) });
const Real = globalThis.Response; globalThis.Response = class extends Real { constructor(b, o = {}) { if (o.status === 101) { super(null, { status: 200 }); Object.defineProperty(this, 'status', { value: 101 }); this.webSocket = o.webSocket; } else super(b, o); } };
globalThis.WebSocketRequestResponsePair = class { constructor(a, b) { this.request = a; this.response = b; } };
// one line: the far end (client) and the object's end (server). deaf: the network has gone quiet, and neither side is told
class End { constructor() { this.at = null; this.deaf = false; this.got = []; this.onmsg = null; this.onend = null; this.open = true; }
  send(s) { if (!this.open) throw new Error('closed'); const o = this.peer; if (this.deaf || o.deaf) return; if (o.onmsg) o.onmsg(s); else o.got.push(s); }
  close(code = 1005, why = '') { if (!this.open) return; this.open = false; const o = this.peer; if (o.open && !this.deaf && !o.deaf) { o.open = false; if (o.onend) o.onend(code, why); } }
  serializeAttachment(a) { const s = structuredClone(a); if (JSON.stringify(s).length > 16000) throw new Error('too big'); this.at = s; } deserializeAttachment() { return this.at && structuredClone(this.at); } }
globalThis.WebSocketPair = class { constructor() { const a = new End(), b = new End(); a.peer = b; b.peer = a; this[0] = a; this[1] = b; } };
export async function makeWorld(src = '../src/worker.js', vars = {}) {
  const W = await import(src), stats = { req: 0, rows: 0, wakes: 0 }, env = { DEV: '1', ...vars }, all = [];
  const space = Cls => { const M = new Map(); all.push(M); const slot = name => { let o = M.get(name); if (!o) { o = { name, socks: new Set(), db: new DatabaseSync(':memory:'), auto: null, obj: null, last: 0, busy: 0 };
        const sql = { exec(q, ...a) { if (/^\s*(INSERT|UPDATE|DELETE|REPLACE)/i.test(q)) stats.rows++; return o.db.prepare(q).all(...a.map(v => v === undefined ? null : typeof v === 'boolean' ? +v : v))[Symbol.iterator](); } };
        o.ctx = { storage: { sql }, getWebSockets: () => [...o.socks], setWebSocketAutoResponse: p => { o.auto = p; }, waitUntil() {},
          acceptWebSocket: ws => { o.socks.add(ws); ws.onmsg = s => { if (o.auto && s === o.auto.request) { try { ws.send(o.auto.response); } catch (_) {} return; } stats.req += .05; run(o, x => x.webSocketMessage(ws, s)).catch(() => {}); }; ws.onend = (c, r) => { run(o, x => x.webSocketClose(ws, c, r, true)).catch(() => {}); o.socks.delete(ws); }; } };
        M.set(name, o); } return o; };
      const wake = o => { const now = Date.now(); if (!o.obj || !o.busy && now - o.last > 10000) { o.obj = new Cls(o.ctx, env); stats.wakes++; } o.last = now; return o.obj; };
      const run = async (o, f) => { o.busy++; try { return await f(wake(o)); } catch (e) { stats.err = e; if (!/planned/.test(e.message)) console.error('server:', o.name, e.message); throw e; } finally { o.busy--; o.last = Date.now(); } };
      return { idFromName: n => n, slots: M, get: name => new Proxy({}, { get: (_, k) => k === 'then' ? undefined : (...a) => { stats.req++; const o = slot(name); if (api.fail && api.fail(name, k)) return Promise.reject(new Error('planned')); return run(o, x => k === 'fetch' ? x.fetch(...a) : x[k](...a.map(v => structuredClone(v)))); } }) }; };
  env.LOBBY = space(W.Lobby); env.ROOM = space(W.Room); env.ACCOUNTS = space(W.Accounts);
  const settle = async () => { for (let i = 0; i < 12; i++) await new Promise(r => setImmediate(r)); };
  const api = { env, stats, settle, fail: null, fetch: (req, ctx) => { stats.http = (stats.http || 0) + 1; return W.default.fetch(req, env, ctx || { waitUntil() {} }); },
    post: async (op, b) => (await api.fetch(new Request('http://x/account/' + op, { method: 'POST', body: JSON.stringify(b) }))).json(),
    join: async (x, sid = '') => (await api.fetch(new Request('http://x/ws?x=' + x + (sid ? '&s=' + sid : ''), { headers: { Upgrade: 'websocket' } }))).webSocket };
  return api;
}
