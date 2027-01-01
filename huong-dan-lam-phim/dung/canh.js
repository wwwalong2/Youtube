// ===== các cảnh. c(i,j)=giờ bắt đầu mẩu j của câu i, ce(i)=giờ hết câu i =====
const L0=i=>()=>D.lines[i].start-.1;
const HEADS=[];
function headsInit(){const h=document.getElementById('hd');for(const q of HEADS){q.a=D.lines[q.l0].start-.1;q.b=q.l1+1<D.lines.length?D.lines[q.l1+1].start-.1:D.dur;
  q.el=E(h,'inset:0');q.s=seal(q.el,158,212,112,q.seal,RED,q.fs||54);q.t=E(q.el,`left:292px;top:${q.top||128}px;width:740px;font-size:${q.tf||122}px;color:${CR};-webkit-text-stroke:22px ${INK};transform-origin:0 50%`,q.txt,'an')}}
const head=(l0,l1,seal,txt,o={})=>HEADS.push({l0,l1,seal,txt,...o});
head(3,4,'CẦN<br>CÓ','Chuẩn bị');head(5,8,'BƯỚC<br>1','Gửi đề bài');head(9,12,'BƯỚC<br>2','Chọn kiểu vẽ',{tf:112,top:134});head(13,14,'BƯỚC<br>3','Kịch bản');head(15,18,'BƯỚC<br>4','Giọng đọc');
head(19,21,'BƯỚC<br>5','Vẽ và dựng');head(22,26,'BƯỚC<br>6','Xem rồi chê',{tf:116});head(27,29,'BƯỚC<br>7','Bìa + tên kênh',{tf:102,top:142});head(30,32,'BƯỚC<br>8','Lên lịch đăng',{tf:106,top:138});head(33,34,'KHOE<br>XÍU','Lịch của tui',{fs:50,tf:112,top:134});
const _boot=boot,_seek=seek;
boot=d=>{_boot(d);headsInit()};
seek=async t=>{for(const q of HEADS){const on=t>=q.a&&t<q.b;q.el.style.display=on?'block':'none';if(on){pop(q.s,t,q.a,{r:-7+Math.sin(t*1.6)*2.5,r0:-60});slide(q.t,t,q.a+.1,{dx:300,r:-1.5})}}await _seek(t)};

const TAP=['mua-8_phan-3-tap-1','mua-1_tap-06','mua-4_phan-2-tap-3','tet-2027_con-nien','mua-8_phan-1-tap-1','mua-6_phan-1-tap-4','mua-2_tap-11','mua-8_phan-2-tap-1','mua-7_phan-2-tap-5','mua-5_phan-1-tap-3','tet-2027_mai-an-tiem','mua-3_phan-2-tap-3','mua-8_phan-4-tap-1','mua-1_tap-04','mua-8_phan-6-tap-3','mua-2_tap-20','mua-4_phan-1-tap-1','tet-2027_thanh-giong','mua-7_phan-1-tap-2','mua-8_phan-3-tap-4','mua-5_phan-3-tap-1'];
const QA={tall:'left:0;top:0;width:100%;height:100%;object-fit:cover'};

// ---------- BÌA (1 giây đầu) ----------
scene(()=>0,()=>D.lines[0].start-.1,'het',p=>{
  const F=[];const P=[['mua-8_phan-3-tap-1',-330,-13],['mua-4_phan-1-tap-1',330,13],['mua-8_phan-1-tap-1',-205,-7],['mua-6_phan-1-tap-4',205,7]];
  P.forEach(([n,x,r],i)=>F.push([pic(p,`bia/m_${n}.jpg`,`left:${540-190}px;top:${i<2?985:945}px;width:380px;height:676px`),x,r]));
  const ph=phone(p,540-235,860,470,880,{head:0}),w=clip(ph.scr,'wall',145,'left:-6px;top:-6px;width:442px;height:852px;border:0;border-radius:60px;box-shadow:none');
  const r=tag(p,0,262,'HƯỚNG DẪN · 8 BƯỚC',{fs:64,bg:RED,col:CR});r.style.left='50%';r.style.marginLeft='-290px';
  const a=big(p,384,'Làm phim hoạt hình',126),b=big(p,546,'bằng điện thoại',150,{col:MU});
  const wm=E(p,`left:0;width:1080px;top:1776px;text-align:center;font-size:50px;color:${CR};-webkit-text-stroke:12px ${INK};text-transform:none`,'@thandangkechuyen','an');
  return t=>{w.play(t,0);F.forEach(([e,x,r],i)=>{const k=back(pr(t,.05+i*.05,.4));tf(e,{x:x*lerp(.4,1,k),r:r*k,o:1,s:lerp(.9,1,k)})});tf(ph,{y:(1-eo(pr(t,0,.3)))*80,s:1+.012*Math.sin(t*5)});
    pop(r,t,0,{d:.25,s0:.7,r:-2});pop(a,t,0,{d:.25,s0:.8});pop(b,t,.05,{d:.3,s0:.75});tf(wm,{o:1})}
},{full:1,cut:0});

// ---------- MỞ ĐẦU ----------
scene(L0(0),L0(1),'bien',p=>{
  const W=E(p,'left:0;top:0;width:1080px;height:1920px;transform-origin:540px 640px'),w=clip(W,'wall',145,'left:0;top:0;width:1080px;height:1920px;border:0;border-radius:0;box-shadow:none');
  const ph=phone(p,540-255,330,510,1060,{head:0,bg:INK});const s=clip(ph.scr,'wall',145,'left:-2px;top:-2px;width:476px;height:1030px;border:0;border-radius:60px;box-shadow:none');
  const a=tag(p,90,200,'103 TẬP',{fs:150,bg:RED,col:CR}),b=tag(p,590,300,'1 TUẦN',{fs:110});
  const d=big(p,150,'1 cái điện thoại',132,{col:CR});
  return t=>{const k=eio(pr(t,c(0,2)-.1,.5));w.play(t,1.15);s.play(t,1.15);tf(W,{s:lerp(1.02+.02*(t-1.2),.42,k),o:1-pr(k,.7,.3)});tf(ph,{s:lerp(2.1,1,k),o:pr(k,.45,.4)});
    pop(a,t,c(0,0)+.15,{r:-5,b:c(0,2)-.15});pop(b,t,c(0,1)+.05,{r:4,b:c(0,2)-.15});pop(d,t,c(0,2)+.2,{r:-2})}
},{cut:0,sun:0});
scene(L0(1),L0(2),'bien',p=>{
  const but=`<svg viewBox="0 0 200 200" style="position:absolute;left:70px;top:40px;width:260px"><g stroke="${INK}" stroke-width="9" stroke-linejoin="round"><path d="M40 160L55 112L138 29L171 62L88 145Z" fill="${MU}"/><path d="M40 160L55 112L88 145Z" fill="#fff3d2"/><path d="M40 160L46 141L59 154Z" fill="${INK}"/><path d="M121 46L154 79" /><path d="M138 29L171 62L184 49Q188 42 181 35L165 19Q158 12 151 16Z" fill="${RED}"/></g></svg>`;
  const phim=`<svg viewBox="0 0 200 200" style="position:absolute;left:70px;top:40px;width:260px"><g stroke="${INK}" stroke-width="9" stroke-linejoin="round"><rect x="22" y="80" width="156" height="98" rx="8" fill="#fff3d2"/><path d="M22 80L16 54L168 18L175 44Z" fill="${TE}"/><path d="M52 46L72 69M88 37L108 60M124 28L144 51" stroke="${CR}"/><path d="M84 106L84 152L124 129Z" fill="${RED}"/></g></svg>`;
  const o=`width:400px;height:430px;background:${CR};border:8px solid ${INK};border-radius:40px;box-shadow:0 14px 0 rgba(29,20,16,.35);`;
  const lb=x=>`<div style="position:absolute;left:0;right:0;bottom:22px;text-align:center;font:72px/1.1 Anton;color:${INK}">${x}</div>`;
  const a=E(p,`left:90px;top:190px;${o}`,but+lb('BIẾT VẼ')),b=E(p,`left:560px;top:190px;${o}`,phim+lb('BIẾT DỰNG'));
  const x1=dau(p,400,140,140,0),x2=dau(p,870,140,140,0);
  const m=bub(p,150,780,780,'',{fs:62,pad:'44px 50px'}),ok=dau(p,120,960,140,1);m.style.borderWidth='8px';typed(m,[{x:'Làm cho tui '},{x:'1 tập phim',c:'hi'},{x:' nha'}]);
  return t=>{pop(a,t,c(1,0)-.05,{r:-3});{const k=pr(t,c(1,1)-.05,.3);tf(b,{r:3,s:lerp(.9,1,back(k)),o:lerp(.3,1,k)*pr(t,c(1,0),.3)})}pop(x1,t,c(1,0)+.55,{s0:2.4,d:.22});pop(x2,t,c(1,1)+.55,{s0:2.4,d:.22});
    pop(m,t,c(1,2)-.2,{s0:.6});m.type(t,c(1,2)-.05,.8);pop(ok,t,c(1,2)+.85)}
});
scene(L0(2),L0(3),'bien',p=>{
  const n=big(p,100,'8 bước',300,{col:CR,sw:40});const S=[],ten=['ĐỀ BÀI','KIỂU VẼ','KỊCH BẢN','GIỌNG','DỰNG','CHÊ','BÌA','ĐĂNG'];
  for(let i=0;i<8;i++){const g=E(p,`left:${60+(i%4)*242}px;top:${560+(i/4|0)*340}px;width:234px;height:320px`);seal(g,117,108,104,i+1,[RED,TE,NA,PU][(i+(i/4|0))%4],120);E(g,`left:-10px;right:-10px;top:226px;text-align:center;font-size:54px;color:${CR};-webkit-text-stroke:13px ${INK}`,ten[i],'an');S.push(g)}
  return t=>{pop(n,t,c(2,0)-.08,{s0:1.8,d:.28,r:-2});S.forEach((g,i)=>pop(g,t,c(2,0)+.5+i*.11,{r:Math.sin(t*3+i)*2}))}
});

