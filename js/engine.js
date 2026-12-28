// Lõi chiến đấu: không đụng tới giao diện nên chạy thử tự động được.
const HP0=62,GROW=1.115;
const lvMul=lv=>1+.08*(lv-1)+.0002*(lv-1)**2,starMul=s=>1+.18*s;
// Ải vô hạn: 30 ải đầu địch mạnh theo cấp số nhân, sau đó bám theo đà lên cấp của người chơi để không bị tắc
const refLv=n=>1+2.2*n;
function foeMul(n,g=GROW){const k=Math.min(n,29);return Math.pow(g,k)*(n>29?lvMul(refLv(n))/lvMul(refLv(29))*deepMul(n):1)}
const deepMul=n=>n>29?1+.25*Math.log(1+(n-29)/20):1;
const mapOf=n=>(n/PER|0)%MAPS.length;
function bossOf(n){if(n<MAPS.length*PER)return MAPS[mapOf(n)].boss[(n%PER)/2|0];const L=HEROES.filter(h=>h.q>0);return L[rng(n*17+3)()*L.length|0].id}
// Bậc ngoại hình khi chưa có đồ: theo phẩm chất và cấp
const tierBase=(h,lv)=>h.q!=null?Math.min(3,h.q+(lv>=100)+(lv>=300)):lv>=400?4:lv>=150?3:lv>=60?2:lv>=20?1:0;
function baseStats(id,lv,star=0,gear={}){const h=H[id]||SD[id],w=WP[h.wp],m=(h.q!=null?QUAL[h.q].m:h.m)*lvMul(lv)*starMul(star),G=k=>1+(gear[k]||0);
 return{atk:w.atk*m*G('atk'),hp:w.hp*m*G('hp'),spd:w.spd*(1+.04*(h.q||0))*G('spd'),rg:w.rg*G('rg'),arm:w.arm+(gear.arm||0)}}
function genWaves(n){const ch=Math.min(4,n/PER|0),i=n%PER,r=rng(n*131+7),W=6+ch+(i>2?1:0),out=[];
 const pool=['bo'];if(n>0)pool.push('khien');if(n>1)pool.push('ky');if(n>3)pool.push('cung');if(n>5)pool.push('phu');
 for(let w=0;w<W;w++){const q=[],c=8+w*1.6+ch*1.5|0,a=w==0?'bo':pool[r()*pool.length|0],b=pool[r()*pool.length|0],gap=Math.max(.42,1-.05*w-.03*ch);
  for(let k=0;k<c;k++)q.push({k:k%3==2?b:a,g:gap});
  if(w==W-1){q.push({k:'tuong',g:1.5,hero:bossOf(n)})}else if(w==(W>>1)&&n>7)q.push({k:'tuong',g:1.5,hero:n<30?MAPS[ch].boss[0]:bossOf(n+5000),mini:1});
  out.push(q)}return out}
