// Checks the Orders part of the admin page against a local server, never the live one, while the photo upload isn't in the game: the same set-up as admin-api.mjs, then  node online/test/orders-admin.mjs [http://127.0.0.1:8787]
const B = process.argv[2] || 'http://127.0.0.1:8787'; let bad = 0, ck = ''; const ok = (n, c, x) => { console.log(c ? 'ok  ' : 'FAIL', n, c ? '' : JSON.stringify(x)); if (!c) bad++; };
const adm = async (op, b) => { const r = await fetch(B + '/admin/' + op, { method: 'POST', headers: { Origin: B, Cookie: ck }, body: JSON.stringify(b || {}) }), c = r.headers.get('set-cookie'); if (c) ck = c.split(';')[0]; return r.json(); };
const pay = { op: 'pay', name: 'Test Name', acc: '00-01 23 45x', mob: '+673 000 0000' };
ok('no sign-in, no saving', (await adm('set', pay)).error === 'signin'); ok('no sign-in, no reading', (await adm('data')).error === 'signin'); await adm('login', { password: 'test-only-password' });
let r = (await adm('data')).orders; ok('starts empty and off', r && !r.wait.length && !r.open.length && !r.done.length && !r.pay.name && !r.pay.acc && !r.pay.mob && !r.pay.open && !r.ready && r.game === false && !('use' in r), r);
ok('details saved', (await adm('set', pay)).ok); r = (await adm('data')).orders; ok('details kept, letters dropped', r.pay.name === 'Test Name' && r.pay.acc === '00012345' && r.pay.mob === '+673 000 0000' && r.ready && !r.pay.open, r);
ok('orders cannot be opened yet', (await adm('set', { op: 'orders', open: true })).error === 'notyet'); ok('still off', !(await adm('data')).orders.pay.open);
for (const p of ['/order/new', '/order/state', '/photo/read', '/config', '/', '/health']) { const q = await fetch(B + p, p[1] === 'o' || p[1] === 'p' ? { method: 'POST', body: JSON.stringify({ kind: 'car', email: 'a@example.com' }) } : {}), t = await q.text(); ok('nothing of it at ' + p, !/Test Name|00012345|673 000|BEJ /.test(t), t); }
await adm('set', { op: 'pay', name: '', acc: '', mob: '' }); r = (await adm('data')).orders; ok('details can be removed', !r.ready && !r.pay.name && !r.pay.acc && !r.pay.mob, r);
const w = (await adm('data')); ok('the rest of the page still answers', w.days.length === 30 && w.up.rooms && w.up.accounts && w.areas && w.trips && w.stores);
console.log(bad ? bad + ' FAILED' : 'all good'); process.exit(bad ? 1 : 0);