// ---------- CHUẨN BỊ ----------
scene(L0(3),L0(5),'can',p=>{
  const ph=phone(p,110,400,860,1000);const R=[],X=[];
  const ic=[`<div style="font:800 64px/104px 'Be Vietnam Pro'">C</div>`,`<div style="font:700 42px/104px 'JetBrains Mono'">&lt;/&gt;</div>`,`<svg viewBox="0 0 100 100" width="104" height="104" style="display:block"><path d="M18 34L46 34L54 24L82 24L82 76L18 76Z" fill="${CR}" stroke="${INK}" stroke-width="5" stroke-linejoin="round"/></svg>`];
  const nd=[['App Claude','bản trả phí'],['Mở thẻ Code','ở thanh dưới hoặc menu'],['Nối GitHub','chọn 1 kho để chứa file']];
  nd.forEach(([a,b],i)=>{const r=E(ph.scr,`left:34px;right:34px;top:${146+i*216}px;height:192px;background:#fff;border:6px solid ${INK};border-radius:34px`,`<div style="position:absolute;left:28px;top:35px;width:116px;height:116px;border-radius:30px;border:6px solid ${INK};background:${[RED,NA,TE][i]};color:${CR};text-align:center;overflow:hidden">${ic[i]}</div><div style="position:absolute;left:174px;top:30px;font:800 54px/1.2 'Be Vietnam Pro';color:${INK};white-space:nowrap">${a}</div><div style="position:absolute;left:174px;top:104px;font:600 37px/1.3 'Be Vietnam Pro';color:#7a5a3a;white-space:nowrap">${b}</div>`);R.push(r);X.push(dau(ph.scr,690,196+i*216,92,1))});
  const A=[()=>c(3,1),()=>c(3,3),()=>c(4,0)],T=[()=>c(3,2)+.55,()=>c(3,3)+.75,()=>c(4,2)+.35];
  return t=>{slide(ph,t,L0(3)(),{dy:700,d:.5});R.forEach((r,i)=>{const k=pr(t,A[i]()-.05,.3);tf(r,{s:lerp(.96,1,back(k))+.03*Math.sin(k*Math.PI),o:lerp(.28,1,k)})});X.forEach((x,i)=>pop(x,t,T[i](),{s0:2,d:.25}))}
});

// ---------- BƯỚC 1 ----------
const DEBAI=[{x:'Làm video dọc 1080×1920,',c:'q1'},{x:' '},{x:'dài 20 giây.',c:'q1'},{x:' Kể chuyện Odin đổi mắt. '},{x:'Hài, nhanh, 3 giây đầu phải gây tò mò.',c:'q1'},{x:' '},{x:'Chữ đừng sát mép dưới, mép phải. Nhân vật đừng giống phim có sẵn.',c:'q1'}];
scene(L0(5),L0(7),'b1',p=>{
  const ph=phone(p,110,400,860,1000);const m=bub(ph.scr,40,186,750,'',{fs:41,lh:1.45,pad:'22px 30px'});typed(m,DEBAI);const g=tag(ph.scr,40,122,'GÕ THEO NÈ',{fs:40});
  const Q=[...m.querySelectorAll('.q1')],N=[];const ten=['KHỔ HÌNH','THỜI LƯỢNG','GIỌNG ĐIỆU','ĐIỀU CẤM'];
  ten.forEach((x,i)=>N.push(tag(p,i%2?560:96,1022+(i/2|0)*106,`${i+1}. ${x}`,{fs:58,bg:[MU,MU,MU,RED][i],col:i==3?CR:INK})));
  return t=>{slide(ph,t,L0(5)(),{dy:700,d:.45});pop(g,t,c(5,1)-.1,{r:-3});pop(m,t,c(5,0)+.3,{s0:.7});m.type(t,c(5,0)+.5,3.0);
    Q.forEach((q,i)=>q.style.setProperty('--k',100*eo(pr(t,c(6,i)-.05,.35))+'%'));N.forEach((n,i)=>pop(n,t,c(6,i)-.05,{r:i%2?2:-2}))}
});
scene(L0(7),L0(9),'b1',p=>{
  const ph=phone(p,110,400,860,1000);const m=bub(ph.scr,40,140,750,'',{fs:42});typed(m,[{x:'Cho tôi xem '},{x:'phân cảnh (storyboard)',c:'hi'},{x:' trước khi dựng.'}]);
  const r=bub(ph.scr,30,416,770,'',{it:1,pad:'0'});r.style.height='420px';const S=[];
  for(let i=0;i<5;i++){const s=pic(r,`img/sb${i+1}.jpg`,`left:${18+i*147}px;top:70px;width:136px;height:242px;border-width:5px;border-radius:14px`);E(r,`left:${18+i*147}px;width:136px;top:322px;text-align:center;font:44px Anton;color:${INK}`,i+1);S.push(s)}
  E(r,`left:26px;top:12px;font:800 34px 'Be Vietnam Pro';color:${INK}`,'Đây, 5 cảnh. Duyệt không?');
  const ci=E(p,`left:0;top:0`,`<svg width="1080" height="1300" style="position:absolute"><ellipse cx="524" cy="994" rx="100" ry="150" fill="none" stroke="${RED}" stroke-width="16" stroke-linecap="round" pathLength="100" stroke-dasharray="100" class="el"/></svg>`),el=ci.querySelector('.el');
  const s1=tag(p,210,742,'SỬA Ở ĐÂY: 1 CÂU LÀ XONG',{fs:50,bg:RED,col:CR}),k=dau(p,830,1060,130,1);
  return t=>{tf(ph,{});tf(m,{s:1});m.type(t,c(7,1)+.1,1.7);pop(r,t,c(7,3)+.1,{s0:.6});S.forEach((s,i)=>pop(s,t,c(7,3)+.3+i*.1));
    el.style.strokeDashoffset=100*(1-eo(pr(t,c(8,0)+.3,.5)));ci.style.visibility=t>c(8,0)+.3?'visible':'hidden';pop(s1,t,c(8,0)+.75,{r:-3});pop(k,t,c(8,1)+.2)}
},{cut:0});

