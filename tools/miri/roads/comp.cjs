const S='/home/user/bejaurr',R=require(S+'/road-engine.js');global.window={};const A=['miri','tujoh'];for(const a of A){require(`${S}/data-${a}-topology.js`);require(`${S}/data-${a}-heights.js`)}
const N=R.load(A.map(a=>window.BEJ_TOPO[a]),A.map(a=>window.BEJ_HEIGHTS[a])),L=N.links;
// tarjan-lite: SCC through kosaraju on nodes
const fw=new Map(),bw=new Map(),add=(m,a,b)=>m.has(a)?m.get(a).push(b):m.set(a,[b]);for(const l of L){if(!N.open(l))continue;add(fw,l.a,l.b);add(bw,l.b,l.a)}
const seen=new Set(),ord=[];for(const s of fw.keys()){if(seen.has(s))continue;const st=[[s,0]];seen.add(s);while(st.length){const t=st[st.length-1],o=fw.get(t[0])||[];if(t[1]<o.length){const n=o[t[1]++];if(!seen.has(n)){seen.add(n);st.push([n,0])}}else{ord.push(t[0]);st.pop()}}}
const c=new Map();let k=0;const sz=[];for(const s of ord.reverse()){if(c.has(s))continue;const q=[s];c.set(s,k);let n=0;while(q.length){const u=q.pop();n++;for(const v of bw.get(u)||[])if(!c.has(v)){c.set(v,k);q.push(v)}}sz.push(n);k++}
const len=Array(k).fill(0),ex=Array(k),cl=Array(k);for(const l of L){if(!N.open(l))continue;const a=c.get(l.a);if(a===c.get(l.b)){len[a]+=l.len;ex[a]=N.nodes.get(l.a);cl[a]=N.ways.get(l.way).name}}
[...Array(k).keys()].sort((a,b)=>len[b]-len[a]).slice(0,14).forEach(i=>console.log(i,sz[i],Math.round(len[i]),ex[i]&&[Math.round(ex[i].x),Math.round(ex[i].y)],cl[i]));
const main=[...Array(k).keys()].sort((a,b)=>len[b]-len[a])[0];
// main roads not in the big piece
const done=new Set();for(const l of L){const w=N.ways.get(l.way);if(/trunk|primary|secondary|tertiary/.test(w.cls)&&!(c.get(l.a)===main&&c.get(l.b)===main)&&!done.has(w.id)){done.add(w.id);const a=N.nodes.get(l.a),b=N.nodes.get(l.b);console.log(w.id,w.cls,w.name,[a.x,a.y,b.x,b.y].map(Math.round),'open',!!N.open(l),'comp',c.get(l.a),c.get(l.b),'dir',w.dir)}}
