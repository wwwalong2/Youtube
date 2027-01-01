// ===== phim app thật: màn hình quay thật nằm trong cảnh 3D. Mọi thứ tính theo t nên xuất lại lúc nào cũng y hệt =====
import * as T from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {C,M,nhom,hop,tru,cau,vong,anh,mat,chu,nen,khung,camera,mu3} from './mohinh.js';
import {tu6,y6,TW,TH,U6} from './tu6.js';
const V3=T.Vector3,PI=Math.PI,$=i=>document.getElementById(i);
let D,VT;const TEN='mo that vao doc kq day luu m3d tu mat tu3d rieng bp tdo rai rap bay excel vang het'.split(' '),I=k=>{const i=TEN.indexOf(k);if(i<0)throw Error('dòng '+k);return i};
const c=(k,j=0)=>D.lines[I(k)].t[j],L=k=>D.lines[I(k)].start-.1;
const R=new T.WebGLRenderer({canvas:$('gl'),antialias:true,preserveDrawingBuffer:true});R.setSize(1080,1920,false);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFShadowMap;R.toneMapping=T.NeutralToneMapping;R.toneMappingExposure=1;
const S=new T.Scene();{const p=new T.PMREMGenerator(R);S.environment=p.fromScene(new RoomEnvironment(),.04).texture;S.environmentIntensity=.55}
const sun=new T.DirectionalLight('#fff4e0',2.4);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-9,right:9,top:9,bottom:-9,near:1,far:40});sun.shadow.radius=5;sun.shadow.bias=-.0004;sun.shadow.normalBias=.03;S.add(sun,sun.target);S.add(new T.HemisphereLight('#dff0ff','#ffd9a8',.55));
const cam=new T.PerspectiveCamera(26,1080/1920,.5,140);let YO=230;
function nhin(x,y,z,d,az,el){az*=PI/180;el*=PI/180;cam.position.set(x+d*Math.sin(az)*Math.cos(el),y+d*Math.sin(el),z+d*Math.cos(az)*Math.cos(el));cam.lookAt(x,y,z);cam.updateMatrixWorld();sun.target.position.set(x,0,z);sun.position.set(x+5,11,z+9)}
const chieu=(o,x=0,y=0,z=0)=>{const v=new V3(x,y,z);if(o){o.updateWorldMatrix(true,false);o.localToWorld(v)}v.project(cam);return[(v.x+1)*540,(1-v.y)*960]};
const san=new T.Mesh(new T.PlaneGeometry(200,200),new T.MeshStandardMaterial({roughness:.95,map:(()=>{const t=anh(256,256,(g,w,h)=>{nen(g,w,h,'#fff');g.strokeStyle='rgba(40,25,10,.13)';g.lineWidth=5;g.strokeRect(0,0,w,h)});t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(160,160);return t})()}));san.rotation.x=-PI/2;san.receiveShadow=true;S.add(san);S.fog=new T.Fog('#fff',38,85);S.background=new T.Color();
const nay=(o,t,a,d=.38,k=1)=>{const u=pr(t,a,d);o.visible=u>0;o.scale.setScalar(Math.max(.001,back(u)*k))};
const roi=(t,a,h,d=.42)=>{const u=pr(t,a,d);if(u<1)return h*(1-u*u);const v=(t-a-d)/.3;return v<1?Math.abs(Math.sin(v*PI))*h*.05*(1-v):0};
const phao=(p,n,x,y,z)=>{const F=[];for(let i=0;i<n;i++)F.push(hop(p,.13+rn(i)*.1,.13,.03,[C.red,C.mu,C.cr,'#5fd0b0','#7fb5ff'][i%5],0,0,0,.01));return(t,a)=>F.forEach((m,i)=>{const u=t-a;m.visible=u>0&&u<2;if(!m.visible)return;const g=rn(i+50)*2*PI,v=1.2+rn(i+80)*2.6;m.position.set(x+Math.cos(g)*v*eo(clamp(u/.8)),y+(2.2+rn(i+20)*3)*u-4.2*u*u,z+Math.sin(g)*v*eo(clamp(u/.8)));m.rotation.set(u*7*rn(i+3),u*5,u*6*rn(i+6))})};
const SC=[];const canh=(a,b,mau,dung,o={})=>SC.push({a,b,mau,dung,o});
const tua=(p,tx,fs=128,y=92,o={})=>big(p,y,tx,fs,o);

