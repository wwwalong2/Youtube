// ===== mô hình 3D dùng chung =====
import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
export const C={ink:'#1d1410',cr:'#fbeecb',red:'#d8322a',mu:'#f6b02c',te:'#2f9a8c',na:'#24549a',gr:'#3aa35c',pu:'#7350b0',or:'#ec6a2c',tr:'#f7f3ea',xam:'#3a434d',toi:'#23282e'};
const MM={};export const M=(c,o={})=>{const k=c+JSON.stringify(o);return MM[k]||(MM[k]=new T.MeshStandardMaterial({color:c,roughness:.6,metalness:0,...o}))};
export const nhom=(p,x=0,y=0,z=0)=>{const g=new T.Group();g.position.set(x,y,z);p.add(g);return g};
const dat=(p,g,c,x,y,z,o)=>{const m=new T.Mesh(g,c.isMaterial?c:M(c,o));m.castShadow=m.receiveShadow=true;m.position.set(x,y,z);p.add(m);return m};
export const hop=(p,w,h,d,c,x=0,y=0,z=0,r=.05,o)=>dat(p,new RoundedBoxGeometry(w,h,d,3,Math.min(r,w/2.02,h/2.02,d/2.02)),c,x,y,z,o);
export const tru=(p,r1,r2,h,c,x=0,y=0,z=0,s=36,o)=>dat(p,new T.CylinderGeometry(r1,r2,h,s),c,x,y,z,o);
export const cau=(p,r,c,x=0,y=0,z=0,o)=>dat(p,new T.SphereGeometry(r,28,18),c,x,y,z,o);
export const vong=(p,r,t,c,x=0,y=0,z=0,arc=Math.PI*2,o)=>dat(p,new T.TorusGeometry(r,t,14,48,arc),c,x,y,z,o);
export function anh(w,h,f){const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');g.lineJoin='round';f(g,w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t}
export const mat=(p,w,h,t,x=0,y=0,z=0,o={})=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshStandardMaterial({map:t,roughness:.9,...o}));m.receiveShadow=true;m.position.set(x,y,z);p.add(m);return m};
export const chu=(g,s,x,y,fs,col=C.ink,f='Be Vietnam Pro',al='center')=>{g.font=(f==='Anton'?'400 ':'800 ')+fs+`px "${f}"`;g.textAlign=al;g.textBaseline='middle';g.fillStyle=col;g.fillText(s,x,y)};
export const nen=(g,w,h,c)=>{g.fillStyle=c;g.fillRect(0,0,w,h)};
export const khung=(g,x,y,w,h,r,fill,st,lw=8)=>{g.beginPath();g.roundRect(x,y,w,h,r);if(fill){g.fillStyle=fill;g.fill()}if(st){g.strokeStyle=st;g.lineWidth=lw;g.stroke()}};

