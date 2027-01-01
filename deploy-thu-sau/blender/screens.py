"""Vẽ nội dung màn hình máy tính theo từng khung hình -> assets/screen.mp4"""
import sys, math, random, subprocess, pathlib; sys.path.insert(0,str(pathlib.Path(__file__).parent)); import story
from PIL import Image, ImageDraw, ImageFont
ROOT=pathlib.Path(__file__).resolve().parent.parent; W,H=1280,720
def F(n,s,c={}): return c.setdefault((n,s),ImageFont.truetype(str(ROOT/"assets/fonts"/n),s))
XB,BD,MD,MO="BeVietnamPro-ExtraBold.ttf","BeVietnamPro-Bold.ttf","BeVietnamPro-Medium.ttf","JetBrainsMono.ttf"; BG=(16,20,32)
def new(bg=BG): i=Image.new("RGB",(W,H),bg); return i,ImageDraw.Draw(i)
def c(d,x,y,t,f,col): d.text((x,y),t,font=f,fill=col,anchor="mm")
CODE=[("git commit -m \"fix css\"",(150,220,160)),(".button {",(240,200,110)),("  color: red;",(240,120,120)),("  /* em chỉ sửa 1 dòng */",(110,130,150)),("}",(240,200,110)),("",0),("npm run build  ✓".replace("✓","OK"),(150,220,160)),("npm test       OK",(150,220,160))]
def ide(t):
    i,d=new(); d.rectangle((0,0,W,54),fill=(30,36,54)); [d.ellipse((24+k*34,18,42+k*34,36),fill=q) for k,q in enumerate(((240,90,85),(245,190,70),(90,200,100)))]; c(d,W/2,27,"du-an-cua-fresher",F(MD,24),(150,160,185))
    for k,(s,q) in enumerate(CODE):
        d.text((50,92+k*50),str(k+1),font=F(MO,30),fill=(70,80,105)); s and d.text((110,92+k*50),s,font=F(MO,32),fill=q)
    if t*2%2<1: d.rectangle((110,92+8*50,126,126+8*50),fill=(220,225,240))
    d.rounded_rectangle((760,100,1230,470),26,fill=(28,46,44),outline=(80,210,130),width=5); d.ellipse((925,135,1065,275),fill=(60,190,110)); d.line([(958,208),(988,238),(1036,176)],fill="white",width=16,joint="curve")
    c(d,995,325,"SẴN SÀNG",F(XB,54),(235,255,240)); c(d,995,400,"DEPLOY",F(XB,66),(120,240,160)); d.rectangle((0,660,W,H),fill=(40,90,200)); d.text((40,670),"main  |  0 lỗi  |  0 cảnh báo  |  Thứ Sáu 16:59",font=F(MD,28),fill="white"); return i
rn=random.Random(4); CF=[(rn.uniform(0,W),rn.uniform(-500,0),rn.uniform(260,520),rn.uniform(0,6),rn.choice([(255,90,90),(255,205,70),(90,200,255),(160,110,255),(110,230,140)])) for _ in range(120)]
def deploy(t):
    if t<1.75:
        i,d=new(); u=min(1,(t/1.6)); u=u*.62/.5 if u<.5 else (.62+.37*((u-.5)/.5)**.5 if t<1.6 else 1); u=min(1,u); c(d,W/2,110,"ĐANG DEPLOY LÊN PRODUCTION…",F(XB,58),(230,235,250)); d.rounded_rectangle((140,200,1140,290),45,fill=(40,48,70)); d.rounded_rectangle((140,200,140+max(90,1000*u),290),45,fill=(70,150,255)); c(d,W/2,385,f"{int(u*100)}%",F(XB,110),(255,255,255)); return i
    t-=1.75; i,d=new((14,92,56)); k=story.ease("back",min(1,t/.3)); r=105*k; d.ellipse((W/2-r,130-r,W/2+r,130+r),fill=(70,225,130)); d.line([(W/2+x*.78*k,130+y*.78*k) for x,y in((-62,4),(-16,50),(66,-46))],fill="white",width=max(1,int(27*k)),joint="curve"); c(d,W/2,330,"THÀNH CÔNG!",F(XB,max(8,int(128*k))),(255,255,255)); c(d,W/2,450,"Cuối tuần vui vẻ :D",F(BD,52),(180,255,210))
    for x,y,v,a,q in CF:
        yy=y+v*t*1.3; xx=x+30*math.sin(a+t*4); w=12*abs(math.cos(a+t*7))+3; d.rectangle((xx-w,yy-9,xx+w,yy+9),fill=q)
    return i
def bugs(n,t,title="PHÁT HIỆN BUG"):
    b=int(18*math.sin(t*9)); i,d=new((118+b,10,16)); 
    for y in range(0,H,8): d.line([(0,y),(W,y)],fill=(96+b,6,12),width=2)
    c(d,W/2,120,title,F(XB,76),(255,220,210)); sz=330 if n<100 else 300; c(d,W/2,350,str(n),F(XB,sz),(255,255,255)); c(d,W/2,590,"BUG",F(XB,130),(255,205,70)); return i
def glitch(i,a,r):
    o=i.copy()
    for _ in range(int(14*a)): y=r.randrange(0,H-60); h=r.randrange(8,60); o.paste(i.crop((0,y,W,y+h)),(r.randrange(-160,160),y))
    R,G,B=o.split(); R=R.transform(R.size,Image.AFFINE,(1,0,10*a,0,1,0)); B=B.transform(B.size,Image.AFFINE,(1,0,-10*a,0,1,0)); return Image.merge("RGB",(R,G,B))