// ---- màn hình: 1675x1000 điểm ảnh thật = 6,7 x 4 đơn vị
const SW=6.7,SH=4,YC=3.15,ZM=.1,X=p=>(p-837.5)*.004,Y=p=>YC-(p-500)*.004;
const MH=nhom(S);{hop(MH,SW+.26,SH+.26,.2,'#20262c',0,YC,0,.09);hop(MH,SW+.3,SH+.3,.1,'#11151a',0,YC,-.06,.09);hop(MH,.9,1.5,.16,'#aeb8c1',0,.8,-.16,.04);hop(MH,2.6,.12,1.5,'#aeb8c1',0,.06,0,.05)}
const cv=document.createElement('canvas');cv.width=1675;cv.height=1000;const cx=cv.getContext('2d'),tx=new T.CanvasTexture(cv);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=16;tx.generateMipmaps=true;tx.minFilter=T.LinearMipmapLinearFilter;
{const m=new T.Mesh(new T.PlaneGeometry(SW,SH),new T.MeshBasicMaterial({map:tx,toneMapped:false}));m.position.set(0,YC,ZM+.005);MH.add(m)}
const nap=async u=>{const r=await fetch(u);if(!r.ok)throw Error('thiếu ảnh '+u);return createImageBitmap(await r.blob())};
const fn=s=>`m/${String(Math.round(s*30)).padStart(5,'0')}.jpg`;
let CAN=null,DANG=null;const KHO=new Map();
async function napKhung(){if(!CAN||CAN===DANG)return;let b=KHO.get(CAN);if(!b){b=await nap(CAN);KHO.set(CAN,b);if(KHO.size>6){const k=KHO.keys().next().value;KHO.get(k).close();KHO.delete(k)}}cx.drawImage(b,0,0);tx.needsUpdate=true;DANG=CAN}
// phim(t,[[lúc,giây gốc,tốc độ,giây gốc cuối],..])
const phim=(t,K)=>{let k=K[0];for(const q of K)if(t>=q[0])k=q;const s=Math.min(k[3]===undefined?1e9:k[3],k[1]+Math.max(0,t-k[0])*(k[2]||0));CAN=fn(s);return s};
// bay máy quay: [lúc, lâu, x ảnh, y ảnh, bề rộng ảnh thấy được, xoay, ngẩng]
const may=(t,K,dr=1)=>{let s=K[0].slice(2);s[2]=Math.log(s[2]);for(let i=1;i<K.length;i++){const k=eio(pr(t,K[i][0],K[i][1]));if(k<=0)break;s=s.map((v,j)=>lerp(v,j==2?Math.log(K[i][4]):K[i][2+j],k))}const w=Math.exp(s[2]);nhin(X(s[0]),Y(s[1]),ZM,w*.0154,s[3]+Math.sin(t*.8)*1.3*dr,s[4]);return w};
// vòng báo bấm chuột + khung khoanh
const bam=ui=>{const e=E(ui,`left:-90px;top:-90px;width:180px;height:180px;border:16px solid ${RED};border-radius:50%`),f=E(ui,`left:-70px;top:-70px;width:140px;height:140px;border-radius:50%;background:${MU}`);return(t,a,px,py)=>{const u=pr(t,a,.5),p=chieu(null,X(px),Y(py),ZM);tf(e,{x:p[0],y:p[1],s:.25+eo(u)*.95,o:u>0&&u<1?1-u*u:0});tf(f,{x:p[0],y:p[1],s:.2+eo(u)*.7,o:u>0&&u<1?.6*(1-u):0})}};
const vien=(ui,col=RED)=>{const e=E(ui,`left:0;top:0;border:11px solid ${col};border-radius:22px;box-shadow:0 0 0 5px ${INK}55`);return(t,a,b,px,py,w,h)=>{const p=chieu(null,X(px),Y(py),ZM),q=chieu(null,X(px+w),Y(py+h),ZM),u=pr(t,a,.22);e.style.width=q[0]-p[0]+28+'px';e.style.height=q[1]-p[1]+28+'px';tf(e,{x:p[0]-14,y:p[1]-14,s:lerp(1.25,1,eo(u)),o:u*(1-pr(t,b,.15))})}};
const nhan=(ui,y,tx,fs,bg=RED,col=CR)=>{const w=E(ui,`left:0;width:1080px;top:${y}px;text-align:center`,`<span style="display:inline-block;padding:0 30px;background:${bg};color:${col};border:8px solid ${INK};font:${fs}px/1.42 Anton;white-space:nowrap;box-shadow:0 9px 0 rgba(29,20,16,.35)">${tx}</span>`);return w};
const dongho=(ui)=>{const e=E(ui,`left:330px;top:1046px;width:420px;height:186px;background:${INK};border:8px solid ${CR};border-radius:36px;color:${CR};text-align:center;box-shadow:0 10px 0 rgba(29,20,16,.35)`,`<div style="font:88px/112px Anton"></div><div style="font:800 34px/42px 'Be Vietnam Pro';color:${MU}">giờ thật, tua nhanh</div>`),n=e.firstChild;return(t,a,b,v)=>{n.textContent=v.toFixed(1).replace('.',',')+' giây';pop(e,t,a,{b})}};
const to3=(p,t,w=2.9,h=2.06)=>{const q=nhom(p);hop(q,w,h,.03,'#fff',0,0,0,.01);const m=new T.Mesh(new T.PlaneGeometry(w-.02,h-.02),new T.MeshBasicMaterial({map:t,toneMapped:false}));m.position.z=.018;q.add(m);return q};
const IM={};const catAnh=(k,x,y,w,h,s=1)=>anh(Math.round(w*s),Math.round(h*s),(g,W,H)=>g.drawImage(IM[k],x,y,w,h,0,0,W,H));
const BVTRONG=()=>{const t=catAnh('trong',322,218,905,640,1.4),g=t.image.getContext('2d'),f=(x,y,w,h)=>{g.fillStyle='#fff';g.fillRect((x-322)*1.4,(y-218)*1.4,w*1.4,h*1.4)};f(660,218,260,62);f(322,800,270,60);g.strokeStyle='#1d1410';g.lineWidth=9;g.strokeRect(22,22,t.image.width-44,t.image.height-44);return t};

// chữ CAM nhỏ đặt ngay mũi tên xanh app đã vẽ, phóng theo màn hình
const chuCam=(ui,co=10)=>{const A=VT.cam.map(([x,y,dx,dy])=>{const e=E(ui,`left:0;top:0;width:200px;margin-left:-100px;height:60px;margin-top:-30px;text-align:center;font:800 40px/60px 'Be Vietnam Pro';color:#d3261e;paint-order:stroke fill;-webkit-text-stroke:11px #fff`,'CAM');return{e,x:x+dx,y:y+dy,r:Math.hypot(x-745,y-416)}});
  return(t,a,b)=>{for(const q of A){const u=pr(t,a+q.r/340*.5,.22)*(1-pr(t,b,.15));if(u<=0){tf(q.e,{o:0});continue}const p=chieu(null,X(q.x),Y(q.y),ZM+.01),p2=chieu(null,X(q.x+20),Y(q.y),ZM+.01);tf(q.e,{x:p[0],y:p[1],s:(p2[0]-p[0])/20*co/40*(.6+.4*back(u)),o:Math.min(1,u*2)})}}};