// ---- mặt bằng: 8 camera, 6 ổ mạng, 3 wifi, 1 tủ rack
export const TUONG=[[-2.7,-1.8,1.9,-1.8],[-2.7,1.8,1.9,1.8],[-2.7,-1.8,-2.7,1.8],[1.9,-1.8,1.9,1.8],[-.6,-1.8,-.6,-.2],[-2.7,.3,-1.3,.3],[.1,.3,1.9,.3],[-.6,.9,-.6,1.8]];
export const MON={cam:[[-2.48,-1.56,45],[1.68,-1.56,-45],[-2.48,1.52,135],[1.68,1.52,-135],[-.84,-1.56,-45],[-.36,-1.56,45],[-2.48,.55,70],[1.66,.06,-120]],o:[[-2.0,-1.66],[-1.35,-1.66],[.45,-1.66],[1.05,-1.66],[-1.7,1.66],[.35,1.66]],wifi:[[-1.65,-.75],[.65,-.75],[-1.5,1.05]],rack:[[1.1,1.15]]};
export const MAU={cam:C.red,o:C.mu,wifi:C.gr,rack:C.pu};
export function veBV(g,w,h,so='BV-01'){const s=w/6,X=x=>(x+3)*s,Y=z=>(z+2.12)*s;nen(g,w,h,'#1f5fae');g.strokeStyle='rgba(255,255,255,.16)';g.lineWidth=2;for(let i=0;i<w;i+=s*.25){g.beginPath();g.moveTo(i,0);g.lineTo(i,h);g.stroke()}for(let i=0;i<h;i+=s*.25){g.beginPath();g.moveTo(0,i);g.lineTo(w,i);g.stroke()}
  g.strokeStyle='#fff';g.lineWidth=s*.035;g.strokeRect(s*.08,s*.08,w-s*.16,h-s*.16);g.lineWidth=s*.07;g.lineCap='round';TUONG.forEach(([a,b,c,d])=>{g.beginPath();g.moveTo(X(a),Y(b));g.lineTo(X(c),Y(d));g.stroke()});
  const q=(x,z,c,f)=>{g.fillStyle=c;g.strokeStyle='#fff';g.lineWidth=s*.025;f(X(x),Y(z));g.fill();g.stroke()};MON.cam.forEach(([x,z,a])=>q(x,z,C.red,(u,v)=>{const r=(90-a)*Math.PI/180;g.beginPath();g.moveTo(u,v);g.arc(u,v,s*.28,r-.5,r+.5);g.closePath()}));MON.o.forEach(([x,z])=>q(x,z,C.mu,(u,v)=>{g.beginPath();g.rect(u-s*.08,v-s*.08,s*.16,s*.16)}));MON.wifi.forEach(([x,z])=>q(x,z,C.gr,(u,v)=>{g.beginPath();g.arc(u,v,s*.11,0,7)}));MON.rack.forEach(([x,z])=>q(x,z,C.pu,(u,v)=>{g.beginPath();g.rect(u-s*.15,v-s*.15,s*.3,s*.3)}));
  g.strokeStyle='#fff';g.lineWidth=s*.03;g.beginPath();g.moveTo(X(2.1),s*.08);g.lineTo(X(2.1),h-s*.08);g.moveTo(X(2.1),h-s*.75);g.lineTo(w-s*.08,h-s*.75);g.moveTo(X(2.1),h-s*.42);g.lineTo(w-s*.08,h-s*.42);g.stroke();chu(g,so,X(2.51),h-s*.25,s*.25,'#fff','Anton');chu(g,'A3',X(2.51),h-s*.58,s*.25,C.mu,'Anton')}
