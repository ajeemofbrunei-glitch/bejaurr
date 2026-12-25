var __defProp = Object.defineProperty;
var __name = (target, value) => __defProp(target, "name", { value, configurable: true });

// src/worker.js
import { DurableObject } from "cloudflare:workers";

// src/core.js
var ZONES = [[-1e9, 12e3], [12e3, 34e3], [34e3, 56e3], [56e3, 1e9]];
var ROOM_MAX = 24;
var SEND_MAX = 12;
var NEAR_M = 2500;
var zoneOf = /* @__PURE__ */ __name((x) => Math.max(0, ZONES.findIndex(([a, b]) => x >= a && x < b)), "zoneOf");
var BADW = "fuck|shit|bitch|cunt|dick|pussy|nigg|babi|pukima|puki|bodoh|sial|lanchau|pantat|kontol|anjing";
var BAD = /(fuck|shit|bitch|cunt|dick|pussy|nigg|babi|pukima|puki|bodoh|sial|lanchau|pantat|kontol|anjing)/i;
function cleanName(n) {
  n = String(n || "").replace(/\s+/g, " ").trim();
  if (!/^[A-Za-z0-9 _.-]{3,16}$/.test(n)) return null;
  if (BAD.test(n.replace(/[^A-Za-z]/g, ""))) return null;
  return n;
}
__name(cleanName, "cleanName");
var cleanCar = /* @__PURE__ */ __name((k, col) => ({ car: Number.isInteger(k) && k >= 0 && k < 64 ? k : 0, col: Number.isInteger(col) && col >= 0 && col < 64 ? col : 0 }), "cleanCar");
function makeLimiter() {
  return { tokens: 20, last: Date.now(), over: 0 };
}
__name(makeLimiter, "makeLimiter");
function allow(L) {
  const now = Date.now();
  L.tokens = Math.min(20, L.tokens + (now - L.last) / 1e3 * 20);
  L.last = now;
  if (L.tokens >= 1) {
    L.tokens -= 1;
    L.over = Math.max(0, L.over - 0.05);
    return "ok";
  }
  L.over += 1;
  return L.over > 60 ? "kick" : "drop";
}
__name(allow, "allow");
function believable(prev, p, now) {
  if (![p.x, p.y, p.h, p.v].every(Number.isFinite) || Math.abs(p.x) > 2e5 || Math.abs(p.y) > 2e5 || Math.abs(p.v) > 90) return false;
  if (!prev) return true;
  const dt = Math.max(0.05, (now - prev.t) / 1e3), d = Math.hypot(p.x - prev.x, p.y - prev.y);
  if (d <= 85 * dt + 5) return true;
  return now - (prev.jump || 0) > 3e3 ? "jump" : false;
}
__name(believable, "believable");
function nearest(me, others) {
  return others.filter((o) => o.id !== me.id && o.p && Math.hypot(o.p.x - me.p.x, o.p.y - me.p.y) < NEAR_M).sort((a, b) => Math.hypot(a.p.x - me.p.x, a.p.y - me.p.y) - Math.hypot(b.p.x - me.p.x, b.p.y - me.p.y)).slice(0, SEND_MAX).map((o) => o.id);
}
__name(nearest, "nearest");
var ABC = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ";
function newCode(rand) {
  const b = rand(16);
  let s = "";
  for (let i = 0; i < 16; i++) s += ABC[b[i] % 32];
  return s.slice(0, 4) + "-" + s.slice(4);
}
__name(newCode, "newCode");
function splitCode(c) {
  const m = /^([2-9A-HJ-NP-Z]{4})-([2-9A-HJ-NP-Z]{12})$/.exec(String(c || "").toUpperCase().trim());
  return m ? { id: m[1], secret: m[2] } : null;
}
__name(splitCode, "splitCode");
async function hashSecret(subtle, salt, secret) {
  const d = await subtle.digest("SHA-256", new TextEncoder().encode(salt + ":" + secret));
  return [...new Uint8Array(d)].map((b) => b.toString(16).padStart(2, "0")).join("");
}
__name(hashSecret, "hashSecret");
var BADG = new RegExp(BADW, "gi");
function cleanChat(t) {
  t = String(t || "").replace(/[\u0000-\u001f\u007f]/g, " ").replace(/\s+/g, " ").trim().slice(0, 120);
  return t ? t.replace(BADG, (m) => "*".repeat(m.length)) : null;
}
__name(cleanChat, "cleanChat");
var cleanGroup = /* @__PURE__ */ __name((g) => {
  g = String(g || "").toUpperCase().replace(/[^A-Z0-9]/g, "").slice(0, 12);
  return g.length >= 4 ? g : "";
}, "cleanGroup");

