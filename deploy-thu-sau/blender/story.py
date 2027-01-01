"""KỊCH BẢN hoạt hình câm: danh sách cảnh + khoá chuyển động (không phụ thuộc bpy).
Mỗi cảnh: (tên, số giây, nhịp vẽ 1|2, hàm diễn). Thời gian trong hàm diễn tính theo giây của cảnh.
Kênh vịt: x y z rz rx sq | hx(+cúi) hy hz(đầu) | jaw lid(-75 mở..55 nhắm) gx gz(+nhìn xuống) pup | brow browr | wl wr wp | prop"""
import math
FPS = 24
DUCK0 = dict(x=0,y=0,z=.035,rz=0,rx=0,sq=1,hx=0,hy=0,hz=0,jaw=0,lid=-75,gx=0,gz=0,pup=1,brow=0,browr=0,wl=0,wr=0,wp=0,prop=0,show=1)
def ease(k,u):
    if k=="lin": return u
    if k=="hold": return 0 if u<1 else 1
    if k=="in": return u*u
    if k=="out": return 1-(1-u)**3
    if k=="back": c=1.9; return 1+(c+1)*(u-1)**3+c*(u-1)**2
    if k=="bounce":
        if u<.55: return (u/.55)**2
        if u<.82: v=(u-.685)/.135; return .86+.14*v*v
        v=(u-.91)/.09; return .96+.04*v*v
    return u*u*(3-2*u)
class Shot:
    def __init__(s,name,dur,step,state): s.name,s.dur,s.step=name,dur,step; s.keys={}; s.layers={}; s.state=state; s.sfx=[]; s.noblink=set()
    def set(s,who,/,**kw):
        for c,v in kw.items(): s.keys[(who,c)]=[(0.,v,"io")]
    def k(s,who,t,d=.25,e="io",/,**kw):
        """Từ thời điểm t, trong d giây, chuyển tới các giá trị mới."""
        for c,v in kw.items():
            L=s.keys.setdefault((who,c),[(0.,s.state[(who,c)],"io")]); cur=s.raw(who,c,t); L[:]=[q for q in L if q[0]<t-1e-6] or [(0.,cur,"io")]; L+= [(t,cur,"io"),(t+d,v,e)] if t>L[-1][0] else [(t+d,v,e)]
    def layer(s,who,c,f): s.layers.setdefault((who,c),[]).append(f)
    def raw(s,who,c,t):
        L=s.keys.get((who,c)); 
        if not L: return s.state[(who,c)]
        if t<=L[0][0]: return L[0][1]
        for a,b in zip(L,L[1:]):
            if t<=b[0]: return a[1]+(b[1]-a[1])*ease(b[2],(t-a[0])/max(1e-6,b[0]-a[0]))
        return L[-1][1]
    def val(s,who,c,t): return s.raw(who,c,t)+sum(f(t) for f in s.layers.get((who,c),[]))
    def fx(s,t,n,g=1.): s.sfx.append((t,n,g))
    def hop(s,w,t,d,h,snd="hop",land=.80,**to):
        s.k(w,t-.10,.09,sq=.82); s.k(w,t,.06,sq=1.16); s.k(w,t+.08,d-.08,sq=1.03)
        if to: s.k(w,t,d,"lin",**to)
        s.layer(w,"z",lambda q:4*h*((q-t)/d)*(1-(q-t)/d) if t<q<t+d else 0)
        s.k(w,t+d,.06,"out",sq=land); s.k(w,t+d+.06,.20,"back",sq=1); s.k(w,t,d*.5,wl=45,wr=45); s.k(w,t+d*.5,d*.6,wl=0,wr=0)
        if snd: s.fx(t,snd)
    def osc(s,w,c,a,b,amp,hz,ph=0): s.layer(w,c,lambda q:amp*math.sin(2*math.pi*hz*(q-a)+ph)*min(1,(q-a)/.08,(b-q)/.08) if a<q<b else 0)
    def look(s,w,t,d=.18,e="out",/,**kw): s.k(w,t,d,e,**kw)
