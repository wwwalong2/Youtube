// Mô phỏng người chơi tự động để cân bằng độ khó: node tests/sim.js [ai|thu] [từ ải] [đến ải]
const part=process.argv[2]||'',from=+(process.argv[3]||0),to=+(process.argv[4]||30);
const fs=require('fs'),vm=require('vm'),path=require('path');
const src=['data','art','engine'].map(f=>fs.readFileSync(path.join(__dirname,'../js',f+'.js'),'utf8')).join('\n');
vm.runInThisContext(src+`
function run(n,team,slv,gear={}){const b=new Battle({map:mapOf(n),n,slv,cap:Math.min(40,18+(n/2|0))});const todo=team.slice();b.started=0;let t=0;
 const buy=()=>{for(let g=0;g<20;g++){if(todo.length&&b.tw.length<b.cap){const[id,lv,st]=todo[0];if(b.luong<b.cost(id))return;const c=b.best(WP[H[id].wp].rg);if(!c)return;b.place(id,...c,lv,st,gear);todo.shift();continue}
  const up=b.tw.filter(t=>t.g<5).sort((a,c)=>c.atk/b.upCost(c)-a.atk/b.upCost(a))[0];const s=SOLD[b.tw.length%4],free=b.tw.length<b.cap&&b.tw.length<up?.g*13;
  if(free&&b.luong>=s.cost){const c=b.best(WP[s.wp].rg);if(!c)return;b.place(s.id,...c,slv,0,{});continue}if(up&&!free&&b.luong>=b.upCost(up)){b.upgrade(up);continue}return}};
 buy();b.start();while(!b.over&&t<1200){b.update(1/30);t+=1/30;if((t*30|0)%15==0)buy()}
 return{n,over:b.over,life:b.life,t:t|0,k:b.killed+'/'+b.total,units:b.tw.length}}
globalThis.run=run;globalThis.HERO=HEROES`);
let bad=0;const names=['luubi','quanvu','truongphi','hoangtrung','bangthong','thaisutu','trieuvan','lucton','camninh','quachgia'];
// Ải sâu: 10 tướng, chỉ tiêu số bạc thưởng lần đầu của các ải đã qua, nửa lên cấp nửa rèn đồ (node tests/sim.js sau 200 203)
if(part=='sau')for(let n=from;n<to;n++){let T=0;for(let i=0;i<n;i++)T+=500+800*i**1.2;let lv=1,a=T/20;while(a>20*lv**1.2)a-=20*lv++**1.2;let g=0,b=T/60;while(b>600*(g+1)*(1+.4*g))b-=600*(g+1)*(1+.4*g++);
 const w=.5*(1+.12*g),r=run(n,names.map(i=>[i,lv,5]),lv,{atk:w,hp:w*1.5,arm:60});console.log(r,'lv',lv,'rèn +'+g)}
else if(part!='thu')for(let n=from;n<to;n++){const lv=Math.round(refLv(n)),k=Math.min(10,3+(n/2|0)),st=Math.min(4,n/7|0);const r=run(n,names.slice(0,k).map(i=>[i,lv,st]),lv);console.log(r,'lv',lv);if(r.over!='win')bad++;if(n%6==5){const w=run(n,names.slice(0,3).map(i=>[i,Math.max(1,lv/3|0),0]),Math.max(1,lv/3|0));console.log('   đội yếu:',w.over,w.life)}}
if(part!='thu'&&part!='sau')console.log(bad?bad+' ải thua':'ổn');
// Thánh thú và công thành
vm.runInThisContext(`
function runBeast(i,L,lv,st){const n=2+L*2,b=new Battle({mode:'beast',map:BEAST[i].map,beast:BEAST[i],n,lv:L,luong:1500,cap:24});['luubi','quanvu','truongphi','hoangtrung','bangthong','trieuvan'].forEach(id=>{const c=b.best(WP[H[id].wp].rg);b.place(id,...c,lv,st,{})});let k=0;while(b.luong>=60&&b.tw.length<20){const s=SOLD[k++%4],c=b.best(WP[s.wp].rg);b.place(s.id,...c,lv,0,{})}b.start();while(!b.over)b.update(1/30);return[BEAST[i].n,L,b.over,(100-b.time)|0,b.pct.toFixed(2)].join(' ')}
function runSiege(i,lv,st,N){const b=mkSiege(i),t=HEROES.filter(h=>h.q>0).slice(0,N);b.start();b.left=N;let k=0,T=0;while(!b.over){if(k<N&&T>k*1.2){b.sent=1;b.send(t[k++].id,lv,st,{});b.left--}b.update(1/30);T+=1/30}return[LORDS[i].city,b.over,T|0,'gate',b.gate/b.gmax].join(' ')}`);
if(part!='ai'&&part!='sau')for(const[i,L,lv,st]of[[0,0,6,0],[1,0,6,0],[2,0,6,0],[3,0,6,0],[0,5,26,1],[1,5,26,1],[2,10,48,3]])console.log(runBeast(i,L,lv,st));
if(part!='ai'&&part!='sau')LORDS.forEach((l,i)=>console.log(runSiege(i,l.lv,l.star,Math.min(8,3+i)),'| mạnh hơn:',runSiege(i,Math.round(l.lv*1.4+2),l.star+1,Math.min(8,4+i))));