// ---------- BƯỚC 2 ----------
scene(L0(9),L0(10),'b2',p=>{
  const ph=phone(p,110,400,860,1000);const m=bub(ph.scr,150,180,640,'',{fs:56});typed(m,[{x:'Vẽ sao cho đẹp đẹp, nghệ nghệ nha'}]);
  const r=bub(ph.scr,40,480,420,'Nghệ… là nghệ sao?',{it:1,fs:50});const x=dau(p,170,520,190,0);
  return t=>{slide(ph,t,L0(9)(),{dy:700,d:.45});pop(m,t,c(9,0)+.35,{s0:.7});m.type(t,c(9,1),1.2);pop(r,t,c(9,1)+1.3,{s0:.6});pop(x,t,c(9,2)+.25,{s0:2.4,d:.22,r:-8})}
});
scene(L0(10),L0(11),'b2',p=>{
  const g=tag(p,70,372,'GÕ THEO NÈ',{fs:40});const m=bub(p,70,430,940,'',{fs:47});typed(m,[{x:'Làm mẫu tập 1 theo '},{x:'4 kiểu vẽ',c:'hi'},{x:', tôi chọn 1 để làm cả bộ.'}]);
  const K=['k1','k2','k3','nhat4'].map((n,i)=>{const w=clip(p,n,120,`left:${52+i*246}px;top:668px;width:236px;height:420px`);w.lb=seal(p,170+i*246,1116,62,i+1,i==3?RED:NA,64);return w});
  const v=E(p,`left:${40+3*246}px;top:656px;width:260px;height:444px;border:16px solid ${RED};border-radius:34px`),k=dau(p,880,590,140,1);
  return t=>{pop(m,t,c(10,0)-.1,{s0:.7});pop(g,t,c(10,0),{r:-3});m.type(t,c(10,0),1.25);const s=pr(t,c(10,1)+.45,.3);
    K.forEach((w,i)=>{w.play(t,c(10,0));pop(w,t,c(10,0)+.3+i*.12);if(s>0&&i<3)w.style.opacity=lerp(1,.38,s);if(s>0&&i==3)tf(w,{s:lerp(1,1.06,s)});pop(w.lb,t,c(10,0)+.42+i*.12)});pop(v,t,c(10,1)+.45,{s0:1.5,d:.25,s:1.05});pop(k,t,c(10,1)+.6)}
});
scene(L0(11),L0(12),'b2',p=>{
  const ds=['mua-2_tap-11','mua-7_phan-2-tap-5','mua-8_phan-3-tap-4','mua-6_phan-1-tap-5','mua-8_phan-6-tap-2'].map((n,i)=>pic(p,`bia/m_${n}.jpg`,`left:${540-165}px;top:520px;width:330px;height:587px`));
  const C=[['nhat',83,'NHẬT BẢN','TRUYỆN TRANH'],['viet',96,'VIỆT NAM','MỰC TÀU'],['baby',83,'BABYLON','RỐI BÓNG']].map(([n,k,a,b],i)=>{const g=E(p,'left:0;top:0;width:1080px;height:1290px');const w=clip(g,n,k,'left:290px;top:358px;width:500px;height:889px');const x=tag(g,70,500,a,{fs:84,bg:RED,col:CR}),y=tag(g,i==0?560:610,1020,b,{fs:84});return{g,w,x,y}});
  return t=>{ds.forEach((e,i)=>{const k=back(pr(t,c(11,0)+.05+i*.1,.4)),o=1-pr(t,c(11,1)-.15,.15);tf(e,{x:(i-2)*175*k,y:Math.abs(i-2)*34,r:(i-2)*7*k,o:o*clamp(k*3)})});
    C.forEach((q,i)=>{const a=c(11,i+1)-.08,b=i<2?c(11,i+2)-.08:L0(12)()+1;const on=t>=a&&t<b;q.g.style.display=on?'block':'none';if(!on)return;q.w.play(t,a);slide(q.w,t,a,{dx:i%2?-700:700,d:.32});pop(q.x,t,a+.15,{r:-5});pop(q.y,t,a+.5,{r:4})})}
},{cut:0});
scene(L0(12),L0(13),'b2',p=>{
  const B=[];for(let i=0;i<10;i++){const n=`mua-4_phan-${1+(i/5|0)}-tap-${1+i%5}`;B.push(pic(p,`bia/s_${n}.jpg`,`left:${46+i%5*200}px;top:${376+(i/5|0)*360}px;width:188px;height:334px`))}
  const s=tag(p,250,1080,'CẢ MÙA 1 KIỂU',{fs:104,bg:RED,col:CR});
  return t=>{B.forEach((e,i)=>pop(e,t,L0(12)()+.05+i*.07));pop(s,t,c(12,2)-.05,{s0:2.2,d:.24,r:-4})}
});

// ---------- BƯỚC 3 ----------
const HOOK=()=>ce(13)+.12;
scene(L0(13),L0(14),'b3',p=>{
  const ph=E(p,`left:120px;top:400px;width:840px;height:560px;background:#fffaf0;border:8px solid ${INK};border-radius:26px;box-shadow:0 14px 0 rgba(29,20,16,.35)`);
  for(let i=0;i<5;i++)E(ph,`left:110px;right:50px;top:${104+i*96}px;height:5px;background:#e3cfa0`);E(ph,`left:84px;top:0;bottom:0;width:5px;background:#e59b90`);
  const so=E(ph,`left:20px;top:36px;font:58px Anton;color:${RED}`,'1');const l=E(ph,`left:116px;top:22px;right:10px;white-space:nowrap;font:800 51px/96px 'Be Vietnam Pro';color:${INK}`);typed(l,[{x:'Căn nhà này có chân gà!'}]);
  const ba=E(ph,`left:110px;top:118px;right:10px;white-space:nowrap;font:600 42px/96px 'Be Vietnam Pro';color:#a48f6b`);typed(ba,[{x:'2. Và bà chủ nhà ăn thịt người!'}]);
  const n=big(p,1010,'3 giây đầu quyết định',104);
  const w=clip(p,'hook',82,'left:290px;top:358px;width:500px;height:889px',{hold:1}),v=tag(p,80,520,'VÍ DỤ',{fs:84,bg:RED,col:CR});
  return t=>{const h=HOOK();slide(ph,t,L0(13)(),{dy:700,d:.45,r:-1.5});l.type(t,c(13,1),1.1);ba.type(t,c(13,2)+.1,.8);so.style.visibility=t>c(13,1)?'visible':'hidden';pop(n,t,c(13,2)-.05,{s0:.6,b:h-.2});
    if(t>h-.18)ph.style.opacity=1-pr(t,h-.18,.15);w.play(t,h);slide(w,t,h-.14,{dy:900,d:.28});pop(v,t,h+.1,{r:-6})}
});
scene(L0(14),L0(15),'b3',p=>{
  const ph=E(p,`left:60px;top:380px;width:620px;height:850px;background:#fffaf0;border:8px solid ${INK};border-radius:26px;box-shadow:0 14px 0 rgba(29,20,16,.35)`);const Y=['Căn nhà này<br>có chân gà!','Và bà chủ nhà<br>ăn thịt người!','Bà bay bằng<br>cái cối giã!'],R=[];
  Y.forEach((x,i)=>{R.push(E(ph,`left:28px;top:${26+i*166}px;right:20px;height:150px`,`<div style="position:absolute;left:0;top:30px;font:62px/1.2 Anton;color:${RED}">${i+1}</div><div style="position:absolute;left:66px;top:8px;font:800 45px/1.42 'Be Vietnam Pro';color:${INK}">${x}</div><div style="position:absolute;left:0;right:0;bottom:-6px;height:5px;background:#e3cfa0"></div>`))});
  const e=E(ph,`left:20px;right:20px;top:560px;height:250px;background:${MU};border:6px solid ${INK};border-radius:22px;padding:18px 24px;font:800 42px/1.38 'Be Vietnam Pro';color:${INK}`,'<span style="font:44px Anton;color:#b3211b">TẬP SAU:</span><br>ông già giấu cái chết trong một quả trứng!');
  const w=clip(p,'teaser',110,'left:716px;top:500px;width:320px;height:569px',{hold:1}),s=tag(p,706,1090,'MUỐN COI TIẾP!',{fs:50,bg:RED,col:CR});
  return t=>{slide(ph,t,L0(14)(),{dx:-700,r:-1});R.forEach((r,i)=>slide(r,t,c(14,0)+.1+i*.35,{dx:80,d:.25}));pop(e,t,c(14,1)+.05,{s0:.7});w.play(t,c(14,1)-.7);slide(w,t,c(14,1)+.1,{dx:500,r:2});pop(s,t,c(14,2)+.55,{r:-3})}
});

// ---------- BƯỚC 4 ----------
function song(p,x,y,w,h,n,col){const s=E(p,`left:${x}px;top:${y}px;width:${w}px;height:${h}px`),B=[];for(let i=0;i<n;i++)B.push(E(s,`left:${i*w/n}px;width:${w/n*.58}px;top:0;height:${h}px;border-radius:99px;background:${col};transform-origin:50% 50%`));s.B=B;
  s.ve=(t0,dt,tn,c1,c2)=>B.forEach((b,i)=>{const a=t0+i*dt,v=Math.max(.07,WV[Math.round(a*100)]||0,(WV[Math.round(a*100)+3]||0)*.9);b.style.transform=`scaleY(${v})`;b.style.background=a<tn?c1:c2});return s}