J,S_,C,W,B,P,X,H="J","S","cam","world","btn","phone","box","hero"
DUO=dict(x=0,y=-6.6,z=1.95,tx=0,ty=.2,tz=1.25,lens=42,f=8)

def s01(s): # toàn cảnh, tên phim
    s.set(C,x=.9,y=-13.2,z=4.5,tx=.0,ty=.6,tz=2.0,lens=40,f=11); s.k(C,0,s.dur,"io",x=.1,y=-10.4,z=3.1,tz=1.95)
    s.set(S_,x=2.05,y=.35,rz=18,lid=18,brow=-.02,hx=6); s.osc(S_,"hx",0,3.6,7,.45); s.layer(S_,"sq",lambda t:.012*math.sin(t*3))
    s.set(J,x=-8,y=-.2,rz=90); s.set(W,clk=0); s.k(W,1.5,.01,"hold",clk=1); s.fx(1.5,"tick",1.0)
    for i,(t,x) in enumerate(((2.05,-5.9),(2.50,-4.2),(2.95,-3.1))): s.hop(J,t,.36,.55,x=x)
    s.set(J,prop=0); s.k(J,2,1.5,"lin",prop=900); s.fx(.25,"title",.9)
def s02(s): # fresher hớn hở, thấy nút
    s.set(C,**DUO); s.set(J,x=-2.9,y=.0,rz=40,hz=-10,jaw=14,brow=.03); s.hop(J,.12,.34,.5,x=-2.0); s.k(J,.5,.2,rz=10,hz=0)
    s.hop(J,.75,.26,.30,jaw=26); s.hop(J,1.12,.26,.30); s.fx(.80,"quackj"); s.fx(1.15,"quackj",.8); s.k(J,1.45,.15,jaw=8)
    s.look(J,1.75,.14,hz=42,rz=32,gx=22,gz=8,jaw=0); s.k(J,1.95,.12,"back",brow=.07,pup=1.28,jaw=20,sq=1.10); s.k(J,2.1,.3,sq=1); s.fx(1.95,"bling"); s.k("bang",1.95,.16,"back",sc=1); s.k("bang",2.75,.15,"in",sc=0)
    s.k(J,2.5,.5,rx=12,hx=-6,x=-1.85); s.layer(J,"prop",lambda t:max(0,t-1.9)**2*700); s.fx(2.0,"whirr",.6)
    s.set(S_,rz=14,lid=22,hx=8); s.k(S_,1.2,.5,hx=0); s.k(S_,2.45,.12,lid=-22); s.k(S_,2.75,.35,gx=-30,rz=-8,hz=-14); s.k(S_,3.0,.2,brow=.05,browr=-6); s.noblink|={J}
def s03(s): # senior lắc đầu, chỉ biển cấm
    s.set(C,x=1.15,y=-4.3,z=1.75,tx=2.2,ty=.1,tz=1.28,lens=50,f=8); s.set(S_,rz=-22,hz=-12,gx=-14,lid=-15,brow=-.01,browr=12)
    for i,a in enumerate((24,-30,20,-14)): s.k(S_,.15+i*.22,.2,hz=a)
    s.fx(.2,"no",.9); s.fx(.64,"no",.9); s.k(S_,1.1,.2,"back",wr=80,wp=10); s.fx(1.1,"whoosh",.6); s.k(S_,1.15,.22,hz=26,hx=-16,hy=-4,gx=20,gz=-20,lid=-40)
def s04(s): # biển cấm
    s.set(C,x=1.9,y=-2.6,z=3.5,tx=3.05,ty=2.3,tz=3.92,lens=62,f=7); s.fx(.05,"sting",.9)
