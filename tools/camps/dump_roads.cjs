// dump the engine's ways with widths and joints
const path=require('path'),fs=require('fs'); global.window=global; global.self=global; const repo=process.argv[2];
const E=require(repo+'/road-engine.js'),B=require(repo+'/roads3-game.js');
const ar=['bsb','belait','tutong','brunei','temburong','tujoh']; for(const a of ar) for(const k of ['topology','heights']) require(`${repo}/data-${a}-${k}.js`);
const net=E.load(ar.map(a=>window.BEJ_TOPO[a]),ar.map(a=>window.BEJ_HEIGHTS[a])); const W=[]; const r3=B.start(net,ar).swap(W);
const out=[]; for(const w of net.ways.values()){ const L=r3.R.get(w.id); if(!L) continue; out.push({id:w.id,area:w.area,cls:w.cls,name:w.name,priv:w.priv,dir:w.dir,bridge:w.bridge,h:net.H.has(w.id),rw:L[0].rw,n:w.nodes,p:w.nodes.map(i=>{const q=net.nodes.get(i);return [q.x,q.y]})}); }
fs.writeFileSync(process.argv[3],JSON.stringify(out)); console.log(out.length);