class Battle{
 // o: mode camp|beast|siege|demo, map, n (ải), slv (cấp lính), cap (quân lệnh)
 constructor(o){Object.assign(this,{mode:'camp',n:0,slv:1,cap:18},o);const m=MAPS[this.map];this.p=m.p;this.info=mapInfo(this.map);this.seg=[];let L=0;
  for(let i=1;i<m.p.length;i++){const l=Math.abs(m.p[i][0]-m.p[i-1][0])+Math.abs(m.p[i][1]-m.p[i-1][1]);this.seg.push([L,l,m.p[i-1],m.p[i]]);L+=l}this.len=L;
  this.T=0;this.tw=[];this.wk=[];this.pj=[];this.fire=[];this.fx=[];this.life=20;this.luong=o.luong??340;this.wave=0;this.q=[];this.qt=0;this.next=Infinity;this.killed=0;this.over=null;this.drum=0;this.ev=[];this.rnd=rng((Math.random()*1e9)|0);this.combos=[];
  this.waves=this.mode=='camp'?genWaves(this.n):this.mode=='demo'?genWaves(2):[];this.total=this.waves.reduce((a,w)=>a+w.length,0);
  this.hp0=HP0*foeMul(this.n);this.dm=0;
  if(this.mode=='beast'){this.time=100;this.total=1}
  if(this.mode=='siege'){this.time=150;this.gmax=this.gate=o.gate;this.total=0}}
 pos(d){for(const[a,l,p,q]of this.seg)if(d<=a+l){const t=(d-a)/l;return[p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t]}return[...this.p.at(-1)]}
 free(x,y){return x>=0&&y>=0&&x<GW&&y<GH&&!this.info.path.has(x+','+y)&&!this.info.block.has(x+','+y)&&!this.tw.some(t=>t.x==x&&t.y==y)}
 cost(id){const h=H[id];return h?QUAL[h.q].cost:SD[id].cost}
 mkUnit(id,lv,star,gear,team){const h=H[id]||SD[id],s=baseStats(id,lv,star,gear);return{id,h,n:h.n,look:h.look,wp:h.wp,q:h.q??-1,wt:gear.wt??tierBase(h,lv),at:gear.at??tierBase(h,lv),lv,...s,max:s.hp,team,g:1,cd:Math.random()*.5,rage:0,cm:1,buff:0,stun:0,slow:0,ko:0,sw:0,x:0,y:0,face:1,sk:h.sk,hero:h.q!=null}}
 place(id,x,y,lv,star,gear,team=0){if(!this.free(x,y))return null;if(!team){const c=this.cost(id);if(this.luong<c||this.tw.length>=this.cap)return null;if(H[id]&&this.tw.some(t=>t.id==id))return null;this.luong-=c}
  const u=this.mkUnit(id,lv,star,gear,team);u.x=x;u.y=y;u.spent=this.cost(id);this.tw.push(u);this.combo();this.ev.push('place');return u}
 combo(){const L=this.mode=='siege'?this.wk:this.tw,ids=new Set(L.map(t=>t.id));const old=this.combos;this.combos=COMBO.filter(c=>c.m.every(i=>ids.has(i)));for(const t of L){let b=0;for(const c of this.combos)if(c.m.includes(t.id))b+=c.b;t.cm=1+b}
  for(const c of this.combos)if(!old.includes(c))this.ev.push(['combo',c.n])}
 upCost(t){return Math.round(this.cost(t.id)*1.15*t.g)}
 upgrade(t){const c=this.upCost(t);if(t.g>=5||this.luong<c)return false;this.luong-=c;t.spent+=c;t.g++;t.max*=1.3;t.hp=t.ko>0?0:t.max;this.fx.push({k:'ring',x:t.x,y:t.y,r:1,c:'#ffe27a',t:.5,T:.5});this.ev.push('up');return true}
 sell(t){this.tw=this.tw.filter(a=>a!=t);this.luong+=Math.round(t.spent*.6);this.combo()}
 score(x,y,rg){let s=0;for(const k of this.info.path){const[a,b]=k.split(',');if(a>=0&&b>=0&&Math.hypot(a-x,b-y)<=rg)s++}return s}
 best(rg){let b=null,bs=0;for(let x=0;x<GW;x++)for(let y=0;y<GH;y++)if(this.free(x,y)){const s=this.score(x,y,rg)+(((x*7+y*13)%5)*.05);if(s>bs){bs=s;b=[x,y]}}return b}
 start(){if(this.next!=Infinity)return;this.next=0;this.ev.push('horn');if(this.mode=='beast')this.spawnBeast()}
 call(){if(this.next==Infinity)return this.start();if(this.wave<this.waves.length&&!this.q.length&&this.next>0){this.luong+=Math.round(this.next*2);this.next=0}}
 spawn(e){const t=ET[e.k],wv=this.wave-1,hp=this.hp0*t.hp*(1+.17*wv)*(e.mini?.5:1),ch=this.map,h=e.hero&&H[e.hero],o=(this.rnd()-.5)*.44;
  const army=MAPS[ch].army,look=h?h.look:{hair:'short',hc:'#2a1c18',hat:e.k=='phu'?'scholar':e.k=='cung'?'band':ch==0?'turban':'helm',ac:army,robe:shade(army,-.25),trim:shade(army,.45),beard:e.k=='khien'?'bushy':undefined};if(!h)for(const k of['robe','trim'])look[k]=hexOf(look[k]);
  const w={kind:e.k,id:h?h.id:'e_'+e.k+ch,look,wp:h?h.wp:t.wp,n:h?h.n:t.n,hero:!!h,q:h?h.q:-1,wt:Math.min(4,h?1+this.n/10:this.n/18)|0,at:Math.min(4,h?1+this.n/10:this.n/25)|0,sk:h&&!e.mini?h.sk:null,h,s:t.s*(e.mini?.85:1),boss:t.boss,horse:t.horse,heal:t.heal,d:0,o,v:t.v*(.94+this.rnd()*.12),hp,max:hp,arm:t.arm,r:t.r,atk:(t.atk||0)*26*foeMul(this.n,1.095),rg:t.rg||0,spd:.7,cd:1,rage:0,cm:1,g:1,buff:0,stun:0,slow:0,sw:0,face:1,team:1,lv:this.n*2+1};this.put(w);this.wk.push(w);if(h)this.ev.push(['boss',h.n])}
 spawnBeast(){const b=this.beast,hp=this.hp0*70;const w={kind:'beast',beast:b.id,n:b.n,hero:true,q:2,sk:b.sk,h:{sn:b.n+' nổi giận'},s:2.2,boss:1,d:0,o:0,v:b.id=='long'?.75:b.id=='vu'?.42:.6,hp,max:hp,arm:b.id=='vu'?110:50,r:0,atk:62*foeMul(this.n,1.095),rg:2.6,spd:.7,cd:1,rage:0,cm:1,g:1,buff:0,stun:0,slow:0,sw:0,face:1,team:1,lv:this.lv};this.put(w);this.wk.push(w);this.ev.push(['boss',b.n])}
 // Công thành: cho tướng xuất quân chạy theo đường
 send(id,lv,star,gear){const u=this.mkUnit(id,lv,star,gear,0);Object.assign(u,{kind:'ally',d:0,o:(this.rnd()-.5)*.4,v:.62,s:1.1,hp:u.hp*2.4,max:u.max*2.4,lv});this.put(u);this.wk.push(u);this.combo();this.ev.push('horn');return u}
 put(w){const[x,y]=this.pos(w.d),b=this.pos(w.d+.1);const dx=b[0]-x,dy=b[1]-y;w.x=x+(dy?w.o:0);w.y=y+(dx?w.o:0);if(dx||dy){w.dx=dx;w.dy=dy}}
 foes(u){return this.wk.includes(u)?this.tw.filter(t=>t.ko<=0):this.wk}
 hit(t,dmg,src,magic,crit){if(t.hp<=0||t.dead)return;const ar=magic?t.arm*.3:t.arm;let d=dmg*100/(100+ar)*(.92+this.rnd()*.16);if(!crit&&this.rnd()<.1){d*=1.8;crit=1}t.hp-=d;t.fl=.12;
  if(this.fx.length<90&&(crit||this.rnd()<.35))this.fx.push({k:'txt',x:t.x+(this.rnd()-.5)*.4,y:t.y,s:Math.max(1,Math.round(d)),c:crit,t:.8,T:.8});
  if(src)src.dealt=(src.dealt||0)+d;if(t.hp<=0)this.die(t)}
 die(t){t.hp=0;if(this.tw.includes(t)){if(this.mode=='siege'){t.dead=1;this.tw=this.tw.filter(a=>a!=t)}else{t.ko=9;t.rage=0}this.fx.push({k:'ring',x:t.x,y:t.y,r:.8,c:'#fff',t:.4,T:.4});return}
  t.dead=1;this.killed++;if(this.mode!='siege')this.luong+=t.r;this.fx.push({k:'puff',x:t.x,y:t.y,t:.45,T:.45,s:t.s});this.ev.push(t.boss?'bossdie':'die')}
 dmgOf(u){return u.atk*(1+.45*(u.g-1))*u.cm*(u.buff>0?1.35:1)}
 near(L,x,y,r){return L.filter(e=>!(e.hp<=0)&&Math.hypot(e.x-x,e.y-y)<=r)}
 attack(u,t,F){const D=this.dmgOf(u),k=u.kind=='beast'?'cleave':WP[u.wp]?.hit||'one';u.sw=.28;u.tx=t.x;u.ty=t.y;u.rage+=u.kind=='tuong'||u.kind=='beast'?9:11;
  if(k=='arrow'||k=='orb')this.pj.push({k,x:u.x,y:u.y,t,D,u,s:k=='arrow'?11:7});
  else{this.fx.push({k:'slash',x:u.x,y:u.y,x2:t.x,y2:t.y,w:u.wp,t:.2,T:.2,q:u.wt});
   if(k=='one')this.hit(t,D,u);else if(k=='cleave')this.near(F,t.x,t.y,.85).slice(0,4).forEach((e,i)=>this.hit(e,D*(e==t?1:.55),u));
   else{this.hit(t,D,u);const a=Math.atan2(t.y-u.y,t.x-u.x);F.filter(e=>e!=t&&Math.hypot(e.x-u.x,e.y-u.y)<=u.rg+.5&&Math.abs(Math.sin(Math.atan2(e.y-u.y,e.x-u.x)-a))<.3&&Math.cos(Math.atan2(e.y-u.y,e.x-u.x)-a)>0).slice(0,3).forEach(e=>this.hit(e,D*.7,u))}}}
 cast(u,t,F){const k=u.sk,s=SK[k],D=this.dmgOf(u)*s.m;u.rage=0;u.sw=.4;this.fx.push({k:'name',x:u.x,y:u.y,s:u.h.sn,c:QUAL[u.q]?.c||'#fff',t:1.1,T:1.1});this.ev.push('skill');const A=this.wk.includes(u)?this.wk:this.tw.filter(a=>a.ko<=0);
  const ring=(x,y,r,c)=>this.fx.push({k:'ring',x,y,r,c,t:.5,T:.5});
  if(k=='line'){const l=Math.hypot(t.x-u.x,t.y-u.y)||1;this.pj.push({k:'dragon',x:u.x,y:u.y,ox:u.x,oy:u.y,dx:(t.x-u.x)/l,dy:(t.y-u.y)/l,go:0,D,u,s:9,set:new Set()})}
  else if(k=='nova'){ring(u.x,u.y,2.4,'#ffb13a');this.near(F,u.x,u.y,2.4).forEach(e=>this.hit(e,D,u,0,1))}
  else if(k=='rain'){F.slice().sort((a,b)=>(b.d||0)-(a.d||0)).slice(0,10).forEach(e=>{this.fx.push({k:'drop',x:e.x,y:e.y,t:.35,T:.35});this.hit(e,D,u,0,1)})}
  else if(k=='fire'){this.fire.push({x:t.x,y:t.y,r:1.5,t:4,D,u,F:this.wk.includes(u)});ring(t.x,t.y,1.5,'#ff6a1e')}
  else if(k=='ice'){ring(t.x,t.y,1.8,'#9fe4ff');this.near(F,t.x,t.y,1.8).forEach(e=>{e.slow=3;this.hit(e,D,u,1)})}
  else if(k=='stun'){ring(u.x,u.y,2.5,'#ffe97a');this.near(F,u.x,u.y,2.5).forEach(e=>{e.stun=Math.max(e.stun,e.boss?.7:1.6);this.hit(e,D,u,1)})}
  else if(k=='bolt'){const c=[t];let p=t;for(let i=0;i<6;i++){const n=F.filter(e=>!c.includes(e)&&e.hp>0).sort((a,b)=>Math.hypot(a.x-p.x,a.y-p.y)-Math.hypot(b.x-p.x,b.y-p.y))[0];if(!n||Math.hypot(n.x-p.x,n.y-p.y)>2.6)break;c.push(p=n)}this.fx.push({k:'bolt',p:[[u.x,u.y],...c.map(e=>[e.x,e.y])],t:.35,T:.35});c.forEach(e=>this.hit(e,D,u,1,1))}
  else if(k=='heal'){A.forEach(a=>{a.hp=Math.min(a.max,a.hp+a.max*s.m);if(a!=u&&!a.boss)a.rage+=12});ring(u.x,u.y,3,'#8dff9c')}
  else if(k=='buff'){this.near(A,u.x,u.y,3.2).forEach(a=>a.buff=6);ring(u.x,u.y,3.2,'#ffd24a')}
  else if(k=='exec'){this.fx.push({k:'slash',x:u.x,y:u.y,x2:t.x,y2:t.y,w:u.wp,t:.35,T:.35,q:3});this.hit(t,D,u,0,1)}}
 // Ba kế của chủ công
 spell(k,x,y,pw){const F=this.mode=='siege'?this.tw.slice():this.wk;if(k=='hoa'){this.fire.push({x,y,r:1.9,t:5,D:pw*1.5,u:null,F:this.mode=='siege'});this.near(F,x,y,1.9).forEach(e=>this.hit(e,pw*4,null,1,1));this.fx.push({k:'ring',x,y,r:1.9,c:'#ff6a1e',t:.6,T:.6})}
  if(k=='bang'){F.forEach(e=>{e.slow=6;e.stun=Math.max(e.stun,e.boss?1:2.5)});this.fx.push({k:'flash',c:'#bfeaff',t:.5,T:.5})}
  if(k=='trong'){this.drum=8;this.fx.push({k:'flash',c:'#ffd24a',t:.5,T:.5})}this.ev.push('skill')}
 unit(u,dt,F){if(u.buff>0)u.buff-=dt;if(u.sw>0)u.sw-=dt;if(u.fl>0)u.fl-=dt;if(u.slow>0)u.slow-=dt;if(u.stun>0){u.stun-=dt;return}if(!u.atk)return;
  u.cd-=dt*(u.team==0&&this.drum>0?1.6:1);if(u.cd>0)return;let t=null,b=-1;for(const e of F){if(e.hp<=0||e.dead)continue;const d=Math.hypot(e.x-u.x,e.y-u.y);if(d<=u.rg+.15){const s=e.d!=null?e.d:9-d;if(s>b){b=s;t=e}}}if(!t){u.cd=.08;return}
  u.cd=1/u.spd;u.face=t;if(u.sk&&u.rage>=100)this.cast(u,t,F);else this.attack(u,t,F)}
 update(dt){if(this.over)return;this.T+=dt;if(this.drum>0)this.drum-=dt;
  if(this.next!=Infinity){if(this.time!=null){this.time-=dt;if(this.time<=0)return this.end(false)}
   if(this.q.length){this.qt-=dt;if(this.qt<=0){const e=this.q.shift();this.spawn(e);this.qt=e.g;if(!this.q.length)this.next=this.wave<this.waves.length?16:0}}
   else if(this.wave<this.waves.length){if(!this.wk.length&&this.next>3)this.next=3;this.next-=dt;if(this.next<=0){if(this.wave)this.luong+=25+this.wave*4;this.q=this.waves[this.wave++].slice();this.qt=0;if(this.wave>1)this.ev.push('horn')}}
   else if(this.mode=='demo'){this.wave=0;this.next=2}
   else if(this.mode=='camp'&&!this.wk.length)return this.end(true)}
  const alive=this.tw.filter(t=>t.ko<=0);
  for(const t of this.tw){if(t.ko>0){t.ko-=dt;if(t.ko<=0)t.hp=t.max;continue}if(this.mode!='siege')t.hp=Math.min(t.max,t.hp+t.max*.012*dt);this.unit(t,dt,this.wk)}
  for(const w of this.wk){if(w.dead)continue;this.unit(w,dt,alive);if(w.dead)continue;
   if(w.heal){w.hc=(w.hc||2)-dt;if(w.hc<=0){w.hc=3;this.near(this.wk,w.x,w.y,1.8).forEach(e=>{if(!e.boss)e.hp=Math.min(e.max,e.hp+e.max*.14)});this.fx.push({k:'ring',x:w.x,y:w.y,r:1.8,c:'#8dff9c',t:.5,T:.5})}}
   if(w.stun>0)continue;const hold=w.kind=='ally'&&alive.some(t=>!t.dead&&Math.hypot(t.x-w.x,t.y-w.y)<=w.rg);w.d+=w.v*(w.slow>0?.45:1)*(hold?.35:1)*dt;
   if(w.d>=this.len){if(w.kind=='ally'){w.d=this.len;this.gate-=this.dmgOf(w)*.8*dt;w.sw=.2+.15*Math.sin(this.T*9);if(this.gate<=0)return this.end(true)}
    else if(w.kind=='beast')w.d=0;else if(this.mode=='demo')w.dead=1;else{w.dead=1;this.life-=w.boss?5:1;this.killed++;this.ev.push('leak');if(this.life<=0){this.life=0;return this.end(false)}}}
   this.put(w)}
  for(const p of this.pj){const F=p.u.team==0==(this.mode!='siege')?this.wk:alive;if(p.k=='dragon'){p.x+=p.dx*p.s*dt;p.y+=p.dy*p.s*dt;p.go+=p.s*dt;for(const e of F)if(e.hp>0&&!p.set.has(e)&&Math.hypot(e.x-p.x,e.y-p.y)<.85){p.set.add(e);this.hit(e,p.D,p.u,0,1)}if(p.go>7)p.done=1;continue}
   const dx=p.t.x-p.x,dy=p.t.y-p.y,l=Math.hypot(dx,dy),s=p.s*dt;p.dx=dx;p.dy=dy;if(l<=s){p.done=1;if(p.k=='arrow')this.hit(p.t,p.D,p.u);else{this.near(F,p.t.x,p.t.y,.95).slice(0,5).forEach(e=>this.hit(e,p.D*(e==p.t?1:.6),p.u,1));this.fx.push({k:'ring',x:p.t.x,y:p.t.y,r:.8,c:'#c9b2ff',t:.25,T:.25})}}else{p.x+=dx/l*s;p.y+=dy/l*s}}
  this.pj=this.pj.filter(p=>!p.done);
  for(const f of this.fire){f.t-=dt;f.k=(f.k||0)-dt;if(f.k<=0){f.k=.5;const F=f.F?this.tw.filter(t=>t.ko<=0):this.wk;this.near(F,f.x,f.y,f.r).forEach(e=>this.hit(e,f.D*.5,f.u,1))}}
  this.fire=this.fire.filter(f=>f.t>0);for(const f of this.fx)f.t-=dt;this.fx=this.fx.filter(f=>f.t>0);
  if(this.mode=='beast'&&this.wk.some(w=>w.dead))return this.end(true);
  this.wk=this.wk.filter(w=>!w.dead);if(this.mode=='siege'&&this.sent&&!this.wk.length&&!this.left)this.end(false)}
 end(w){if(this.over)return;this.over=w?'win':'lose';this.stars=w?(this.mode!='camp'?3:this.life>=18?3:this.life>=10?2:1):0;this.pct=this.mode=='beast'?(w?1:1-(this.wk[0]?this.wk[0].hp/this.wk[0].max:1)):0}
}
// Dựng thành của lãnh chúa thứ i; thủ quân được tường thành tiếp sức
function mkSiege(i){const l=LORDS[i],b=new Battle({mode:'siege',map:l.map,gate:2600*lvMul(l.lv)*starMul(l.star)*(1+i*.2)});
 l.h.concat(Array.from({length:l.s},(_,k)=>SOLD[k%4].id)).forEach(id=>{const c=b.best(WP[(H[id]||SD[id]).wp].rg),u=c&&b.place(id,...c,l.lv,H[id]?l.star:0,{},1);if(u){u.atk*=SIEGE.atk;u.hp=u.max*=SIEGE.hp}});return b}
const SIEGE={atk:2.2,hp:2.6};
function hexOf(c){if(c[0]=='#')return c;return'#'+c.match(/\d+/g).map(v=>(+v).toString(16).padStart(2,'0')).join('')}
