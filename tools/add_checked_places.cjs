// Puts the rows of tools/checked_places.csv into the game's lists, in the lists' own order. Run again after any rebuild of these files; a row that is already there is left alone, so running it twice changes nothing.
// usage: node tools/add_checked_places.cjs search    data-search.js (find a place and drive there) and data-homes.js (kampongs for the home search)
'use strict';
const fs = require('fs'), path = require('path'), root = path.join(__dirname, '..'), what = process.argv[2], file = f => path.join(root, f);
const cells = l => { const o = []; let c = '', q = false; for (let i = 0; i < l.length; i++) { const h = l[i]; if (q) { if (h === '"') { if (l[i + 1] === '"') { c += h; i++; } else q = false; } else c += h; } else if (h === '"') q = true; else if (h === ',') { o.push(c); c = ''; } else c += h; } o.push(c); return o; };
const [H, ...L] = fs.readFileSync(path.join(__dirname, 'checked_places.csv'), 'utf8').split('\n').filter(l => l && !l.startsWith('#')).map(cells), rows = L.map(r => Object.fromEntries(H.map((h, i) => [h, r[i]])));
const clean = s => (s || '').replace(/[|`\\$]/g, ' ').trim();
if (what === 'search') {
  let s = fs.readFileSync(file('data-search.js'), 'utf8'); const i = s.indexOf('`') + 1, j = s.lastIndexOf('`'), lines = s.slice(i, j).split('\n'); let n = 0;
  for (const r of rows) { const l = [r.kind, clean(r.name), clean(r.also), clean(r.where), r.x + ',' + r.y, r.road].join('|'); if (lines.includes(l)) continue; let at = lines.findIndex(q => { const [k, m] = q.split('|'); return k === r.kind && m.localeCompare(clean(r.name)) > 0; }); if (at < 0) { at = lines.length; while (at && lines[at - 1].split('|')[0] !== r.kind) at--; if (!at) at = lines.length; } lines.splice(at, 0, l); n++; }
  fs.writeFileSync(file('data-search.js'), s.slice(0, i) + lines.join('\n') + s.slice(j)); console.log('data-search.js:', n, 'added,', lines.length, 'places');
  s = fs.readFileSync(file('data-homes.js'), 'utf8'); const a = s.indexOf('=', s.indexOf('window.BEJ_HOMES')) + 1, b = s.lastIndexOf('}') + 1, D = JSON.parse(s.slice(a, b)); n = 0;
  for (const r of rows.filter(r => r.kind === 'village')) { const d = r.where.split(', ').pop(), x = +r.x, y = +r.y; if (D.a.some(q => q[0] === r.name && Math.hypot(q[4] - x, q[5] - y) < 5000)) continue; D.a.push([r.name, 'k', '', d, x, y]); n++; } // at the end: the roads and house numbers point at areas by their place in the list
  let f = 0; for (const q of D.a) if (q[0] === 'Perumahan Negara Mentiri Kawasan A' && !q[3]) { q[3] = 'Brunei-Muara'; f++; } // its own point lies in that district
  // slips in the open map's road names, one source of each named in ROAD_CORRECTIONS.csv
  const SLIP = { 'SImpang 70': 'Simpang 70', 'Simpang Simpang 455': 'Simpang 455', 'Simpang Simpang 49-8': 'Simpang 49-8', 'Jalan Lorong Satu. Barat': 'Jalan Lorong Satu Barat', 'Jalan Kecil Lumut-Singai Bakong': 'Jalan Kecil Lumut-Sungai Bakong', 'Jalan Kecil Lumut-Singai Tali': 'Jalan Kecil Lumut-Sungai Tali' };
  for (const n of ['162-7', '373-8', '39-32', '189-22', '262', '612-20', '185-2', '125-21']) SLIP[n] = 'Simpang ' + n; let t = 0; for (const q of D.r) if (SLIP[q[0]]) { q[0] = SLIP[q[0]]; t++; } for (const q of D.n) if (SLIP[q[1]]) { q[1] = SLIP[q[1]]; t++; }
  fs.writeFileSync(file('data-homes.js'), s.slice(0, a) + JSON.stringify(D) + s.slice(b)); console.log('data-homes.js:', n, 'kampongs added,', f, 'district filled in,', t, 'road names tidied,', D.a.length, 'areas');
} else { console.error('usage: node tools/add_checked_places.cjs search'); process.exit(1); }