scene(L0(15),L0(16),'b4',p=>{
  const ph=phone(p,110,400,860,1000);const g=tag(ph.scr,400,136,'GÕ THEO NÈ',{fs:40});const m=bub(ph.scr,370,206,420,'',{fs:62});typed(m,[{x:'Giọng nam',c:'hi'}]);
  const r=bub(ph.scr,34,400,740,`<div style="position:absolute;left:30px;top:44px;width:110px;height:110px;border-radius:50%;background:${RED};border:6px solid ${INK}"><svg viewBox="0 0 100 100"><path d="M38 28L74 50L38 72Z" fill="${CR}"/></svg></div>`,{it:1,pad:'0'});r.style.height='206px';const s=song(r,170,40,530,120,40,INK);
  const x=E(ph.scr,`left:44px;top:632px;font:600 40px 'Be Vietnam Pro';color:#7a5a3a`,'Xong, 33 câu thoại.');
  return t=>{slide(ph,t,L0(15)(),{dy:700,d:.45});pop(g,t,c(15,1)+.1,{r:-3});pop(m,t,c(15,0)+.4,{s0:.6});m.type(t,c(15,2)+.35,.7);pop(r,t,c(15,3)+.1,{s0:.6});s.ve(D.lines[15].start,.085,t,RED,'#b59c69');pop(x,t,c(15,3)+.35,{s0:.8})}
});
scene(L0(16),L0(17),'b4',p=>{
  const ph=phone(p,110,400,860,1000);const o=E(ph.scr,'inset:0;background:rgba(29,20,16,.55)');
  const d=E(ph.scr,`left:50px;top:190px;width:720px;height:530px;background:${CR};border:8px solid ${INK};border-radius:44px`,`<div style="position:absolute;left:46px;top:40px;right:40px;font:800 54px/1.25 'Be Vietnam Pro';color:${INK}">Cho phép mở mạng?</div><div style="position:absolute;left:46px;top:130px;right:40px;font:600 42px/1.42 'Be Vietnam Pro';color:#5f452c">Để tải giọng đọc tiếng Việt về máy dựng.</div>`);
  const md=E(d,`left:36px;top:122px;width:0;height:132px;background:rgba(244,178,51,.5);border-radius:12px`);
  const b0=E(d,`left:36px;bottom:40px;width:300px;height:124px;border:6px solid ${INK};border-radius:32px;text-align:center;font:800 46px/110px 'Be Vietnam Pro';color:${INK}`,'Từ chối'),b1=E(d,`right:36px;bottom:40px;width:300px;height:124px;border:6px solid ${INK};border-radius:32px;text-align:center;font:800 46px/110px 'Be Vietnam Pro';color:${CR};background:${GR}`,'Duyệt');
  const f=E(p,'left:800px;top:1065px;width:190px;height:230px',`<svg viewBox="0 0 100 120"><path d="M34 62L34 16Q34 6 43 6Q52 6 52 16L52 48L80 54Q90 57 88 68L82 104Q80 114 70 114L46 114Q38 114 33 106L14 78Q10 70 17 66Q24 63 30 70Z" fill="#f3c9a0" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/></svg>`);
  return t=>{tf(ph,{});const a=c(16,0);o.style.opacity=pr(t,a-.1,.25);pop(d,t,a,{s0:.6});md.style.width=640*eio(pr(t,c(16,2)-.1,.65))+'px';const q=c(16,2)+.85,k=pr(t,q-.35,.3),h=t>q&&t<q+.14;tf(f,{x:lerp(180,-60,eo(k)),y:lerp(220,-86,eo(k)),s:h?.88:1,o:clamp(k*4)});tf(b1,{s:h?.9:1});tf(b0,{})}
},{cut:0});
scene(L0(17),L0(18),'b4',p=>{
  const bx=E(p,`left:50px;top:420px;width:980px;height:760px;background:${CR};border:8px solid ${INK};border-radius:44px;box-shadow:0 14px 0 rgba(29,20,16,.35)`);
  const a0=D.lines[17].start-.05,T=D.lines[17].end-a0+.1,W=900,s=song(bx,32,60,W,300,72,INK),X=t=>32+W*(t-a0)/T;
  const ws=D.lines[17].words.map(([w,o],i)=>{const e=E(bx,`left:${X(o)-10}px;top:${430+(i%2)*130}px;padding:4px 18px 8px;border:6px solid ${INK};border-radius:18px;background:#fff;font:58px/1.25 Anton;color:${INK};white-space:nowrap`,w.toUpperCase());const g=E(bx,`left:${X(o)}px;top:220px;width:5px;height:${214+(i%2)*130}px;background:${RED}`);return{e,g,o}});
  const h=E(bx,`left:0;top:30px;width:8px;height:690px;background:${RED};border-radius:9px`);
  return t=>{slide(bx,t,L0(17)(),{dy:600});s.ve(a0,T/72,t,RED,'#b59c69');tf(h,{x:clamp(X(t),32,32+W)});ws.forEach(q=>{pop(q.e,t,q.o-.05,{s0:.5,d:.2});q.e.style.background=t>=q.o?MU:'#fff';q.g.style.visibility=t>=q.o-.05?'visible':'hidden'})}
});
scene(L0(18),L0(19),'b4',p=>{
  const ph=phone(p,110,400,860,1000);const r=bub(ph.scr,34,140,740,'',{it:1,pad:'0'});r.style.height='190px';const s=song(r,40,35,640,110,44,INK);const sp=tag(ph.scr,520,296,'NHANH QUÁ!',{fs:46,bg:RED,col:CR});
  const g=tag(ph.scr,420,410,'GÕ THEO NÈ',{fs:40});const m=bub(ph.scr,140,474,650,'',{fs:54});typed(m,[{x:'Video hơi nhanh, '},{x:'làm chi tiết xíu',c:'hi'}]);const k=dau(ph.scr,80,640,110,1);
  return t=>{slide(ph,t,L0(18)(),{dy:700,d:.45});pop(r,t,c(18,0)-.1,{s0:.7});s.ve(D.lines[18].start-.6+(t-c(18,0))*2.2,.07,0,INK,INK);pop(sp,t,c(18,0)+.5,{r:-4+Math.sin(t*26)*1.4});pop(g,t,c(18,1)-.1,{r:-3});pop(m,t,c(18,1)+.1,{s0:.7});m.type(t,c(18,1)+.2,1.6);pop(k,t,c(18,3)+.75)}
});

// ---------- BƯỚC 5 ----------
const MA=`<u>const</u> CTRAI=(x,y,z,o={})=>
 nguoi(x,y,z,{ao:<i>'#fbf5e6'</i>,
  quan:<i>'#f0e6cc'</i>,toc:<i>'bui'</i>,
  sau:()=>{ <u>for</u>(<u>let</u> i=0;i&lt;n;i++)
   DUOIC(<s>40</s>,<s>-150</s>,<s>.72</s>,goc,i)},
  truoc:()=>{ F([[<s>-62</s>,<s>-330</s>],
   [<s>0</s>,<s>-250</s>],[<s>62</s>,<s>-330</s>]],
   <i>'#bcd6d2'</i>,{w:<s>7</s>})} })`;
