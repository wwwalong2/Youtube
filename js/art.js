// Toàn bộ hình vẽ bằng canvas, không dùng ảnh ngoài.
const TAU=Math.PI*2,INK='#2b1510';
const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const mk=(w,h)=>{const c=document.createElement('canvas');c.width=Math.max(1,Math.ceil(w));c.height=Math.max(1,Math.ceil(h));return c};
function shade(hex,k){const n=parseInt(hex.slice(1),16);const f=v=>Math.max(0,Math.min(255,Math.round(k<0?v*(1+k):v+(255-v)*k)));return`rgb(${f(n>>16)},${f(n>>8&255)},${f(n&255)})`}
function shp(g,f,fill,lw=3.2,st=INK){g.beginPath();f(g);if(fill){g.fillStyle=fill;g.fill()}if(lw){g.lineWidth=lw;g.strokeStyle=st;g.lineJoin=g.lineCap='round';g.stroke()}}
const ell=(x,y,a,b,r=0)=>g=>g.ellipse(x,y,a,b,r,0,TAU);
const poly=(...p)=>g=>{for(let i=0;i<p.length;i+=2)i?g.lineTo(p[i],p[i+1]):g.moveTo(p[i],p[i+1]);g.closePath()};
// Chibi: gốc (0,0) ở gót chân, cao khoảng 100
function chibi(g,L){
 const sk=L.skin||'#f6cda0',hc=L.hc||'#2a1c18',rb=L.robe,tr=L.trim,bc=L.beard&&(L.bc||shade(hc,-.1));
 if(L.cape){shp(g,g=>{g.moveTo(-12,-38);g.quadraticCurveTo(-34,-22,-31,-2);g.quadraticCurveTo(-20,-7,-12,-1);g.quadraticCurveTo(0,-6,12,-3);g.lineTo(13,-38);g.closePath()},L.cape);
  shp(g,g=>{g.moveTo(-24,-20);g.lineTo(-23,-6);g.moveTo(-16,-22);g.lineTo(-16,-6)},null,2,shade(L.cape,-.35))}
 if(L.hair=='long')shp(g,g=>{g.moveTo(-28,-66);g.bezierCurveTo(-42,-44,-36,-24,-27,-17);g.lineTo(-18,-24);g.lineTo(16,-24);g.quadraticCurveTo(30,-30,27,-62);g.closePath()},hc);
 if(L.hair=='pony')shp(g,g=>{g.moveTo(-20,-84);g.bezierCurveTo(-52,-92,-50,-54,-41,-34);g.quadraticCurveTo(-37,-48,-30,-50);g.quadraticCurveTo(-32,-66,-18,-72);g.closePath()},hc);
 // chân
 shp(g,g=>g.roundRect(-13,-12,11,12,4),'#4a2c20');shp(g,g=>g.roundRect(3,-12,11,12,4),'#4a2c20');
 // áo
 shp(g,g=>{g.moveTo(-13,-40);g.quadraticCurveTo(-20,-22,-20,-8);g.quadraticCurveTo(0,-1,20,-8);g.quadraticCurveTo(19,-24,13,-40);g.closePath()},rb);
 g.save();g.beginPath();g.moveTo(-13,-40);g.quadraticCurveTo(-20,-22,-20,-8);g.quadraticCurveTo(0,-1,20,-8);g.quadraticCurveTo(19,-24,13,-40);g.clip();
 g.fillStyle=shade(rb,-.28);g.fillRect(-22,-40,13,40);g.fillStyle=shade(rb,.25);g.fillRect(11,-38,4,30);
 g.fillStyle=tr;g.fillRect(-24,-10,48,4);g.beginPath();g.moveTo(-3,-40);g.lineTo(7,-40);g.lineTo(3,-20);g.closePath();g.fill();
 g.fillStyle='#5a3318';g.fillRect(-24,-22,48,5);g.fillStyle='#f4ca55';g.fillRect(-1,-23,8,7);g.restore();
 // vai giáp
 if(!L.fem&&L.hat!='scholar'&&L.hat!='none'){shp(g,ell(-15,-35,8,6,-.4),tr,2.6);shp(g,ell(16,-35,7,6,.4),tr,2.6)}else{shp(g,ell(-15,-32,6,8,.4),shade(rb,-.12),2.6);shp(g,ell(16,-32,6,8,-.4),rb,2.6)}
 shp(g,ell(-17,-23,4.6,4.6),sk,2.4);
 // đầu
 shp(g,ell(-27,-58,5,7),sk);
 shp(g,g=>{g.moveTo(-28,-66);g.bezierCurveTo(-31,-94,31,-94,29,-64);g.bezierCurveTo(29,-44,14,-36,2,-36);g.bezierCurveTo(-14,-36,-27,-46,-28,-66)},sk);
 g.fillStyle='rgba(190,70,40,.16)';g.beginPath();g.ellipse(-17,-52,9,14,.3,0,TAU);g.fill();
 // mắt
 const ey=-60;for(const[x,i]of[[-6,0],[15,1]]){if(L.patch&&!i){shp(g,ell(x,ey,8,7),'#1c1416',2);shp(g,g=>{g.moveTo(-28,-70);g.lineTo(26,-76)},null,3,'#1c1416');continue}
  g.fillStyle='#fff';g.beginPath();g.ellipse(x,ey,5.6,7.6,0,0,TAU);g.fill();g.fillStyle=INK;g.beginPath();g.ellipse(x+1.4,ey+.6,4,6.2,0,0,TAU);g.fill();
  g.fillStyle='#fff';g.beginPath();g.arc(x+2.8,ey-2.4,1.8,0,TAU);g.fill();
  if(L.fem)shp(g,g=>{g.moveTo(x-7,ey-5);g.quadraticCurveTo(x,ey-11,x+7,ey-6)},null,2.6);
  else shp(g,g=>{g.moveTo(x-7*(i?-1:1),ey-12+(i?0:0));g.lineTo(x+6*(i?-1:1),ey-8)},null,3.6,L.bc||hc)}
 g.fillStyle='rgba(240,90,70,.35)';for(const x of[-15,22]){g.beginPath();g.ellipse(x,-50,4.5,3,0,0,TAU);g.fill()}
 if(!bc||L.beard=='goatee')shp(g,g=>{g.moveTo(1,-47);g.quadraticCurveTo(6,-44,10,-48)},null,2.2);
 if(L.beard=='long')shp(g,g=>{g.moveTo(-10,-48);g.quadraticCurveTo(5,-53,20,-49);g.bezierCurveTo(22,-30,12,-16,7,-9);g.bezierCurveTo(-2,-18,-12,-30,-10,-48)},bc,2.6);
 if(L.beard=='bushy')shp(g,g=>{g.moveTo(-26,-56);g.lineTo(-24,-40);g.lineTo(-17,-42);g.lineTo(-12,-30);g.lineTo(-3,-36);g.lineTo(5,-26);g.lineTo(11,-35);g.lineTo(20,-32);g.lineTo(21,-43);g.lineTo(28,-46);g.lineTo(27,-56);g.quadraticCurveTo(6,-46,-26,-56)},bc,2.6);
 if(L.beard=='short')shp(g,g=>{g.moveTo(-6,-49);g.quadraticCurveTo(5,-54,17,-49);g.quadraticCurveTo(14,-45,10,-47);g.lineTo(6,-34);g.lineTo(0,-47);g.closePath()},bc,2);
 if(L.beard=='goatee')shp(g,g=>{g.moveTo(1,-42);g.lineTo(11,-42);g.lineTo(6,-29);g.closePath()},bc,2);
 // tóc trước
 if(L.hair!='none'){const sp=L.hair=='spiky';shp(g,g=>{g.moveTo(-30,-56);if(sp){g.lineTo(-40,-70);g.lineTo(-33,-76);g.lineTo(-38,-92);g.lineTo(-23,-92);g.lineTo(-18,-107);g.lineTo(-4,-96);g.lineTo(9,-106);g.lineTo(15,-93);g.lineTo(31,-93);g.lineTo(28,-79);g.lineTo(35,-68)}else{g.bezierCurveTo(-38,-104,38,-104,32,-62)}
  g.quadraticCurveTo(27,-68,24,-76);g.quadraticCurveTo(18,-68,11,-75);g.quadraticCurveTo(4,-67,-3,-76);g.quadraticCurveTo(-10,-66,-19,-70);g.quadraticCurveTo(-24,-64,-30,-56)},hc);
  shp(g,g=>{g.moveTo(-18,-83);g.quadraticCurveTo(-4,-91,12,-86)},null,3,shade(hc,.35))}
 if(L.hair=='bun')shp(g,ell(-2,-96,9,8),hc);
 const a=L.ac||'#c9a040';
 switch(L.hat){
 case'band':shp(g,g=>{g.moveTo(-31,-72);g.quadraticCurveTo(0,-86,32,-72);g.lineTo(31,-65);g.quadraticCurveTo(0,-78,-30,-64);g.closePath()},a,2.6);shp(g,poly(-30,-69,-46,-62,-43,-56,-46,-48,-29,-62),a,2.6);break;
 case'crown':shp(g,g=>{g.moveTo(-15,-90);g.lineTo(-18,-107);g.lineTo(-8,-101);g.lineTo(0,-113);g.lineTo(8,-101);g.lineTo(18,-107);g.lineTo(15,-90);g.quadraticCurveTo(0,-95,-15,-90)},a,2.8);shp(g,ell(0,-98,3,3),'#d8302a',1.6);break;
 case'helm':case'plume':shp(g,g=>{g.moveTo(-33,-66);g.bezierCurveTo(-36,-108,36,-108,33,-66);g.quadraticCurveTo(0,-84,-33,-66)},a);shp(g,g=>{g.moveTo(-33,-70);g.quadraticCurveTo(0,-88,33,-70)},null,3,shade(a,-.35));
  g.fillStyle=shade(a,.55);g.beginPath();g.ellipse(-12,-90,9,3.4,-.5,0,TAU);g.fill();
  shp(g,poly(-34,-72,-40,-46,-29,-50,-28,-68),shade(a,-.15),2.6);
  if(L.hat=='plume'){for(const s of[-1,1])shp(g,g=>{g.moveTo(s*7,-96);g.bezierCurveTo(s*14,-128,s*38,-138,s*50,-120);g.bezierCurveTo(s*36,-126,s*22,-116,s*15,-94);g.closePath()},'#d8342a',2.6);shp(g,ell(0,-92,6,6),'#ffe07a',2.4)}
  else{shp(g,g=>{g.moveTo(0,-98);g.bezierCurveTo(-2,-118,-20,-118,-26,-106);g.bezierCurveTo(-18,-108,-10,-104,-5,-96);g.closePath()},'#c9302a',2.4);shp(g,ell(0,-98,4,4),'#ffe07a',2)}break;
 case'scholar':shp(g,g=>{g.moveTo(-25,-80);g.lineTo(-21,-112);g.quadraticCurveTo(0,-120,22,-112);g.lineTo(26,-80);g.quadraticCurveTo(0,-91,-25,-80)},a);shp(g,g=>{g.moveTo(-7,-88);g.lineTo(-7,-113);g.moveTo(9,-88);g.lineTo(9,-113)},null,2.2,shade(a,-.35));shp(g,poly(-24,-82,-40,-70,-38,-50,-28,-68),shade(a,-.12),2.4);break;
 case'turban':shp(g,g=>{g.moveTo(-33,-68);g.bezierCurveTo(-42,-108,42,-108,33,-68);g.quadraticCurveTo(0,-82,-33,-68)},a);shp(g,g=>{g.moveTo(-28,-82);g.quadraticCurveTo(0,-76,26,-92);g.moveTo(-20,-94);g.quadraticCurveTo(4,-88,31,-78)},null,2.4,shade(a,-.35));shp(g,poly(-31,-74,-47,-70,-42,-58,-30,-66),a,2.4);break;
 case'tiger':shp(g,g=>{g.moveTo(-34,-64);g.bezierCurveTo(-40,-108,40,-108,34,-64);g.quadraticCurveTo(0,-82,-34,-64)},a);shp(g,ell(-22,-98,8,8),a,2.6);shp(g,ell(22,-98,8,8),a,2.6);shp(g,g=>{for(const x of[-8,0,8]){g.moveTo(x,-101);g.lineTo(x*.7,-90)}},null,3);break;
 case'flower':for(let i=0;i<5;i++){const t=i*TAU/5;shp(g,ell(-19+7*Math.cos(t),-88+7*Math.sin(t),5,5),a,2)}shp(g,ell(-19,-88,3.6,3.6),'#ffd24a',1.6);break;
 case'bald':g.fillStyle='rgba(255,255,255,.4)';g.beginPath();g.ellipse(-10,-82,8,3.6,-.5,0,TAU);g.fill();break}
}
// Vũ khí: gốc ở tay cầm, hướng lên
function weapon(g,t,q=0){const m=['#cfd6da','#b7d9ef','#ffe08a','#ffd24a'][q]||'#cfd6da',wd='#6b3a1c',rod=(a,b)=>shp(g,x=>x.roundRect(-2.6,a,5.2,b-a,2),wd,2.4);
 switch(t){
 case'dao':rod(-34,34);shp(g,g=>{g.moveTo(-3,-32);g.bezierCurveTo(24,-34,24,-62,2,-80);g.bezierCurveTo(8,-62,-4,-54,-6,-40);g.closePath()},m,2.6);shp(g,ell(0,-32,5,4),q?'#2fa35c':'#b3271c',2);break;
 case'thuong':rod(-46,40);shp(g,poly(0,-82,8,-60,3,-46,-3,-46,-8,-60),m,2.6);shp(g,g=>{g.moveTo(-3,-46);g.quadraticCurveTo(-13,-36,-9,-28);g.lineTo(0,-38);g.lineTo(9,-28);g.quadraticCurveTo(13,-36,3,-46);g.closePath()},'#d8342a',2);break;
 case'kich':rod(-46,40);shp(g,poly(0,-86,7,-62,3,-46,-3,-46,-7,-62),m,2.6);shp(g,g=>{g.moveTo(4,-60);g.quadraticCurveTo(12,-58,18,-72);g.quadraticCurveTo(28,-52,17,-36);g.quadraticCurveTo(12,-48,4,-48);g.closePath()},m,2.6);break;
 case'kiem':shp(g,poly(-4.5,-8,-4.5,-54,0,-64,4.5,-54,4.5,-8),m,2.6);shp(g,g=>g.roundRect(-11,-10,22,6,3),'#e0ac38',2.2);shp(g,g=>g.roundRect(-2.6,-4,5.2,14,2),wd,2.2);break;
 case'cung':shp(g,g=>{g.moveTo(-4,-34);g.bezierCurveTo(22,-22,22,22,-4,34)},null,8,INK);shp(g,g=>{g.moveTo(-4,-34);g.bezierCurveTo(22,-22,22,22,-4,34)},null,4.4,q?'#e8a838':'#a8662c');shp(g,g=>{g.moveTo(-4,-34);g.lineTo(-4,34)},null,1.4,'#fff6df');break;
 case'quat':for(let i=-3;i<=3;i++){g.save();g.rotate(i*.27);shp(g,ell(0,-24,5.4,19),i%2?'#fff':m,2);g.restore()}shp(g,g=>g.roundRect(-2.4,-6,4.8,20,2),wd,2.2);break;
 case'khien':shp(g,ell(4,-6,15,19),'#8a4a26');shp(g,ell(4,-6,9,12),'#c98a3d',2.2);shp(g,ell(4,-6,3.6,4),'#ffe08a',2);break}}