def s05(s): # đèn xanh đèn đỏ
    s.set(C,x=0,y=-7.0,z=2.1,tx=.1,ty=.2,tz=1.25,lens=44,f=9); s.set(S_,rz=-10,hz=0,wl=0,wp=0,lid=-20,browr=6,brow=0,hx=0,gx=-10,gz=0); s.set(J,x=-2,rz=20,hx=18,hz=0,lid=-20,brow=.01,browr=-16,gz=10,gx=0,rx=0,pup=1,jaw=0)
    s.k(S_,.25,.4,rz=72,hz=6,lid=4); s.osc(S_,"hy",.8,1.9,5,1.6)
    s.look(J,.55,.15,hx=0,hz=40,rz=45,gx=10,gz=0,lid=-40,browr=10)
    s.hop(J,.95,.16,.10,"tip",x=-1.78); s.hop(J,1.32,.16,.10,"tip",x=-1.56); s.hop(J,1.69,.16,.10,"tip",x=-1.36)
    s.k(S_,1.98,.13,"back",rz=-48,hz=-8,lid=-45,gx=-8,browr=16,brow=-.01); s.fx(1.98,"whip"); s.k(J,2.02,.10,rz=8,hz=-48,hx=-22,gz=-18,gx=-16,lid=-60,browr=-8,jaw=12); s.fx(2.35,"whistle",.9); s.osc(J,"hy",2.4,3.5,5,1.4)
    s.k(S_,2.5,.4,lid=12,hx=8); s.k(S_,2.7,.3,hy=8); s.k(S_,3.35,.45,rz=72,hz=6,hx=0,hy=0,lid=4,browr=6)
    s.k(J,3.55,.25,gx=26); s.look(J,3.95,.14,hz=34,hx=4,rz=52,gx=12,gz=6,jaw=0,lid=-45,browr=14)
    s.k(J,4.3,.35,sq=.74,hx=10,lid=-50); s.osc(J,"rz",4.6,5.45,9,5.5); s.fx(4.65,"wiggle"); s.k(J,4.9,.4,pup=1.3,lid=-75)
    s.k(S_,5.2,.35,rz=-30,hz=-6); s.k(S_,5.5,.12,"back",lid=-75,brow=.06,browr=-8,pup=.75,jaw=24,sq=1.08); s.fx(5.5,"gasp"); s.noblink|={S_,J}
    s.k(J,5.50,.10,sq=1.25,hx=-20,wl=60,wr=60); s.k(J,5.58,.27,"lin",x=-.9,z=1.5); s.fx(5.52,"boing",1.)
def s06(s): # cú nhảy quay chậm
    s.set(C,x=-1.7,y=-6.3,z=.95,tx=.1,ty=0,tz=2.05,lens=35,f=8); s.k(C,0,s.dur,x=-.8,tx=.35,tz=1.9)
    s.set(J,x=-1.35,y=-.15,z=1.15,rz=35,sq=1.12,hx=-14,hz=0,jaw=26,lid=-75,pup=1.3,brow=.06,browr=0,gx=0,gz=12,wl=70,wr=70); s.k(J,0,2.15,"lin",x=0,rz=15); s.layer(J,"z",lambda t:4*.92*(t/2.15)*(1-t/2.15)+.05*t)
    s.osc(J,"wl",0,2.1,40,3.2); s.osc(J,"wr",0,2.1,40,3.2); s.osc(J,"hy",0,2.1,6,.9); s.layer(J,"prop",lambda t:t*520); s.k(J,1.3,.8,hx=16,gz=18)
    s.set(S_,rz=-52,hz=0,hx=-4,lid=-75,brow=.06,browr=-10,jaw=30,pup=.7,wl=95,wr=95,gz=-12,gx=0,sq=1); s.osc(S_,"wl",.1,2.3,22,2.2); s.osc(S_,"wr",.1,2.3,22,2.2); s.k(S_,.1,2,"lin",hx=-12); s.fx(0,"slowmo"); s.noblink|={J,S_}
