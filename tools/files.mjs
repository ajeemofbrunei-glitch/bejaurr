// Lists the game's files with a fingerprint of each one's contents, inside index.html, so that after an update a phone downloads only the files that changed.
// Run it after ANY change to a data, code or asset file and before every push to main:   node tools/files.mjs
// To only check that the list is right (this is what the job on GitHub does):              node tools/files.mjs --check
// After a merge conflict in the list, keep either side and run it again.
import fs from 'fs'; import path from 'path'; import { createHash } from 'crypto'; import { execSync } from 'child_process'; import { fileURLToPath } from 'url';
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'), A = '/*files*/', B = '/*end files*/';
const SKIP = /^(sw\.js|wrangler\.toml|manifest\.webmanifest|data\.js|data-kb\.js|data-east\.raw\.js)$|LICENSE|\.(md|txt|html)$|^assets\/ui\//; // not loaded by the game, or named in the page's style where no fingerprint can go
const list = execSync('git ls-files -co --exclude-standard', { cwd: root, encoding: 'utf8' }).split('\n').filter(f => (/^(assets|places|posts|houses)\//.test(f) || /^[^/]+\.(js|json|bin)$/.test(f)) && !SKIP.test(f) && fs.existsSync(path.join(root, f))).sort();
const H = {}; for (const f of list) H[f] = createHash('sha256').update(fs.readFileSync(path.join(root, f))).digest('hex').slice(0, 12);
const page = path.join(root, 'index.html'), old = fs.readFileSync(page, 'utf8'), i = old.indexOf(A), j = old.indexOf(B); if (i < 0 || j < i) throw new Error('index.html has lost its file list markers');
let s = old.slice(0, i) + A + '\n' + JSON.stringify(H, null, 0).replace(/","/g, '",\n"') + '\n' + old.slice(j);
s = s.replace(/<script src="([\w.-]+\.js)(\?h=\w+)?"><\/script>/g, (m, f) => H[f] ? `<script src="${f}?h=${H[f]}"></script>` : m);
if (process.argv.includes('--check')) { if (s !== old) { console.error('The file list in index.html is out of date. Run: node tools/files.mjs'); process.exit(1); } console.log('The file list is right:', list.length, 'files'); }
else { fs.writeFileSync(page, s); console.log(list.length, 'files listed', s === old ? '(no change)' : '(index.html updated)'); }