scene(L0(19),L0(21),'b5',p=>{
  const cd=E(p,`left:44px;top:376px;width:560px;height:520px;background:#15110f;border:8px solid ${INK};border-radius:30px;overflow:hidden;box-shadow:0 14px 0 rgba(29,20,16,.35)`,`<div style="position:absolute;left:0;right:0;top:0;height:56px;background:#3a2c22"></div>`+[RED,MU,GR].map((x,i)=>`<div style="position:absolute;left:${24+i*40}px;top:16px;width:26px;height:26px;border-radius:50%;background:${x}"></div>`).join(''));
  const co=E(cd,'left:24px;top:76px;overflow:hidden',MA,'code'),mk=E(cd,'left:0;right:0;top:0;bottom:0;background:#15110f');
  const k=E(p,`left:560px;top:420px;width:466px;height:814px;border:8px solid ${INK};border-radius:28px;overflow:hidden;background:#fbeecb;box-shadow:0 14px 0 rgba(29,20,16,.35)`);
  const a=img(k,'img/net.png',QA.tall),bw=E(k,'left:0;top:0;right:0;overflow:hidden;height:0'),b=img(bw,'img/mang.png','left:0;top:0;width:450px;height:798px;object-fit:cover');const cv=clip(k,'house',119,'left:0;top:0;width:450px;height:798px;border:0;border-radius:0;box-shadow:none');const ln=E(k,`left:0;right:0;top:0;height:10px;background:${RED}`);
  const aw=E(k,'left:0;right:0;bottom:0;background:#fbeecb');
  const lb=['1. NÉT','2. MÀU','3. CHUYỂN ĐỘNG'].map((x,i)=>tag(p,70,930+i*102,x,{fs:54,bg:[CR,MU,RED][i],col:i==2?CR:INK}));
  const nh=[];for(let i=0;i<9;i++)nh.push(E(p,`left:${300+rn(i)*560}px;top:${700+rn(i+30)*260}px;font-size:${100+rn(i+7)*60}px;color:${[MU,CR,RED][i%3]};-webkit-text-stroke:16px ${INK}`,i%2?'♪':'♫','an'));
  const sf=['CỘP!','CỤC TÁC!','VÈO!'].map((x,i)=>big(p,[500,620,1040][i],x,110,{x:[40,20,560][i],w:500,col:[MU,CR,MU][i]}));
  return t=>{const t0=c(19,1);slide(cd,t,L0(19)(),{dx:-700,r:-1.5});const q=pr(t,t0-.2,3.4),row=8*q,rl=Math.floor(row);mk.style.top=76+rl*41.85+'px';
    mk.style.left='0';slide(k,t,t0+.25,{dx:700,r:1.5});
    const k1=pr(t,c(19,1)+.5,2.1),k2=eio(pr(t,c(20,0)+.1,.7)),k3=pr(t,c(20,1)+.25,.25);aw.style.top=798*k1+'px';aw.style.display=k1<1?'block':'none';bw.style.height=798*k2+'px';cv.style.opacity=k3;cv.style.visibility=k3>0?'visible':'hidden';cv.play(t,c(20,1)+.25);co.style.opacity=1-.65*pr(t,c(20,2),.3);const y=k1<1?k1:k2;ln.style.top=798*y-5+'px';ln.style.visibility=(k1>0&&k1<1)||(k2>0&&k2<1)?'visible':'hidden';
    pop(lb[0],t,c(19,1)+.6,{r:-2});pop(lb[1],t,c(20,0)+.1,{r:2});pop(lb[2],t,c(20,1)+.2,{r:-2});
    nh.forEach((e,i)=>{const a=c(20,2)+i*.07,u=pr(t,a,1.9);tf(e,{y:-420*eo(u),x:Math.sin(t*3+i*2)*26,r:Math.sin(t*4+i)*12,o:clamp(u*8)*(1-pr(u,.75,.25)),s:back(pr(t,a,.3))})});sf.forEach((e,i)=>pop(e,t,c(20,3)+.02+i*.2,{s0:1.9,d:.2,r:[-8,5,-5][i]}))}
});
scene(L0(21),L0(22),'b5',p=>{
  const F=[];for(let r=0;r<2;r++){const s=E(p,`left:-200px;top:${800+r*0}px;width:3000px;height:410px;background:${INK}`);if(r)s.style.display='none';for(let i=0;i<16;i++){F.push(pic(s,`clip/house/${String(1+i*3).padStart(4,'0')}.jpg`,`left:${i*196}px;top:44px;width:180px;height:320px;border-width:0;border-radius:10px;box-shadow:none`));for(let j=0;j<4;j++)for(const y of[12,374])E(s,`left:${i*196+10+j*49}px;top:${y}px;width:26px;height:22px;border-radius:6px;background:${CR}`)}s.id='ph'+r;if(!r)p.ph=s;else break}
  const n=big(p,350,'0',330,{col:MU,sw:44}),u=big(p,700,'khung hình / 1 tập',84);
  return t=>{const k=eo(pr(t,c(21,0),c(21,2)-c(21,0)+.1)),v=Math.round(3545*k);n.textContent=String(v).replace(/(\d)(\d{3})$/,'$1.$2');tf(n,{s:1+.05*Math.sin(pr(t,c(21,2),.3)*Math.PI)});pop(u,t,c(21,0)+.2);tf(p.ph,{x:-((t-c(21,0))*330)%196*1-196*0,r:-1.5})}
});

// ---------- BƯỚC 6 ----------
scene(L0(22),L0(23),'b6',p=>{
  const w=clip(p,'hades',120,'left:60px;top:380px;width:478px;height:850px');const st=['XEM','CHÊ','SỬA'],S=st.map((x,i)=>tag(p,620,430+i*270,x,{fs:130,bg:[CR,RED,MU][i],col:i==1?CR:INK}));
  const V=[0,1].map(i=>E(p,`left:${700}px;top:${618+i*270}px;width:110px;height:80px`,`<svg viewBox="0 0 110 80"><path d="M35 4L75 4L75 34L104 34L55 78L6 34L35 34Z" fill="${CR}" stroke="${INK}" stroke-width="7" stroke-linejoin="round"/></svg>`));
  const im=tag(p,90,1120,'QUAN TRỌNG NHẤT!',{fs:64,bg:RED,col:CR});
  return t=>{w.play(t,c(22,0)-.4);slide(w,t,L0(22)(),{dx:-600,r:-2});S.forEach((e,i)=>pop(e,t,i==1?c(22,2)+.55:i==0?c(22,2)-.05:c(22,2)+.95,{r:[-3,4,-3][i]}));V.forEach((e,i)=>pop(e,t,c(22,2)+.4+i*.45));pop(im,t,c(22,1)-.05,{s0:2,d:.24,r:-3})}
});
const BQ=(p,y,pieces,ok,o={})=>{const m=bub(p,o.x||110,y,o.w||800,'',{fs:o.fs||58,pad:'34px 42px'});m.style.borderWidth='8px';typed(m,pieces);m.k=dau(p,(o.x||110)+(o.w||800)-60,y-70,150,ok);return m};
scene(L0(23),L0(24),'b6',p=>{
  const ph=phone(p,110,400,860,1000);const m=bub(ph.scr,110,190,680,'',{fs:64});typed(m,[{x:'Sửa cho đẹp hơn đi'}]);const x=dau(p,770,470,180,0);const r=bub(ph.scr,34,430,560,'Đẹp hơn là… chỗ nào, sửa cái gì?',{it:1,fs:52});
  const Q=[0,1,2,3].map(i=>E(p,`left:${700+i%2*150}px;top:${860+(i/2|0)*150}px;font-size:${190-i*18}px;color:${MU};-webkit-text-stroke:24px ${INK}`,'?','an'));
  return t=>{slide(ph,t,L0(23)(),{dy:700,d:.45});pop(m,t,c(23,0)+.1,{s0:.7});m.type(t,c(23,1)-.1,1.3);pop(x,t,c(23,1)+1.45,{s0:2.4,d:.22,r:-8});pop(r,t,c(23,2)-.1,{s0:.6});Q.forEach((q,i)=>pop(q,t,c(23,2)+.35+i*.16,{r:Math.sin(t*4+i*2)*12}))}
});
scene(L0(24),L0(25),'b6',p=>{
  const g=tag(p,70,366,'GÕ VẦY NÈ',{fs:48});const m=BQ(p,440,[{x:'Tập 6',c:'hi'},{x:' lủng củng '},{x:'ở đoạn Hades ế vợ',c:'hi'}],1,{x:70,w:900,fs:62});
  const w=clip(p,'hades',120,'left:95px;top:730px;width:290px;height:516px');const a=tag(p,440,800,'TẬP NÀO? TẬP 6',{fs:70}),b=tag(p,440,936,'ĐOẠN NÀO? Ế VỢ',{fs:70}),d=tag(p,440,1072,'SAI GÌ? LỦNG CỦNG',{fs:70});
  return t=>{pop(g,t,c(24,0)-.05,{r:-3});pop(m,t,c(24,0),{s0:.7});m.type(t,c(24,0)+.3,2.2);pop(m.k,t,c(24,2)+.95,{s0:2});w.play(t,c(24,0));slide(w,t,c(24,1)-.1,{dy:600,r:-2});pop(a,t,c(24,1)+.1,{r:-1});pop(d,t,c(24,1)+.55,{r:-1});pop(b,t,c(24,2)+.4,{r:1})}
});
scene(L0(25),L0(26),'b6',p=>{
  const m=BQ(p,440,[{x:'Bỏ bớt mấy tiếng '},{x:'oành oành',c:'hi'},{x:' đi, '},{x:'chói tai',c:'hi'}],1,{x:70,w:900,fs:62});
  const w=clip(p,'am',71,'left:95px;top:730px;width:290px;height:516px');
  const O=['OÀNH','OÀNH!'].map((x,i)=>big(p,740+i*170,x,190-i*20,{x:440,w:600,col:RED}));
  const v=E(p,`left:470px;top:1110px;width:500px;height:60px;border:8px solid ${INK};border-radius:40px;background:${CR};overflow:hidden`),f=E(v,`left:0;top:0;bottom:0;width:100%;background:${RED}`),n=E(p,`left:0;top:1090px;width:100px;height:100px;border-radius:50%;border:8px solid ${INK};background:${MU}`);
  return t=>{pop(m,t,c(25,0)-.05,{s0:.7});m.type(t,c(25,0)+.2,2.3);pop(m.k,t,c(25,3)+.35,{s0:2});w.play(t,c(25,0));slide(w,t,c(25,0),{dy:600,r:-2});const k=eio(pr(t,c(25,3)-.1,.6)),vol=lerp(1,.22,k);f.style.width=vol*100+'%';pop(v,t,c(25,1));pop(n,t,c(25,1)+.1,{x:470+500*vol-50});
    O.forEach((e,i)=>{pop(e,t,c(25,2)-.05+i*.28,{s0:1.9,d:.2,s:lerp(1,.45,k),r:[-6,5][i]+(1-k)*Math.sin(t*40+i)*2});e.style.opacity=e.style.opacity*lerp(1,.55,k)})}
});
scene(L0(26),L0(27),'b6',p=>{
  const S=['TẬP NÀO','ĐOẠN NÀO','SAI CÁI GÌ'].map((x,i)=>{const e=E(p,`left:120px;top:${388+i*292}px;width:840px;height:220px;background:${[MU,CR,RED][i]};border:10px solid ${INK};border-radius:44px;text-align:center;font:138px/190px Anton;color:${i==2?CR:INK};box-shadow:0 14px 0 rgba(29,20,16,.35)`,x);return e});
  const P=[0,1].map(i=>E(p,`left:490px;top:${590+i*292}px;width:100px;height:100px;border-radius:50%;background:${INK};text-align:center;font:84px/92px Anton;color:${CR}`,'+'));
  return t=>{S.forEach((e,i)=>{const k=pr(t,c(26,i+1)-.06,.32);tf(e,{r:[-2,1.5,-1.5][i]*k,s:lerp(.84,1,back(k)),o:lerp(.3,1,k)})});P.forEach((e,i)=>pop(e,t,c(26,i+2)-.1))}
});

