// ===== tủ rack treo tường 6U, dựng theo tờ "Mặt trước (mở cửa)" của app: ODF, patch panel, quản lý cáp, switch PoE, tấm che, PDU =====
import * as T from 'three';
import {C,M,nhom,hop,tru,cau,anh,mat,chu,nen,khung} from './mohinh.js';
export const TW=5,TH=3.083,TD=2.9,U6=.3704,PW=4.02; // 1 đơn vị = 120 mm
export const y6=u=>.34+(u-.5)*U6;const ZF=TD/2-.42;
const PX=[.28,.335,.39,.446,.5,.556,.625,.682,.7375,.791,.846,.9],OX=[.416,.51,.603,.694],SX=[.249,.368,.487,.606,.725,.845];
const X=f=>(f-.5)*PW,RY=[.1,-.07];
const W=2600,H=Math.round(W*(U6-.02)/PW);
const nenTB=(g,w,h,a,b)=>{const q=g.createLinearGradient(0,0,0,h);q.addColorStop(0,a);q.addColorStop(1,b);g.fillStyle=q;g.fillRect(0,0,w,h);for(const x of[36,w-36])for(const y of[h*.25,h*.75]){g.fillStyle='#aeb7bf';g.beginPath();g.arc(x,y,15,0,7);g.fill();g.fillStyle='#4a535c';g.fillRect(x-10,y-2,20,4)}};
const cong=(g,w,h,sang)=>PX.forEach((f,i)=>[h*.28,h*.72].forEach((y,r)=>{khung(g,w*f-52,y-40,104,80,8,'#08090b',sang?'#59636d':'#7b858f',5);g.fillStyle='#c9a13a';for(let k=0;k<6;k++)g.fillRect(w*f-34+k*12,y-30,5,16);chu(g,String(i*2+1+r),w*f-72,y,24,sang?'#26313c':'#dfe5ea')}));
const MT={6:(g,w,h)=>{nenTB(g,w,h,'#343b43','#22272d');chu(g,'ODF-R04',95,h*.5,92,'#fff','Anton','left');OX.forEach((f,i)=>{khung(g,w*f-62,h*.18,124,h*.64,10,'#1c6fc4','#0b0d10',7);khung(g,w*f-34,h*.32,68,h*.36,6,'#05070a');chu(g,String(i+1),w*f+92,h*.5,54,'#dfe5ea')});chu(g,'4 CORE SC/UPC',w*.8,h*.5,54,'#dfe5ea',undefined,'left')},
 5:(g,w,h)=>{nenTB(g,w,h,'#2a3037','#1a1e23');chu(g,'PP-R04',95,h*.34,84,'#fff','Anton','left');chu(g,'CAT6 24P',95,h*.76,50,'#9fd0ff',undefined,'left');cong(g,w,h,0)},
 4:(g,w,h)=>{nenTB(g,w,h,'#3a424b','#272d34')},
 3:(g,w,h)=>{nenTB(g,w,h,'#eef2f5','#cbd3da');chu(g,'SW-R04',95,h*.34,84,'#1d3c66','Anton','left');chu(g,'PoE 24P',95,h*.76,50,'#1d3c66',undefined,'left');cong(g,w,h,1);for(const y of[h*.27,h*.73]){khung(g,w*.957-46,y-38,92,76,8,'#0b0d10','#8c97a1',6)}},
 2:(g,w,h)=>{nenTB(g,w,h,'#333a42','#242a30');for(let i=0;i<22;i++)khung(g,w*.09+i*(w*.84/22),h*.2,40,h*.6,18,'#0a0c0e')},
 1:(g,w,h)=>{nenTB(g,w,h,'#dfe4e8','#b9c1c8');khung(g,w*.109-105,h*.14,210,h*.72,10,'#fff',C.or,9);khung(g,w*.109-34,h*.24,68,h*.3,6,'#2b3138');chu(g,'25A',w*.109,h*.72,48,C.ink);SX.forEach(f=>{khung(g,w*f-120,h*.1,240,h*.8,16,'#22272c','#0b0d10',6);for(const s of[-50,50]){g.fillStyle='#000';g.beginPath();g.arc(w*f+s,h*.42,19,0,7);g.fill()}g.fillStyle='#000';g.beginPath();g.arc(w*f,h*.72,15,0,7);g.fill()})}};