// ================= BÌA + MỞ =================
canh(()=>0,()=>L('that'),'#f2b23a',(g,ui)=>{const b=chuCam(ui),m=mu3(g,.62),bv=to3(g,BVTRONG(),3.6,2.546),tu=tu6(g);tu.g.scale.setScalar(.56);tu.g.position.set(1.75,0,2.1);tu.g.rotation.y=-.2;tu.cua.visible=false;tu.vao.visible=false;
  const a=tag(ui,0,118,'APP QUẢN LÝ DỰ ÁN',{fs:62,bg:RED,col:CR});a.style.left='50%';a.style.marginLeft='-244px';const d=tua(ui,'Bản vẽ trống vô',148,226),e=tua(ui,'tự đặt camera',158,398,{col:MU}),s=nhan(ui,1066,'KHỐI LƯỢNG ĐÂY!',104);
  return t=>{const z=1.08,f=c('mo',0),h=c('mo',1)+.28,k=c('mo',2)-.1;if(t<z){YO=-60;phim(t,[[0,28.5]]);may(t,[[0,0,837,440,1980,-16,9]],0);b(t,99,999)}else{YO=230;
      phim(t,[[0,27.2],[h-.3,27.95,1,28.05],[h,28.14,1,28.5],[k,58.6,0],[k+.55,59.6,0]]);may(t,[[0,0,837,500,1900,-14,8],[z,.5,740,520,1120,-4,3],[h+.1,.7,700,455,470,4,3],[k-.1,.35,1010,540,1060,5,3]]);b(t,h,k-.12)}
    m.visible=t<z+.25;m.position.set(-1.75,0,2.2);m.rotation.y=.25;m.chay(t,.6,1);tu.g.visible=t<z;
    const u=pr(t,f+.1,.85),q=u*u*(3-2*u);bv.visible=t>=z&&u>0&&u<1;bv.position.set(lerp(3.4,X(746),q),lerp(5.6,Y(522),q)+Math.sin(u*PI)*.5,lerp(6.5,ZM+.04,q));bv.rotation.set(lerp(-.9,0,q),lerp(-1.3,0,q),lerp(.9,0,q));
    const vis=t<z;for(const[x,i]of[[a,0],[d,1],[e,2]]){if(vis)tf(x,{r:-2,s:1+.0*i});else tf(x,{o:1-pr(t,z,.12),r:-2,s:1+pr(t,z,.12)*.3})}pop(s,t,c('mo',2)+.25,{s0:1.8,d:.24,r:-3})}},{bia:1});

// ================= APP THẬT =================
canh(()=>L('that'),()=>L('vao'),'#2f9a8c',(g,ui)=>{const m=mu3(g,.66),s=tag(ui,256,150,'<span style="display:block;line-height:1.38">APP THẬT</span>',{fs:150,bg:RED,col:CR});
  return t=>{const a=L('that');phim(t,[[a,0,.6,1.7]]);may(t,[[a,0,837,540,2250,26,12],[a,.9,837,500,1830,-13,7],[c('that',1),.6,800,420,1480,-5,4]]);m.position.set(lerp(-5.5,-1.35,eo(pr(t,a+.1,.7))),0,2.5);m.rotation.y=.3;m.chay(t,t<a+.8?1:.45,1);m.visible=t<c('that',1)+.45;m.scale.setScalar(.66*Math.max(.001,1-eio(pr(t,c('that',1)+.15,.3))));pop(s,t,c('that',0)+.45,{s0:2,d:.24,r:-4})}});

// ================= DỰ ÁN MỚI, CHỌN FILE, QUĂNG VÔ =================
canh(()=>L('vao'),()=>L('doc'),'#2b6cb5',(g,ui)=>{const bv=to3(g,BVTRONG(),3.6,2.546),q=bam(ui),q2=bam(ui),v0=vien(ui),h=tua(ui,'Quăng mặt bằng vô',118),v=vien(ui),w=E(ui,'inset:0;background:#fff');
  return t=>{const a=L('vao'),f=c('vao',0),k=c('vao',1),d=c('vao',2),hit=d+.78;phim(t,[[a,1.2,1.5,2.9],[f+.78,2.97,1,3.4],[k,3.75,1,4.36]]);may(t,[[a,0,800,420,1480,-5,4],[a+.05,.45,300,250,720,9,4],[k-.25,.5,930,260,930,-5,4],[d-.1,.5,837,420,1500,-9,6]]);
    q(t,f+.74,128,246);v0(t,f+.34,k-.3,58,226,210,40);q2(t,k+.62,959,207);v(t,k+.05,d-.05,892,184,134,46);const u=pr(t,d,.8),e=u*u*(3-2*u);bv.visible=u>0&&u<1;bv.position.set(lerp(3.2,X(915),e),lerp(5.8,Y(260),e)+Math.sin(u*PI)*.6,lerp(8,ZM,e));bv.rotation.set(lerp(-1,0,e),lerp(-1.6,0,e)+Math.sin(u*PI)*.6,lerp(1.2,0,e));bv.scale.setScalar(lerp(1.15,.16,u*u*u));pop(h,t,d-.05,{r:-2});w.style.opacity=t>hit?(1-pr(t,hit,.3))*.8:0;w.style.visibility=t>hit&&t<hit+.3?'visible':'hidden'}});

