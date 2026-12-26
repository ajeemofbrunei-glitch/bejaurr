// Checks the admin page and the counts against a local server, never the live one. In a copy of the repo, with ADMIN_PASSWORD="test-only-password" and DEV="1" in .dev.vars:
//   npx wrangler dev --port 8787   then   node online/test/admin-api.mjs   (it locks its own sign-in out, so start with a fresh .wrangler folder each time)
const B='http://127.0.0.1:8787', O={Origin:B}; let bad=0; const ok=(n,c,x)=>{console.log(c?'ok  ':'FAIL',n,c?'':JSON.stringify(x));if(!c)bad++};
let ck=''; const adm=async(op,b,h={})=>{const r=await fetch(B+'/admin/'+op,{method:'POST',headers:{...O,Cookie:ck,...h},body:JSON.stringify(b||{})});const s=r.headers.get('set-cookie');return{s:r.status,j:await r.json(),c:s}};
const post=async(p,b,h={})=>{const r=await fetch(B+p,{method:'POST',headers:{Origin:'https://ajeemofbrunei-glitch.github.io','User-Agent':'Mozilla/5.0 (Linux; Android 15; SM-F956B Build/AP3A; wv) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36',...h},body:typeof b==='string'?b:JSON.stringify(b)});return{s:r.status,j:await r.json()}};
let r=await fetch(B+'/admin');const t=await r.text();ok('page',r.status===200&&/control room/.test(t)&&/frame-ancestors 'none'/.test(r.headers.get('content-security-policy')));
ok('data needs sign-in',(await adm('data')).s===401);ok('set needs sign-in',(await adm('set',{op:'area',id:'bandar',closed:true})).s===401);
ok('other site refused',(await adm('login',{password:'test-only-password'},{Origin:'https://evil.example'})).s===403);
ok('forged cookie',(await (ck='__Host-bejadmin='+(Date.now()+1e9)+'.'+'a'.repeat(64),adm('data'))).s===401);ck='';
ok('wrong password',(await adm('login',{password:'nope'})).j.error==='wrong');
r=await adm('login',{password:'test-only-password'});ok('login',r.s===200&&/HttpOnly; Secure; SameSite=Strict/.test(r.c),r);ck=r.c.split(';')[0];
r=await adm('data');ok('data',r.s===200&&r.j.days.length===30&&r.j.up.rooms&&r.j.up.accounts,r);const base=r.j.days[29];
r=await post('/hello',{first:1});ok('hello',r.s===200&&Array.isArray(r.j.areas),r);await post('/hello',{first:0});
await post('/count',{trip:'kb-bsb',area:'kb'});await post('/count',{trip:'free',area:'tutong'});await post('/count',{trip:'mcdLambak'});await post('/count',{trip:'__proto__'});await post('/count',{trip:'made-up'});await post('/count',{trip:'free',area:'constructor'});
await post('/count',{err:'<img src=x onerror=alert(1)> boom',ver:'2026-12-27 00:54',area:'bandar'});await post('/count',{err:'<img src=x onerror=alert(1)> boom',ver:'2026-12-27 00:54',area:'bandar'});
ok('bad body',(await post('/count','xx')).s===400);ok('null body',(await post('/count','null')).s===400);ok('big body',(await post('/count','x'.repeat(900))).s===413);
r=await adm('data');const d=r.j.days[29];ok('counts',d.players-base.players===1&&d.opens-base.opens===2&&d.drives-base.drives===3&&d.trips['kb-bsb']>=1&&d.areas.bandar>=2&&d.areas.tutong>=1&&Object.keys(d.trips).length===3,d);
ok('error row',r.j.errors[0].n>=2&&r.j.errors[0].phone==='SM-F956B, Android 15, Chrome 131',r.j.errors);ok('use',r.j.use.req>0&&r.j.use.dob>0,r.j.use);
r=await adm('set',{op:'area',id:'bandar',closed:true});ok('close',r.j.areas[0]==='bandar',r);await adm('set',{op:'trip',id:'kb-seria',closed:true});await adm('set',{op:'notice',text:'Bandar is closed tonight.',hours:3});
ok('bad area',(await adm('set',{op:'area',id:'toString',closed:true})).s===400);
r=await (await fetch(B+'/config')).json();ok('config seen by games',r.areas.includes('bandar')&&r.trips.includes('kb-seria')&&r.notice.text==='Bandar is closed tonight.',r);
await adm('set',{op:'area',id:'bandar',closed:false});await adm('set',{op:'trip',id:'kb-seria',closed:false});await adm('set',{op:'notice',text:''});r=await adm('data');ok('open again',!r.j.closed.areas.length&&!r.j.closed.trips.length&&!r.j.notice,r.j.closed);
// online play still works: accounts, friends, two players
const acc=async(op,b)=>{const r=await fetch(B+'/account/'+op,{method:'POST',headers:{Origin:B},body:JSON.stringify(b)});return r.json()};const n=Date.now()%1e6;
const a=await acc('new',{name:'Ann'+n,car:1,col:1}),b=await acc('new',{name:'Ben'+n,car:2,col:2});ok('accounts',a.code&&b.code,[a,b]);await acc('friendAdd',{code:a.code,name:b.name});await acc('friendAccept',{code:b.code,name:a.name});
const join=(c,x)=>new Promise(res=>{const w=new WebSocket(B.replace('http','ws')+'/ws?x='+x);w.got=[];w.onmessage=e=>{const m=JSON.parse(e.data);w.got.push(m);if(m.t==='w'){w.send(JSON.stringify({t:'hi',code:c,car:1,col:1}));setTimeout(()=>res(w),600)}}});
const w1=await join(a.code,69000),w2=await join(b.code,69000);for(let i=0;i<5;i++){w1.send(JSON.stringify({t:'p',x:69000+i,y:-31300,h:0,v:5}));w2.send(JSON.stringify({t:'p',x:69010+i,y:-31300,h:0,v:5}));await new Promise(r=>setTimeout(r,150))}
const id=w1.got.find(m=>m.t==='j');w1.send(JSON.stringify({t:'c',to:id&&id.id,text:'hi'}));await new Promise(r=>setTimeout(r,500));ok('two players see each other and chat',w1.got.some(m=>m.t==='p')&&w2.got.some(m=>m.t==='c'),w1.got);
const fr=await acc('friends',{code:a.code});ok('friend online',fr.friends[0].online===true,fr);r=await adm('data');ok('online count',r.j.online.n>=1&&r.j.online.areas.bandar>=1,r.j.online);ok('no names in answer',!JSON.stringify(r.j).includes('Ann'+n));
w1.close();w2.close();await new Promise(r=>setTimeout(r,1500));r=await adm('data');ok('players leave',r.j.online.n===0,r.j.online);ok('awake time counted',r.j.use.sec>0,r.j.use);
for(const x of[a,b])await acc('delete',{code:x.code});
const old=ck;ck='';let last;for(let i=0;i<9;i++)last=await adm('login',{password:'x'+i});ok('lockout',last.s===429,last);ok('still locked with right password',(await adm('login',{password:'test-only-password'})).s===429);ck=old;ok('signed-in phone still in',(await adm('data')).s===200);
let m=0;for(let k=0;k<8;k++)await Promise.all(Array.from({length:40},()=>post('/count',{trip:'tengah'})));r=await adm('data');m=r.j.days[29].trips.tengah;ok('flood cut off',m<=480&&m>=100,m);
console.log(bad?bad+' FAILED':'ALL PASSED');process.exit(bad?1:0);
