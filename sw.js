// Bejaurr offline cache: game files load from the phone after the first visit, and refresh in the background.
// The page itself always comes from the network, so the Update button sees new versions. Change VERSION when big data files change.
const VERSION = 'bejaurr-2026-12-26a';
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim())));
const CDN = /(^|\.)(cdn\.jsdelivr\.net|unpkg\.com|cdnjs\.cloudflare\.com)$/;
self.addEventListener('fetch', e => {
  const r = e.request; if (r.method !== 'GET' || r.headers.has('range')) return;
  const u = new URL(r.url), same = u.origin === self.location.origin;
  if (!same && !CDN.test(u.hostname)) return; // the online server, radio streams and the rest go straight to the network
  if (same && (r.mode === 'navigate' || u.pathname.endsWith('/') || u.pathname.endsWith('.html') || u.pathname.endsWith('sw.js'))) return;
  e.respondWith(caches.open(VERSION).then(async c => {
    const hit = await c.match(r);
    const net = fetch(r).then(res => { if (res.ok || res.type === 'opaque') c.put(r, res.clone()).catch(() => {}); return res; }).catch(() => hit || Response.error());
    if (hit) { e.waitUntil(net.catch(() => {})); return hit; }
    return net; }));
});