// ---------- BƯỚC 7 ----------
scene(L0(27),L0(28),'b7',p=>{
  const a=pic(p,'bia/m_tet-2027_con-nien.jpg','left:300px;top:366px;width:484px;height:860px');const k=tag(p,70,640,'ẢNH BÌA',{fs:84}),n=E(p,`left:434px;top:952px;width:272px;height:72px;border:12px solid ${RED};border-radius:26px`),m=tag(p,720,850,'TÊN KÊNH',{fs:70,bg:RED,col:CR}),s=tag(p,150,1092,'LÀM TỪ TẬP 1!',{fs:110,bg:MU});
  return t=>{slide(a,t,L0(27)(),{dy:900,r:-1});pop(k,t,c(27,1)-.02,{r:-6});pop(n,t,c(27,1)+.55,{s0:1.5,d:.25});pop(m,t,c(27,1)+.6,{r:5});pop(s,t,c(27,2)+.25,{s0:2,d:.24,r:-3})}
});
scene(L0(28),L0(29),'b7',p=>{
  const N=[];for(let s=1;s<=15;s++)N.push(`mua-1_tap-${String(s).padStart(2,'0')}`);for(let s=1;s<=20;s++)N.push(`mua-2_tap-${String(s).padStart(2,'0')}`);N.push('mua-3_dac-biet');for(const a of[1,2])for(let s=1;s<=4;s++)N.push(`mua-3_phan-${a}-tap-${s}`);for(let s=1;s<=4;s++)N.push(`mua-4_phan-1-tap-${s}`);
  const G=N.slice(0,48).map((n,i)=>{const e=pic(p,`bia/s_${n}.jpg`,`left:${44+i%8*125}px;top:${366+(i/8|0)*146}px;width:117px;height:138px;border-width:4px;border-radius:12px;box-shadow:none`);const s=E(e,`left:-6px;right:-6px;top:52px;height:30px;background:${RED};text-align:center;font:800 15.5px/29px 'Be Vietnam Pro';color:${CR};white-space:nowrap`,'@thandang…');return{e,s}});
  const n=E(p,`left:330px;top:620px;width:420px;height:360px;background:${INK};border:10px solid ${CR};border-radius:60px;text-align:center;font:280px/330px Anton;color:${MU}`,'0');
  return t=>{G.forEach((q,i)=>{pop(q.e,t,L0(28)()+.02*(i%8+(i/8|0)),{d:.25});pop(q.s,t,c(28,1)+i*.026,{s0:2.2,d:.14,r:-6})});n.textContent=Math.min(48,Math.max(0,Math.round((t-c(28,1))/.026)));pop(n,t,c(28,1)-.05,{s0:.5})}
});
scene(L0(29),L0(30),'b7',p=>{
  const e=pic(p,'bia/m_mua-8_phan-6-tap-4.jpg','left:300px;top:372px;width:480px;height:853px');const im=e.querySelector('img');
  const o1=E(e,'z-index:2;left:0;right:0;top:0;height:107px;background:rgba(29,20,16,.9)'),o2=E(e,'z-index:2;left:0;right:0;bottom:0;height:107px;background:rgba(29,20,16,.72)'),fr=E(e,`z-index:3;left:0;right:0;top:101px;height:640px;border:8px dashed ${MU}`);
  const ch=E(e,`z-index:0;left:0;right:0;top:0;text-align:center;font-size:104px;line-height:1.1;color:${MU};-webkit-text-stroke:20px ${INK}`,'Tên tập','an');
  const k=dau(p,720,330,150,1),x=dau(p,720,330,150,0),a=tag(p,56,600,'GẦN GIỮA',{fs:84,bg:GR,col:CR}),b=tag(p,60,420,'BỊ CHE!',{fs:96,bg:RED,col:CR});const g=E(p,`left:800px;top:960px;width:250px;text-align:center;font-size:56px;color:${CR};-webkit-text-stroke:14px ${INK}`,'Khung TikTok','an');
  return t=>{slide(e,t,L0(29)(),{dy:900});im.style.filter='blur(7px) brightness(.8)';const s=eio(pr(t,c(29,2)-.1,.45));tf(ch,{y:lerp(360,30,s)});pop(a,t,c(29,1)-.05,{r:-4,b:c(29,2)-.05});pop(k,t,c(29,1)+.35,{b:c(29,2)-.05});for(const q of[o1,o2])q.style.opacity=pr(t,L0(29)()+.35,.3);pop(fr,t,L0(29)()+.3,{s0:1.2});pop(g,t,L0(29)()+.5,{r:4});
    pop(x,t,c(29,3)+.1,{s0:2.4,d:.22});pop(b,t,c(29,3)+.1,{r:-5});ch.style.clipPath=''}
});