function horse(g,c){shp(g,g=>{g.moveTo(-34,-34);g.quadraticCurveTo(-52,-30,-46,-10);g.quadraticCurveTo(-40,-20,-32,-22);g.closePath()},shade(c,-.4));
 for(const x of[-28,-15,10,22])shp(g,g=>g.roundRect(x,-18,8,18,3),shade(c,-.15),2.6);
 shp(g,ell(0,-26,33,15),c);shp(g,g=>{g.moveTo(14,-34);g.quadraticCurveTo(24,-62,40,-66);g.lineTo(58,-48);g.quadraticCurveTo(56,-38,46,-42);g.quadraticCurveTo(38,-34,32,-20);g.closePath()},c);
 shp(g,g=>{g.moveTo(16,-38);g.quadraticCurveTo(20,-62,38,-69);g.lineTo(34,-56);g.quadraticCurveTo(24,-48,22,-34);g.closePath()},shade(c,-.45),2.4);g.fillStyle=INK;g.beginPath();g.arc(44,-54,2.6,0,TAU);g.fill();shp(g,ell(-2,-38,16,6),'#b3271c',2.4)}
const SPR=new Map();
// ảnh đệm: vẽ một lần rồi dán lại cho nhẹ máy
function sprite(key,h,f){const k=key+'|'+Math.round(h);let c=SPR.get(k);if(!c){if(SPR.size>400)SPR.clear();const s=h/100;c=mk(130*s,150*s);const g=c.getContext('2d');g.translate(65*s,142*s);g.scale(s,s);f(g);SPR.set(k,c)}return c}
const stamp=(g,c,h)=>g.drawImage(c,-65*h/100,-142*h/100);
function wpSprite(t,q,h){const k='w'+t+q+'|'+Math.round(h);let c=SPR.get(k);if(!c){const s=h/100;c=mk(80*s,150*s);const g=c.getContext('2d');g.translate(40*s,100*s);g.scale(s,s);weapon(g,t,q);SPR.set(k,c)}return c}
function drawChar(g,key,L,wp,q,h,swing=0,hs){
 if(hs){g.save();g.scale(h/100,h/100);horse(g,hs);g.restore();g.translate(-h*.04,-h*.3)}
 stamp(g,sprite(key,h,g=>chibi(g,L)),h);
 if(wp){g.save();g.translate(h*.2,-h*.24);g.rotate(wp=='cung'?swing*.3:.22+swing*1.5);g.drawImage(wpSprite(wp,q,h),-h*.4,-h);g.fillStyle=L.skin||'#f6cda0';g.strokeStyle=INK;g.lineWidth=h*.022;g.beginPath();g.arc(0,0,h*.046,0,TAU);g.fill();g.stroke();g.restore()}}
