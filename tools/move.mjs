// Points the game at its new address, in the page and in the online server at once.
//   node tools/move.mjs https://play.example.com/ try    only a phone that opens the old address with ?move=1 is moved; everyone else plays on as before
//   node tools/move.mjs https://play.example.com/        everyone: the old address no longer opens the game and sends players on with what is kept on their phone
//   node tools/move.mjs off                              no move at all
// Going back to off can't bring players back who have moved: what they do at the new address stays there. Run tools/files.mjs after it.
import fs from 'fs'; const a = process.argv[2] || '', all = process.argv[3] !== 'try' && a !== 'off'; let u = '';
if (process.argv[3] && process.argv[3] !== 'try') { console.error('The second word can only be try'); process.exit(1); }
if (a !== 'off') { try { const x = new URL(a); if (x.protocol !== 'https:' || x.pathname !== '/' || x.search || x.hash || /github\.io$/.test(x.hostname)) throw 0; u = x.href; } catch (_) { console.error('Give the full new address, like https://play.example.com/ , or off'); process.exit(1); } }
const root = new URL('../', import.meta.url), set = (f, re, to) => { const p = new URL(f, root), s = fs.readFileSync(p, 'utf8'); if ((s.match(re) || []).length !== 1) throw new Error(f + ' has lost its line ' + re); fs.writeFileSync(p, s.replace(re, (_, x, y) => x + to + y)); };
for (const f of ['index.html', 'online/src/worker.js']) set(f, /(\bSITE = ')[^']*(')/g, u); set('index.html', /(\bALL = )(?:true|false)(, here)/g, String(all));
console.log(!u ? 'The game stays where it is' : all ? 'Everyone now moves to ' + u : 'Only phones that open the old address with ?move=1 move to ' + u);
