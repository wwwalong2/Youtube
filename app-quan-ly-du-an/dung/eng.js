// ===== máy dựng: mọi thứ vẽ theo t (giây), không có hoạt ảnh tự chạy =====
const INK='#1d1410',CR='#fbeecb',RED='#d8322a',MU='#f4b233',TE='#2f8f86',NA='#274a78',GR='#3f9a5a',PU='#5b3f86';
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,k)=>a+(b-a)*k;
const pr=(t,a,d)=>clamp((t-a)/d),eo=k=>1-Math.pow(1-k,3),eio=k=>k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2;
const back=k=>{const c=1.9;return k<=0?0:k>=1?1:1+(c+1)*Math.pow(k-1,3)+c*Math.pow(k-1,2)};
const rn=i=>{const x=Math.sin(i*127.1+11.7)*43758.5453;return x-Math.floor(x)};
const KENH=''; // tên kênh hiện trên hình; để trống = không hiện
let D,PEND=[];const SC=[];
const c=(i,j=0)=>D.lines[i].t[j],ce=i=>D.lines[i].end;
function E(p,css='',html='',cls=''){const e=document.createElement('div');e.style.cssText='position:absolute;'+css;if(cls)e.className=cls;e.innerHTML=html;p.appendChild(e);return e}
function tf(e,{x=0,y=0,s=1,r=0,o=1,sx,sy}={}){e.style.transform=`translate(${x}px,${y}px) rotate(${r}deg) scale(${sx===undefined?s:sx},${sy===undefined?s:sy})`;e.style.opacity=o;e.style.visibility=o<=.001||s<=.001?'hidden':'visible'}
// bật ra
function pop(e,t,a,o={}){const k=pr(t,a,o.d||.34);tf(e,{s:lerp(o.s0===undefined?.3:o.s0,1,back(k))*(o.s||1),o:clamp(k*3)*(o.b?1-pr(t,o.b,.2):1),r:(o.r||0)+(1-k)*(o.r0||0),x:o.x||0,y:(o.y||0)})}
function slide(e,t,a,o={}){const k=eo(pr(t,a,o.d||.4));tf(e,{x:(o.dx||0)*(1-k)+(o.x||0),y:(o.dy||0)*(1-k)+(o.y||0),r:o.r||0,o:clamp(k*2)*(o.b?1-pr(t,o.b,.2):1),s:o.s||1})}
// clip
function clip(p,name,n,css,o={}){const w=E(p,'overflow:hidden;background:#000;border:7px solid '+INK+';border-radius:26px;box-shadow:0 14px 0 rgba(29,20,16,.35);'+css);
  const im=document.createElement('img');im.style.cssText='position:absolute;left:0;top:0;width:100%;height:100%;object-fit:cover';w.appendChild(im);
  w.im=im;w.play=(t,a=0)=>{let f=Math.floor(Math.max(0,t-a)*24);f=o.hold?Math.min(f,n-1):f%n;src(im,`clip/${name}/${String(f+1).padStart(4,'0')}.jpg`)};w.play(0);return w}
function src(im,u){if(im._u===u)return;im._u=u;im.src=u;PEND.push(im.decode().catch(()=>{if(im._u===u)throw new Error('thiếu ảnh '+u)}))}
function img(p,u,css){const im=document.createElement('img');im.style.cssText='position:absolute;'+css;p.appendChild(im);src(im,u);return im}
const pic=(p,u,css)=>{const w=E(p,'overflow:hidden;border:6px solid '+INK+';border-radius:20px;box-shadow:0 10px 0 rgba(29,20,16,.35);'+css);img(w,u,'left:0;top:0;width:100%;height:100%;object-fit:cover');return w};
// chữ gõ dần: pieces=[{x:'chữ',c:lớp}]
function typed(p,pieces){const P=[];let n=0;for(const q of pieces){const s=document.createElement('span');if(q.c)s.className=q.c;const v=document.createElement('span'),h=document.createElement('span');h.style.opacity=0;s.append(v,h);p.appendChild(s);P.push({v,h,x:q.x,a:n,s});n+=q.x.length}
  p.n=n;p.P=P;p.type=(t,a,d)=>{const m=Math.round(n*pr(t,a,d));for(const q of P){const k=clamp(m-q.a,0,q.x.length);q.v.textContent=q.x.slice(0,k);q.h.textContent=q.x.slice(k);if(m>=q.a&&(m<q.a+q.x.length)){q.s.insertBefore(car,q.h)}}car.style.visibility=m<n&&(m>0||Math.floor(t*3.2)%2===0)?'visible':'hidden'};const car=document.createElement('span');car.style.cssText='display:inline-block;width:0;overflow:visible;white-space:nowrap;color:'+MU;car.textContent='▏';p.type(0,1,1);return p}