// ---- Thánh thú: gốc ở giữa chân, cỡ khoảng 100 ----
function dragonHead(g,c){shp(g,g=>{g.moveTo(-24,-6);g.quadraticCurveTo(-46,-30,-56,-26);g.quadraticCurveTo(-44,-10,-34,4);g.quadraticCurveTo(-50,10,-54,22);g.quadraticCurveTo(-36,22,-20,14);g.closePath()},'#f2b632');
 shp(g,g=>{g.moveTo(-26,-14);g.bezierCurveTo(-8,-30,16,-22,24,-10);g.quadraticCurveTo(44,-14,48,-2);g.quadraticCurveTo(46,8,28,8);g.quadraticCurveTo(36,14,30,18);g.quadraticCurveTo(4,24,-26,14);g.closePath()},c);
 shp(g,g=>{g.moveTo(-6,-22);g.quadraticCurveTo(-22,-40,-40,-42);g.quadraticCurveTo(-24,-32,-16,-18);g.closePath()},'#fbe7b0');shp(g,ell(8,-10,6,6),'#fff',2.4);g.fillStyle='#c0221a';g.beginPath();g.arc(10,-10,3,0,TAU);g.fill();
 shp(g,poly(26,8,30,16,34,8),'#fff',1.6);shp(g,g=>{g.moveTo(42,-6);g.bezierCurveTo(60,-20,64,0,54,16);g.moveTo(34,6);g.bezierCurveTo(48,18,40,30,28,32)},null,3,'#f2b632')}