def s07(s): # bấm!
    s.set(C,x=-.55,y=-4.3,z=1.7,tx=.1,ty=-.15,tz=1.50,lens=37,f=8); s.set(J,x=0,y=-.15,z=2.35,rz=0,sq=1.12,hx=10,hz=0,jaw=10,lid=-75,wl=80,wr=80,prop=0); s.k(J,0,.14,"in",z=1.20)
    s.k(J,.14,.08,"out",sq=.66,z=1.05,wl=10,wr=10,lid=45); s.k(B,.14,.06,"out",z=-.15); s.k(J,.24,.3,"back",sq=1); s.k(J,.5,.14,lid=-75,jaw=0); s.fx(.14,"slam"); s.fx(.16,"click"); s.noblink|={J}
def s08(s): # thành công!
    s.set(C,x=0,y=-6.6,z=3.15,tx=0,ty=2.0,tz=2.2,lens=41,f=9); s.set(J,x=0,y=-.15,z=1.05,rz=178,hx=-16,hz=0,jaw=0,wl=0,wr=0,sq=1,lid=-75,gz=0,pup=1,brow=.02); s.set(S_,x=2.35,rz=-140,hz=-10,hx=-12,jaw=0,brow=0,browr=0,pup=1,wl=0,wr=0,lid=-45)
    s.fx(.1,"progress"); s.fx(1.75,"success"); s.k("conf",1.75,2.6,"lin",t=2.6)
    s.k(J,1.85,.28,rz=360,hx=0,jaw=28,brow=.05); s.hop(J,2.1,.3,.42,"quackj",wl=60); s.k(J,2.45,.55,"lin",rz=720); s.hop(J,2.55,.32,.5,"quackj"); s.hop(J,3.05,.3,.4,"quackj"); s.layer(J,"prop",lambda t:max(0,t-1.8)*1100)
    s.k(S_,2.3,.5,rz=-42,hz=-6,hx=0,lid=6); s.k(S_,2.9,.3,hy=-5)
    s.set(W,monr=.4,mong=.6,monb=1,mon=60); s.k(W,1.75,.1,monr=.3,mong=1,monb=.45,mon=90)
def s09(s): # bọ ló đầu
    s.set(C,x=-.5,y=-1.9,z=4.35,tx=0,ty=2.5,tz=4.42,lens=46,f=7); s.set(H,x=.1,y=3.2,z=3.75,rz=0,ry=0,rx=-10,show=1); s.k(H,.35,.35,"out",z=4.40); s.fx(.35,"pop")
    s.k(H,.85,.12,rz=30); s.fx(.85,"tip"); s.k(H,1.2,.12,rz=-30); s.fx(1.2,"tip"); s.k(H,1.5,.1,rz=0); s.k(H,1.65,.28,"back",z=4.565,y=2.45,rx=0); s.fx(1.65,"boingb"); s.osc(H,"ry",2.1,3.2,14,3.2); s.osc(H,"rz",2.1,3.2,10,1.6); s.fx(2.12,"hello")
    s.set(W,monr=.3,mong=1,monb=.45); s.k(W,2.9,.05,monr=1,mong=.08,monb=.05,alarm=60)
def s10(s): # phản ứng
    s.set(C,**{**DUO,"y":-5.9,"x":.9,"tx":1.05,"tz":1.55,"lens":42}); s.set(J,x=0,y=-.15,z=1.05,rz=18,hz=0,jaw=24,lid=-40,hx=0,brow=.05,wl=0,wr=0,prop=0); s.set(S_,x=2.05,rz=-24,hz=-4,hx=0,hy=0,lid=6,browr=10)
    s.look(J,.18,.1,hx=-18,pup=.62,lid=-75,brow=.08); s.fx(.18,"uhoh"); s.k(J,.5,.5,jaw=30); s.k(S_,.55,.45,lid=50,hx=20,brow=-.02); s.fx(.6,"sigh"); s.k(J,1.2,.2,hz=35,hx=-4); s.noblink|={J,S_}