// src/worker.js
var ORIGINS = ["https://ajeemofbrunei-glitch.github.io"];
var cors = /* @__PURE__ */ __name((req, env) => {
  const o = req.headers.get("Origin") || "";
  const ok = ORIGINS.includes(o) || env.DEV === "1";
  return { "Access-Control-Allow-Origin": ok ? o || "*" : ORIGINS[0], "Access-Control-Allow-Methods": "POST, GET, OPTIONS", "Access-Control-Allow-Headers": "Content-Type", "Vary": "Origin" };
}, "cors");
var json = /* @__PURE__ */ __name((req, env, o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { "Content-Type": "application/json", ...cors(req, env) } }), "json");
var worker_default = {
  async fetch(req, env) {
    const u = new URL(req.url);
    if (req.method === "OPTIONS") return new Response(null, { headers: cors(req, env) });
    if (u.pathname === "/ws") {
      if (req.headers.get("Upgrade") !== "websocket") return new Response("expected a websocket", { status: 426 });
      const o = req.headers.get("Origin") || "";
      if (env.DEV !== "1" && !ORIGINS.includes(o)) return new Response("not allowed", { status: 403 });
      const zone = zoneOf(Number(u.searchParams.get("x")) || 0);
      const room = await env.LOBBY.get(env.LOBBY.idFromName("lobby")).pick(zone);
      return env.ROOM.get(env.ROOM.idFromName(room)).fetch(new Request(req.url + "&room=" + encodeURIComponent(room), req));
    }
    if (u.pathname.startsWith("/account/") && req.method === "POST") {
      if (Number(req.headers.get("Content-Length") || 0) > 400) return json(req, env, { error: "too big" }, 413);
      let body;
      try {
        body = await req.json();
      } catch (_) {
        return json(req, env, { error: "bad request" }, 400);
      }
      const r = await env.ACCOUNTS.get(env.ACCOUNTS.idFromName("accounts")).handle(u.pathname.slice(9), body);
      return json(req, env, r, r.error ? 400 : 200);
    }
    if (u.pathname === "/health") return json(req, env, { ok: true });
    return new Response("Bejaurr online", { headers: cors(req, env) });
  }
};
var Lobby = class extends DurableObject {
  static {
    __name(this, "Lobby");
  }
  constructor(ctx, env) {
    super(ctx, env);
    this.counts = /* @__PURE__ */ new Map();
  }
  async pick(zone) {
    let best = null;
    for (let k = 0; k < 50; k++) {
      const name = "z" + zone + "-" + k, n = this.counts.get(name) || 0;
      if (n < ROOM_MAX) {
        best = name;
        break;
      }
    }
    this.counts.set(best, (this.counts.get(best) || 0) + 1);
    return best;
  }
  async report(room, n) {
    if (n > 0) this.counts.set(room, n);
    else this.counts.delete(room);
  }
};
var Room = class extends DurableObject {
  static {
    __name(this, "Room");
  }
  constructor(ctx, env) {
    super(ctx, env);
    this.players = /* @__PURE__ */ new Map();
    this.room = null;
    this.nextId = 1;
    for (const ws of ctx.getWebSockets()) {
      const a = ws.deserializeAttachment();
      if (a) {
        this.players.set(a.id, { ...a, ws, lim: makeLimiter(), hear: [], hearT: 0 });
        this.nextId = Math.max(this.nextId, a.id + 1);
        this.room = a.room;
      }
    }
  }
  async fetch(req) {
    const u = new URL(req.url);
    this.room = u.searchParams.get("room");
    if (this.players.size >= 28) return new Response("room full", { status: 503 });
    const pair = new WebSocketPair(), [client, server] = Object.values(pair);
    this.ctx.acceptWebSocket(server);
    const id = this.nextId++;
    server.serializeAttachment({ id, room: this.room });
    this.players.set(id, { id, room: this.room, ws: server, lim: makeLimiter(), hear: [], hearT: 0, name: null });
    server.send(JSON.stringify({ t: "w", id, room: this.room }));
    this.tellLobby();
    return new Response(null, { status: 101, webSocket: client });
  }
  tellLobby() {
    this.env.LOBBY.get(this.env.LOBBY.idFromName("lobby")).report(this.room, this.players.size).catch(() => {
    });
  }
  async webSocketMessage(ws, msg) {
    const a = ws.deserializeAttachment(), P = this.players.get(a && a.id);
    if (!P) {
      ws.close(1008, "unknown");
      return;
    }
    if (typeof msg !== "string" || msg.length > 300) return;
    const ok = allow(P.lim);
    if (ok === "kick") {
      if (this.env.DEV === "1") console.log("kick", P.id);
      ws.close(1008, "too many messages");
      return;
    }
    if (ok === "drop") return;
    let m;
    try {
      m = JSON.parse(msg);
    } catch (_) {
      return;
    }
    const now = Date.now();
    if (m.t === "hi") {
      const name = cleanName(m.name);
      if (!name) {
        ws.send(JSON.stringify({ t: "e", why: "name" }));
        return;
      }
      Object.assign(P, { name, grp: cleanGroup(m.grp), ...cleanCar(m.car, m.col) });
      ws.serializeAttachment({ id: P.id, room: this.room, name: P.name, car: P.car, col: P.col, grp: P.grp });
      for (const o of this.players.values()) {
        if (o === P || !o.name) continue;
        const friend = !!P.grp && P.grp === o.grp;
        try {
          o.ws.send(JSON.stringify({ t: "j", id: P.id, name: P.name, car: P.car, col: P.col, friend }));
        } catch (_) {
        }
        ws.send(JSON.stringify({ t: "j", id: o.id, name: o.name, car: o.car, col: o.col, friend }));
      }
      return;
    }
    if (m.t === "c" && P.name) {
      if (now - (P.chatT || 0) < 700) return;
      const to = this.players.get(m.to), text = cleanChat(m.text);
      if (!to || to === P || !to.name || !text || !P.grp || P.grp !== to.grp) return;
      P.chatT = now;
      try {
        to.ws.send(JSON.stringify({ t: "c", from: P.id, name: P.name, text }));
      } catch (_) {
      }
      ws.send(JSON.stringify({ t: "cs", to: to.id, text }));
      return;
    }
    if (m.t === "p" && P.name) {
      const p = { x: +m.x, y: +m.y, h: +m.h, v: +m.v }, b = believable(P.p, p, now);
      if (!b) return;
      P.p = { ...p, t: now, jump: b === "jump" ? now : P.p && P.p.jump || 0 };
      const out = JSON.stringify({ t: "p", id: P.id, x: Math.round(p.x * 10) / 10, y: Math.round(p.y * 10) / 10, h: Math.round(p.h * 1e3) / 1e3, v: Math.round(p.v * 10) / 10 });
      for (const o of this.players.values()) {
        if (o === P || !o.p) continue;
        if (now - o.hearT > 2e3) {
          o.hear = nearest(o, [...this.players.values()]);
          o.hearT = now;
        }
        if (o.hear.includes(P.id)) try {
          o.ws.send(out);
        } catch (_) {
        }
      }
    }
  }
  sendTo(P, pick, obj) {
    const s = JSON.stringify(obj);
    for (const o of this.players.values()) if (o !== P) try {
      o.ws.send(s);
    } catch (_) {
    }
  }
  async webSocketClose(ws) {
    this.drop(ws);
  }
  async webSocketError(ws) {
    this.drop(ws);
  }
  drop(ws) {
    const a = ws.deserializeAttachment();
    if (this.env.DEV === "1") console.log("room", this.room, "drop", JSON.stringify(a));
    if (!a || !this.players.has(a.id)) return;
    this.players.delete(a.id);
    this.sendTo(null, null, { t: "l", id: a.id });
    this.tellLobby();
  }
};
var Accounts = class extends DurableObject {
  static {
    __name(this, "Accounts");
  }
  constructor(ctx, env) {
    super(ctx, env);
    this.sql = ctx.storage.sql;
    this.sql.exec("CREATE TABLE IF NOT EXISTS acc (id TEXT PRIMARY KEY, salt TEXT, hash TEXT, name TEXT UNIQUE COLLATE NOCASE, car INTEGER, col INTEGER, made INTEGER, seen INTEGER)");
    this.made = [];
  }
  async handle(op, b) {
    const subtle = crypto.subtle, now = Date.now();
    if (op === "new") {
      const name = cleanName(b.name);
      if (!name) return { error: "name" };
      this.made = this.made.filter((t) => now - t < 36e5);
      if (this.made.length > 300) return { error: "busy" };
      this.made.push(now);
      if ([...this.sql.exec("SELECT 1 FROM acc WHERE name = ?", name)].length) return { error: "taken" };
      for (let tries = 0; tries < 5; tries++) {
        const code = newCode((n) => crypto.getRandomValues(new Uint8Array(n))), { id, secret } = splitCode(code);
        if ([...this.sql.exec("SELECT 1 FROM acc WHERE id = ?", id)].length) continue;
        const salt = [...crypto.getRandomValues(new Uint8Array(12))].map((x) => x.toString(16).padStart(2, "0")).join(""), c = cleanCar(b.car, b.col);
        this.sql.exec("INSERT INTO acc VALUES (?, ?, ?, ?, ?, ?, ?, ?)", id, salt, await hashSecret(subtle, salt, secret), name, c.car, c.col, now, now);
        return { code, name, ...c };
      }
      return { error: "busy" };
    }
    const k = splitCode(b.code);
    if (!k) return { error: "code" };
    const row = [...this.sql.exec("SELECT * FROM acc WHERE id = ?", k.id)][0];
    if (!row || row.hash !== await hashSecret(subtle, row.salt, k.secret)) return { error: "code" };
    if (op === "open") {
      this.sql.exec("UPDATE acc SET seen = ? WHERE id = ?", now, k.id);
      return { name: row.name, car: row.car, col: row.col };
    }
    if (op === "save") {
      const c = cleanCar(b.car, b.col);
      this.sql.exec("UPDATE acc SET car = ?, col = ?, seen = ? WHERE id = ?", c.car, c.col, now, k.id);
      return { ok: true, ...c };
    }
    if (op === "delete") {
      this.sql.exec("DELETE FROM acc WHERE id = ?", k.id);
      return { ok: true };
    }
    return { error: "op" };
  }
};