function beastArt(g,id,t){const w=Math.sin(t*6);
 if(id=='ho'){const c='#f3f6fa';shp(g,g=>{g.moveTo(-40,-38);g.bezierCurveTo(-74,-44,-66,-86,-52,-88);g.bezierCurveTo(-58,-66,-52,-56,-38,-54);g.closePath()},c);
  for(const[x,k]of[[-36,1],[-22,-1],[14,1],[28,-1]])shp(g,g=>g.roundRect(x+w*3*k,-22,13,22,5),shade(c,-.1));shp(g,ell(-4,-38,42,22),c);
  shp(g,g=>{for(const x of[-32,-20,-8,4]){g.moveTo(x,-58);g.quadraticCurveTo(x+5,-46,x-1,-36)}},null,5,'#3d4654');
  shp(g,ell(20,-86,9,9),c);shp(g,ell(50,-84,9,9),c);shp(g,ell(36,-64,27,24),c);shp(g,g=>{g.moveTo(36,-87);g.lineTo(36,-76);g.moveTo(28,-85);g.lineTo(30,-76);g.moveTo(44,-85);g.lineTo(42,-76);g.moveTo(11,-62);g.lineTo(20,-60);g.moveTo(12,-54);g.lineTo(20,-55)},null,4,'#3d4654');
  for(const x of[27,47]){shp(g,ell(x,-66,5,4.4),'#ffd23a',2.2);g.fillStyle=INK;g.fillRect(x-1,-70,2.4,8)}shp(g,ell(38,-54,12,8),'#fff',2);shp(g,ell(39,-58,4,3),'#e0705a',1.8);shp(g,poly(31,-49,34,-41,37,-49),'#fff',1.6);shp(g,poly(42,-49,45,-41,48,-49),'#fff',1.6)}
 if(id=='tuoc'){g.translate(0,-30+w*4);for(const[a,c]of[[-.5,'#ffb52e'],[0,'#ff7a26'],[.45,'#e0381e']]){g.save();g.rotate(a);shp(g,g=>{g.moveTo(-10,-4);g.bezierCurveTo(-40,-22,-66,4,-84,-8);g.bezierCurveTo(-70,20,-36,16,-10,8);g.closePath()},c);g.restore()}
  for(const s of[1,-1]){g.save();g.translate(0,-16);g.scale(1,.75+w*.3);g.rotate(s>0?-.5:-1);shp(g,g=>{g.moveTo(4,6);g.bezierCurveTo(-6,-40,-34,-66,-54,-68);g.quadraticCurveTo(-46,-52,-50,-44);g.quadraticCurveTo(-38,-36,-40,-24);g.quadraticCurveTo(-26,-14,-22,2);g.closePath()},s>0?'#ff5a24':'#c92d18');g.restore()}
  shp(g,ell(4,-6,24,17,-.35),'#ff6a2a');shp(g,g=>{g.moveTo(10,-14);g.quadraticCurveTo(22,-40,34,-46);g.quadraticCurveTo(48,-46,46,-34);g.quadraticCurveTo(34,-24,26,0);g.closePath()},'#ff8a34');shp(g,poly(45,-42,60,-36,45,-32),'#ffd23a',2.4);
  shp(g,g=>{g.moveTo(34,-46);g.quadraticCurveTo(24,-62,12,-62);g.quadraticCurveTo(24,-54,28,-42);g.closePath()},'#ffd23a',2.4);g.fillStyle='#fff';g.beginPath();g.arc(39,-39,3.6,0,TAU);g.fill();g.fillStyle=INK;g.beginPath();g.arc(40,-39,1.8,0,TAU);g.fill()}
 if(id=='vu'){for(const[x,k]of[[-40,1],[-16,-1],[12,-1],[30,1]])shp(g,g=>g.roundRect(x+w*2*k,-18,17,18,6),'#6d8a5a');
  shp(g,g=>{g.moveTo(34,-34);g.quadraticCurveTo(48,-60,66,-54);g.quadraticCurveTo(78,-44,66,-36);g.quadraticCurveTo(54,-30,46,-14);g.closePath()},'#7f9d68');g.fillStyle=INK;g.beginPath();g.arc(64,-47,3,0,TAU);g.fill();
  shp(g,g=>{g.moveTo(-52,-16);g.bezierCurveTo(-50,-76,44,-80,46,-16);g.closePath()},'#38566e');shp(g,g=>{g.moveTo(-52,-16);g.lineTo(46,-16);g.moveTo(-26,-17);g.lineTo(-16,-44);g.lineTo(12,-44);g.lineTo(22,-17);g.moveTo(-16,-44);g.lineTo(-30,-54);g.moveTo(12,-44);g.lineTo(26,-54)},null,4,'#1d3142');
  shp(g,g=>{g.moveTo(-20,-62);g.bezierCurveTo(-46,-84,6,-92,-4,-70);g.bezierCurveTo(-10,-56,34,-60,22,-92)},null,12,INK);shp(g,g=>{g.moveTo(-20,-62);g.bezierCurveTo(-46,-84,6,-92,-4,-70);g.bezierCurveTo(-10,-56,34,-60,22,-92)},null,7,'#8a5ac0');shp(g,ell(25,-94,10,7,.3),'#8a5ac0',2.6);g.fillStyle='#ffe04a';g.beginPath();g.arc(28,-96,2.4,0,TAU);g.fill()}
 if(id=='long'){for(let i=9;i>=0;i--){const x=-12-i*7,y=-30+Math.sin(t*4+i*.7)*10,r=15-i*.9;shp(g,poly(x-4,y-r-7,x+7,y-r+2,x-8,y-r+4),'#f2b632',2);shp(g,ell(x,y,r,r),i%2?'#2fae7a':'#279468',2.6)}g.translate(8,-34);dragonHead(g,'#35bd86')}
}
// ---- Nền bản đồ ----
const TH={
 grass:{g:'#6fa83a',g2:'#5d9432',hi:'#8cc24e',st:'#cbb990',se:'#7d6a48',jt:'#a08e68',w:'#3d8fc4',tree:['#3f8a2e','#58a83a']},
 brick:{g:'#8a5a38',g2:'#7a4c2e',hi:'#a06c46',st:'#b9a98f',se:'#3f2a1c',jt:'#85745c',tree:['#5a7a34','#76983f'],brick:1},
 autumn:{g:'#cf9a34',g2:'#bd8628',hi:'#e2b552',st:'#d6c9a4',se:'#7a5a2c',jt:'#a8966c',w:'#4d86a6',tree:['#d9641e','#f08a2a']},
 night:{g:'#4d6b4a',g2:'#42603f',hi:'#63825a',st:'#b3a68c',se:'#3a3527',jt:'#83775e',w:'#1f4f8a',tree:['#2c5a3a','#3d7548']},
 snow:{g:'#e3ebf0',g2:'#d0dde6',hi:'#fbfdff',st:'#b4b9bf',se:'#6d7a88',jt:'#858d97',tree:['#3d6a58','#eaf2f5']}};
