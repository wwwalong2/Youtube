// Vẽ trận đấu lên canvas
class View{
 constructor(cv){this.cv=cv;this.g=cv.getContext('2d')}
 fit(b,w,h){const port=this.port=h>w;const c=Math.max(8,Math.min(w/(port?GH:GW),h/(port?GW:GH)));this.dpr=Math.min(2,devicePixelRatio||1);const key=[b.map,port,c.toFixed(2)].join();this.c=c;const W=c*(port?GH:GW),Hh=c*(port?GW:GH);
  if(this.key!=key){this.key=key;this.cv.width=W*this.dpr;this.cv.height=Hh*this.dpr;this.cv.style.width=W+'px';this.cv.style.height=Hh+'px';this.bg=drawMap(b.map,c*this.dpr,port)}}
 P(x,y){const c=this.c;return this.port?[(y+.5)*c,(x+.5)*c]:[(x+.5)*c,(y+.5)*c]}
 cell(px,py){const a=Math.floor(px/this.c),b=Math.floor(py/this.c);return this.port?[b,a]:[a,b]}
 draw(b,o={}){const g=this.g,c=this.c,T=b.T;g.setTransform(1,0,0,1,0,0);g.drawImage(this.bg,0,0);g.setTransform(this.dpr,0,0,this.dpr,0,0);
  if(o.pick){for(let x=0;x<GW;x++)for(let y=0;y<GH;y++)if(b.free(x,y)){const[a,d]=this.P(x,y);g.fillStyle='rgba(255,240,170,.26)';g.strokeStyle='rgba(255,250,215,.6)';g.lineWidth=1;g.beginPath();g.roundRect(a-c*.45,d-c*.45,c*.9,c*.9,c*.14);g.fill();g.stroke()}}
  if(o.sel&&b.tw.includes(o.sel)){const[a,d]=this.P(o.sel.x,o.sel.y);g.fillStyle='rgba(120,220,255,.16)';g.strokeStyle='rgba(220,250,255,.9)';g.lineWidth=2;g.beginPath();g.arc(a,d,o.sel.rg*c,0,TAU);g.fill();g.stroke()}
  for(const f of b.fire){const[a,d]=this.P(f.x,f.y);g.globalAlpha=Math.min(1,f.t);g.fillStyle='rgba(255,90,20,.32)';g.beginPath();g.ellipse(a,d,f.r*c,f.r*c*.8,0,0,TAU);g.fill();for(let i=0;i<9;i++){const q=i*2.4,rr=f.r*c*(.2+.7*((i*37%10)/10)),x=a+Math.cos(q)*rr,y=d+Math.sin(q)*rr*.8,h=c*(.55+.25*Math.sin(T*11+i*2));g.fillStyle=i%2?'#ff7a1c':'#ffc93a';g.beginPath();g.moveTo(x-c*.16,y);g.quadraticCurveTo(x-c*.2,y-h*.5,x+c*.03*Math.sin(T*9+i),y-h);g.quadraticCurveTo(x+c*.22,y-h*.4,x+c*.16,y);g.fill()}g.globalAlpha=1}
  const L=[...b.tw.map(u=>[u,1]),...b.wk.map(u=>[u,0])].map(([u,t])=>{const p=this.P(u.x,u.y);return[u,t,p[0],p[1]]}).sort((a,b)=>a[3]-b[3]);
  for(const[u,t,x,y]of L)this.unit(b,u,t,x,y);
  for(const p of b.pj){const[x,y]=this.P(p.x,p.y),o=this.P(p.x+p.dx,p.y+p.dy),a=Math.atan2(o[1]-y,o[0]-x);g.save();g.translate(x,y-c*.3);
   if(p.k=='dragon'){g.rotate(a);if(Math.abs(a)>Math.PI/2)g.scale(1,-1);const s=c/52;g.scale(s,s);g.globalAlpha=.92;for(let i=12;i>0;i--){if(i*.22>p.go)continue;g.fillStyle=i%2?'#ffd24a':'#ff8a2a';g.beginPath();g.arc(-20-i*11,Math.sin(T*14-i*.8)*9,14-i*.9,0,TAU);g.fill()}dragonHead(g,'#ffc23a')}
   else if(p.k=='arrow'){g.rotate(a);g.strokeStyle=INK;g.lineWidth=c*.09;g.beginPath();g.moveTo(-c*.32,0);g.lineTo(c*.1,0);g.stroke();g.strokeStyle='#fff0b8';g.lineWidth=c*.045;g.stroke();g.fillStyle='#ffe07a';g.beginPath();g.moveTo(c*.22,0);g.lineTo(c*.04,-c*.08);g.lineTo(c*.04,c*.08);g.fill()}
   else{g.fillStyle='rgba(180,140,255,.4)';g.beginPath();g.arc(0,0,c*.24,0,TAU);g.fill();g.fillStyle='#f2e8ff';g.beginPath();g.arc(0,0,c*.12,0,TAU);g.fill()}g.restore()}
  for(const f of b.fx)this.effect(b,f);
  if(b.mode=='siege'&&b.next!=Infinity){const[x,y]=this.P(...b.p.at(-1));this.bar(Math.min(x,this.c*(this.port?GH:GW)-c*1.3)-c,y+c*.75,c*2,b.gate/b.gmax,'#ffb02e',c*.14)}
  if(o.aim){const[x,y]=this.P(...o.aim);g.strokeStyle='#ff6a1e';g.lineWidth=3;g.beginPath();g.arc(x,y,1.9*c,0,TAU);g.stroke()}}
 bar(x,y,w,k,col,h=3){const g=this.g;g.fillStyle='#2b1510';g.fillRect(x-1,y-1,w+2,h+2);g.fillStyle=col;g.fillRect(x,y,w*Math.max(0,Math.min(1,k)),h)}
 unit(b,u,tower,x,y){const g=this.g,c=this.c,T=b.T,s=u.s||(u.hero?1.08:.95),h=c*1.32*s,fy=y+c*.42;g.save();
  g.fillStyle='rgba(30,12,4,.34)';g.beginPath();g.ellipse(x,fy,h*.3,h*.1,0,0,TAU);g.fill();
  if(u.hero&&u.q>=0&&u.kind!='beast'){g.strokeStyle=QUAL[u.q].c;g.globalAlpha=.55+.3*Math.sin(T*4+x);g.lineWidth=c*.07;g.beginPath();g.ellipse(x,fy,h*.36,h*.14,0,0,TAU);g.stroke();const pt=Math.max(u.wt,u.at);if(pt>2||u.g>=4){g.globalAlpha=.5;g.fillStyle=GL[pt]||QUAL[u.q].c;for(let i=0;i<(pt>3?8:4);i++){const k=(T*.9+i*.25+u.x*.3)%1;g.beginPath();g.ellipse(x+Math.sin(i*2.1+u.y)*h*.32,fy-k*h*.8,c*.05*(1-k)+.5,c*.16*(1-k)+.5,0,0,TAU);g.fill()}}g.globalAlpha=1}
  // hướng nhìn
  let dir=1;if(u.tx!=null&&(tower||u.sw>0)){const p=this.P(u.tx,u.ty);dir=p[0]<x-1?-1:p[0]>x+1?1:u.dir||1}else if(!tower){const p=this.P(u.x+(u.dx||0),u.y+(u.dy||0));dir=p[0]<x-.01?-1:p[0]>x+.01?1:u.dir||1}u.dir=dir;
  const mv=!tower&&u.stun<=0,bob=mv?Math.abs(Math.sin(T*8+u.o*20))*c*.09:Math.sin(T*3+u.x*2+u.y)*c*.02;
  if(u.ko>0)g.globalAlpha=.4;
  if(u.kind=='beast'){if(u.beast=='long'){for(let i=22;i>0;i--){const q=u.d-i*.17;if(q<0)continue;const[px,py]=b.pos(q),[a,d]=this.P(px,py),r=c*(.44-i*.012),w=Math.sin(T*5+i*.5)*c*.14;g.fillStyle=INK;g.beginPath();g.arc(a+w,d-c*.25+w*.3,r+2,0,TAU);g.fill();g.fillStyle=i%2?'#2fae7a':'#23895f';g.beginPath();g.arc(a+w,d-c*.25+w*.3,r,0,TAU);g.fill();if(i%2){g.fillStyle='#f2b632';g.beginPath();g.arc(a+w,d-c*.25-r*.7+w*.3,r*.34,0,TAU);g.fill()}}g.translate(x,y-c*.25);g.scale(dir*c/34,c/34);dragonHead(g,'#35bd86')}
   else{g.translate(x,fy);g.scale(dir*c*2.2/100,c*2.2/100);beastArt(g,u.beast,T)}}
  else{g.translate(x,fy-bob);g.scale(dir,1);if(mv)g.rotate(Math.sin(T*8+u.o*20)*.05);const sw=u.sw>0?Math.sin(Math.min(1,u.sw/.28)*Math.PI):0;drawChar(g,u.id,u.look,u.wp,u.wt,h,sw,u.horse?'#8a5a34':0,u.at)}
  g.restore();
  const top=fy-h*(u.kind=='beast'?.95:u.horse?1.35:1.04)-c*.05,w=u.boss?c*1.7:c*.72;
  if(u.ko>0){this.txt(Math.ceil(u.ko)+'s',x,y-c*.2,c*.42,'#fff');return}
  if(u.fl>0&&!tower){g.fillStyle='rgba(255,255,255,.35)';g.beginPath();g.ellipse(x,fy-h*.45,h*.26,h*.4,0,0,TAU);g.fill()}
  if(tower||u.kind=='ally'){this.bar(x-w/2,top,w,u.hp/u.max,u.team?'#ff5a3a':'#ffe14a',Math.max(2,c*.06));if(u.sk)this.bar(x-w/2,top+c*.1,w,u.rage/100,'#ff8a2a',Math.max(1.5,c*.035));this.txt(u.lv,x,top-c*.1,c*(u.lv>=1000?.29:.33),u.lv>=1000?'#ff7ae0':u.lv>=300?'#ff9a3a':u.lv>=100?'#ffe14a':'#5ff0ff');if(u.g>1)for(let i=1;i<u.g;i++){g.fillStyle='#ffd24a';g.strokeStyle=INK;g.lineWidth=1.5;g.beginPath();g.arc(x+(i-u.g/2)*c*.17,fy+c*.04,c*.065,0,TAU);g.stroke();g.fill()}}
  else if(u.hp<u.max||u.boss)this.bar(x-w/2,top,w,u.hp/u.max,'#f0412a',u.boss?c*.12:Math.max(2,c*.06));
  if(u.boss)this.txt(u.n,x,top-c*.12,c*.36,'#ffb8a0');
  if(u.stun>0)this.txt('✶ ✶',x,top-c*.05,c*.34,'#ffe97a');if(u.slow>0){g.fillStyle='rgba(140,220,255,.4)';g.beginPath();g.ellipse(x,fy-h*.2,h*.3,h*.26,0,0,TAU);g.fill()}
  if(u.buff>0){g.fillStyle='#ffb02e';g.beginPath();g.moveTo(x+c*.42,top-c*.2);g.lineTo(x+c*.54,top);g.lineTo(x+c*.3,top);g.fill()}}
 txt(s,x,y,sz,col,al='center'){const g=this.g;g.font=`800 ${sz}px "Be Vietnam Pro",Arial,sans-serif`;g.textAlign=al;g.lineJoin='round';g.lineWidth=sz*.26;g.strokeStyle='#1d0c08';g.strokeText(s,x,y);g.fillStyle=col;g.fillText(s,x,y)}
 effect(b,f){const g=this.g,c=this.c,k=1-f.t/f.T;if(f.k=='flash'){g.globalAlpha=.5*(1-k);g.fillStyle=f.c;g.fillRect(0,0,9999,9999);g.globalAlpha=1;return}
  if(f.k=='bolt'){const p=f.p.map(q=>this.P(...q));for(const[w,cl]of[[c*.2,'rgba(150,120,255,.5)'],[c*.07,'#fff']]){g.strokeStyle=cl;g.lineWidth=w;g.beginPath();p.forEach(([x,y],i)=>{if(!i)return g.moveTo(x,y-c*.4);const o=p[i-1];for(let j=1;j<4;j++)g.lineTo(o[0]+(x-o[0])*j/4+Math.sin(b.T*60+j*i*3)*c*.2,o[1]-c*.3+(y-o[1])*j/4+Math.cos(b.T*50+j)*c*.16);g.lineTo(x,y-c*.2)});g.stroke()}return}
  const[x,y]=this.P(f.x,f.y);
  if(f.k=='txt')this.txt((f.c?'-':'')+f.s,x,y-c*(.5+k*.8),c*(f.c?.44:.3),f.c?'#ff5a45':'#fff3dc');
  if(f.k=='name'){g.globalAlpha=Math.min(1,f.t*3);this.txt(f.s,Math.max(f.s.length*c*.13,Math.min(x,c*(this.port?GH:GW)-f.s.length*c*.13)),Math.max(c*.5,y-c*(1.5+k*.4)),c*.42,f.c);g.globalAlpha=1}
  if(f.k=='ring'){g.globalAlpha=1-k;g.strokeStyle=f.c;g.lineWidth=c*.16*(1-k)+1;g.beginPath();g.arc(x,y,f.r*c*(.3+.7*k),0,TAU);g.stroke();g.globalAlpha=(1-k)*.25;g.fillStyle=f.c;g.fill();g.globalAlpha=1}
  if(f.k=='puff'){g.globalAlpha=1-k;g.fillStyle='#fff4dc';for(let i=0;i<5;i++){const a=i*TAU/5;g.beginPath();g.arc(x+Math.cos(a)*c*.5*k*f.s,y-c*.1+Math.sin(a)*c*.4*k*f.s,c*.16*(1-k*.5),0,TAU);g.fill()}g.globalAlpha=1}
  if(f.k=='drop'){g.strokeStyle='#fff0b8';g.lineWidth=c*.07;g.beginPath();g.moveTo(x+c*(1-k)*.6,y-c*2.4*(1-k)-c*.5);g.lineTo(x,y-c*2.4*(1-k));g.stroke()}
  if(f.k=='slash'){const q=this.P(f.x2,f.y2),a=Math.atan2(q[1]-y,q[0]-x),col=['#e4fbff','#e4fbff','#8fdcff','#dcaaff','#ffd24a'][f.q]||'#e4fbff';g.save();g.translate(x,y-c*.2);g.rotate(a);g.globalAlpha=1-k;g.strokeStyle=g.fillStyle=col;const l=Math.hypot(q[0]-x,q[1]-y);if(f.w=='thuong'){g.beginPath();g.moveTo(c*.2,-c*.08);g.lineTo(l+c*.35*k,0);g.lineTo(c*.2,c*.08);g.fill()}else{const R=Math.max(c*.7,l);g.beginPath();g.arc(0,0,R,-.8+k*.5,.8);g.arc(-R*.22,0,R*.98,.62,-.6+k*.5,true);g.fill()}g.restore()}}
}