def s11(s): # gõ lia lịa, bug tăng
    s.set(C,x=0,y=-8.0,z=2.55,tx=0,ty=0,tz=1.58,lens=36,f=10); s.set(J,x=-.05,y=-1.45,z=.05,rz=0,hz=0,hx=6,jaw=0,lid=-35,browr=16,brow=-.01,pup=1,wl=12,wr=12,rx=0); s.set(S_,x=2.35,y=.35,rz=-35,hz=0,hx=0,lid=6,hy=0); s.set(H,x=.1,y=2.45,z=4.565,rz=0,ry=0,rx=0)
    def peck(t):
        if not .25<t<2.95: return 0
        return max(0,math.sin(2*math.pi*(4.0+.55*t)*(t-.25)))
    s.layer(J,"rx",lambda t:30*peck(t)); s.layer(J,"hx",lambda t:26*peck(t)); s.layer(J,"x",lambda t:.45*math.sin(t*3.1) if t<2.95 else .45*math.sin(2.95*3.1)); s.layer(J,"prop",lambda t:min(t,3)*900); s.fx(.25,"typing"); s.osc(H,"z",.3,4.2,.05,2.5); s.osc(H,"ry",.3,4.2,8,1.25)
    s.k(J,3.0,.2,"back",hx=-8,lid=10,jaw=16,brow=.05,browr=-6,wl=40,wr=40); s.fx(3.05,"quackj",.8); s.k(S_,2.2,.5,hz=40,hx=-16,lid=-30); s.k(S_,3.1,.3,rz=-10,hz=10,hx=0,lid=-10); s.k(S_,3.5,.14,"back",lid=-75,brow=.06)
    s.k(J,3.6,.35,hz=75,rz=45,lid=-40,jaw=6,wl=0,wr=0); s.set(W,mon=80); 
    for t in (.6,1.0,1.4,1.75,2.05,2.3,2.5,2.7,2.85): s.fx(t,"blip",.8)
def s12(s): # một con rơi trúng mũ, ngước lên
    s.set(C,x=-.9,y=-5.2,z=1.3,tx=-.25,ty=-1.3,tz=1.12,lens=50,f=7); s.set(J,x=-.3,y=-1.3,z=.05,rz=14,hz=8,hx=0,jaw=4,lid=-45,brow=0,browr=0,pup=1,gx=0,gz=0,rx=0,prop=0)
    s.set("b0",x=-.28,y=-1.52,z=5,rx=0,rz=20,on=1); s.k("b0",.25,.17,"in",z=1.50); s.fx(.42,"tok"); s.k(J,.42,.06,sq=.84,lid=40); s.k(J,.5,.25,"back",sq=1); s.k(J,.62,.1,lid=-60); s.layer("b0","z",lambda t:max(0,.35*math.sin((t-.42)*9)) if .42<t<.42+math.pi/9 else 0); s.layer("b0","x",lambda t:-max(0,t-.42)*1.6); s.layer("b0","rx",lambda t:max(0,t-.42)*420); s.layer("b0","z",lambda t:-max(0,t-.77)**2*14)
    s.k(J,1.0,.6,hx=-20,gz=-13,hz=-4,lid=-75,brow=.06); s.k(J,1.6,.12,pup=.55,jaw=18); s.k(J,1.7,.1,"back",brow=.10); s.k(W,1.05,.8,key=70,sun=.8,amb=.16,alarm=160); s.fx(1.05,"rumble"); s.fx(1.68,"gulp"); s.noblink|={J}
