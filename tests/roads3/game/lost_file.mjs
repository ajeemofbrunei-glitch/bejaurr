// a road file lost on a weak signal: LOSE = how many times it fails
import pw from '/opt/node22/lib/node_modules/playwright/index.js';const {chromium}=pw;import fs from 'fs';
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});const c=await b.newContext({viewport:{width:760,height:360},serviceWorkers:'block'});const p=await c.newPage();let n=0;const L=+process.env.LOSE,E=[];p.on('pageerror',e=>E.push(e.message));p.on('console',m=>/roads3/.test(m.text())&&E.push(m.text()));
await p.route(/^https?:\/\/(?!127)/,r=>{const u=r.request().url();const f=/three\.min\.js/.test(u)?'build/three.min.js':(u.match(/three@0\.128\.0\/(.*?)(\?|$)/)||[])[1];if(f&&fs.existsSync('/tmp/w/three/package/'+f))return r.fulfill({path:'/tmp/w/three/package/'+f,contentType:'text/javascript',headers:{'access-control-allow-origin':'*'}});return r.abort();});
await p.route(/data-brunei-heights\.js/,r=>n++<L?r.abort():r.continue());
await p.goto(`http://127.0.0.1:${process.env.PORT}/index.html?muted=1&graphics=fast`,{waitUntil:'load',timeout:90000}).catch(e=>E.push(e.message.slice(0,80)));
await p.waitForFunction(()=>window.__roads3!==undefined,null,{timeout:60000}).catch(()=>E.push('never'));
console.log('lost',L,'asked',n,'new roads',await p.evaluate(()=>!!window.__roads3),E.join(' | ').slice(0,400));await b.close();