function pathCells(m){const s=new Set();for(let i=1;i<m.p.length;i++){let[x,y]=m.p[i-1];const[a,b]=m.p[i];while(1){s.add(x+','+y);if(x==a&&y==b)break;x+=Math.sign(a-x);y+=Math.sign(b-y)}}return s}
function mapInfo(mi){const m=MAPS[mi];if(m.info)return m.info;const path=pathCells(m),block=new Map(),r=rng(77+mi*13),e=m.p.at(-1);
 for(let dx=-1;dx<=1;dx++)for(let dy=-1;dy<=1;dy++){const k=(e[0]+dx)+','+(e[1]+dy);if(!path.has(k))block.set(k,'gate')}
 if(m.w)for(let i=1;i<m.w.length;i++)for(let t=0;t<=1;t+=.05){const x=Math.round(m.w[i-1][0]+(m.w[i][0]-m.w[i-1][0])*t),y=Math.round(m.w[i-1][1]+(m.w[i][1]-m.w[i-1][1])*t),k=x+','+y;if(!path.has(k)&&!block.has(k))block.set(k,'w')}
 let n=0,g=0;while(n<13&&g++<400){const x=r()*GW|0,y=r()*GH|0,k=x+','+y;const edge=x==0||y==0||x==GW-1||y==GH-1;if(path.has(k)||block.has(k)||(!edge&&n<10))continue;block.set(k,r()<.7?'tree':'rock');n++}
 return m.info={path,block}}