// ================= ĐỌC BẢN VẼ, RẢI CAMERA =================
canh(()=>L('doc'),()=>L('kq'),'#2f9a8c',(g,ui)=>{const b=chuCam(ui),h1=tua(ui,'App đọc bản vẽ',136),h2=tua(ui,'Tự rải camera',146),h3=tua(ui,'Tự đặt tủ, đi cáp',124),d=dongho(ui);
  return t=>{const a=L('doc'),r=c('doc',1),u=c('doc',2),x=r+.42,v=4.7/(x-a);const s=Math.min(28.1,23.62+(t-a)*(28.1-23.62)/(x-a));phim(t,[[a,23.62,(28.1-23.62)/(x-a),28.1],[x,28.14,1,28.5]]);may(t,[[a,0,837,480,1250,-7,4],[a+.85,.5,746,540,1100,5,4],[x-.1,.35,746,510,960,-5,4],[x+.4,.6,690,455,440,4,3],[u+.1,1.2,815,440,500,-4,3]]);
    b(t,x,u+.25);pop(h1,t,c('doc',0),{r:-2,b:r-.1});pop(h2,t,r+.1,{r:-2,b:u-.1});pop(h3,t,u+.02,{r:-2});d(t,a+.15,u-.15,clamp((t-a)*v,0,4.7))}});

// ================= KẾT QUẢ 82 CAMERA =================
canh(()=>L('kq'),()=>L('day'),'#e9743a',(g,ui)=>{const m=mu3(g,.5),A=[nhan(ui,100,'82 CAMERA',140),nhan(ui,318,'19 TỦ RACK',124,PU)],s=nhan(ui,1046,'CHỪNG 5 GIÂY',116,MU,INK),v=vien(ui);
  return t=>{const a=L('kq');phim(t,[[a,28.5]]);may(t,[[a,0,760,425,560,4,3],[a,.55,560,760,900,-5,3]]);v(t,c('kq',0)+.1,99,308,872,436,40);pop(A[0],t,c('kq',0),{s0:1.8,d:.24,r:-3});pop(A[1],t,c('kq',1),{s0:1.8,d:.24,r:2});pop(s,t,c('kq',2)-.02,{s0:1.8,d:.24,r:-2});m.visible=false}});

// ================= BẤM DÀY =================
canh(()=>L('day'),()=>L('luu'),'#7a58b8',(g,ui)=>{const q=bam(ui),h=tua(ui,'Muốn kín hơn?',140),s=nhan(ui,100,'130 CAMERA',140),v=vien(ui),v2=vien(ui);
  return t=>{const a=L('day'),k=c('day',1),r=c('day',2);phim(t,[[a,41.0,.6,41.6],[k+.5,41.72,1,42.4],[r-.1,42.9,1,44.3]]);may(t,[[a,0,1300,300,900,-8,4],[a,.5,1430,262,620,6,3],[r-.35,.55,746,520,1090,-5,4],[r+.8,.5,560,770,900,-3,3]]);
    v(t,a+.35,k-.05,1324,203,304,46);q(t,k+.42,1542,226);v2(t,r+1.2,99,308,872,452,40);pop(h,t,a+.15,{r:-2,b:r-.15});pop(s,t,r+.1,{s0:1.8,d:.24,r:-3})}});

// ================= LƯU RA KHỐI LƯỢNG =================
canh(()=>L('luu'),()=>L('m3d'),'#e9743a',(g,ui)=>{const q=bam(ui),q2=bam(ui),h=tua(ui,'Ra bảng khối lượng',118);
  const K=[['Camera IP 4MP','130','cái'],['Ổ cứng 10TB','23','cái'],['Switch PoE 8 cổng','16','cái'],['Tủ rack 6U','18','tủ']].map(([n,s,d],i)=>E(ui,`left:80px;top:${300+i*205}px;width:920px;height:172px;background:#fffdf6;border:8px solid ${INK};border-radius:34px;box-shadow:0 12px 0 rgba(29,20,16,.35)`,`<div style="position:absolute;left:44px;top:0;font:800 62px/156px 'Be Vietnam Pro';color:${INK}">${n}</div><div style="position:absolute;right:44px;top:0;font:112px/150px Anton;color:${RED}">${s} <span style="font:800 50px 'Be Vietnam Pro';color:${INK}">${d}</span></div>`));
  return t=>{const a=L('luu'),b1=c('luu',0)+.22,k=c('luu',1),n=c('luu',2)-.05;phim(t,[[a,55.6,.9,55.96],[b1+.12,56.2,1,56.6],[k-.12,57.3,1,57.8],[k+.28,58.35,.6,58.85],[n,59.6,0]]);may(t,[[a,0,1400,200,900,-7,3],[a,.35,1440,130,740,6,3],[b1+.08,.4,837,560,1300,-4,3],[k+.3,.6,990,520,1300,5,4]]);
    q(t,b1,1500,89);q2(t,k+.14,1145,808);pop(h,t,k+.3,{r:-2});K.forEach((e,i)=>slide(e,t,n+i*.19,{dx:i%2?1100:-1100,d:.36}))}});

// ================= MÔ HÌNH 3D CỦA APP =================
canh(()=>L('m3d'),()=>L('tu'),'#2b6cb5',(g,ui)=>{const h=tua(ui,'Mô hình 3D',150);return t=>{const a=L('m3d');phim(t,[[a,50.25,.95,53.3]]);may(t,[[a,0,800,520,1500,14,8],[a,1.0,745,535,1060,-9,6],[c('m3d',2)+.35,1.3,700,560,800,7,5]]);pop(h,t,c('m3d',1)-.05,{r:-2})}});