export const A3W=6,A3H=4.24;
export const toBV=(p,so,k=1,res=1400)=>{const g=nhom(p);hop(g,A3W*k,A3H*k,.035,'#dfe8f2',0,0,0,.01);const m=mat(g,A3W*k-.01,A3H*k-.01,anh(res,Math.round(res*A3H/A3W),(c,w,h)=>veBV(c,w,h,so)),0,0,.02);m.castShadow=false;return g};
// ---- thiết bị
export function camera(p){const g=nhom(p);tru(g,.2,.2,.07,C.tr,0,0,0);tru(g,.055,.055,.3,C.tr,0,.16,0);const b=nhom(g,0,.38,0);b.rotation.x=.22;const th=tru(b,.19,.19,.68,C.tr,0,0,.08);th.rotation.x=Math.PI/2;hop(b,.46,.06,.84,C.cr,0,.2,.14,.03);const d=tru(b,.2,.2,.1,C.toi,0,0,.44);d.rotation.x=Math.PI/2;const k=cau(b,.12,'#0c1118',0,0,.46,{roughness:.08,metalness:.3});k.scale.z=.6;cau(b,.03,C.red,.12,.11,.48,{emissive:C.red,emissiveIntensity:1.4});return g}
export function wifi(p){const g=nhom(p);tru(g,.38,.42,.14,C.tr,0,0,0,48);tru(g,.22,.22,.02,'#e3e7ea',0,.075,0,48);const r=vong(g,.13,.018,C.gr,0,.085,0,Math.PI*2,{emissive:C.gr,emissiveIntensity:1.2});r.rotation.x=Math.PI/2;return g}
export function omang(p){const g=nhom(p);hop(g,.5,.5,.1,C.tr,0,0,0,.05);for(const x of[-.1,.1]){hop(g,.15,.17,.03,C.toi,x,.02,.045,.02);hop(g,.11,.05,.03,C.mu,x,-.05,.05,.01)}return g}
export function cuon(p){const g=nhom(p);for(let i=0;i<5;i++){const v=vong(g,.34,.06,i%2?'#3bb5a4':C.te,0,0,-.2+i*.1);v.scale.setScalar(1+(i%2)*.05)}const d=tru(g,.05,.05,.3,C.te,.42,-.28,.2);d.rotation.z=.7;return g}
// ---- tủ rack 12U
export const U=.325,RW=2.3,RH=4.45,RD=1.7,Y1=.28;
export const TB=[{u:12,n:1,ten:'Khay đấu dây',mau:C.or},{u:11,n:1,ten:'Quản lý cáp',mau:C.te},{u:10,n:1,ten:'Switch',mau:C.na},{u:7,n:2,ten:'Đầu ghi camera',mau:C.red},{u:1,n:3,ten:'Bộ lưu điện',mau:C.pu}];
export const yU=d=>Y1+(d.u-1+d.n/2)*U;
function matTB(i){const d=TB[i];return anh(1200,Math.round(1200/1.9*(d.n*U-.03)),(g,w,h)=>{nen(g,w,h,['#2b3036','#30363d','#8d9aa8','#20252b','#191c20'][i]);g.fillStyle='rgba(255,255,255,.12)';g.fillRect(0,0,w,6);
  for(const x of[28,w-28]){g.fillStyle='#c9d0d6';g.beginPath();g.arc(x,h/2,11,0,7);g.fill()}
  if(i==0){for(let j=0;j<16;j++){khung(g,80+j*66,h*.34,50,h*.42,5,'#0b0d10',C.or,6)}}
  if(i==1){for(let j=0;j<5;j++)khung(g,100+j*210,h*.22,160,h*.56,30,'#0b0d10','#5c6670',8)}
  if(i==2){for(let r=0;r<2;r++)for(let j=0;j<12;j++)khung(g,250+j*68,h*.14+r*h*.38,54,h*.3,5,'#11161b','#dfe5ea',4);khung(g,70,h*.24,140,h*.5,8,C.na);chu(g,'SW',140,h*.5,64,'#fff','Anton')}
  if(i==3){for(let j=0;j<4;j++){khung(g,360+j*195,h*.16,176,h*.68,12,'#39424c','#0b0d10',8);khung(g,385+j*195,h*.68,126,16,8,'#8e9aa5')}khung(g,70,h*.2,250,h*.34,10,'#0c1b12',C.gr,6);chu(g,'REC',195,h*.375,70,'#ff5a4d','Anton')}
  if(i==4){khung(g,90,h*.16,420,h*.5,16,'#0f2b1c',C.gr,8);chu(g,'100%',300,h*.42,150,'#67e08c','Anton');for(let j=0;j<9;j++)khung(g,620+j*56,h*.16,26,h*.68,13,'#090b0d');khung(g,90,h*.74,120,40,20,C.red);khung(g,240,h*.74,270,40,20,'#3a434d')}})}