function tree(g,x,y,s,t,r){g.save();g.translate(x,y);g.scale(s/60,s/60);g.fillStyle='rgba(30,15,5,.3)';g.beginPath();g.ellipse(4,4,28,10,0,0,TAU);g.fill();
 if(t=='snow'){for(let i=0;i<3;i++){shp(g,poly(0,-74+i*18,-15-i*6,-40+i*18,15+i*6,-40+i*18),'#3d6a58',3);shp(g,poly(0,-74+i*18,-9-i*3,-55+i*18,0,-52+i*18,8+i*3,-56+i*18),'#f4f9fb',0)}g.restore();return}
 const[c,d]=TH[t].tree;shp(g,poly(-5,2,-3,-24,4,-24,6,2),'#6b3f20',3);
 for(const[a,b,q]of[[-15,-28,16],[15,-28,16],[0,-44,20]])shp(g,ell(a,b,q,q*.88),c,3);for(const[a,b,q]of[[-15,-31,12],[14,-31,12],[-2,-48,15]]){g.fillStyle=d;g.beginPath();g.ellipse(a-1,b,q,q*.8,0,0,TAU);g.fill()}
 g.fillStyle='rgba(255,255,255,.28)';for(let i=0;i<5;i++){g.beginPath();g.arc(-14+r()*20,-56+r()*20,2.4,0,TAU);g.fill()}g.restore()}