// node_modules/wrangler/templates/middleware/middleware-ensure-req-body-drained.ts
var drainBody = /* @__PURE__ */ __name(async (request, env, _ctx, middlewareCtx) => {
  try {
    return await middlewareCtx.next(request, env);
  } finally {
    try {
      if (request.body !== null && !request.bodyUsed) {
        const reader = request.body.getReader();
        while (!(await reader.read()).done) {
        }
      }
    } catch (e) {
      console.error("Failed to drain the unused request body.", e);
    }
  }
}, "drainBody");
var middleware_ensure_req_body_drained_default = drainBody;

// node_modules/wrangler/templates/middleware/middleware-miniflare3-json-error.ts
function reduceError(e) {
  return {
    name: e?.name,
    message: e?.message ?? String(e),
    stack: e?.stack,
    cause: e?.cause === void 0 ? void 0 : reduceError(e.cause)
  };
}
__name(reduceError, "reduceError");
var jsonError = /* @__PURE__ */ __name(async (request, env, _ctx, middlewareCtx) => {
  try {
    return await middlewareCtx.next(request, env);
  } catch (e) {
    const error = reduceError(e);
    const body = JSON.stringify(error);
    const headers = {
      "Content-Type": "application/json",
      "MF-Experimental-Error-Stack": "true"
    };
    const encoded = encodeURIComponent(body);
    if (encoded.length <= 8192) {
      headers["MF-Experimental-Error-Stack-Payload"] = encoded;
    }
    return new Response(body, { status: 500, headers });
  }
}, "jsonError");
var middleware_miniflare3_json_error_default = jsonError;

