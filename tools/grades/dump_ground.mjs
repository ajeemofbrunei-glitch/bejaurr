import { serve, launch, open, testCopy } from './lib_game.mjs'; import fs from 'fs';
const [repo, out] = process.argv.slice(2), d = testCopy(repo, '/tmp/dg-' + process.pid, '{ TERR, get R3() { return R3; } }'), s = await serve(d), b = await launch();
const g = await open(b, s.port, 'time=day&muted=1&weather=clear&packs=all&graphics=fast', { timeout: 110000 }); 
const r = await g.page.evaluate(() => JSON.stringify({ x0: T.TERR.x0, y0: T.TERR.y0, step: T.TERR.step, T: T.TERR.T, N: T.TERR.N, tiles: [...T.TERR.map.values()].map(t => [t.ti, t.tj, [...t.g].map(v => +v.toFixed(2))]) })); fs.writeFileSync(out, r); console.log(r.length); process.exit(0);