// ================= BẢN VẼ TỦ =================
canh(()=>L('tu'),()=>L('mat'),'#2f9a8c',(g,ui)=>{const h=tua(ui,'App tự vẽ tủ rack',126);return t=>{const a=L('tu');phim(t,[[a,73.5]]);may(t,[[a,0,837,500,1800,20,9],[a,.9,1000,540,1500,-10,6],[c('tu',1)-.1,.7,1128,582,1060,-3,3]]);pop(h,t,c('tu',1)-.05,{r:-2})}});
canh(()=>L('mat'),()=>L('tu3d'),'#2f9a8c',(g,ui)=>{const H=[['Mặt trước',150],['Mặt bên',150],['Sơ đồ đấu nối',140],['Bảng đấu cổng',140]].map(([x,f])=>nhan(ui,96,x.toUpperCase(),Math.round(f*.8),RED));
  return t=>{const a=L('mat'),w=D.lines[I('mat')].words.find(q=>/^bên/i.test(q[0])),T0=[c('mat',0),(w?w[1]:c('mat',0)+.8)-.35,c('mat',1),c('mat',2)];phim(t,[[a,73.5]]);may(t,[[a,0,1128,582,1060,-3,3],[a,.45,838,392,480,-4,3],[T0[1]-.08,.4,1205,392,460,4,3],[T0[2]-.1,.45,882,612,520,-4,3],[T0[3]-.1,.45,1352,640,560,4,3]],.5);H.forEach((h,i)=>pop(h,t,T0[i]-.03,{r:-2,d:.26,b:i<3?T0[i+1]-.2:undefined}))}});

// ================= TỦ 3D THIẾT BỊ THẬT =================
canh(()=>L('tu3d'),()=>L('rieng'),'#35588f',(g,ui)=>{const r=tu6(g),bg=nhom(g,0,0,-1.9);const bv=to3(bg,catAnh('sd4',664,252,384,262,3),4.1,2.797);bv.position.y=5.15;hop(bg,4.32,3.02,.06,C.ink,0,5.15,-.05,.04);for(const x of[-1.7,1.7])hop(bg,.14,3.9,.1,'#aeb8c1',x,1.95,-.12,.03);const h=nhan(ui,84,'TỦ RACK 3D',116),f=phao(g,36,0,2.6,1.4);
  return t=>{const a=L('tu3d'),k=c('tu3d',1)-.1,d=c('tu3d',2)-.2;r.g.position.y=.42+roi(t,a,6,.36);YO=170;const z=eio(pr(t,d+.1,.9));nhin(lerp(.1,.35,z),lerp(3.3,2.05,z),lerp(0,1,z),lerp(29,19.2,z)-.15*(t-a),lerp(-16,14,eio(pr(t,a+.3,3.2)))+z*3,lerp(9,7,z));
    r.lap(u=>eo(pr(t,a+.42+(6-u)*.17,.4)));r.cam(i=>pr(t,i<7?k+.35+i*.15:i==7?d+.2:d+.55,.62));r.nhay(t,t>d+.9);pop(h,t,c('tu3d',0),{r:-2});f(t,d+1.5)}},{chu:'Hình 3D dựng theo bản vẽ của app'});

// ================= MỖI TỦ MỘT TỜ =================
const TOS=[73.5,98.4,99.6,100.8,101.7,104.7,103.1,106.4,108.3,110.3,112.7,118.0];
canh(()=>L('rieng'),()=>L('bp'),'#e9743a',(g,ui)=>{const h=tua(ui,'Mỗi tủ 1 tờ',150),Q=TOS.map((s,i)=>to3(g,catAnh('to'+i,660,i?217:250,935,664,1),2.7,1.917));Q.forEach((q,i)=>{hop(q,2.82,2.04,.025,C.ink,0,0,-.008,.01)});
  return t=>{const a=L('rieng'),n=Math.min(TOS.length-1,Math.max(0,Math.floor((t-a-.05)/.125)));phim(t,[[a,TOS[n]]]);may(t,[[a,0,1000,540,1350,7,5],[a+.15,1.1,837,370,2380,-7,5]]);Q.forEach((q,i)=>{const s=a+.15+i*.125,u=pr(t,s,.7),e=eo(u),col=i%3,row=Math.floor(i/3);q.visible=u>0;const gx=(col-1)*2.42,gy=6.55-row*1.78;q.position.set(lerp(X(1128),gx,e),lerp(Y(549),gy,e)+Math.sin(u*PI)*.5,lerp(ZM+.05,2.2+i*.02,e));q.rotation.set(Math.sin(u*PI)*-.5,Math.sin(u*PI)*.7,lerp(0,(rn(i)-.5)*.07,e)+Math.sin(t*2+i)*.01);q.scale.setScalar(lerp(1.35,.8,e))});pop(h,t,c('rieng',1),{r:-2})}});

// ================= BIỆN PHÁP =================
canh(()=>L('bp'),()=>L('tdo'),'#7a58b8',(g,ui)=>{const h=tua(ui,'Biện pháp thi công',116),s=nhan(ui,1066,'SOẠN SẴN LUÔN',100);return t=>{const a=L('bp'),k=c('bp',1)-.25;phim(t,[[a,81.5,.8,82.9],[k-.15,86.6,2.1,91.6]]);may(t,[[a,0,837,500,1750,-16,8],[a,.8,900,420,1250,6,5],[k-.2,.7,1030,540,960,-5,4]]);pop(h,t,c('bp',0),{r:-2});pop(s,t,c('bp',1)+.35,{s0:1.8,d:.24,r:-3})}});

