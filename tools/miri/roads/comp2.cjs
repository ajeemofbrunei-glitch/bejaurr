const fs=require('fs');const src=fs.readFileSync('/tmp/w/comp.cjs','utf8').split('[...Array(k)')[0];eval(src.replace(/const /g,'var ').replace(/let /g,'var '));
const main=[...Array(k).keys()].sort((a,b)=>len[b]-len[a])[0];const out=[];const ed=[];
for(const l of L){if(N.ways.get(l.way).area!=='miri')continue;const P=N.points(l).map(p=>[Math.round(p.x),Math.round(p.y)]);out.push({w:l.way,m:c.get(l.a)===main&&c.get(l.b)===main,ca:c.get(l.a),cb:c.get(l.b),o:!!N.open(l),d:N.ways.get(l.way).dir,cls:N.ways.get(l.way).cls,n:N.ways.get(l.way).name,P})}
for(const n of N.nodes.values())if(/[xe]/.test(n.marks||''))ed.push([Math.round(n.x),Math.round(n.y),n.marks]);
fs.writeFileSync('/tmp/w/links.json',JSON.stringify(out));const mk={};for(const n of N.nodes.values())for(const ch of n.marks||'')mk[ch]=(mk[ch]||0)+1;console.log(mk,out.length,out.filter(q=>!q.m).length)

const by={};for(const q of out)if(q.o)(by[q.w]=by[q.w]||[]).push(q.m);const shut=Object.keys(by).filter(k=>!by[k].some(Boolean)).map(Number);
if(process.argv[2]==='close'){const old=fs.existsSync('/tmp/w/closed.json')?JSON.parse(fs.readFileSync('/tmp/w/closed.json')):[];fs.writeFileSync('/tmp/w/closed.json',JSON.stringify([...new Set([...old,...shut])]));let m=0;for(const q of out)if(shut.includes(q.w)&&q.o)for(let i=1;i<q.P.length;i++)m+=Math.hypot(q.P[i][0]-q.P[i-1][0],q.P[i][1]-q.P[i-1][1]);console.log('closed ways',shut.length,(m/1000).toFixed(1)+' km of links')}else console.log('open but not joined',shut.length)
