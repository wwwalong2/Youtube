"""Vẽ nội dung màn hình máy tính theo từng khung hình -> assets/screen.mp4"""
import sys, math, random, subprocess, pathlib; sys.path.insert(0,str(pathlib.Path(__file__).parent)); import story
from PIL import Image, ImageDraw, ImageFont
ROOT=pathlib.Path(__file__).resolve().parent.parent; W,H=1280,720
def F(n,s,c={}): return c.setdefault((n,s),ImageFont.truetype(str(ROOT/"assets/fonts"/n),s))
XB,BD,MD,MO="BeVietnamPro-ExtraBold.ttf","BeVietnamPro-Bold.ttf","BeVietnamPro-Medium.ttf","JetBrainsMono.ttf"; BG=(16,20,32)
def new(bg=BG): i=Image.new("RGB",(W,H),bg); return i,ImageDraw.Draw(i)
def c(d,x,y,t,f,col): d.text((x,y),t,font=f,fill=col,anchor="mm")
def ide(t):
    i,d=new((14,24,44)); d.rectangle((0,0,W,70),fill=(24,58,120)); d.text((34,35),"GIÁM SÁT MẠNG CÔNG TY",font=F(XB,36),fill="white",anchor="lm"); d.text((W-34,35),"Thứ Sáu 16:59",font=F(BD,30),fill=(180,205,255),anchor="rm")
    d.rounded_rectangle((34,104,770,500),22,fill=(20,36,66)); d.text((64,128),"Băng thông",font=F(BD,34),fill=(150,180,230))
    for g in range(4): d.line([(64,215+g*70),(740,215+g*70)],fill=(36,58,98),width=2)
    P=[(64+x*13.5,365-70*math.sin((x+t*6)*.33)-28*math.sin((x+t*6)*.91+1)) for x in range(51)]; d.polygon(P+[(739,480),(64,480)],fill=(24,84,110)); d.line(P,fill=(70,220,240),width=8,joint="curve")
    for k,(a,b) in enumerate((("Ping","1 ms"),("Tốc độ","1 Gbps"),("Thiết bị","127"))): x=34+k*250; d.rounded_rectangle((x,528,x+236,690),20,fill=(20,36,66)); d.text((x+118,566),a,font=F(MD,32),fill=(150,180,230),anchor="mm"); d.text((x+118,634),b,font=F(XB,50),fill="white",anchor="mm")
    d.rounded_rectangle((806,104,1246,690),30,fill=(18,62,50),outline=(80,220,140),width=7); d.ellipse((936,150,1116,330),fill=(60,200,115)); d.line([(980,242),(1016,280),(1078,200)],fill="white",width=22,joint="curve"); c(d,1026,420,"MẠNG",F(XB,92),(235,255,240)); c(d,1026,530,"ỔN ĐỊNH",F(XB,84),(120,245,165)); c(d,1026,630,"(đừng đụng vào)",F(MD,40),(150,210,180)); return i
rn=random.Random(4); CF=[(rn.uniform(0,W),rn.uniform(-500,0),rn.uniform(260,520),rn.uniform(0,6),rn.choice([(255,90,90),(255,205,70),(90,200,255),(160,110,255),(110,230,140)])) for _ in range(120)]
def deploy(t):
    if t<1.75:
        i,d=new(); u=min(1,(t/1.6)); u=u*.62/.5 if u<.5 else (.62+.37*((u-.5)/.5)**.5 if t<1.6 else 1); u=min(1,u); c(d,W/2,110,"PHÁT HIỆN DÂY MỚI, ĐANG KẾT NỐI…",F(XB,54),(230,235,250)); d.rounded_rectangle((140,200,1140,290),45,fill=(40,48,70)); d.rounded_rectangle((140,200,140+max(90,1000*u),290),45,fill=(70,150,255)); c(d,W/2,385,f"{int(u*100)}%",F(XB,110),(255,255,255)); return i
    t-=1.75; i,d=new((14,92,56)); k=story.ease("back",min(1,t/.3)); r=105*k; d.ellipse((W/2-r,130-r,W/2+r,130+r),fill=(70,225,130)); d.line([(W/2+x*.78*k,130+y*.78*k) for x,y in((-62,4),(-16,50),(66,-46))],fill="white",width=max(1,int(27*k)),joint="curve"); c(d,W/2,325,"NHANH GẤP ĐÔI!",F(XB,max(8,int(118*k))),(255,255,255)); c(d,W/2,450,"(chắc vậy)",F(BD,52),(180,255,210))
    for x,y,v,a,q in CF:
        yy=y+v*t*1.3; xx=x+30*math.sin(a+t*4); w=12*abs(math.cos(a+t*7))+3; d.rectangle((xx-w,yy-9,xx+w,yy+9),fill=q)
    return i
def bugs(n,t,title="GÓI TIN LẠ"):
    b=int(18*math.sin(t*9)); i,d=new((118+b,10,16)); 
    for y in range(0,H,8): d.line([(0,y),(W,y)],fill=(96+b,6,12),width=2)
    c(d,W/2,120,title,F(XB,76),(255,220,210)); sz=330 if n<100 else 300; c(d,W/2,350,str(n),F(XB,sz),(255,255,255)); c(d,W/2,590,"GÓI TIN",F(XB,116),(255,205,70)); return i