// ================= TIẾN ĐỘ: NÚT THẬT TRONG APP =================
canh(()=>L('tdo'),()=>L('rai'),'#2f9a8c',(g,ui)=>{const q=bam(ui),v=vien(ui),h=tua(ui,'Lập tiến độ',150),e=E(ui,`left:270px;top:1020px;width:540px;height:210px;background:#fffdf6;border:8px solid ${INK};border-radius:36px;text-align:center;box-shadow:0 12px 0 rgba(29,20,16,.35)`,`<div style="font:800 38px/56px 'Be Vietnam Pro';color:${INK};padding-top:8px">Số ngày triển khai (ví dụ)</div><div style="font:104px/124px Anton;color:${RED}"></div>`),n=e.lastChild;
  return t=>{const a=L('tdo'),k=c('tdo',2)+.1;phim(t,[[a,143.85]]);may(t,[[a,0,1250,420,1100,-10,6],[a+.15,.9,1290,497,640,5,4],[k+.3,.5,1330,520,760,-3,4]]);v(t,a+.75,99,1472,474,128,46);q(t,k,1536,497);pop(h,t,c('tdo',0),{r:-2});n.textContent=Math.round(lerp(1,30,eo(pr(t,k+.42,.75))))+' ngày';pop(e,t,k+.28,{r:-1})}});
// ================= TIẾN ĐỘ: RẢI VIỆC (HÌNH MINH HOẠ) =================
canh(()=>L('rai'),()=>L('rap'),'#7a58b8',(g,ui)=>{const V=[['Dựng trụ',1,4,C.or],['Lắp máng cáp',3,10,C.mu],['Kéo cáp mạng',7,16,C.na],['Lắp tủ rack',13,18,C.pu],['Lắp camera',16,25,C.red],['Cấu hình, chạy thử',24,30,C.gr]],b=nhom(g,0,3.1,0),WB=1680,HB=1256,U=300;
  hop(b,WB/U+.3,HB/U+.3,.24,C.ink,0,0,-.14,.12);mat(b,WB/U,HB/U,anh(WB,HB,(x,w,h)=>{nen(x,w,h,'#fffdf6');x.fillStyle='#168a63';x.fillRect(0,0,w,200);chu(x,'CÔNG VIỆC',300,104,92,'#fff','Anton');
    for(let d=0;d<30;d++){const X0=600+d*36;x.fillStyle=Math.floor(d/5)%2?'#eef4ee':'#fffdf6';x.fillRect(X0,200,36,h-200)}for(let k=0;k<6;k++){chu(x,String(k*5+5),600+k*180+90,104,92,'#fff','Anton')}
    x.strokeStyle='#1d1410';x.lineWidth=5;for(let i=0;i<=6;i++){x.beginPath();x.moveTo(0,200+i*176);x.lineTo(w,200+i*176);x.stroke()}x.beginPath();x.moveTo(600,0);x.lineTo(600,h);x.stroke();V.forEach((v,i)=>{x.fillStyle='#1d1410';x.font='800 '+(v[0].length>14?54:72)+'px "Be Vietnam Pro"';x.textAlign='left';x.textBaseline='middle';x.fillText(v[0],26,200+176*(i+.5))})}),0,0,0);
  for(const x of[-2.1,2.1])hop(b,.16,3.4,.14,'#aeb8c1',x,-2.3,-.3,.03);
  const K=[];V.forEach((v,i)=>{for(let d=v[1];d<=v[2];d++)K.push({m:hop(b,.112,.4,.2,v[3],0,0,0,.03),x:-WB/U/2+2+(d-.5)*.12,y:HB/U/2-(200+176*(i+.5))/U,i,j:d-v[1]})});const h=tua(ui,'Tự tính, tự rải việc',112),f=phao(g,36,0,4.4,.8);
  return t=>{const a=L('rai'),k=c('rai',1)-.15;YO=215;const e=eo(pr(t,a,.8));nhin(0,2.95,0,lerp(31,25.2,e),lerp(24,-9,eio(pr(t,a,3.6))),lerp(14,7,e));
    K.forEach((q,n)=>{const s=k+q.i*.3+q.j*.035,u=pr(t,s,.42),w=u*u*(3-2*u);q.m.visible=u>0;q.m.position.set(lerp(q.x*.5+(rn(n)-.5)*3,q.x,w),lerp(4.4+rn(n+9)*1.5,q.y,w),lerp(3.2,.12,w));q.m.rotation.set((1-w)*5*rn(n+3),(1-w)*4,(1-w)*6*rn(n+5))});pop(h,t,c('rai',0),{r:-2});f(t,k+2.15)}},{chu:'Hình minh hoạ, ví dụ làm 30 ngày'});

// ================= RÁP THEO MẪU =================
const exc=p=>{const q=nhom(p);hop(q,1.9,2.4,.16,'#fff',0,0,0,.1);hop(q,1.9,.62,.2,'#1d7a46',0,.89,0,.08);mat(q,1.6,.5,anh(640,200,(x,w,h)=>{nen(x,w,h,'#1d7a46');chu(x,'EXCEL',w/2,h/2+4,160,'#fff','Anton')}),0,.89,.105);mat(q,1.6,1.5,anh(640,600,(x,w,h)=>{nen(x,w,h,'#fff');chu(x,'MẪU',w/2,h*.28,150,C.ink,'Anton');chu(x,'CHỦ ĐẦU TƯ',w/2,h*.56,104,C.red,'Anton');for(let i=0;i<2;i++)khung(x,60,h*(.74+i*.12),w-120,34,8,'#d5eadd')}),0,-.25,.085);return q};
canh(()=>L('rap'),()=>L('bay'),'#3aa35c',(g,ui)=>{const q=bam(ui),q2=bam(ui),v=vien(ui),v2=vien(ui),x=exc(g),h=tua(ui,'Ráp theo mẫu',146);
  return t=>{const a=L('rap'),k=c('rap',1),n=c('rap',2),b=c('rap',3),hit=n+.72;phim(t,[[a,123.4,.5,124.45],[k+.4,124.62,1,125.4],[n,125.9,.5,126.4],[b-.2,143.85,.45,144.4]]);may(t,[[a,0,837,420,1500,-10,6],[a+.1,.6,560,330,820,6,4],[n-.2,.5,850,400,1180,-6,5],[b-.22,.5,1340,330,760,5,4]]);
    v(t,a+.55,k+.45,472,296,232,48);q(t,k+.36,586,318);const u=pr(t,n+.02,.74),e=u*u*(3-2*u);x.visible=u>0&&u<1;x.position.set(lerp(-3.4,X(930),e),lerp(6.4,Y(437),e)+Math.sin(u*PI)*.5,lerp(7.5,ZM+.1,e));x.rotation.set(lerp(-.6,0,e),lerp(1.4,0,e),lerp(-.8,0,e));x.scale.setScalar(lerp(1.15,.2,u*u*u));v2(t,b+.15,99,1448,232,168,46);q2(t,b+.95,1531,254);pop(h,t,k-.05,{r:-2})}});