// ---------- BƯỚC 8 ----------
scene(L0(30),L0(31),'b8',p=>{
  const o=(x,y,w,h,bg,tx,col,fs)=>E(p,`left:${x}px;top:${y}px;width:${w}px;height:${h}px;background:${bg};border:9px solid ${INK};border-radius:40px;display:flex;align-items:center;justify-content:center;text-align:center;font:${fs||76}px/1.15 Anton;color:${col};box-shadow:0 12px 0 rgba(29,20,16,.35)`,`<div>${tx}</div>`);
  const sv=E(p,'left:0;top:0',`<svg width="1080" height="1290" style="position:absolute"><g fill="none" stroke="${INK}" stroke-width="18" stroke-linecap="round"><path class="d" pathLength="100" d="M540 540L540 700"/><path class="d" pathLength="100" d="M540 930L540 985L285 985L285 1040"/><path class="d" pathLength="100" d="M540 930L540 985L795 985L795 1040"/></g></svg>`),d=[...sv.querySelectorAll('.d')];d.forEach(x=>x.setAttribute('stroke-dasharray','100'));
  const a=o(330,384,420,160,CR,'Claude',INK,92),b=o(150,690,780,250,MU,'App lên lịch<div style="font:600 38px/1.35 \'Be Vietnam Pro\';margin-top:6px">ví dụ: Buffer, Metricool, Zernio</div>',INK,92),y=o(90,1030,390,170,RED,'YouTube',CR,88),z=o(600,1030,390,170,INK,'TikTok',CR,88);
  return t=>{pop(a,t,c(30,0)+.25);pop(b,t,c(30,2)+.15);const k=[pr(t,c(30,2),.3),pr(t,c(30,3)-.1,.35),pr(t,c(30,3)+.45,.35)];d.forEach((x,i)=>{x.setAttribute('stroke-dashoffset',100*(1-k[i]));x.style.visibility=k[i]>0?'visible':'hidden'});pop(y,t,c(30,3)+.12);pop(z,t,c(30,3)+.72)}
});
scene(L0(31),L0(32),'b8',p=>{
  const g=tag(p,70,366,'GÕ THEO NÈ',{fs:40});const m=bub(p,70,424,940,'',{fs:46});typed(m,[{x:'Lên lịch đăng '},{x:'1 ngày 3 tập',c:'hi'},{x:' cho YouTube và TikTok: '},{x:'6h30, 10h30, 16h30',c:'hi'}]);
  const bx=E(p,`left:60px;top:668px;width:960px;height:566px;background:${CR};border:8px solid ${INK};border-radius:34px;box-shadow:0 14px 0 rgba(29,20,16,.35)`);const G=[];
  ['T2','T3','T4','T5','T6','T7','CN'].forEach((x,i)=>E(bx,`left:${116+i*117}px;width:108px;top:8px;text-align:center;font:44px/1.2 Anton;color:${INK}`,x));
  const H=['6:30','10:30','16:30'].map((x,i)=>E(bx,`left:8px;width:104px;top:${118+i*164}px;text-align:center;font:38px Anton;color:${RED}`,x));
  for(let i=0;i<21;i++){const d=i/3|0,h=i%3;E(bx,`left:${118+d*117}px;top:${66+h*164}px;width:104px;height:154px;border:4px dashed #cbb582;border-radius:12px`);G.push(pic(bx,`bia/s_${TAP[i]}.jpg`,`left:${118+d*117}px;top:${66+h*164}px;width:104px;height:154px;border-width:4px;border-radius:12px;box-shadow:none`))}
  return t=>{pop(g,t,c(31,0)-.05,{r:-3});pop(m,t,c(31,0)-.05,{s0:.7});m.type(t,c(31,0)+.1,2.1);slide(bx,t,c(31,0)+.05,{dy:700});G.forEach((e,i)=>pop(e,t,c(31,1)+i*.06,{d:.22,s0:1.7}));H.forEach((e,i)=>tf(e,{s:1+.28*Math.sin(pr(t,c(31,2)+.1+i*.15,.35)*Math.PI)}))}
});
scene(L0(32),L0(33),'b8',p=>{
  const ph=phone(p,160,400,760,1000,{head:0,bg:NA});const ng=E(ph.scr,'inset:0');for(let i=0;i<26;i++)E(ng,`left:${rn(i)*700}px;top:${rn(i+50)*760}px;width:8px;height:8px;border-radius:50%;background:${CR};opacity:${.3+rn(i+9)*.6}`);
  E(ph.scr,`left:0;right:0;top:46px;text-align:center;font:150px/1.1 Anton;color:${CR}`,'6:30');
  const n=E(ph.scr,`left:24px;right:24px;top:262px;height:250px;background:${CR};border:7px solid ${INK};border-radius:36px`,`<div style="position:absolute;left:196px;top:34px;white-space:nowrap;font:800 40px/1.25 'Be Vietnam Pro';color:${INK}">Tập 1: Odin đổi mắt</div>`);pic(n,'bia/s_mua-1_tap-01.jpg','left:24px;top:20px;width:146px;height:196px;border-width:5px;border-radius:16px;box-shadow:none');
  const c1=E(n,`left:196px;top:110px;padding:6px 26px;border-radius:30px;background:#dcc48c;font:800 40px/1.5 'Be Vietnam Pro';color:#5f452c`,'Đang chờ đăng…'),c2=E(n,`left:196px;top:110px;padding:6px 26px;border-radius:30px;background:${GR};font:800 40px/1.5 'Be Vietnam Pro';color:${CR}`,'Đã lên thiệt!');const k=dau(p,830,600,150,1);
  const mo=E(ph.scr,`left:255px;top:560px;width:210px;height:210px;border-radius:50%;box-shadow:inset -52px 14px 0 0 ${MU}`);mo.style.transform='none';
  const z=[0,1,2].map(i=>E(p,`left:${610+i*85}px;top:${1060-i*95}px;font-size:${90+i*34}px;color:${CR};-webkit-text-stroke:18px ${INK}`,'Z','an'));
  return t=>{slide(ph,t,L0(32)(),{dy:700,d:.45});pop(n,t,c(32,0)+.15,{s0:.7});const q=c(32,1)+.35;c1.style.visibility=t<q?'visible':'hidden';pop(c2,t,q,{s0:.7,d:.2});pop(k,t,q+.1,{s0:2.2,d:.24});slide(mo,t,c(32,2)-.05,{dy:200});z.forEach((e,i)=>pop(e,t,c(32,2)+.25+i*.2,{r:Math.sin(t*2.4+i)*10,y:Math.sin(t*2+i)*10}))}
});

