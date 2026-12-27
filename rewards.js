// Rewards for the truck deliveries: what this player has earned and bought, as the server says (online/src/rewards.js). Loaded with the deliveries only (questOK in index.html).
// Game money only: it is earned by driving and has nothing to do with BND, mine-pay.js or the photo orders. The screens are in quests-game.js, and in styles.js on the Choose your car screen.
window.BEJ_REWARDS = (() => {
  // the plan, pay and prices to show before the server has answered; the server's own list decides. online/test/rewards-api.mjs checks that the two are the same
  const PLAN = [['mcdKB'], ['mcdSeria'], ['mcdGadong'], ['mcdJer'], ['mcdTilong'], ['mcdAirport', 'mcdLambak'], []], PAY = { mcdKB: 150, mcdSeria: 100, mcdGadong: 30, mcdJer: 15, mcdTilong: 35, mcdAirport: 30, mcdLambak: 30 };
  const PRICE = { plate: 900, stripes: 100, ombak: 100, kotak: 100, kilat: 100, api: 100, race: 200, carbon: 200, belukar: 200, rimba: 200, harimau: 200, songket: 300, senja: 300, batik: 300, simpur: 300, galaksi: 300, rfive: 100, rsteel: 100, rmulti: 150, rmesh: 150, rmag: 150, rsix: 150, rturbo: 200, rdish: 200, rwire: 200, rbead: 200, rgold: 300, rwireg: 300, slip: 100, sduck: 150, sroof: 150, sbar: 200, swing: 250, sgt: 400, tblue: 200, tpurple: 200, hslight: 100, hlow: 200, hlift: 300, fkit: 150, kkit: 100, bkit: 150, fbar: 150, kstep: 100, brear: 150 }; const SET = { kit: 350, steel: 350 }; // a whole body kit
  const TOLL = 3;
  const DAYS = ['Isnin (Monday)', 'Selasa (Tuesday)', 'Rabu (Wednesday)', 'Khamis (Thursday)', 'Jumaat (Friday)', 'Sabtu (Saturday)', 'Ahad (Sunday)'], KEY = 'bejaurr.rewards', A = () => window.BEJ_ACCOUNT, dayNo = () => Math.floor((Date.now() + 8 * 3600e3) / 864e5);
  let M = {}; try { M = JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (_) {} // { id: whose, s: the server's last answer, at: the day it came, wait: deliveries done but not told to the server yet }
  const keep = () => { try { localStorage.setItem(KEY, JSON.stringify(M)); } catch (_) {} }, heard = [], tell = () => { for (const f of heard) try { f(); } catch (e) { console.warn('rewards:', e.message); } };
  const id = () => A() && A().code ? A().code.slice(0, 4) : '', st = () => M.id === id() && id() && M.s || null, take = s => { if (!s || !Array.isArray(s.have)) return; if (M.id !== id()) M.wait = []; M.id = id(); M.s = s; M.at = dayNo(); keep(); tell(); };
  const post = async (op, b) => { const code = A().code, r = await Promise.race([A().post(op, { code, ...b }), new Promise((_, no) => setTimeout(() => no(new Error('no answer')), 8000))]); if (code !== A().code) throw new Error('another player now'); return r; };
  const R = { DAYS, get s() { return st(); }, get price() { return (st() || {}).price || PRICE; }, get sets() { return st() ? st().sets : SET; }, get plan() { return (st() || {}).plan || PLAN; }, get pay() { return (st() || {}).pay || PAY; }, get named() { return !!id(); }, get money() { return (st() || { money: 0 }).money; }, on: f => heard.push(f), has: x => !!st() && st().have.includes(x), get truck() { return !!st() && st().truck; }, get stores() { return (st() || { stores: [] }).stores; },
    get event() { return (st() || {}).event || null; }, // the surprises on the way, as the server has them
    get katok() { const s = st(); return s && s.katok ? M.at === dayNo() ? s.katok : { ...s.katok, left: Math.max(1, s.katok.left) } : null; }, // nasi katok: { pay, left today }
    get day() { const s = st(); return s && M.at === dayNo() ? s.day : (dayNo() + 3) % 7; },
    // the stores that pay now, as far as this phone knows; the server is asked again when a delivery starts
    get open() { const s = st(), d = R.day; return s && M.at === dayNo() ? s.open : d === 6 ? Object.keys(R.pay) : R.plan[d]; },
    paidToday: k => { const s = st(); return !!s && M.at === dayNo() && s.paid.includes(k); }, payDay: k => R.plan.findIndex(l => l.includes(k)),
    async load() { if (!R.named) { tell(); return false; } try { if (A().from) { const r = await post('rewardMove', { from: A().from }); if (r.error) return false; A().moved(); take(r); }
        for (const w of M.id === id() ? (M.wait || []).slice() : []) { const { k, ...o } = w, r = await post(k ? 'rewardKatokDone' : 'rewardDone', o); M.wait = M.wait.filter(x => x.job !== w.job); keep(); take(r.state); } // told now, after a weak signal
        const r = await post('rewards'); if (r.error) return false; take(r); return true; } catch (_) { return false; } },
    // { job, pay } or { error: 'notoday' | 'net' | ... }
    async start(store) { try { const r = store === 'katok' ? await post('rewardKatok', {}) : await post('rewardStart', { store, ...(R.want !== undefined ? { ev: R.want } : {}) }); /* want: for tests, and only a test server listens */ take(r.state); return r; } catch (_) { return { error: 'net' }; } },
    // { paid } or { wait: true } when the server can't be reached: it is told later
    async done(job, stars, less, k) { if (M.id !== id()) { M = { id: id() }; } M.wait = [...(M.wait || []).filter(w => w.job !== job), { job, stars, ...(less ? { less: 1 } : {}), ...(k ? { k } : {}) }].slice(-5); keep(); try { const r = await post(k ? 'rewardKatokDone' : 'rewardDone', { job, stars, ...(less ? { less: 1 } : {}) }); M.wait = M.wait.filter(w => w.job !== job); keep(); take(r.state); return r; } catch (_) { return { wait: true }; } },
    // the toll on the way to Miri (border-game.js). Not kept for later when the signal is gone: then that trip is free
    get toll() { return (st() || {}).toll || TOLL; }, async payToll() { const id = Math.random().toString(36).slice(2, 12); try { const r = await post('rewardToll', { id }); take(r.state); return r; } catch (_) { return { error: 'net' }; } },
    async buy(item) { try { const r = await post('rewardBuy', { item }); take(r.state); return r; } catch (_) { return { error: 'net' }; } } };
  R.load(); return R; })();