// sao răng cưa
function seal(p,x,y,R,txt,col=RED,fs=50){const w=E(p,`left:${x-R}px;top:${y-R}px;width:${2*R}px;height:${2*R}px`);const n=16;let d='';for(let i=0;i<n*2;i++){const r=i%2?R*.84:R*.985,a=i/(n*2)*Math.PI*2;d+=(i?'L':'M')+(R+r*Math.cos(a)).toFixed(1)+' '+(R+r*Math.sin(a)).toFixed(1)}
  w.innerHTML=`<svg width="${2*R}" height="${2*R}" style="position:absolute;overflow:visible"><path d="${d}Z" fill="${col}" stroke="${INK}" stroke-width="7" stroke-linejoin="round"/></svg><div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;text-align:center;font:${fs}px/1.02 Anton;color:${CR}">${txt}</div>`;return w}
// điện thoại + khung chat
function phone(p,x,y,w,h,o={}){const f=E(p,`left:${x}px;top:${y}px;width:${w}px;height:${h}px;background:${INK};border-radius:78px;box-shadow:0 18px 0 rgba(29,20,16,.35)`);
  const s=E(f,`left:20px;top:20px;right:20px;bottom:20px;background:${o.bg||'#fff8e6'};border-radius:60px;overflow:hidden`);
  if(o.head!==0)E(s,`left:0;top:0;right:0;height:104px;background:#f3e2b6;border-bottom:5px solid ${INK}`,`<div style="position:absolute;left:44px;top:25px;font:800 42px 'Be Vietnam Pro';color:${INK}">${o.head||'Claude'}</div><div style="position:absolute;right:40px;top:24px;padding:4px 22px;border-radius:26px;background:${INK};color:${CR};font:700 32px/46px 'JetBrains Mono','Be Vietnam Pro'">&lt;/&gt; Code</div>`);
  f.scr=s;return f}