// ---------- KHOE LỊCH ----------
scene(L0(33),L0(34),'b8',p=>{
  const F=[];for(let i=0;i<14;i++)F.push(pic(p,`bia/s_${TAP[i]}.jpg`,'left:465px;top:640px;width:150px;height:267px;border-width:5px;border-radius:14px'));
  const bl=E(p,'left:240px;top:372px;width:600px;height:664px');for(let i=3;i>0;i--)E(bl,`left:${i*7}px;right:${-i*7}px;top:${i*9}px;height:664px;background:#e9d3a0;border:7px solid ${INK};border-radius:30px`);
  const mk=()=>{const g=E(bl,`left:0;top:0;width:600px;height:664px;background:#fffaf0;border:8px solid ${INK};border-radius:30px;overflow:hidden;transform-origin:50% 0`);g.h=E(g,`left:0;right:0;top:0;height:150px;border-bottom:8px solid ${INK};text-align:center;font:84px/146px Anton;color:${CR};background:${RED}`);g.n=E(g,`left:0;right:0;top:140px;text-align:center;font:344px/1.1 Anton;color:${RED}`);g.f=E(g,`left:0;right:0;bottom:22px;text-align:center;font:72px/1.2 Anton;color:${INK}`);return g};
  const A=mk(),B=mk();const TH=['CHỦ NHẬT','THỨ HAI','THỨ BA','THỨ TƯ','THỨ NĂM','THỨ SÁU','THỨ BẢY'];
  const dat=(g,i)=>{const d=new Date(Date.UTC(2027,0,1+i)),m=d.getUTCMonth()+1,n=d.getUTCDate(),te=m===2&&n>=6;g.h.textContent=`THÁNG ${m} · 2027`;g.n.textContent=n;g.f.textContent=te?`MÙNG ${n-5} TẾT`:TH[d.getUTCDay()];g.f.style.color=te?RED:INK};
  for(const x of[150,420])E(bl,`left:${x}px;top:-34px;width:30px;height:76px;border-radius:16px;background:${MU};border:7px solid ${INK}`);
  const hoa=(x,y,r)=>E(p,`left:${x-r}px;top:${y-r}px;width:${2*r}px;height:${2*r}px`,`<svg viewBox="-50 -50 100 100">${[0,72,144,216,288].map(a=>`<path d="M0 0C-26 -12 -22 -44 0 -45C22 -44 26 -12 0 0Z" transform="rotate(${a})" fill="#ffd23f" stroke="${INK}" stroke-width="4.5" stroke-linejoin="round"/>`).join('')}<circle r="9" fill="${RED}" stroke="${INK}" stroke-width="4"/></svg>`);
  const H=[[130,420,82],[950,470,92],[120,930,72],[975,900,66]].map(a=>hoa(...a));
  const n=E(p,`left:70px;top:1078px;width:940px;height:150px;text-align:center;font-size:118px;color:${MU};-webkit-text-stroke:22px ${INK};white-space:nowrap`,'0','an');
  return t=>{slide(bl,t,L0(33)(),{dy:-900,d:.45,r:-2});
    const a=c(33,1)-.1,z=(c(33,3)+.87)+.1,u=clamp((t-a)/(z-a)),d=40*(1-Math.pow(1-u,1.5)),i=Math.min(40,Math.floor(d)),q=i>=40?0:d-i;
    dat(A,Math.min(40,i+1));dat(B,i);tf(A,{});tf(B,{y:-q*664*.9,r:-q*14,x:-q*60,o:i>=40?1:1-pr(q,.55,.45)});
    F.forEach((e,j)=>{const s=c(33,2)-.1+j*.11,k=pr(t,s,.95),g=(j%2?1:-1)*(1.15+.35*rn(j));const w=eo(k);tf(e,{x:Math.sin(g)*w*680,y:-Math.cos(g*1.25)*w*420+k*k*300,r:g*40*k,s:.7+.5*k,o:clamp(k*6)*(1-pr(k,.82,.18))})});
    n.textContent=(v=>v>=200?'HƠN 200 LƯỢT ĐĂNG':v+' LƯỢT ĐĂNG')(Math.round(200*eo(pr(t,c(33,2)-.05,.9))));pop(n,t,c(33,2)-.1,{s0:.5,r:-2});
    H.forEach((e,j)=>pop(e,t,c(33,3)+.35+j*.1,{r:Math.sin(t*2+j)*14,r0:-160}))}
},{xong:1});
scene(L0(34),L0(35),'b8',p=>{
  const ph=phone(p,120,384,620,980,{head:0,bg:'#fff8e6'});
  E(ph.scr,`left:0;right:0;top:0;height:128px;background:${NA};border-bottom:6px solid ${INK};text-align:center;font:72px/118px Anton;color:${CR}`,'THÀNH QUẢ');
  const ct=[150,230,200,330,420].map((h,i)=>E(ph.scr,`left:${46+i*102}px;top:${690-h}px;width:84px;height:${h}px;border:7px dashed ${INK};border-radius:16px;background:${[TE,MU,RED,MU,TE][i]}55;transform-origin:50% 100%`));
  const hq=[150,230,200,330,420].map((h,i)=>E(ph.scr,`left:${46+i*102}px;top:${690-h/2-50}px;width:84px;text-align:center;font-size:84px;color:${CR};-webkit-text-stroke:15px ${INK}`,'?','an'));
  E(ph.scr,`left:30px;right:30px;top:694px;height:9px;background:${INK};border-radius:9px`);const cho=E(ph.scr,`left:0;right:0;top:726px;text-align:center;font:800 44px 'Be Vietnam Pro';color:${INK}`,'Đang chờ…');
  // ly trà nóng
  const ly=E(p,'left:700px;top:800px;width:330px;height:420px',`<svg viewBox="0 0 330 420" style="position:absolute;overflow:visible"><g fill="none" stroke="${INK}" stroke-width="30" stroke-linecap="round" class="kh"><path/><path/><path/></g><g fill="none" stroke="${CR}" stroke-width="15" stroke-linecap="round" class="kh"><path/><path/><path/></g><path d="M238 210Q320 200 312 262Q304 322 226 318" fill="none" stroke="${INK}" stroke-width="44"/><path d="M238 210Q320 200 312 262Q304 322 226 318" fill="none" stroke="${RED}" stroke-width="26"/><path d="M34 168L250 168L232 372Q230 392 210 392L74 392Q54 392 52 372Z" fill="${RED}" stroke="${INK}" stroke-width="10" stroke-linejoin="round"/><ellipse cx="142" cy="168" rx="108" ry="24" fill="#8a4a1c" stroke="${INK}" stroke-width="10"/><path d="M70 232L214 232" stroke="${CR}" stroke-width="12" stroke-linecap="round"/><path d="M74 262L210 262" stroke="${MU}" stroke-width="12" stroke-linecap="round"/></svg>`);const kh=[...ly.querySelectorAll('.kh path')];
  const dh=E(p,'left:768px;top:420px;width:250px;height:250px',`<svg viewBox="-125 -125 250 250" style="position:absolute;overflow:visible"><circle r="112" fill="${CR}" stroke="${INK}" stroke-width="13"/>${[...Array(12)].map((_,i)=>`<path d="M0 -94L0 ${i%3?-84:-74}" stroke="${INK}" stroke-width="8" stroke-linecap="round" transform="rotate(${i*30})"/>`).join('')}<path class="kg" d="M0 0L0 -46" stroke="${INK}" stroke-width="14" stroke-linecap="round"/><path class="kp" d="M0 0L0 -74" stroke="${RED}" stroke-width="10" stroke-linecap="round"/><circle r="10" fill="${INK}"/></svg>`),kg=dh.querySelector('.kg'),kp=dh.querySelector('.kp');
  return t=>{const a=L0(34)();slide(ph,t,a,{dy:900,d:.45,r:-2});slide(ly,t,c(34,1)-.1,{dx:500,d:.4});pop(dh,t,c(34,0)+.05,{r0:-90});kp.setAttribute('transform',`rotate(${(t-a)*420})`);kg.setAttribute('transform',`rotate(${200+(t-a)*35})`);
    kh.forEach((e,i)=>{const j=i%3,x=82+j*60;let d='';for(let y=0;y<=10;y++)d+=(y?'L':'M')+(x+Math.sin(y*.75-t*5+j*1.7)*11).toFixed(1)+' '+(128-y*9.5-j%2*10).toFixed(1);e.setAttribute('d',d)});
    ct.forEach((e,i)=>{const k=back(pr(t,c(34,0)+.1+i*.1,.35));tf(e,{sy:k*(1+.05*Math.sin(t*5+i*1.3)),sx:1,o:clamp(k*3)})});hq.forEach((e,i)=>pop(e,t,c(34,2)-.05+i*.1,{s0:2,d:.25,r:Math.sin(t*4+i*1.4)*13}));cho.style.opacity=.55+.45*Math.sin(t*6)}
},{xong:1});

// ---------- TÓM TẮT ----------
scene(L0(35),L0(36),'het',p=>{
  const h=big(p,46,'8 bước, lưu lại nha',100,{col:MU});
  const R=[['Gửi đề bài','“Cho tôi xem storyboard trước khi dựng”'],['Chọn kiểu vẽ','“Làm mẫu 4 kiểu, tôi chọn 1”'],['Kịch bản','Câu đầu gây tò mò, cuối hẹn tập sau'],['Giọng đọc','“Giọng nam”, “hơi nhanh, chi tiết xíu”'],['Vẽ và dựng','Nó làm, bạn chờ'],['Xem rồi chê','Tập nào + đoạn nào + sai cái gì'],['Bìa + tên kênh','Có từ tập 1, chữ để gần giữa'],['Lên lịch đăng','“1 ngày 3 tập, 6h30, 10h30, 16h30”']].map(([a,b],i)=>{const e=E(p,`left:44px;top:${196+i*130}px;width:992px;height:120px;background:${i%2?'#fff6df':CR};border:6px solid ${INK};border-radius:26px`,`<div style="position:absolute;left:128px;top:5px;font:50px/1.2 Anton;color:${INK};text-transform:uppercase;white-space:nowrap">${a}</div><div style="position:absolute;left:128px;top:63px;font:600 33px/1.3 'Be Vietnam Pro';color:#6b4a2b;white-space:nowrap">${b}</div>`);seal(e,62,54,48,i+1,RED,50);return e});
  return t=>{pop(h,t,L0(35)()+.05,{s0:.6,r:-1.5});R.forEach((e,i)=>slide(e,t,L0(35)()+.1+i*.1,{dx:i%2?800:-800,d:.35}))}
},{xong:1,sun:0});
// ---------- KẾT ----------
scene(L0(36),()=>D.dur+1,'het',p=>{
  const W=E(p,'left:0;top:0;width:1080px;height:1290px;overflow:hidden'),B=[];for(let i=0;i<24;i++){const r=i/6|0;B.push([pic(W,`bia/s_${TAP[(i*5+r)%21]}.jpg`,`left:${i%6*216}px;top:${-20+r*380}px;width:204px;height:363px;box-shadow:none`),r])}E(W,'inset:0;background:rgba(29,20,16,.5)');
  const a=big(p,180,'Bạn muốn làm phim',112),b=big(p,320,'về chuyện gì?',170,{col:MU});
  const q=E(p,`left:130px;top:620px;width:820px;height:170px;background:${CR};border:9px solid ${INK};border-radius:90px;box-shadow:0 14px 0 rgba(29,20,16,.35)`,`<div style="position:absolute;left:26px;top:22px;width:106px;height:106px;border-radius:50%;background:${TE};border:6px solid ${INK}"></div>`);const qt=E(q,`left:166px;top:42px;font:800 50px/1.3 'Be Vietnam Pro';color:${INK};white-space:nowrap`);typed(qt,[{x:'Chuyện Tấm Cám đi ad!'}]);
  const f=E(p,`left:240px;top:900px;width:600px;height:200px;background:${RED};border:10px solid ${INK};border-radius:50px;text-align:center;font:124px/174px Anton;color:${CR};box-shadow:0 16px 0 rgba(29,20,16,.4)`,'FOLLOW +');
  return t=>{B.forEach(([e,r],i)=>{const x=((t-c(36,0))*(r%2?60:-60));tf(e,{x:x%216-(r%2?216:0)})});pop(a,t,c(36,0)-.08,{r:-2});pop(b,t,c(36,1)-.1,{r:-2});pop(q,t,c(36,2)-.1,{s0:.7});qt.type(t,c(36,2)+.1,1.1);const h=pr(t,c(36,3)+.45,.25);pop(f,t,c(36,3)-.12,{s:1+.05*Math.sin(t*7)-.12*Math.sin(h*Math.PI),r:-2})}
},{xong:1,sun:0});