def glitch(i,a,r):
    o=i.copy()
    for _ in range(int(14*a)): y=r.randrange(0,H-60); h=r.randrange(8,60); o.paste(i.crop((0,y,W,y+h)),(r.randrange(-160,160),y))
    R,G,B=o.split(); R=R.transform(R.size,Image.AFFINE,(1,0,10*a,0,1,0)); B=B.transform(B.size,Image.AFFINE,(1,0,-10*a,0,1,0)); return Image.merge("RGB",(R,G,B))
STEP=[(.6,2),(1.0,4),(1.4,8),(1.8,16),(2.15,32),(2.5,64),(2.8,127)]
def av(d,x,y,boss):
    d.ellipse((x-46,y-46,x+46,y+46),fill=(225,60,60) if boss else (250,200,60)); k="white" if boss else (40,30,20)
    if boss: d.line([(x-28,y-22),(x-7,y-10)],fill=k,width=7); d.line([(x+28,y-22),(x+7,y-10)],fill=k,width=7); d.ellipse((x-22,y-8,x-10,y+6),fill=k); d.ellipse((x+10,y-8,x+22,y+6),fill=k); d.arc((x-18,y+10,x+18,y+38),180,360,fill=k,width=6)
    else: d.ellipse((x-24,y-16,x-8,y+4),fill=k); d.ellipse((x+8,y-16,x+24,y+4),fill=k); d.ellipse((x-9,y+12,x+9,y+26),fill=k)
def chat(t):
    i,d=new((236,239,245)); d.rectangle((0,0,W,92),fill=(44,54,92)); av(d,70,46,True); d.text((135,20),"SẾP",font=F(XB,42),fill="white"); d.text((245,30),"nhắn bằng 4G",font=F(MD,28),fill=(255,170,170))
    M=[(.35,1,["Cả công ty mất mạng!!!"]),(1.75,0,["Dạ… sếp thử tắt đi","bật lại chưa ạ?"]),(3.45,1,["CẬU thử tắt đi","bật lại cho tôi!!!"])]; y=122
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
def off(): i,d=new((2,2,3)); return i
def boot(t):
    if t<.5: i,d=new((6,10,18)); c(d,W/2,310,"ĐANG BẬT LẠI",F(XB,84),"white"); [d.ellipse((W/2-90+k*80-16,430-16,W/2-90+k*80+16,430+16),fill=(90,220,150) if int(t*12)%3==k else (40,60,80)) for k in range(3)]; return i
    return ok(t-.5)
def ok(t):
    i,d=new((14,92,56)); k=story.ease("back",min(1,max(0,t)/.3)); r=120*k; d.ellipse((W/2-r,150-r,W/2+r,150+r),fill=(70,225,130)); d.line([(W/2+x*.9*k,150+y*.9*k) for x,y in((-62,4),(-16,50),(66,-46))],fill="white",width=max(1,int(30*k)),joint="curve"); c(d,W/2,375,"CÓ MẠNG RỒI!",F(XB,max(8,int(128*k))),"white"); c(d,W/2,505,"Cách sửa: tắt đi bật lại",F(BD,56),(190,255,215)); return i
def final(t):
    i,d=new((14,30,58)); d.rectangle((0,0,W,110),fill=(24,58,120)); c(d,W/2,55,"BÁO CÁO SỰ CỐ",F(XB,62),"white")
    for k,(a,b) in enumerate((("Nguyên nhân","1 con vịt"),("Cách sửa","Tắt đi bật lại"),("Quản lý dây","Hoàn tất"))):
        if t>.15+k*.3: y=205+k*120; d.ellipse((90,y-32,154,y+32),fill=(60,200,115)); d.line([(106,y),(118,y+13),(140,y-14)],fill="white",width=9,joint="curve"); d.text((190,y),a+":",font=F(MD,54),fill=(170,195,235),anchor="lm"); d.text((620,y),b,font=F(XB,60),fill=(255,215,90) if k==0 else "white",anchor="lm")
    return i
def frame(name,t):
    n=name[:2]; r=random.Random(int(t*24))
    if n<"07" and n!="18": return ide(t)
    if n=="07": return ide(t) if t<.19 else deploy(0)
    if n=="08": return deploy(t)
    if n=="09": return deploy(9) if t<2.5 else (glitch(bugs(1,t) if r.random()<.55 else deploy(9),1,r) if t<2.85 else bugs(1,t))
    if n=="10": return bugs(1,t)
    if n=="11":
        v=1; last=-9
        for a,b in STEP:
            if t>=a: v,last=b,a
        im=bugs(v,t,"ĐANG SỬA MẠNG…" if t<3 else "ĐÃ SỬA XONG (?)"); return glitch(im,.6,r) if 0<=t-last<.09 else im
    if n in("12","13","14"): im=bugs(127,t,"!!! LOOP MẠNG !!!" if n!="12" else "ĐÃ SỬA XONG (?)"); return glitch(im,.5,r) if r.random()<.25 and n!="12" else im
    if n=="15": return chat(t)
    if n=="16": return chat(99)
    if n=="17": return chat(99) if t<.98 else (off() if t<2.72 else boot(t-2.72))
    return final(t)
if __name__=="__main__":
    shots,n=story.build(); p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","24","-i","-","-c:v","libx264","-g","1","-bf","0","-crf","25","-pix_fmt","yuv420p",str(ROOT/"assets/screen.mp4")],stdin=subprocess.PIPE)
    for s in shots:
        for k in range(s.n): p.stdin.write(frame(s.name,(k//s.step*s.step)/24).tobytes())
    p.stdin.close(); p.wait(); print("screen.mp4",n,"khung")