// bong bóng của mình (phải) / của nó (trái)
const bub=(p,x,y,w,html,o={})=>E(p,`left:${x}px;top:${y}px;width:${w}px;padding:${o.pad||'26px 34px'};box-sizing:border-box;background:${o.bg||(o.it?'#efdfb4':INK)};color:${o.col||(o.it?INK:CR)};font:600 ${o.fs||44}px/${o.lh||1.36} 'Be Vietnam Pro';border-radius:${o.it?'34px 34px 34px 8px':'34px 34px 8px 34px'};border:5px solid ${INK};transform-origin:${o.it?'0':'100%'} 100%;text-wrap:balance`,html);
const tag=(p,x,y,txt,o={})=>E(p,`left:${x}px;top:${y}px;padding:8px 24px 10px;background:${o.bg||MU};color:${o.col||INK};border:6px solid ${INK};font:${o.fs||44}px/1.15 Anton;white-space:nowrap;transform-origin:50% 50%;box-shadow:0 7px 0 rgba(29,20,16,.35)`,txt);
const big=(p,y,txt,fs,o={})=>E(p,`left:${o.x||0}px;width:${o.w||1080}px;top:${y}px;text-align:${o.al||'center'};font-size:${fs}px;color:${o.col||CR};-webkit-text-stroke:${o.sw||Math.round(fs*.17)}px ${INK}`,txt,'an');
const dau=(p,x,y,s,ok)=>E(p,`left:${x}px;top:${y}px;width:${s}px;height:${s}px;border-radius:50%;background:${ok?GR:RED};border:7px solid ${INK};box-sizing:border-box`,`<svg viewBox="0 0 100 100" style="position:absolute;inset:0"><path d="${ok?'M24 54L43 72L77 32':'M30 30L70 70M70 30L30 70'}" fill="none" stroke="${CR}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/></svg>`);
// cảnh
function scene(a,b,col,build,o={}){SC.push({a,b,col,build,o})}
const hl=s=>s.replace(/\*(.+?)\*/g,'<b>$1</b>');
let ROOT,CAPS=[],RAYS,CAPBOX,PROG=[],SEEN=[];
function boot(d){D=d;document.getElementById('wm').textContent=KENH;ROOT=document.getElementById('st');
  RAYS=document.getElementById('rays');CAPBOX=document.getElementById('cap');
  for(const s of SC){s.a=s.a();s.b=s.b();s.el=E(document.getElementById('sc'),'inset:0;visibility:hidden');s.up=s.build(s.el,s)}
  D.lines.forEach((l,i)=>l.chunks.forEach((x,j)=>{const a=l.t[j],b=j+1<l.t.length?l.t[j+1]:(i+1<D.lines.length?D.lines[i+1].start:D.dur);const e=E(CAPBOX,'left:0;right:0;top:0;bottom:0;display:flex;align-items:center;justify-content:center;text-align:center',`<div>${hl(x)}</div>`);CAPS.push({a:a-.04,b:b-.04,e})}));
  for(const[n,x0,k]of[[4,0,'b'],[5,0,'v']])for(let i=0;i<n;i++){const e=E(document.getElementById('band'),`left:${540-(n*128-44)/2+i*128}px;top:392px;width:84px;height:84px;border-radius:${k=='b'?'18px':'50%'};box-sizing:border-box;border:6px solid ${CR};text-align:center;font:46px/70px Anton`,String(i+1));e.k=k;e.n=i+1;PROG.push(e)}
  // thu chữ phụ đề cho vừa 1 dòng tối đa 2 hàng
  for(const q of CAPS){const d=q.e.firstChild;let f=104;d.style.fontSize=f+'px';while(d.offsetHeight>f*1.2*2+6&&f>60){f-=4;d.style.fontSize=f+'px'}}
}
const PAL={cam:['#c9571f','#f6c453'],xam:['#5c6b78','#8fa0ae'],app:['#1f6b5c','#f4b233'],bv:['#1d4f86','#3f78b5'],lam:['#b8452b','#f4b233'],xanh:['#24725a','#3c9277'],tim:['#54408a','#7560ae'],het:['#1d4f86','#f4b233']};
async function seek(t){PEND=[];
  let cur=null;for(const s of SC){const on=t>=s.a&&t<s.b;s.el.style.visibility=on?'visible':'hidden';s.el.style.display=on?'block':'none';if(on)cur=s}
  if(cur){const P=PAL[cur.col],y=(t*9)%54,Y=(t*9)%270,w='rgba(255,255,255,';RAYS.style.background=`radial-gradient(circle at 540px 760px,${P[1]}88 0,transparent 760px),linear-gradient(${w}.13) 4px,transparent 4px) 0 ${Y}px/270px 270px,linear-gradient(90deg,${w}.13) 4px,transparent 4px) ${Y}px 0/270px 270px,linear-gradient(${w}.075) 2px,transparent 2px) 0 ${y}px/54px 54px,linear-gradient(90deg,${w}.075) 2px,transparent 2px) ${y}px 0/54px 54px,${P[0]}`;
    cur.up&&cur.up(t);const k=pr(t,cur.a,.18);if(cur.o.cut!==0)tf(cur.el,{x:0,y:(1-eo(k))*60,o:1});cur.el.style.visibility='visible'}
  for(const q of CAPS){const on=t>=q.a&&t<q.b;q.e.style.visibility=on?'visible':'hidden';if(on){const k=pr(t,q.a,.16);q.e.style.transform=`scale(${lerp(.86,1,back(k))})`}}
  let st=0,kk='';for(const q of HEADS)if(t>=q.a&&t<q.b){st=+(q.seal.match(/\d/)||[0])[0];kk=q.seal[0]=='B'?'b':'v'}PROG.forEach(e=>{const on=st&&e.k===kk,d=e.n<st,n=e.n===st;e.style.display=on?'block':'none';e.style.background=n?RED:d?MU:'transparent';e.style.borderColor=n||d?CR:'rgba(251,238,203,.35)';e.style.color=n?CR:d?INK:'rgba(251,238,203,.45)';e.style.transform=n?`scale(${1.12+.04*Math.sin(t*5)})`:''});
  document.getElementById('band').style.visibility=cur&&cur.o.full?'hidden':'visible';document.getElementById('wm').style.visibility=KENH&&!(cur&&cur.o.full)?'visible':'hidden';document.getElementById('mh').style.visibility=cur&&cur.o.mh?'visible':'hidden';
  await Promise.all(PEND);
}