export function rack(p){const g=nhom(p),r={g,canh:[],vo:nhom(g),tb:[],day:[],den:[]};const x=RW/2-.05,z=RD/2-.05,L='#7fe3ff',lo={emissive:L,emissiveIntensity:1.1};
  const thanh=(w,h,d,a,b,c)=>{const m=hop(g,w,h,d,L,a,b,c,.01,lo);m.castShadow=false;return m};
  for(const[a,c]of[[-x,z],[x,z],[x,-z],[-x,-z]]){const q=nhom(g,a,0,c);const m=hop(q,.06,RH,.06,L,0,RH/2,0,.01,lo);m.castShadow=false;r.canh.push([q,'y'])}
  for(const y of[.04,RH-.04]){for(const c of[z,-z]){const q=nhom(g,-x,y,c);const m=hop(q,RW-.1,.06,.06,L,(RW-.1)/2,0,0,.01,lo);m.castShadow=false;r.canh.push([q,'x'])}for(const a of[-x,x]){const q=nhom(g,a,y,-z);const m=hop(q,.06,.06,RD-.1,L,0,0,(RD-.1)/2,.01,lo);m.castShadow=false;r.canh.push([q,'z'])}}
  const v=r.vo,S='#454f5a';hop(v,RW+.06,.18,RD+.06,S,0,.09,0,.04);hop(v,RW+.06,.18,RD+.06,S,0,RH-.06,0,.04);hop(v,.1,RH-.2,RD,S,-RW/2+.02,RH/2,0,.03);hop(v,.1,RH-.2,RD,S,RW/2-.02,RH/2,0,.03);hop(v,RW-.1,RH-.2,.06,'#2b3138',0,RH/2,-RD/2+.05,.02);
  for(const s of[-1,1]){const t=anh(64,1560,(c,w,h)=>{nen(c,w,h,'#c4ccd3');for(let i=0;i<12;i++){chu(c,String(12-i),w/2,65+i*130,46,C.ink,'Anton')}});hop(v,.13,12*U+.06,.06,'#c4ccd3',s*(RW/2-.11),Y1+6*U,RD/2-.07,.01);mat(v,.12,12*U,t,s*(RW/2-.11),Y1+6*U,RD/2-.035)}
  for(const[a,c]of[[-.9,.6],[.9,.6],[-.9,-.6],[.9,-.6]])tru(v,.09,.09,.12,C.toi,a,-.02,c);
  TB.forEach((d,i)=>{const q=nhom(g,0,yU(d),0),h=d.n*U-.03;hop(q,1.86,h,1.25,['#23282d','#23282d','#7d8a97','#1b1f24','#15181b'][i],0,0,.14,.02);mat(q,1.9,h,matTB(i),0,0,.772,{roughness:.5});r.tb.push(q);
    if(i==2)for(let j=0;j<8;j++)r.den.push(cau(q,.016,'#4dff8f',-.5+j*.11,h*.36,.78,{emissive:'#37ff7f',emissiveIntensity:2}))});
  [C.red,C.mu,C.gr,'#3fa9ff',C.or,'#e65ab0'].forEach((c,i)=>{const xa=-.72+i*.27,xb=-.5+i*.235,ya=yU(TB[0])-.03,yb=yU(TB[2])+.0,zf=.79;const cv=new T.CatmullRomCurve3([[xa,ya,zf],[xa,ya-.05,zf+.16],[(xa+xb)/2+.03,(ya+yb)/2,zf+.27],[xb,yb+.06,zf+.16],[xb,yb,zf]].map(a=>new T.Vector3(...a)));const ge=new T.TubeGeometry(cv,40,.026,10);const m=new T.Mesh(ge,M(c));m.castShadow=true;g.add(m);r.day.push(m)});
  r.ve=(k)=>r.canh.forEach(([q,a],i)=>{const u=eio(clamp(k*1.7-i*.055));q.visible=u>.002;q.scale.set(a=='x'?Math.max(u,.001):1,a=='y'?Math.max(u,.001):1,a=='z'?Math.max(u,.001):1)});
  r.noi=k=>r.day.forEach((m,i)=>{const u=clamp(k*1.6-i*.11);m.visible=u>0;m.geometry.setDrawRange(0,Math.floor(40*u)*60)});
  r.xong=()=>{r.canh.forEach(([q])=>q.visible=false);r.noi(1)};r.nhay=t=>r.den.forEach((d,i)=>d.visible=Math.sin(t*(7+i*1.7)+i*2)>-.35);return r}