canh(()=>L('bay'),()=>L('excel'),'#3aa35c',(g,ui)=>{const d=dongho(ui),h=tua(ui,'Ráp 23 tờ A3',146),f=phao(g,40,0,4,1.2),s=nhan(ui,1030,'XONG!',140);const Q=Array.from({length:12},(_,i)=>to3(g,catAnh('to'+i%TOS.length,660,i%TOS.length?217:250,935,664,.7),1.5,1.065));
  return t=>{const a=L('bay'),x=c('bay',2)+.02,v=7.05/(x-a);phim(t,[[a,144.47,v,151.45],[x,152.3,1,154.5]]);may(t,[[a,0,1340,330,760,5,4],[a,.5,837,540,1060,-5,4],[x-.05,.5,900,420,1500,8,6]]);d(t,a+.1,x-.05,clamp((t-a)*v,0,7));pop(h,t,c('bay',0),{r:-2});pop(s,t,x+.2,{s0:2,d:.24,r:-4});f(t,x+.15);
    Q.forEach((q,i)=>{const s=a+.3+i*(x-a-.75)/12,u=pr(t,s,.55);q.visible=u>0&&u<1;const A=i*2.399,e=u*u;q.position.set(lerp(Math.cos(A)*2.3,0,e),lerp(YC+.2+Math.sin(A)*2.6,Y(560),e),lerp(3.4,ZM+.05,e));q.rotation.set(lerp(-Math.sin(A)*.35,0,e),lerp(Math.cos(A)*.4,0,e),lerp((rn(i)-.5)*1.2,0,e));q.scale.setScalar(lerp(1,.12,e))})}});

// ================= MỞ EXCEL =================
canh(()=>L('excel'),()=>L('vang'),'#2b6cb5',(g,ui)=>{const V=[vien(ui),vien(ui),vien(ui)],H=[['Mở Excel ra',146],['Bản vẽ A3',150],['Biện pháp',150],['Vật tư',160]].map(([x,f])=>tua(ui,x,f));
  return t=>{const a=L('excel'),w=D.lines[I('excel')].words.find(q=>/^biện/i.test(q[0])),T0=[c('excel',0),c('excel',2),(w?w[1]:c('excel',2)+.7),c('excel',3)];phim(t,[[a,171.0],[T0[1]-.05,188.5],[T0[2]-.05,198.2],[T0[3]-.05,212.9]]);may(t,[[a,0,900,480,2000,18,9],[a,.8,650,560,1240,-6,4],[T0[1]-.15,.45,580,620,1180,5,4],[T0[2]-.1,.4,560,620,1130,-4,4],[T0[3]-.1,.4,560,620,1130,4,4]],.6);
    [[180,120],[383,148],[574,152]].forEach(([x,w],i)=>V[i](t,T0[i+1]+.05,i<2?T0[i+2]-.05:99,x,962,w,32));H.forEach((h,i)=>pop(h,t,T0[i]-.03,{r:-2,d:.26,b:i<3?T0[i+1]-.2:undefined}))}});

// ================= TÔ VÀNG =================
canh(()=>L('vang'),()=>L('het'),'#cf4a2c',(g,ui)=>{const v=vien(ui),h=tua(ui,'Tô vàng = chưa biết',112),h2=tua(ui,'Điền rồi hãy gửi',130,92,{col:MU}),m=mu3(g,.5),ok=nhom(g,X(880),Y(470),.9);{const d=tru(ok,.62,.62,.16,C.gr,0,0,0,48);d.rotation.x=PI/2;const a1=hop(ok,.16,.4,.1,C.cr,-.21,-.08,.1,.03);a1.rotation.z=.75;const a2=hop(ok,.16,.75,.1,C.cr,.11,.04,.1,.03);a2.rotation.z=-.62}
  return t=>{const a=L('vang'),k=c('vang',2);phim(t,[[a,212.9]]);may(t,[[a,0,560,620,1130,4,4],[a,.6,600,480,760,-5,4],[k-.1,.6,640,500,980,5,4]]);v(t,c('vang',0)+.3,k+.2,560,281,178,388);pop(h,t,c('vang',0)+.3,{r:-2,b:k-.15});pop(h2,t,k-.03,{r:-2});nay(ok,t,k+.55,.34);ok.rotation.z=.12;m.visible=false}});