STEP=[(.6,2),(1.0,5),(1.4,9),(1.75,17),(2.05,31),(2.3,54),(2.5,79),(2.7,103),(2.85,127)]
def av(d,x,y,boss):
    d.ellipse((x-46,y-46,x+46,y+46),fill=(225,60,60) if boss else (250,200,60)); k="white" if boss else (40,30,20)
    if boss: d.line([(x-28,y-22),(x-7,y-10)],fill=k,width=7); d.line([(x+28,y-22),(x+7,y-10)],fill=k,width=7); d.ellipse((x-22,y-8,x-10,y+6),fill=k); d.ellipse((x+10,y-8,x+22,y+6),fill=k); d.arc((x-18,y+10,x+18,y+38),180,360,fill=k,width=6)
    else: d.ellipse((x-24,y-16,x-8,y+4),fill=k); d.ellipse((x+8,y-16,x+24,y+4),fill=k); d.ellipse((x-9,y+12,x+9,y+26),fill=k)
def chat(t):
    i,d=new((236,239,245)); d.rectangle((0,0,W,92),fill=(44,54,92)); av(d,70,46,True); d.text((135,20),"SẾP",font=F(XB,42),fill="white"); d.text((245,30),"đang rất online",font=F(MD,28),fill=(255,170,170))
    M=[(.35,1,["Web sập rồi!!!"]),(1.75,0,["Dạ… trên máy em","vẫn chạy mà sếp"]),(3.35,1,["Vậy gửi luôn MÁY EM","cho khách hàng!!!"])]; y=122
    for t0,boss,ls in M:
        h=46+64*len(ls)
        if t>=t0:
            k=story.ease("back",min(1,(t-t0)/.22)); w=max(F(BD,54).getlength(s) for s in ls)+80; dy=(1-k)*50
            if boss: av(d,80,y+h-50,1); d.rounded_rectangle((150,y+dy,150+w,y+h+dy),34,fill=(255,255,255)); [d.text((190,y+16+64*j+dy),s,font=F(BD,54),fill=(200,25,30)) for j,s in enumerate(ls)]
            else: av(d,W-80,y+h-50,0); d.rounded_rectangle((W-150-w,y+dy,W-150,y+h+dy),34,fill=(60,130,250)); [d.text((W-110-w,y+16+64*j+dy),s,font=F(BD,54),fill="white") for j,s in enumerate(ls)]
        elif t>t0-.75:
            x=190 if boss else W-300; d.rounded_rectangle((x-40,y+20,x+130,y+90),34,fill=(214,219,230)); [d.ellipse((x+q*40-9,y+46-6*math.sin(t*9-q),x+q*40+9,y+64-6*math.sin(t*9-q)),fill=(120,130,150)) for q in range(3)]
        y+=h+26
    return i
def ship(t):
    i,d=new((22,58,120)); c(d,W/2,130,"ĐANG GIAO MÁY CHO KHÁCH",F(XB,66),"white"); d.rounded_rectangle((140,500,1140,540),20,fill=(60,100,170)); x=160+150*t; d.rounded_rectangle((140,500,min(1140,x+60),540),20,fill=(255,205,70))
    y=300+4*math.sin(t*14); d.rounded_rectangle((x-40,y,x+130,y+120),10,fill=(245,245,250)); d.rounded_rectangle((x+136,y+36,x+215,y+120),14,fill=(240,90,70)); d.rectangle((x+172,y+50,x+205,y+80),fill=(190,225,255)); [(d.ellipse((x+q-26,y+98,x+q+26,y+150),fill=(20,24,40)),d.ellipse((x+q-10,y+114,x+q+10,y+134),fill=(180,190,210))) for q in(8,168)]
    c(d,x+45,y+60,"BUG",F(XB,54),(210,40,40)); c(d,W/2,625,"Trạng thái: vẫn chạy (trên máy em)",F(BD,46),(190,215,255)); return i
def frame(name,t):
    n=name[:2]; r=random.Random(int(t*24))
    if n<"07": return ide(t)
    if n=="07": return ide(t) if t<.14 else deploy(0)
    if n=="08": return deploy(t)
    if n=="09": return deploy(9) if t<2.6 else (glitch(bugs(1,t) if r.random()<.55 else deploy(9),1,r) if t<2.95 else bugs(1,t))
    if n=="10": return bugs(1,t)
    if n=="11":
        v=1; last=-9
        for a,b in STEP:
            if t>=a: v,last=b,a
        im=bugs(v,t,"ĐANG SỬA BUG…" if t<3 else "ĐÃ SỬA XONG (?)"); return glitch(im,.6,r) if 0<=t-last<.09 else im
    if n in("12","13","14"): im=bugs(127,t,"!!! CỨU !!!" if n!="12" else "ĐÃ SỬA XONG (?)"); return glitch(im,.5,r) if r.random()<.25 and n!="12" else im
    if n in("15",): return chat(t)
    if n=="16": return chat(99)
    return ship(t)
if __name__=="__main__":
    shots,n=story.build(); p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","24","-i","-","-c:v","libx264","-g","1","-bf","0","-crf","25","-pix_fmt","yuv420p",str(ROOT/"assets/screen.mp4")],stdin=subprocess.PIPE)
    for s in shots:
        for k in range(s.n): p.stdin.write(frame(s.name,(k//s.step*s.step)/24).tobytes())
    p.stdin.close(); p.wait(); print("screen.mp4",n,"khung")
