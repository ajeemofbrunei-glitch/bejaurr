// Check the RTB radio streams and the player's own data service from a plain request
const RTB = 'https://d2kziuzkf9oizb.cloudfront.net/';
for (const p of ['rd001/playlist.m3u8?id=6', 'rd003/playlist.m3u8?id=7', 'rd005/playlist.m3u8?id=4']) {
  for (const origin of ['https://ajeemofbrunei-glitch.github.io', 'https://rtb-player.glueapi.io']) {
    try { const r = await fetch(RTB + p, { headers: { Origin: origin } }); const t = await r.text();
      console.log('STREAM', p, origin, r.status, 'acao=' + r.headers.get('access-control-allow-origin'), t.slice(0, 160).replace(/\n/g, ' / '));
      const m = t.split('\n').find(l => l && !l.startsWith('#')); if (m) { const u = new URL(m, RTB + p).href; const r2 = await fetch(u, { headers: { Origin: origin } }); const t2 = await r2.text(); console.log('   child', r2.status, 'acao=' + r2.headers.get('access-control-allow-origin'), t2.slice(0, 200).replace(/\n/g, ' / '));
        const seg = t2.split('\n').find(l => l && !l.startsWith('#')); if (seg) { const r3 = await fetch(new URL(seg, u).href, { headers: { Origin: origin } }); console.log('   segment', r3.status, r3.headers.get('content-type'), (await r3.arrayBuffer()).byteLength, 'bytes'); } }
    } catch (e) { console.log('STREAM', p, 'error', e.message); }
  }
}
for (const m of ['OPTIONS', 'POST']) { try { const r = await fetch('https://rtb.glueapi.io/v3/content-asset-view', { method: m, headers: { Origin: 'https://rtb-player.glueapi.io', 'Access-Control-Request-Method': 'POST', 'Content-Type': 'application/json' }, body: m === 'POST' ? '{}' : undefined }); console.log('API', m, r.status, 'acao=' + r.headers.get('access-control-allow-origin'), (await r.text()).slice(0, 200)); } catch (e) { console.log('API', m, 'error', e.message); } }
