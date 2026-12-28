// Bejaurr's files on the phone. The page itself always comes from the network, and it names each game file with a fingerprint of its contents (?h=..., made by tools/files.mjs).
// So a saved file is used for as long as its contents are the same, and after an update only the files that changed are downloaded: there is no version number to change here.
// Downloaded areas live in their own cache (bejaurr-packs-*) and are never cleared here.
const KEEP = 'bejaurr-files', CDN = /(^|\.)(cdn\.jsdelivr\.net|unpkg\.com|cdnjs\.cloudflare\.com)$/, scope = self.registration.scope;
const mark = async b => [...new Uint8Array(await crypto.subtle.digest('SHA-256', b))].slice(0, 6).map(x => x.toString(16).padStart(2, '0')).join('');
self.addEventListener('install', () => self.skipWaiting());
// moving over from an older version: its saved files are taken along under their fingerprints, not downloaded again
self.addEventListener('activate', e => e.waitUntil((async () => {
  const to = await caches.open(KEEP);
  for (const k of await caches.keys()) { if (k === KEEP || !k.startsWith('bejaurr-') || k.startsWith('bejaurr-packs')) continue;
    try { const from = await caches.open(k);
      for (const r of await from.keys()) { try { const u = new URL(r.url), res = await from.match(r); if (!res) continue;
        if (u.origin !== self.location.origin) { await to.put(r, res); continue; }
        if (!res.ok || !/\.(js|json|bin|jpe?g|png|webp|mp3|ogg|wav|gltf|glb)$/.test(u.pathname)) continue;
        u.search = '?h=' + await mark(await res.clone().arrayBuffer()); await to.put(u.href, res); } catch (_) {} } } catch (_) {}
    await caches.delete(k); }
  await self.clients.claim(); })()));
const tell = async (id, m) => { const c = id && await self.clients.get(id); if (c) c.postMessage(m); };
self.addEventListener('fetch', e => {
  const r = e.request; if (r.method !== 'GET' || r.headers.has('range')) return;
  const u = new URL(r.url), same = u.origin === self.location.origin, h = same && u.searchParams.get('h'), late = h && u.searchParams.has('late'), key = h ? u.origin + u.pathname + '?h=' + h : r;
  if (!same && !CDN.test(u.hostname)) return; // the online server, radio streams and the rest go straight to the network
  if (same && (r.mode === 'navigate' || u.pathname.endsWith('/') || u.pathname.endsWith('.html') || u.pathname.endsWith('sw.js'))) return;
  e.respondWith((async () => {
    let c = null; try { c = await caches.open(KEEP); } catch (_) { return fetch(r); }
    const hit = await c.match(key).catch(() => null);
    if (h) { if (hit) return hit;
      const res = await fetch(key, { cache: 'no-cache' }); if (!res.ok) return res;
      // kept only if it is the very file the page asked for; if a newer version went live while this page was opening, the page is told, so it can start again on the new one
      const b = await res.arrayBuffer(), ok = await mark(b) === h, out = new Response(b, { status: 200, headers: { 'Content-Type': res.headers.get('Content-Type') || 'application/octet-stream' } });
      if (ok) e.waitUntil(c.put(key, out.clone()).catch(() => {})); else e.waitUntil(tell(e.clientId, { t: 'newer', file: u.pathname }));
      return ok || !late ? out : new Response('', { status: 409 }); } // late: a script for a page that is already running. One of a newer version doesn't fit it and stopped with an error, so it isn't handed over
    const net = fetch(r).then(res => { if (res.ok || res.type === 'opaque') c.put(r, res.clone()).catch(() => {}); return res; }).catch(() => hit || Response.error());
    if (hit) { e.waitUntil(net.catch(() => {})); return hit; }
    return net; })()); });
// once the game has started, files that the newest page no longer names are let go
self.addEventListener('message', e => { const L = e.data && e.data.t === 'files' && e.data.list; if (!L || typeof L !== 'object' || Object.keys(L).length < 20) return;
  e.waitUntil((async () => { const c = await caches.open(KEEP), want = new Set(Object.keys(L).map(f => new URL(f + '?h=' + L[f], scope).href));
    for (const r of await c.keys()) if (new URL(r.url).searchParams.has('h') && !want.has(r.url)) await c.delete(r);
    // on a first visit most files come in before this helper is there. They are taken over from the browser's own store, without any download, so that the second visit is a quick one too
    for (const u of Array.isArray(e.data.used) ? e.data.used : []) { if (!want.has(u) || await c.match(u)) continue; try { const res = await fetch(u, { cache: 'only-if-cached', mode: 'same-origin' }); if (!res.ok) continue; const b = await res.arrayBuffer();
        if (await mark(b) === new URL(u).searchParams.get('h')) await c.put(u, new Response(b, { status: 200, headers: { 'Content-Type': res.headers.get('Content-Type') || 'application/octet-stream' } })); } catch (_) {} }
    // small files that the running game may ask for much later: kept now, while they are still the ones that fit it
    for (const f of Array.isArray(e.data.soon) ? e.data.soon.slice(0, 20) : []) { const u = new URL(f + '?h=' + L[f], scope).href; if (!L[f] || await c.match(u)) continue; try { const res = await fetch(u, { cache: 'no-cache', priority: 'low' }); if (!res.ok) continue; const b = await res.arrayBuffer(); if (await mark(b) === L[f]) await c.put(u, new Response(b, { status: 200, headers: { 'Content-Type': res.headers.get('Content-Type') || 'text/javascript' } })); } catch (_) {} } })()); });