def s13(s): # mưa bọ
    s.set(C,x=.3,y=-11.2,z=4.3,tx=0,ty=-.2,tz=1.75,lens=42,f=11); s.k(C,0,s.dur,"io",y=-9.9,z=3.6,tz=1.72); s.set(J,x=-1.95,y=-.3,z=.035,rz=10,hx=-12,hz=0,jaw=30,lid=-75,pup=.55,brow=.09,gz=0,sq=1); s.set(S_,x=2.05,y=.35,rz=-12,hz=0,hx=0,lid=4,brow=0,browr=0,jaw=0,gx=0,gz=0)
    s.osc(J,"hz",.1,4.6,38,2.1); s.osc(J,"wl",.1,4.6,55,5); s.osc(J,"wr",.1,4.6,55,5,1.5); s.set(J,wl=55,wr=55); s.layer(J,"z",lambda t:.20*abs(math.sin(t*9)) if t<4.4 else 0); s.layer(J,"prop",lambda t:t*1300)
    s.k(S_,2.6,.25,hz=-18,gx=-16); s.k(S_,3.5,.3,hz=0,gx=0); s.k(S_,3.9,.25,lid=30); s.k("sim",0,s.dur,"lin",t=s.dur); s.fx(0,"rain",1.); s.fx(0,"alarm",1.)
    for t in(.4,1.1,1.8,2.6): s.fx(t,"quackp")
    s.set(W,key=70,sun=.8,amb=.16); s.layer(W,"alarm",lambda t:330*(.5+.5*math.sin(t*2*math.pi*1.35))); s.noblink|={S_}; s.layer(C,"shake",lambda t:.03*max(0,1-abs(t-2.2)/2.6))
def s14(s): # sếp gọi
    s.set(C,x=-2.75,y=-3.7,z=2.9,tx=-3.28,ty=-1.30,tz=.1,lens=46,f=18); s.fx(.05,"ring"); s.fx(1.15,"ring"); s.set("sim",t=9); s.set(W,key=130,sun=2,amb=.25,alarm=70)
    for a,b in((.08,.85),(1.18,1.95)): s.osc(P,"x",a,b,.035,10.5); s.osc(P,"rz",a,b,3.2,8.3)
def s15(s): # chat trên màn hình
    s.set(C,x=0,y=-6.3,z=2.75,tx=0,ty=2.4,tz=2.45,lens=42,f=9); s.set(J,x=-1.95,y=-.3,z=.035,rz=150,hx=-16,hz=0,jaw=0,wl=0,wr=0,lid=-60,pup=1,brow=0,prop=0); s.set(S_,x=2.05,y=.35,rz=-155,hx=-12,hz=0,lid=-30); s.set(W,monr=.7,mong=.8,monb=1,mon=75,alarm=40,key=190,sun=3,amb=.3)
    s.fx(.35,"msgin"); s.fx(1.75,"msgout"); s.fx(3.35,"msgin"); s.k(J,.45,.08,sq=.88); s.k(J,.55,.2,"back",sq=1); s.k(J,1.75,.2,hy=14); s.k(J,2.7,.3,hy=0); s.k(J,3.95,.35,hz=-62,hx=0); s.k(S_,4.05,.45,hz=62,hx=0)
def s16(s): # hai đứa nhìn nhau
    s.set(C,**{**DUO,"y":-6.3,"z":1.95,"tz":1.15}); s.set(J,rz=12,hz=34,hx=-6,hy=0,jaw=14,lid=-45,gx=16,brow=.03,pup=1); s.set(S_,rz=-14,hz=-30,hx=4,lid=-20,gx=-16,brow=0,browr=0); s.set(W,key=230,sun=4,amb=.33,alarm=15)
    s.k(J,.7,.5,jaw=0,lid=-65,brow=.07,browr=-14,pup=.7); s.fx(.75,"gulp"); s.k(S_,1.0,.35,brow=.07,browr=-6,lid=-8); s.k(S_,1.5,.35,hz=6,gx=0,jaw=10); s.fx(1.5,"evil"); s.k(J,1.75,.15,sq=.9,hx=6); s.noblink|={J,S_}