function gate(g,x,y,s,c='#b3271c'){g.save();g.translate(x,y);g.scale(s/100,s/100);g.fillStyle='rgba(20,8,4,.35)';g.beginPath();g.ellipse(0,46,96,18,0,0,TAU);g.fill();
 shp(g,g=>g.roundRect(-84,-22,168,68,4),'#a99a86',4);g.fillStyle='#8d7e6a';for(let r=0;r<4;r++)for(let i=0;i<8;i++)g.fillRect(-82+i*21+(r%2?0:10),-18+r*16,18,1.8);
 for(let i=0;i<7;i++)shp(g,g=>g.rect(-84+i*25.5,-34,15,13),'#b9ab97',3);shp(g,g=>{g.moveTo(-24,46);g.lineTo(-24,10);g.arc(0,10,24,Math.PI,0);g.lineTo(24,46);g.closePath()},'#5a2a16',4);g.fillStyle='#f0c04a';for(const a of[-14,-5,5,14])for(const b of[8,20,32]){g.beginPath();g.arc(a,b,2,0,TAU);g.fill()}
 shp(g,g=>g.rect(-42,-64,84,32),'#8f2a1c',4);for(const a of[-34,-12,12,34])shp(g,g=>g.rect(a-3,-64,6,32),'#d8553a',2);
 shp(g,g=>{g.moveTo(-68,-56);g.quadraticCurveTo(-40,-66,-30,-94);g.lineTo(30,-94);g.quadraticCurveTo(40,-66,68,-56);g.quadraticCurveTo(0,-70,-68,-56)},'#3c6f66',4);shp(g,g=>{for(const a of[-20,-7,7,20]){g.moveTo(a,-92);g.lineTo(a*1.8,-65)}},null,2,'#264a44');shp(g,g=>g.roundRect(-36,-100,72,9,4),'#e0a93a',3);
 for(const a of[-1,1]){shp(g,g=>{g.moveTo(a*72,-34);g.lineTo(a*72,-86)},null,4);shp(g,poly(a*72,-86,a*100,-78,a*72,-62),c,3)}g.restore()}