// .wrangler/tmp/bundle-SmEcmc/middleware-insertion-facade.js
var __INTERNAL_WRANGLER_MIDDLEWARE__ = [
  middleware_ensure_req_body_drained_default,
  middleware_miniflare3_json_error_default
];
var middleware_insertion_facade_default = worker_default;

// node_modules/wrangler/templates/middleware/common.ts
var __facade_middleware__ = [];
function __facade_register__(...args) {
  __facade_middleware__.push(...args.flat());
}
__name(__facade_register__, "__facade_register__");
function __facade_invokeChain__(request, env, ctx, dispatch, middlewareChain) {
  const [head, ...tail] = middlewareChain;
  const middlewareCtx = {
    dispatch,
    next(newRequest, newEnv) {
      return __facade_invokeChain__(newRequest, newEnv, ctx, dispatch, tail);
    }
  };
  return head(request, env, ctx, middlewareCtx);
}
__name(__facade_invokeChain__, "__facade_invokeChain__");
function __facade_invoke__(request, env, ctx, dispatch, finalMiddleware) {
  return __facade_invokeChain__(request, env, ctx, dispatch, [
    ...__facade_middleware__,
    finalMiddleware
  ]);
}
__name(__facade_invoke__, "__facade_invoke__");

// .wrangler/tmp/bundle-SmEcmc/middleware-loader.entry.ts
var __Facade_ScheduledController__ = class ___Facade_ScheduledController__ {
  constructor(scheduledTime, cron, noRetry) {
    this.scheduledTime = scheduledTime;
    this.cron = cron;
    this.#noRetry = noRetry;
  }
  scheduledTime;
  cron;
  static {
    __name(this, "__Facade_ScheduledController__");
  }
  #noRetry;
  noRetry() {
    if (!(this instanceof ___Facade_ScheduledController__)) {
      throw new TypeError("Illegal invocation");
    }
    this.#noRetry();
  }
};
function wrapExportedHandler(worker) {
  if (__INTERNAL_WRANGLER_MIDDLEWARE__ === void 0 || __INTERNAL_WRANGLER_MIDDLEWARE__.length === 0) {
    return worker;
  }
  for (const middleware of __INTERNAL_WRANGLER_MIDDLEWARE__) {
    __facade_register__(middleware);
  }
  const fetchDispatcher = /* @__PURE__ */ __name(function(request, env, ctx) {
    if (worker.fetch === void 0) {
      throw new Error("Handler does not export a fetch() function.");
    }
    return worker.fetch(request, env, ctx);
  }, "fetchDispatcher");
  return {
    ...worker,
    fetch(request, env, ctx) {
      const dispatcher = /* @__PURE__ */ __name(function(type, init) {
        if (type === "scheduled" && worker.scheduled !== void 0) {
          const controller = new __Facade_ScheduledController__(
            Date.now(),
            init.cron ?? "",
            () => {
            }
          );
          return worker.scheduled(controller, env, ctx);
        }
      }, "dispatcher");
      return __facade_invoke__(request, env, ctx, dispatcher, fetchDispatcher);
    }
  };
}
__name(wrapExportedHandler, "wrapExportedHandler");
function wrapWorkerEntrypoint(klass) {
  if (__INTERNAL_WRANGLER_MIDDLEWARE__ === void 0 || __INTERNAL_WRANGLER_MIDDLEWARE__.length === 0) {
    return klass;
  }
  for (const middleware of __INTERNAL_WRANGLER_MIDDLEWARE__) {
    __facade_register__(middleware);
  }
  return class extends klass {
    #fetchDispatcher = /* @__PURE__ */ __name((request, env, ctx) => {
      this.env = env;
      this.ctx = ctx;
      if (super.fetch === void 0) {
        throw new Error("Entrypoint class does not define a fetch() function.");
      }
      return super.fetch(request);
    }, "#fetchDispatcher");
    #dispatcher = /* @__PURE__ */ __name((type, init) => {
      if (type === "scheduled" && super.scheduled !== void 0) {
        const controller = new __Facade_ScheduledController__(
          Date.now(),
          init.cron ?? "",
          () => {
          }
        );
        return super.scheduled(controller);
      }
    }, "#dispatcher");
    fetch(request) {
      return __facade_invoke__(
        request,
        this.env,
        this.ctx,
        this.#dispatcher,
        this.#fetchDispatcher
      );
    }
  };
}
__name(wrapWorkerEntrypoint, "wrapWorkerEntrypoint");
var WRAPPED_ENTRY;
if (typeof middleware_insertion_facade_default === "object") {
  WRAPPED_ENTRY = wrapExportedHandler(middleware_insertion_facade_default);
} else if (typeof middleware_insertion_facade_default === "function") {
  WRAPPED_ENTRY = wrapWorkerEntrypoint(middleware_insertion_facade_default);
}
var middleware_loader_entry_default = WRAPPED_ENTRY;
export {
  Accounts,
  Lobby,
  Room,
  __INTERNAL_WRANGLER_MIDDLEWARE__,
  middleware_loader_entry_default as default
};
//# sourceMappingURL=worker.js.map