def s17(s): # đóng thùng
    s.set(C,x=-.28,y=-7.9,z=2.1,tx=-.36,ty=-.4,tz=1.28,lens=44,f=10); s.set(X,show=1); s.set(B,show=0); s.set("sim",t=-1); s.set(H,show=0,x=-2.48,y=-1.36,z=.5,rz=0); s.set(W,key=300,sun=5,amb=.35,alarm=0,mon=55,monr=.5,mong=.7,monb=1)
    s.set(J,x=-1.86,y=-.62,z=.80,rz=6,hx=0,hz=0,hy=0,jaw=0,lid=-45,pup=1,gx=0,brow=.05,browr=-16,sq=1); s.set(S_,x=1.45,y=-.55,rz=-8,hz=0,hx=0,lid=0,brow=0,browr=0,jaw=0,gx=0,sq=1)
    s.k(J,.35,.2,hz=-38,gx=-10); s.fx(.36,"tip"); s.k(J,.95,.2,hz=36,gx=10); s.fx(.96,"tip"); s.k(J,1.45,.2,hz=46,jaw=22,lid=-70); s.fx(1.5,"quackq"); s.layer(J,"prop",lambda t:t*60)
    s.k(S_,1.75,.35,hz=-28,lid=-10); s.k(S_,2.3,.25,hz=0,hx=-3); s.set("shade",show=1,z=3.2); s.k("shade",2.5,.55,"bounce",z=0); s.fx(2.8,"deal"); s.k(S_,2.82,.07,sq=.93); s.k(S_,2.9,.25,"back",sq=1); s.k(S_,3.1,.3,hx=-9,brow=.03); s.k(S_,3.5,.25,hx=6); s.k(S_,3.8,.25,hx=-4)
    s.k(J,2.9,.3,jaw=10,lid=-75); s.k(H,3.85,.02,"hold",show=1); s.k(H,3.9,.3,"back",z=1.34); s.fx(3.9,"pop"); s.osc(H,"ry",4.3,5.3,13,3); s.fx(4.3,"hello"); s.look(J,4.35,.16,hz=-34,hx=8,gx=-12); s.k(J,4.65,.1,"back",brow=.11,pup=.5,jaw=30,sq=1.08); s.fx(4.65,"quackp"); s.fx(5.35,"iris")
SHOTS=[("01_mo_dau",3.5,1,s01),("02_thay_nut",3.5,1,s02),("03_lac_dau",2.0,2,s03),("04_bien_cam",1.4,2,s04),("05_len_len",5.85,2,s05),("06_cu_nhay",2.3,1,s06),("07_bam",.9,1,s07),("08_thanh_cong",3.9,1,s08),("09_bo",3.5,2,s09),("10_phan_ung",1.7,2,s10),("11_go_phim",4.2,1,s11),("12_nguoc_len",2.1,2,s12),("13_mua_bo",4.9,1,s13),("14_sep_goi",2.1,1,s14),("15_chat",5.0,2,s15),("16_nhin_nhau",2.4,2,s16),("17_dong_thung",6.2,2,s17)]
END=3.2   # thẻ kết (giây)
def build():
    st={}
    for d in(J,S_): st.update({(d,c):v for c,v in DUCK0.items()})
    for w,kv in {C:dict(x=0,y=-10,z=3,tx=0,ty=0,tz=1,lens=40,f=8,shake=0),W:dict(clk=1,key=300,sun=5,amb=.35,alarm=0,mon=55,monr=.55,mong=.75,monb=1),B:dict(z=0,show=1),P:dict(x=0,rz=0),X:dict(show=0),H:dict(x=0,y=2.45,z=-30,rx=0,ry=0,rz=0,show=0),"shade":dict(show=0,z=0),"bang":dict(sc=0),"conf":dict(t=-1),"sim":dict(t=-1),"b0":dict(x=0,y=0,z=-40,rx=0,rz=0,on=0)}.items(): st.update({(w,c):v for c,v in kv.items()})
    out=[]; f=1
    for n,d,step,fn in SHOTS:
        s=Shot(n,d,step,dict(st)); fn(s); s.f0=f; s.n=round(d*FPS); f+=s.n
        for key in s.keys: st[key]=s.raw(*key,d)
        # kênh tạm chỉ sống trong một cảnh
        for kk,v in((("bang","sc"),0),(("conf","t"),-1),(("b0","on"),0),((C,"shake"),0)): st[kk]=v
        out.append(s)
    return out, f-1
if __name__=="__main__":
    sh,n=build(); print(n,"khung |",round(n/FPS+END,1),"giây | cần render",sum(-(-s.n//s.step) for s in sh))
