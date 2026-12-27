// The refund and privacy words for a house or car made from a photo, as the owner approved them on 27 December 2026. Each line says what the code really does (mine*.js, online/src/orders.js, online/src/photos.js): change both together.
// The contact email is typed by the owner on the admin page and comes from the server when the words are opened.
(() => {
  const REFUND = [['What you get', 'BND 2 buys the car or house you saw in the preview, for the game on this phone. A car changes the look only, not how it drives.'],
    ['Before you pay', 'You see it in 3D first, for free. So we don\'t refund a change of mind.'],
    ['After you pay', 'A person checks each payment, usually within 1 day. Your car or house then unlocks by itself.'],
    ['Payment not found', 'The game tells you. Check that it went through with your order code, then tap I\'ve paid again.'],
    ['Your money back', 'You get the full BND 2 if we can\'t unlock it within 3 days of finding your payment. You also get back anything you paid twice or by mistake.'],
    ['How to ask', 'Write to {mail} within 14 days with your order code. We pay you back by BIBD within 7 days.'],
    ['Keep your game data', 'If you clear it or change phones, your car or house goes too.']];
  const PRIVACY = [['Your photos', 'Your phone makes them smaller and removes their location. They go through our server to Claude, an AI made by Anthropic outside Brunei, which reads them. We don\'t keep them.'],
    ['At Anthropic', 'Photos are normally deleted within 30 days. They may be kept longer if they\'re flagged for safety or the law requires it.'],
    ['What stays', 'Only shapes and colours, on your phone. Other players see your car only if you allow it, and never your house.'],
    ['Your email', 'We use it only for your receipt. It\'s wiped from our server about 90 days after your order is approved, but the receipt stays in our sent mail.'],
    ['Your payment', 'BIBD shows us the name on your account.'],
    ['Free previews', 'To count them, we keep a scrambled mark of your phone and connection, which changes every day.'],
    ['Questions', 'Write to {mail}.']];
  const css = document.createElement('style'); css.textContent = `#mwSheet{position:fixed;inset:0;z-index:64;background:rgba(0,0,0,.6);display:grid;place-items:center;padding:10px}#mwSheet[hidden]{display:none}
#mwBox{width:min(520px,100%);max-height:calc(100dvh - 20px);overflow:auto;border-radius:18px;background:#141b26;color:#fff;font:16px/1.5 system-ui,sans-serif;text-align:left;outline:none}
#mwTop{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:8px 8px 8px 16px;background:#1f2937;position:sticky;top:0}#mwTop b{font-size:18px}#mwX{width:44px;height:44px;border-radius:50%;border:1px solid rgba(255,255,255,.4);background:none;color:#fff;font-size:17px}
#mwIn{padding:4px 16px 18px}#mwIn h3{margin:16px 0 2px;font-size:18px;color:#ffd77a}#mwIn dl{margin:0}#mwIn dt{font-weight:700;margin-top:11px}#mwIn dd{margin:1px 0 0;overflow-wrap:anywhere}#mwIn a{color:#9fd0ff}#mwBox :focus-visible{outline:3px solid #ffb81c;outline-offset:2px}
.mwLink{align-self:flex-start;min-height:44px!important;padding:0 2px!important;border:0!important;background:none!important;color:#9fd0ff!important;font:600 15px system-ui,sans-serif!important;text-decoration:underline;text-align:left}`; document.head.appendChild(css);
  const sh = document.createElement('div'); sh.id = 'mwSheet'; sh.hidden = true; sh.innerHTML = '<div id="mwBox" role="dialog" aria-modal="true" aria-labelledby="mwT" tabindex="-1"><div id="mwTop"><b id="mwT">Refunds and privacy</b><button id="mwX" type="button" aria-label="Close">&#10005;</button></div><div id="mwIn"></div></div>'; document.body.appendChild(sh);
  const $ = id => document.getElementById(id); let mail = '', from = null;
  // where to write: a link once the server has given the address
  const text = (t, dd) => { const [a, b] = t.split('{mail}'); dd.append(a); if (b === undefined) return; if (mail) { const l = document.createElement('a'); l.href = 'mailto:' + mail; l.textContent = mail; dd.append(l); } else dd.append('the contact email, which can\'t be loaded right now'); dd.append(b); };
  const draw = () => { const I = $('mwIn'); I.textContent = ''; for (const [h, L] of [['Refunds', REFUND], ['Privacy', PRIVACY]]) { const t = document.createElement('h3'), d = document.createElement('dl'); t.textContent = h; for (const [a, b] of L) { const x = document.createElement('dt'), y = document.createElement('dd'); x.textContent = a; text(b, y); d.append(x, y); } I.append(t, d); } };
  const shut = () => { sh.hidden = true; if (from && from.focus) from.focus(); };
  async function open() { from = document.activeElement; draw(); sh.hidden = false; $('mwBox').scrollTop = 0; $('mwBox').focus(); const base = window.BEJ_GAME && window.BEJ_GAME.own && window.BEJ_GAME.own.online; if (mail || !base || window.BEJ_TRIAL) return;
    try { const a = await (await fetch(base + '/order/info' + (window.BEJ_MINEKEY || ''), { method: 'POST', headers: { 'Content-Type': 'text/plain' }, body: '{}' })).json(); if (typeof a.mail === 'string' && /^[^\s@<>?&]+@[^\s@<>?&]+$/.test(a.mail)) { mail = a.mail; draw(); } } catch (_) {} }
  $('mwX').onclick = shut; sh.addEventListener('click', e => { if (e.target === sh) shut(); }); document.addEventListener('keydown', e => { if (e.key === 'Escape' && !sh.hidden) shut(); });
  window.BEJ_WORDS = { open, link: () => { const b = document.createElement('button'); b.type = 'button'; b.className = 'mwLink'; b.textContent = 'Refunds and privacy'; b.onclick = open; return b; } };
})();