// ---- con mũ bảo hộ
export function mu3(p,s=1){const g=nhom(p);g.scale.setScalar(s);const t=nhom(g,0,.95,0),V=C.mu;const d=dat(t,new T.SphereGeometry(1,48,26,0,Math.PI*2,0,Math.PI/2),V,0,0,0,{roughness:.32});d.scale.set(1,1.03,1.08);const r=vong(t,1.04,.15,'#ffc955',0,0,0,Math.PI,{roughness:.35});r.rotation.y=Math.PI/2;r.scale.set(1.06,1,1);const b=tru(t,1.24,1.28,.13,V,0,0,.06,56,{roughness:.32});b.scale.z=1.14;
  const e=nhom(t);for(const x of[-.36,.36]){const w=cau(e,.27,'#fff',x,.44,.86,{roughness:.25});w.scale.z=.55;const k=cau(e,.125,C.ink,x+.02,.44,1.0,{roughness:.2});k.scale.z=.5;cau(e,.035,'#fff',x+.07,.5,1.06,{emissive:'#ffffff',emissiveIntensity:.6})}
  const ch=[-1,1].map(x=>{const q=nhom(g,x*.42,.95,0);tru(q,.075,.075,.7,C.ink,0,-.38,0);hop(q,.3,.2,.46,C.or,0,-.78,.08,.08);return q}),ta=[-1,1].map(x=>{const q=nhom(g,x*1.18,1,0);const a=tru(q,.07,.07,.62,C.ink,0,-.3,0);cau(q,.14,C.tr,0,-.64,0);return q});
  g.chay=(t,v=1,vay=0)=>{const a=Math.sin(t*15)*.75*v;ch[0].rotation.x=a;ch[1].rotation.x=-a;ta[0].rotation.set(-a,0,-.45);ta[1].rotation.set(vay?0:a,0,vay?2.35+Math.sin(t*13)*.35:.45);t;const y=Math.abs(Math.cos(t*15))*.09*v;g.children[0].position.y=.95+y};g.chay(0);return g}
// ---- laptop
export function laptop(p){const g=nhom(p);hop(g,4.6,.2,3,'#b9c2ca',0,.1,0,.1);mat(g,4.1,1.55,anh(1000,380,(c,w,h)=>{nen(c,w,h,'#b9c2ca');for(let r=0;r<4;r++)for(let i=0;i<12;i++)khung(c,10+i*82,10+r*92,70,78,12,'#2b3138')}),0,.205,-.35).rotation.x=-Math.PI/2;hop(g,1.3,.02,.75,'#a5afb8',0,.2,.95,.01);const q=nhom(g,0,.18,-1.42);q.rotation.x=-.2;hop(q,4.6,3.05,.14,C.toi,0,1.55,0,.1);g.mh=mat(q,4.3,2.75,anh(1400,896,(c,w,h)=>{nen(c,w,h,C.or);c.fillStyle='rgba(255,255,255,.1)';for(let i=0;i<w;i+=70)c.fillRect(i,0,3,h);for(let i=0;i<h;i+=70)c.fillRect(0,i,w,3);c.fillStyle=C.ink;c.fillRect(0,0,w,92);chu(c,'–  □  ×',w-130,46,50,C.cr);
    c.save();c.lineWidth=40;c.strokeStyle=C.ink;c.font='400 250px Anton';c.textAlign='center';c.textBaseline='middle';c.strokeText('QUẢN LÝ',w/2,330);c.strokeText('DỰ ÁN',w/2,660);c.restore();chu(c,'QUẢN LÝ',w/2,330,250,C.cr,'Anton');chu(c,'DỰ ÁN',w/2,660,250,C.mu,'Anton')}),0,1.56,.08);g.mh.material=new T.MeshBasicMaterial({map:g.mh.material.map,toneMapped:false});g.sang=mat(q,4.3,2.75,anh(8,8,(c)=>nen(c,8,8,'#fff')),0,1.56,.09,{transparent:true,emissive:'#ffffff',emissiveIntensity:1});g.q=q;return g}
