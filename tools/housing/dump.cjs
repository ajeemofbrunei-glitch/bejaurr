const fs=require('fs'),vm=require('vm'),D='/home/user/ds';global.window={};const R=require(D+'/road-engine.js');const A=['bsb','belait','tutong','brunei','temburong','tujoh'];
for(const a of A)for(const f of['topology','heights'])require(`${D}/data-${a}-${f}.js`);
const N=R.load(A.map(a=>window.BEJ_TOPO[a]),A.map(a=>window.BEJ_HEIGHTS[a]));
// strongly joined: links reachable from the main net and back
const L=N.links;console.log('links',L.length,Object.keys(L[0]).join(),Object.keys(N).join().slice(0,400));
const out=L.map(l=>{const w=N.ways.get(l.way),lo=Math.min(l.from,l.to),hi=Math.max(l.from,l.to);return{i:l.i,o:!!N.open(l),n:w.name||'',w:l.way,p:w.nodes.slice(lo,hi+1).map(n=>{const q=N.nodes.get(n);return[Math.round(q.x*10)/10,Math.round(q.y*10)/10]})}});
fs.writeFileSync('links.json',JSON.stringify(out));
// boxes
for(const f of['data-kb.js','data-bn.js'])vm.runInThisContext(fs.readFileSync(D+'/'+f,'utf8'));let b=window.SERIA_BLD||'';const src={base:b.split(' ').length};
for(const f of fs.readdirSync(D+'/packs'))if(f.endsWith('.js')){const t=fs.readFileSync(D+'/packs/'+f,'utf8');const c={window:{}};c.self=c.window;try{vm.runInNewContext(t,c)}catch(e){console.log(f,e.message)}const P=Object.values(c.window)[0];let q=P&&(P.bld||Object.values(P)[0]&&Object.values(P)[0].bld);if(!q){console.log(f,Object.keys(c.window),t.slice(0,150))}else{src[f]=q.split(' ').length;b+=' '+q}}
console.log(src);fs.writeFileSync('boxes.json',JSON.stringify(b.trim().split(/\s+/).map(s=>s.split(',').map(Number).slice(0,4))));