// ================= KẾT: AI CẦN THÌ SHARE =================
canh(()=>L('het'),()=>D.dur+1,'#2b62ad',(g,ui)=>{const r=tu6(g),m=mu3(g,1.05),f=phao(g,44,.95,1.6,2.2);r.g.scale.setScalar(.5);r.g.visible=false;r.cua.visible=false;r.vao.visible=false;
  // hộp quà: app bật ra
  const G=nhom(g,.95,0,2.0);hop(G,1.5,1.05,1.5,C.red,0,.525,0,.06);hop(G,.26,1.07,1.53,C.mu,0,.53,0,.02);hop(G,1.53,1.07,.26,C.mu,0,.53,0,.02);const N=nhom(G,0,1.1,0);hop(N,1.66,.26,1.66,C.red,0,0,0,.05);hop(N,.28,.28,1.69,C.mu,0,.005,0,.02);hop(N,1.69,.28,.28,C.mu,0,.005,0,.02);for(const x of[-1,1]){const o=vong(N,.2,.07,C.mu,x*.2,.3,0);o.rotation.y=x*.5}
  const A=nhom(g,.95,1.2,2.0);hop(A,1.5,1.5,.22,'#168a63',0,0,0,.2);mat(A,1.3,1.3,anh(780,780,(x,w,h)=>{nen(x,w,h,'#168a63');x.fillStyle='#fff';x.beginPath();x.roundRect(250,40,280,280,60);x.fill();x.imageSmoothingQuality='high';x.drawImage(IM.nha,12,48,46,46,275,65,230,230);chu(x,'QUẢN LÝ',w/2,435,190,'#fff','Anton');chu(x,'DỰ ÁN',w/2,645,190,'#ffd873','Anton')}),0,0,.125);
  const a=tua(ui,'Ai cần?',262,66,{col:MU,sw:40}),b=tua(ui,'mình share cho nhé!',118,392);
  return t=>{const s=L('het'),q=c('het',1)-.05,e=eo(pr(t,s,.9));phim(t,[[s,1.0]]);YO=270;MH.position.set(-1.0,0,-3.9);MH.rotation.y=.16;nhin(0,1.55,0,lerp(30,25,e),lerp(28,-5,e)+2*(t-s),13);r.nhay(t,1);const j=Math.abs(Math.sin((t-s)*6.2));m.position.set(-1.0,j*.45+roi(t,s,6,.36),2.0);m.scale.y=1.05*(1-.12*(1-j));m.rotation.y=.2+Math.sin(t*3)*.12;m.chay(t,.5,1);
    G.position.y=roi(t,s+.12,7,.38);G.visible=t>s+.12;const u=pr(t,q,.55);N.position.set(lerp(0,1.15,u),1.1+Math.sin(u*PI)*1.5-u*.98*(u>.5?(u-.5)*2:0),lerp(0,.55,u));N.rotation.z=-u*1.9;const w=back(pr(t,q+.08,.5));A.visible=t>q+.08;A.scale.setScalar(Math.max(.001,lerp(.2,1,w)));A.position.y=lerp(.8,2.05,w)+Math.sin(t*3)*.06;A.rotation.y=eo(pr(t,q+.08,1.1))*2*PI+Math.sin(t*2)*.12;
    pop(a,t,c('het',0)-.05,{s0:1.8,d:.26,r:-2});pop(b,t,c('het',1)-.05,{r:-1});f(t,q+.1)}},{bia2:1});

// ================= chạy =================
const hl=s=>s.replace(/\*(.+?)\*/g,'<b>$1</b>');const CAPS=[];
window.ready=(async()=>{D=await fetch('data.json').then(r=>r.json());if(D.lines.length!==TEN.length)throw Error('số câu lệch '+D.lines.length);VT=await fetch('cam.json').then(r=>r.json());await document.fonts.ready;await Promise.all(['92px Anton','600 40px "Be Vietnam Pro"','800 40px "Be Vietnam Pro"'].map(f=>document.fonts.load(f,'Việt ở ẩm ế aA✓')));
  IM.trong=await nap(fn(27.5));IM.nha=await nap(fn(1.0));IM.sd4=await nap(fn(73.5));await Promise.all(TOS.map(async(s,i)=>{IM['to'+i]=await nap(fn(s))}));
  for(const s of SC){s.t0=s.a();s.t1=s.b();s.g=nhom(S);s.g.visible=false;s.ui=E($('ui'),'inset:0;display:none');s.up=s.dung(s.g,s.ui)}
  D.lines.forEach((l,i)=>l.chunks.forEach((x,j)=>{const b=j+1<l.t.length?l.t[j+1]:(i+1<D.lines.length?D.lines[i+1].start:D.dur);const e=E($('cap'),'inset:0;display:flex;align-items:center;justify-content:center;text-align:center',`<div class="an" style="color:${CR};padding:44px 30px;margin:-44px -30px">${hl(x)}</div>`),d=e.firstChild;let f=116;const dat=()=>{d.style.fontSize=f+'px';d.style.webkitTextStroke=Math.round(f*.17)+'px '+INK};dat();while(d.offsetHeight-88>f*1.14*2+10&&f>60){f-=4;dat()}CAPS.push({a:l.t[j]-.04,b:b-.04,e})}));
  await window.seek(0);return D.dur})();
window.seek=async t=>{let s0=null;for(const s of SC){const on=t>=s.t0&&t<s.t1;s.g.visible=on;s.ui.style.display=on?'block':'none';if(on)s0=s}
  S.background.set(s0.mau);S.fog.color.set(s0.mau);san.material.color.set(s0.mau);YO=230;MH.position.set(0,0,0);MH.rotation.y=0;MH.visible=!s0.o.chu;
  // chạy 2 lượt: lượt đầu chốt YO, lượt sau tính đúng chỗ chữ bám theo hình
  s0.up(t);cam.setViewOffset(1080,1920,0,YO,1080,1920);s0.up(t);await napKhung();
  for(const q of CAPS){const on=t>=q.a&&t<q.b&&!(s0.o.bia&&t<1.08);q.e.style.visibility=on?'visible':'hidden';if(on)q.e.style.transform=`scale(${lerp(.86,1,back(pr(t,q.a,.16)))})`}
  const bia=s0.o.bia&&t<1.08;$('mh').style.visibility=bia||s0.o.bia2?'hidden':'visible';$('mh').textContent=s0.o.chu||'Màn hình app thật, đã che tên dự án';$('toi').style.opacity=bia?0:1;R.render(S,cam)};