function drawMap(mi,cell,port){const m=MAPS[mi],T=TH[m.th],{path,block}=mapInfo(mi),W=port?GH:GW,Hh=port?GW:GH,c=mk(W*cell,Hh*cell),g=c.getContext('2d'),r=rng(mi*91+5);
 const P=(x,y)=>port?[(y+.5)*cell,(x+.5)*cell]:[(x+.5)*cell,(y+.5)*cell];
 g.fillStyle=T.g;g.fillRect(0,0,c.width,c.height);
 if(T.brick){for(let y=0;y<Hh*3;y++)for(let x=-1;x<W*1.5;x++){g.fillStyle=[T.g,T.g2,T.hi,T.g][r()*4|0];g.fillRect(x*cell*.68+(y%2)*cell*.34,y*cell/3,cell*.65,cell*.3)}}
 else{for(let i=0;i<70;i++){g.fillStyle=i%2?T.g2:T.hi;g.globalAlpha=.35;g.beginPath();g.ellipse(r()*c.width,r()*c.height,cell*(.4+r()),cell*(.2+r()*.5),0,0,TAU);g.fill()}g.globalAlpha=1;
  g.lineWidth=cell*.035;for(let i=0;i<260;i++){const x=r()*c.width,y=r()*c.height,s=cell*.1;g.strokeStyle=i%2?T.hi:T.g2;g.beginPath();g.moveTo(x-s*.7,y-s);g.lineTo(x,y);g.lineTo(x+s*.4,y-s*1.4);g.stroke()}}
 const curve=(pts,w,col)=>{g.strokeStyle=col;g.lineWidth=w*cell;g.lineCap=g.lineJoin='round';g.beginPath();pts.forEach((p,i)=>{const[a,b]=P(...p);if(!i)return g.moveTo(a,b);if(i==pts.length-1)return g.lineTo(a,b);const n=P(...pts[i+1]);g.quadraticCurveTo(a,b,(a+n[0])/2,(b+n[1])/2)});g.stroke()};
 if(m.w){curve(m.w,1.5,T.se);curve(m.w,1.25,T.w);curve(m.w,.7,shade(T.w,.16));g.setLineDash([cell*.5,cell*.7]);curve(m.w,.06,'rgba(255,255,255,.6)');g.setLineDash([])}
 const line=(w,col)=>{g.strokeStyle=col;g.lineWidth=w*cell;g.lineJoin='round';g.lineCap='round';g.beginPath();m.p.forEach((p,i)=>{const q=P(...p);i?g.lineTo(...q):g.moveTo(...q)});g.stroke()};
 g.save();g.translate(0,cell*.07);line(1.06,'rgba(40,20,5,.4)');g.restore();line(1.04,T.se);line(.94,T.jt);
 // đá lát
 for(const k of path){const[x,y]=k.split(',').map(Number),[a,b]=P(x,y);for(let i=0;i<3;i++)for(let j=0;j<3;j++){const cx=a+(i-1)*cell*.31+(r()-.5)*cell*.07,cy=b+(j-1)*cell*.31+(r()-.5)*cell*.07;g.fillStyle=shade(T.st,(r()-.5)*.28);g.beginPath();const n=6,o=r()*2;for(let q=0;q<n;q++){const R=cell*(.13+r()*.045),t=o+q*TAU/n;g.lineTo(cx+R*Math.cos(t),cy+R*Math.sin(t))}g.closePath();g.fill();g.fillStyle='rgba(255,255,255,.18)';g.fillRect(cx-cell*.08,cy-cell*.1,cell*.11,cell*.025)}
  if(m.w){let near=0;for(let i=1;i<m.w.length;i++)for(let t=0;t<=1;t+=.05){if(Math.hypot(m.w[i-1][0]+(m.w[i][0]-m.w[i-1][0])*t-x,m.w[i-1][1]+(m.w[i][1]-m.w[i-1][1])*t-y)<.75)near=1}
   if(near){const hz=path.has((x-1)+','+y)&&path.has((x+1)+','+y)?!port:port;g.save();g.translate(a,b);if(!hz)g.rotate(Math.PI/2);for(let i=0;i<5;i++){g.fillStyle=i%2?'#a86c36':'#94592a';g.fillRect(-cell*.5+i*cell*.2,-cell*.46,cell*.19,cell*.92)}g.fillStyle='#5e3518';g.fillRect(-cell*.52,-cell*.54,cell*1.04,cell*.12);g.fillRect(-cell*.52,cell*.42,cell*1.04,cell*.12);g.restore()}}}
 const items=[...block].filter(b=>b[1]=='tree'||b[1]=='rock').map(([k,t])=>[t,...P(...k.split(',').map(Number))]).sort((a,b)=>a[2]-b[2]);
 for(const[t,a,b]of items){if(t=='tree')tree(g,a,b+cell*.4,cell*.95,m.th,r);else{g.save();g.translate(a,b+cell*.25);g.scale(cell/60,cell/60);
  if(T.brick){shp(g,ell(0,-14,20,17),'#c0392b',3);shp(g,ell(0,-24,18,8),'#f1dcae',3);shp(g,ell(0,-24,7,3),'#c0392b',0)}
  else{shp(g,poly(-24,4,-20,-16,-4,-26,14,-20,24,-2,18,6),'#9a958c',3);shp(g,poly(-18,-14,-4,-24,12,-18,-2,-10),'#c4bfb4',0)}g.restore()}}
 const e=P(...m.p.at(-1));gate(g,Math.min(Math.max(e[0],cell*1.25),c.width-cell*1.25),e[1]+cell*.12,cell*1.35);
 if(m.th=='night'){g.fillStyle='rgba(20,24,70,.26)';g.fillRect(0,0,c.width,c.height);for(let i=0;i<7;i++){const x=r()*c.width,y=r()*c.height,q=g.createRadialGradient(x,y,0,x,y,cell*1.6);q.addColorStop(0,'rgba(255,170,60,.4)');q.addColorStop(1,'rgba(255,170,60,0)');g.fillStyle=q;g.fillRect(0,0,c.width,c.height)}}
 return c}
// Chân dung tướng cho bảng thông tin
function portrait(cv,h,big){const w=cv.clientWidth||80,ht=cv.clientHeight||80,d=Math.min(2,devicePixelRatio||1);cv.width=w*d;cv.height=ht*d;const g=cv.getContext('2d');g.scale(d,d);const c=h.q!=null?QUAL[h.q].c:'#c9a86a',b=big?'#7a2410':shade(c,-.45);
 const gr=g.createLinearGradient(0,0,0,ht);gr.addColorStop(0,b);gr.addColorStop(1,big?'#e08a24':shade(c,-.1));g.fillStyle=gr;g.fillRect(0,0,w,ht);
 if(big){const r=rng(h.id.length*31+h.id.charCodeAt(0));for(let i=0;i<16;i++){const x=i/15*w,f=ht*(.35+r()*.5);g.fillStyle=i%2?'rgba(255,196,60,.55)':'rgba(240,90,30,.5)';g.beginPath();g.moveTo(x-w*.09,ht);g.quadraticCurveTo(x-w*.1,ht-f*.5,x+w*.02,ht-f);g.quadraticCurveTo(x+w*.01,ht-f*.5,x+w*.09,ht);g.fill()}}
 else{g.fillStyle='rgba(255,255,255,.14)';for(let i=0;i<8;i++){g.beginPath();g.moveTo(w/2,ht*.6);g.arc(w/2,ht*.6,w,i*TAU/8,i*TAU/8+.3);g.fill()}}
 const s=big?Math.min(ht*.72,w*.95):ht*.86;g.translate(w*(big?.47:.46),ht*(big?.95:1.12));drawChar(g,h.id,h.look,big?h.wp:null,h.q||0,s,0)}