const ong=(p,pts,r,c,n=60)=>{const cv=new T.CatmullRomCurve3(pts.map(a=>new T.Vector3(...a)),false,'catmullrom',.5);const m=new T.Mesh(new T.TubeGeometry(cv,n,r,10),M(c,{roughness:.45}));m.castShadow=true;m.n=n;p.add(m);return m};
export function tu6(p){const g=nhom(p),r={g,tb:{},day:[],dau:[],den:[]},S='#48525d',I='#7b8793',vo=nhom(g);r.vo=vo;
  hop(vo,TW,.1,TD,S,0,TH-.05,0,.03);hop(vo,TW,.1,TD,S,0,.05,0,.03);hop(vo,.1,TH,TD,S,-TW/2+.05,TH/2,0,.03);hop(vo,.1,TH,TD,S,TW/2-.05,TH/2,0,.03);hop(vo,TW-.1,TH-.1,.06,I,0,TH/2,-TD/2+.04,.02);
  const thuoc=anh(90,1560,(c,w,h)=>{nen(c,w,h,'#dfe5ea');for(let u=1;u<=6;u++)chu(c,'U'+u,w/2,h-(u-.5)*260,62,C.ink,'Anton')});
  for(const s of[-1,1]){hop(vo,.2,TH-.25,.08,'#dfe5ea',s*(PW/2+.1),TH/2,ZF-.06,.01);if(s<0)mat(vo,.19,6*U6,thuoc,-PW/2-.1,.34+3*U6,ZF-.015)}
  const cua=nhom(vo,-TW/2+.02,TH/2,TD/2);cua.rotation.y=-1.95;hop(cua,TW-.1,.18,.08,S,TW/2-.05,TH/2-.1,0,.02);hop(cua,TW-.1,.18,.08,S,TW/2-.05,-TH/2+.1,0,.02);hop(cua,.18,TH,.08,S,.1,0,0,.02);hop(cua,.18,TH,.08,S,TW-.15,0,0,.02);const k=hop(cua,TW-.4,TH-.3,.03,'#bfe9ff',TW/2-.05,0,0,.01,{transparent:true,opacity:.22,roughness:.05});k.castShadow=false;r.cua=cua;
  hop(vo,1.1,.07,.16,'#d08a3c',-.9,.2,ZF+.05,.02,{metalness:.6,roughness:.3});
  // cáp vào nóc tủ: quang, nguồn, mạng
  const nx=f=>(f-.5)*TW;[[.149,C.red],[.282,C.or],[.733,'#2f56d8']].forEach(([f,c])=>{hop(vo,.36,.12,.36,c,nx(f),TH+.05,-.2,.03)});
  r.vao=nhom(vo);const len=(x,dx,r0,c,yv)=>ong(r.vao,[[x+dx,TH-3,-3.3],[x+dx,TH-.4,-3.1],[x+dx,TH+.42,-1.7],[x+dx,TH+.42,-.5],[x+dx,TH+.05,-.2],[x+dx*.6,yv,-.8]],r0,c,70);len(nx(.149),0,.075,'#15181c',y6(6));len(nx(.282),0,.065,C.or,y6(3));for(let i=0;i<7;i++)len(nx(.733),(i-3)*.062,.036,i%2?'#3a63e0':'#2b50c4',y6(5));
  for(let u=6;u>=1;u--){const q=nhom(g,0,y6(u),0),h=U6-.02,sau={6:1.1,5:.35,4:.2,3:1.5,2:.06,1:.5}[u];hop(q,PW,h,.06,['','#c9d0d6','#2b3138','#dbe1e6','#323a42','#22272d','#2c323a'][u],0,0,ZF,.01);if(sau>.1)hop(q,PW-.45,h-.04,sau,u==3?'#b7c0c8':'#2b3138',0,0,ZF-sau/2,.02);mat(q,PW,h,anh(W,H,MT[u]),0,0,ZF+.032,{roughness:.45});
    if(u==4){hop(q,PW*.9,.05,.34,'#1b1f24',0,-.13,ZF+.18,.01);for(let i=0;i<14;i++)hop(q,.05,.27,.34,'#1b1f24',X(.07+i*.0662),0,ZF+.18,.01)}r.tb[u]=q}
  const zc=ZF+.05,cau1=(x,y,c,w=.115,h=.1,l=.2)=>{const q=nhom(g,x,y,zc);hop(q,w,h,l,c,0,0,l/2,.02);r.dau.push(q);return q};
  // 7 sợi Cat6: patch panel -> switch
  const XN=['#2f63ff','#3b78ff','#2450d8','#4a86ff','#2f63ff','#2450d8','#3b78ff'];
  for(let i=0;i<7;i++){const f=PX[i>>1],r1=RY[i%2],x=X(f),a=y6(5)+r1,b=y6(3)+r1,z=zc+.2,d=.34+(i%2?.02:.16)+i*.018,s=(i%2?.055:-.055)+(i-3)*.01;cau1(x,a,'#e9f1f7').i=i;cau1(x,b,'#e9f1f7').i=i;const o=ong(g,[[x,a,z-.05],[x,a-.01,z+.14],[x+s,(a+b)/2+.16,z+d],[x+s,(a+b)/2-.16,z+d],[x,b+.01,z+.14],[x,b,z-.05]],.036,XN[i]);o.i=i;r.day.push(o)}
  // 1 sợi quang đôi SC-LC: ODF cổng 1, 2 -> SFP của switch
  for(let j=0;j<2;j++){const x=X(OX[j]),y=y6(6),xs=X(.957)+(j?.03:-.03),ys=y6(3)+.085,z=zc;cau1(x,y,'#2b6fe0',.13,.14,.24).i=7;cau1(xs,ys,'#2b6fe0',.05,.08,.2).i=7;const o=ong(g,[[x,y,z+.2],[x+.05,y-.02,z+.42],[x+.5,y-.18-j*.04,z+.46],[X(.8),y-.2-j*.04,z+.44],[X(1.0),y-.42,z+.4],[X(1.012)+j*.03,y6(4),z+.44],[xs+.02,ys+.02,z+.4],[xs,ys,z+.17]],.024,'#f7cf2e',90);o.i=7;r.day.push(o)}
  // dây nguồn switch: ổ 1 của PDU vòng hông trái ra sau
  {const x=X(SX[0]),y=y6(1);const q=cau1(x,y,'#14171a',.3,.24,.26);q.i=8;const o=ong(g,[[x,y,zc+.24],[x-.08,y-.02,zc+.5],[x-.6,y+.02,zc+.52],[X(.02),y+.2,zc+.42],[X(-.02),y6(2)+.1,zc+.3],[X(-.035),y6(3),zc-.05],[X(-.03),y6(3),zc-.6]],.045,'#14171a',80);o.i=8;r.day.push(o)}
  for(let i=0;i<7;i++){const q=cau(g,.021,'#4dff8f',X(PX[i>>1])+.085,y6(3)+RY[i%2]+.0,zc+.002,{emissive:'#25ff74',emissiveIntensity:2.4});r.den.push(q)}
  // lắp: k(u)=0..1 cho từng khe; cắm(i)=0..1 cho từng dây 0-6 mạng, 7 quang, 8 nguồn
  r.lap=f=>{for(let u=1;u<=6;u++){const k=f(u),q=r.tb[u];q.visible=k>.001;q.position.z=(1-k)*3.4;q.position.y=y6(u)+(1-k)*.25}};
  r.cam=f=>{r.day.forEach(m=>{const k=f(m.i);m.visible=k>0;m.geometry.setDrawRange(0,Math.floor(m.n*Math.min(1,Math.max(0,(k-.15)/.7)))*60)});r.dau.forEach((q,j)=>{const k=f(q.i);const tr=q.i<7?j%2:q.i==7?j%2:0;const e=tr?Math.min(1,Math.max(0,(k-.8)/.2)):Math.min(1,k/.2);q.visible=e>0;q.position.z=zc+(1-e)*.35})};
  r.nhay=(t,on)=>r.den.forEach((d,i)=>d.visible=on&&Math.sin(t*(9+i*1.9)+i*2)>-.45);r.cam(()=>1);r.nhay(0,1);return r}
