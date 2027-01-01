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
J,S_,C,W,P,H,N,PL,PW="J","S","cam","world","phone","hero","net","plug","pow"
DUO=dict(x=-.32,y=-7.95,z=2.15,tx=-.28,ty=.2,tz=1.28,lens=42,f=9)
SX=2.42   # chỗ đứng của Senior
def mm(a,b): return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def mv(a,v): return [sum(a[i][k]*v[k] for k in range(3)) for i in range(3)]
def rot(x,y,z):
    x,y,z=(math.radians(q) for q in(x,y,z)); cx,sx,cy,sy,cz,sz=math.cos(x),math.sin(x),math.cos(y),math.sin(y),math.cos(z),math.sin(z)
    return mm([[cz,-sz,0],[sz,cz,0],[0,0,1]],mm([[cy,0,sy],[0,1,0],[-sy,0,cy]],[[1,0,0],[0,cx,-sx],[0,sx,cx]]))
def grip(g,scale,p=(0,-.95,.245)):
    """Vị trí + ma trận xoay của vật đang ngậm ở mỏ; g(c) trả giá trị kênh c."""
    Rr=rot(g("rx"),0,g("rz")); Rh=rot(g("hx"),g("hy"),g("hz")); q=max(.3,g("sq")); w=q**-.5; h=mv(Rh,p); l=[h[0]*w,(h[1]-.28)*w,(h[2]+1.02)*q]; o=mv(Rr,[c*scale for c in l]); return [o[0]+g("x"),o[1]+g("y"),o[2]+g("z")], mm(Rr,Rh)
PICK=dict(x=-2.95,y=-.42,z=.035,rz=62,rx=34,hx=30,hy=0,hz=0,sq=1)   # tư thế cúi nhặt dây
_r,_=grip(PICK.get,.74); REST=dict(x=_r[0],y=_r[1],z=max(.10,_r[2]),rz=62,rx=0,hold=0,src=0)
INS=dict(x=-1.235,y=-.15,z=.88,rz=90,rx=0,hold=0,src=0)             # đã cắm vào cổng trống
JIN=dict(x=-2.15,y=-.15,z=.035,rz=90,rx=0,hx=7.5,hy=0,hz=0,sq=1)    # vịt đang cắm dây
def calm(s): s.set(N,m=0,ant=0,wav=1,shk=0)
def storm(s,a=1.): s.set(N,m=1,ant=0,wav=9*a,shk=a)

def s01(s): # toàn cảnh, tên phim
    s.set(C,x=1.0,y=-13.6,z=4.6,tx=.1,ty=.6,tz=2.0,lens=40,f=11); s.k(C,0,s.dur,"io",x=.1,y=-10.9,z=3.1,tz=1.95); calm(s); s.set(PL,**REST)
    s.set(S_,x=SX,y=.30,rz=18,lid=18,brow=-.02,hx=6); s.osc(S_,"hx",0,3.6,7,.45); s.layer(S_,"sq",lambda t:.012*math.sin(t*3))
    s.set(J,x=-8,y=-.42,rz=90); s.set(W,clk=0); s.k(W,1.5,.01,"hold",clk=1); s.fx(1.5,"tick"); s.fx(.25,"title",.9)
    for t,x in((2.05,-6.2),(2.50,-4.8),(2.95,-3.8)): s.hop(J,t,.36,.55,x=x)
    s.layer(J,"prop",lambda t:max(0,t-2)*600)
def s02(s): # thấy sợi dây thừa
    s.set(C,**DUO); calm(s); s.set(PL,**REST); s.set(J,x=-3.6,y=-.42,rz=40,hz=-10,jaw=14,brow=.03); s.hop(J,.12,.34,.5,x=-2.95); s.k(J,.5,.2,rz=10,hz=0)
    s.hop(J,.75,.26,.30,jaw=26); s.hop(J,1.12,.26,.30); s.fx(.80,"quackj"); s.fx(1.15,"quackj",.8); s.k(J,1.45,.15,jaw=8)
    s.look(J,1.72,.14,rz=45,hz=12,hx=16,gx=8,gz=10,jaw=0); s.k(J,1.95,.12,"back",brow=.07,pup=1.28,jaw=20,sq=1.10); s.k(J,2.1,.3,sq=1); s.fx(1.95,"bling"); s.k("bang",1.95,.16,"back",sc=1); s.k("bang",2.55,.15,"in",sc=0)
    s.look(J,2.45,.16,hz=42,hx=-4,gz=0,gx=14); s.fx(2.45,"tip"); s.look(J,2.95,.14,hz=8,hx=16,gz=10); s.fx(2.95,"tip"); s.look(J,3.3,.14,hz=42,hx=-4,gz=0,jaw=26); s.layer(J,"prop",lambda t:max(0,t-1.9)**2*700); s.fx(2.0,"whirr",.6)
    s.set(S_,rz=14,lid=22,hx=8); s.k(S_,1.2,.5,hx=0); s.k(S_,2.55,.12,lid=-22); s.k(S_,2.85,.35,gx=-30,rz=-8,hz=-14); s.k(S_,3.1,.2,brow=.05,browr=-6); s.noblink|={J}
def s02b(s): # cận: đầu dây thừa + cổng trống đang mời gọi
    s.set(C,x=-3.0,y=-3.9,z=2.5,tx=-1.62,ty=-.62,tz=.42,lens=47,f=12); calm(s); s.set(PL,**REST); s.set(J,x=-3.9,y=.2,rz=70,hx=10,hz=0,gx=0); s.fx(.1,"bling",.6)
def s03(s): # senior lắc đầu, chỉ biển cấm
    s.set(C,x=1.35,y=-4.4,z=1.75,tx=SX+.15,ty=.1,tz=1.28,lens=50,f=8); calm(s); s.set(S_,rz=-22,hz=-12,gx=-14,lid=-15,brow=-.01,browr=12)
    for i,a in enumerate((24,-30,20,-14)): s.k(S_,.15+i*.22,.2,hz=a)
    s.fx(.2,"no",.9); s.fx(.64,"no",.9); s.k(S_,1.1,.2,"back",wr=80,wp=10); s.fx(1.1,"whoosh",.6); s.k(S_,1.15,.22,hz=26,hx=-16,hy=-4,gx=20,gz=-20,lid=-40)
def s04(s): s.set(C,x=1.9,y=-2.6,z=3.5,tx=3.05,ty=2.3,tz=3.92,lens=62,f=7); s.fx(.05,"sting",.9)
def s05(s): # đèn xanh đèn đỏ: ngậm dây lẻn tới switch
    s.set(C,**DUO); calm(s); s.set(PL,**REST); s.set(S_,rz=-10,hz=0,wr=0,wl=0,wp=0,lid=-20,browr=6,brow=0,hx=0,hy=0,gx=-10,gz=0); s.set(J,x=-2.95,y=-.42,rz=20,hx=18,hz=0,lid=-20,brow=.01,browr=-16,gz=10,gx=0,rx=0,pup=1,jaw=0)
    s.k(S_,.2,.4,rz=72,hz=6,lid=4); s.osc(S_,"hy",.8,2.1,5,1.6)
    s.look(J,.45,.13,hx=0,hz=40,rz=45,gx=10,gz=0,lid=-40,browr=12); s.k(J,.75,.20,"io",rz=PICK["rz"],rx=PICK["rx"],hx=PICK["hx"],hz=0,gz=10); s.fx(.97,"snip"); s.k(PL,.97,.001,"hold",hold=1); s.k(J,1.10,.20,"back",rx=0,hx=-4,gz=0,rz=70,lid=-55)
    s.hop(J,1.42,.16,.10,"tip",x=-2.82,y=-.34); s.hop(J,1.78,.16,.10,"tip",x=-2.68,y=-.25); s.hop(J,2.12,.16,.10,"tip",x=-2.56,y=-.17)
    s.k(S_,2.36,.13,"back",rz=-48,hz=-8,lid=-45,gx=-8,browr=16,brow=-.01); s.fx(2.36,"whip"); s.k(J,2.40,.10,rz=14,hz=-42,hx=-20,gz=-12,gx=-12,lid=-60,browr=-8); s.fx(2.72,"whistle",.9); s.osc(J,"hy",2.75,3.75,5,1.4)
    s.k(S_,2.85,.4,lid=12,hx=8); s.k(S_,3.05,.3,hy=8); s.k(S_,3.65,.45,rz=72,hz=6,hx=0,hy=0,lid=4,browr=6)
    s.k(J,3.85,.25,gx=26); s.look(J,4.2,.14,hz=8,hx=2,rz=82,gx=8,gz=0,lid=-45,browr=14)
    s.k(J,4.5,.35,sq=.74,hx=-6,lid=-50,x=-2.66); s.osc(J,"rz",4.8,5.65,9,5.5); s.fx(4.85,"wiggle"); s.k(J,5.1,.4,pup=1.3,lid=-75)
    s.k(S_,5.4,.35,rz=-30,hz=-6); s.k(S_,5.7,.12,"back",lid=-75,brow=.06,browr=-8,pup=.75,jaw=24,sq=1.08); s.fx(5.7,"gasp"); s.noblink|={S_,J}
    s.k(J,5.70,.10,sq=1.25,hx=-16,wl=60,wr=60); s.k(J,5.78,.3,"lin",x=-2.5,z=1.35); s.fx(5.72,"boing")
def s06(s): # cú nhảy quay chậm
    s.set(C,x=-2.6,y=-6.6,z=.95,tx=-.75,ty=0,tz=1.85,lens=36,f=8); s.k(C,0,s.dur,x=-1.7,tx=-.45,tz=1.75); calm(s); s.set(PL,hold=1)
    s.set(J,x=-2.95,y=-.15,z=.8,rz=78,sq=1.12,hx=-8,hz=-8,rx=-14,jaw=0,lid=-75,pup=1.3,brow=.06,browr=0,gx=-10,gz=0,wl=70,wr=70); s.k(J,0,2.2,"lin",x=-2.5); s.k(J,.9,1.3,rx=16,hz=0,hx=0); s.layer(J,"z",lambda t:4*1.0*(t/2.15)*(1-t/2.15)-.2*t)
    s.osc(J,"wl",0,2.2,40,3.2); s.osc(J,"wr",0,2.2,40,3.2); s.osc(J,"hy",0,2.2,6,.9); s.layer(J,"prop",lambda t:t*520)
    s.set(S_,rz=-62,hz=0,hx=-4,lid=-75,brow=.06,browr=-10,jaw=30,pup=.7,wl=95,wr=95,gz=-8,gx=0,sq=1); s.osc(S_,"wl",.1,2.3,22,2.2); s.osc(S_,"wr",.1,2.3,22,2.2); s.fx(0,"slowmo"); s.noblink|={J,S_}
def s07(s): # TÁCH!
    s.set(C,x=-2.15,y=-4.1,z=1.35,tx=-1.5,ty=-.15,tz=.98,lens=40,f=9); calm(s); s.set(J,**{**JIN,"x":-2.75},lid=-75,wl=60,wr=60,jaw=0,prop=0,pup=1.2,gx=0,gz=6,brow=0,browr=14); s.set(PL,hold=1); s.k(J,.04,.13,"in",x=-2.15); s.fx(.17,"click"); s.fx(.17,"slam",.5)
    s.k(J,.17,.06,sq=.88); s.k(J,.23,.25,"back",sq=1); s.k(J,.2,.15,wl=10,wr=10); s.k(PL,.19,.001,"hold",hold=0,**{k:INS[k] for k in("x","y","z","rz","rx")}); s.k(N,.19,.02,sock=1); s.fx(.45,"bling",.7); s.k(J,.5,.3,"out",x=-2.42,hx=0); s.k(J,.75,.2,"back",jaw=22,brow=.05,browr=-4); s.noblink|={J}
def s08(s): # mạng nhanh gấp đôi?!
    s.set(C,x=-.25,y=-7.9,z=2.75,tx=-.15,ty=2.0,tz=1.95,lens=38,f=10); calm(s); s.set(PL,**INS); s.set(J,x=-2.42,y=-.2,z=.035,rz=150,hx=-16,hz=0,rx=0,jaw=0,wl=0,wr=0,sq=1,lid=-75,gz=0,pup=1,brow=.02,browr=0); s.set(S_,x=SX,rz=-150,hz=-10,hx=-12,jaw=0,brow=0,browr=0,pup=1,wl=0,wr=0,lid=-45)
    s.fx(.1,"progress"); s.fx(1.75,"success"); s.k("conf",1.75,2.6,"lin",t=2.6); s.k(J,1.85,.28,rz=380,hx=0,jaw=28,brow=.05); s.hop(J,2.1,.3,.42,"quackj",wl=60); s.k(J,2.45,.55,"lin",rz=740); s.hop(J,2.55,.32,.5,"quackj"); s.hop(J,3.05,.3,.4,"quackj"); s.layer(J,"prop",lambda t:max(0,t-1.8)*1100)
    s.k(S_,2.3,.5,rz=-52,hz=-6,hx=0,lid=6); s.k(S_,2.9,.3,hy=-5); s.set(W,monr=.4,mong=.6,monb=1,mon=60); s.k(W,1.75,.1,monr=.3,mong=1,monb=.45,mon=90)
def s09(s): # gói tin lạ ló đầu
    s.set(C,x=-.5,y=-1.9,z=4.35,tx=0,ty=2.5,tz=4.46,lens=44,f=7); s.set(H,x=.1,y=3.2,z=3.7,rz=0,ry=0,rx=-10,show=1); s.k(H,.35,.35,"out",z=4.30); s.fx(.35,"pop")
    s.k(H,.85,.12,rz=30); s.fx(.85,"tip"); s.k(H,1.2,.12,rz=-30); s.fx(1.2,"tip"); s.k(H,1.5,.1,rz=0); s.k(H,1.65,.28,"back",z=4.565,y=2.45,rx=0); s.fx(1.65,"boingb"); s.osc(H,"ry",2.1,3.1,14,3.2); s.osc(H,"rz",2.1,3.1,10,1.6); s.fx(2.12,"hello")
    s.set(W,monr=.3,mong=1,monb=.45); s.k(W,2.8,.05,monr=1,mong=.08,monb=.05,alarm=60)
def s10(s): # phản ứng
    s.set(C,**{**DUO,"y":-7.4}); s.set(N,m=0,wav=2,shk=.1,ant=0); s.set(J,x=-2.5,y=-.2,rz=22,hz=0,jaw=24,lid=-40,hx=0,brow=.05,wl=0,wr=0,prop=0); s.set(S_,x=SX,rz=-24,hz=-4,hx=0,hy=0,lid=6,browr=10); s.set(H,x=.1,y=2.45,z=4.565,rz=0,ry=0,rx=0)
    s.look(J,.18,.1,hx=-16,hz=20,pup=.62,lid=-75,brow=.08); s.fx(.18,"uhoh"); s.k(J,.5,.5,jaw=30); s.k(S_,.55,.45,lid=50,hx=20,brow=-.02); s.fx(.6,"sigh"); s.k(J,1.2,.2,hz=35,hx=-4); s.noblink|={J,S_}
def s11(s): # gõ lia lịa, gói tin nhân đôi
    s.set(C,x=0,y=-8.0,z=2.55,tx=0,ty=0,tz=1.58,lens=36,f=10); s.set(J,x=-.05,y=-1.45,z=.05,rz=0,hz=0,hx=6,jaw=0,lid=-35,browr=16,brow=-.01,pup=1,wl=12,wr=12,rx=0); s.set(S_,x=SX,y=.3,rz=-35,hz=0,hx=0,lid=6,hy=0); s.set(N,m=1,ant=0,wav=3,shk=.2); s.k(N,.5,2.5,"lin",wav=8,shk=.8)
    def peck(t): return max(0,math.sin(2*math.pi*(4.0+.55*t)*(t-.25))) if .25<t<2.95 else 0
    s.layer(J,"rx",lambda t:30*peck(t)); s.layer(J,"hx",lambda t:26*peck(t)); s.layer(J,"x",lambda t:.45*math.sin(min(t,2.95)*3.1)); s.layer(J,"prop",lambda t:min(t,3)*900); s.fx(.25,"typing"); s.osc(H,"z",.3,4.2,.05,2.5); s.osc(H,"ry",.3,4.2,8,1.25)
    s.k(J,3.0,.2,"back",hx=-8,lid=10,jaw=16,brow=.05,browr=-6,wl=40,wr=40); s.fx(3.05,"quackj",.8); s.k(S_,2.2,.5,hz=40,hx=-16,lid=-30); s.k(S_,3.1,.3,rz=-10,hz=10,hx=0,lid=-10); s.k(S_,3.5,.14,"back",lid=-75,brow=.06)
    s.k(J,3.6,.35,hz=75,rz=45,lid=-40,jaw=6,wl=0,wr=0); s.set(W,mon=80)
    for t in(.6,1.0,1.4,1.8,2.15,2.5,2.8): s.fx(t,"blip",.8)
def s12(s): # một gói rơi trúng mũ, ngước lên
    s.set(C,x=-.9,y=-5.2,z=1.3,tx=-.25,ty=-1.3,tz=1.12,lens=50,f=7); s.set(J,x=-.3,y=-1.3,z=.05,rz=14,hz=8,hx=0,jaw=4,lid=-45,brow=0,browr=0,pup=1,gx=0,gz=0,rx=0,prop=0); storm(s,.5)
    s.set("b0",x=-.28,y=-1.52,z=5,rx=0,rz=20,on=1); s.k("b0",.25,.17,"in",z=1.48); s.fx(.42,"tok"); s.k(J,.42,.06,sq=.84,lid=40); s.k(J,.5,.25,"back",sq=1); s.k(J,.62,.1,lid=-60); s.layer("b0","z",lambda t:max(0,.35*math.sin((t-.42)*9)) if .42<t<.42+math.pi/9 else 0); s.layer("b0","x",lambda t:-max(0,t-.42)*1.6); s.layer("b0","rx",lambda t:max(0,t-.42)*420); s.layer("b0","z",lambda t:-max(0,t-.77)**2*14)
    s.k(J,1.0,.6,hx=-18,gz=-9,hz=-4,lid=-75,brow=.06); s.k(J,1.6,.12,pup=.72,jaw=18); s.k(W,1.05,.8,key=135,sun=1.2,amb=.26,alarm=160); s.fx(1.05,"rumble"); s.fx(1.68,"gulp"); s.noblink|={J}
def s13(s): # BÃO GÓI TIN
    s.set(C,x=.3,y=-11.4,z=4.3,tx=0,ty=-.2,tz=1.8,lens=42,f=11); s.k(C,0,s.dur,"io",y=-10.1,z=3.6,tz=1.72); storm(s,1.); s.k(N,3.7,.5,"bounce",ant=1); s.fx(3.7,"wilt"); s.k(N,3.7,.5,wav=0,shk=.4)
    s.set(J,x=-2.3,y=-.3,z=.035,rz=10,hx=-10,hz=0,jaw=30,lid=-75,pup=.72,brow=.06,gz=0,sq=1); s.set(S_,x=SX,y=.3,rz=-12,hz=0,hx=0,lid=4,brow=0,browr=0,jaw=0,gx=0,gz=0)
    s.osc(J,"hz",.1,4.6,38,2.1); s.set(J,wl=55,wr=55); s.osc(J,"wl",.1,4.6,55,5); s.osc(J,"wr",.1,4.6,55,5,1.5); s.layer(J,"z",lambda t:.20*abs(math.sin(t*9)) if t<4.4 else 0); s.layer(J,"prop",lambda t:t*1300)
    s.k(S_,2.6,.25,hz=-18,gx=-16); s.k(S_,3.5,.3,hz=0,gx=0); s.k(S_,3.9,.25,lid=30); s.k("sim",0,s.dur,"lin",t=s.dur); s.fx(0,"rain"); s.fx(0,"alarm")
    for t in(.4,1.1,1.8,2.6): s.fx(t,"quackp")
    s.set(W,key=135,sun=1.2,amb=.26); s.layer(W,"alarm",lambda t:330*(.5+.5*math.sin(t*2*math.pi*1.35))); s.noblink|={S_}; s.layer(C,"shake",lambda t:.03*max(0,1-abs(t-2.2)/2.6))
def s14(s): # sếp gọi
    s.set(C,x=-2.75,y=-3.7,z=2.9,tx=-3.28,ty=-1.30,tz=.1,lens=46,f=18); s.fx(.05,"ring"); s.fx(1.15,"ring"); s.set("sim",t=9); s.set(W,key=130,sun=2,amb=.25,alarm=70); s.set(N,m=1,ant=1,wav=0,shk=.1)
    for a,b in((.08,.85),(1.18,1.95)): s.osc(P,"x",a,b,.035,10.5); s.osc(P,"rz",a,b,3.2,8.3)
def s15(s): # chat
    s.set(C,x=0,y=-6.9,z=3.25,tx=0,ty=2.4,tz=2.38,lens=42,f=10); s.set(J,x=-2.3,y=-.3,z=.035,rz=150,hx=-16,hz=0,jaw=0,wl=0,wr=0,lid=-60,pup=1,brow=0,prop=0); s.set(S_,x=SX,y=.3,rz=-155,hx=-12,hz=0,lid=-30); s.set(W,monr=.7,mong=.8,monb=1,mon=75,alarm=40,key=190,sun=3,amb=.3)
    s.fx(.35,"msgin"); s.fx(1.75,"msgout"); s.fx(3.45,"msgin"); s.k(J,.45,.08,sq=.88); s.k(J,.55,.2,"back",sq=1); s.k(J,1.75,.2,hy=14); s.k(J,2.7,.3,hy=0); s.k(J,4.1,.35,hz=-62,hx=0); s.k(S_,4.2,.45,hz=62,hx=0)
def s16(s): # senior nảy ra ý tưởng
    s.set(C,**{**DUO,"y":-7.4,"tz":1.2}); s.set(J,rz=12,hz=34,hx=-6,hy=0,jaw=14,lid=-45,gx=16,brow=.03,pup=1); s.set(S_,rz=-14,hz=-30,hx=4,lid=0,gx=-16,brow=0,browr=0); s.set(W,key=230,sun=4,amb=.33,alarm=15)
    s.k(S_,.45,.3,hz=4,gx=8,gz=-10,hx=-6); s.k(S_,.95,.12,"back",lid=-70,brow=.06,sq=1.08,jaw=16); s.k(S_,1.1,.25,sq=1,jaw=0); s.fx(.95,"idea"); s.k(S_,1.3,.25,rz=-60,hz=0,lid=-30,browr=12,gx=0,gz=0); s.k(J,1.0,.1,sq=1.05,jaw=22); s.k(J,1.1,.2,sq=1); s.noblink|={S_}
def s17(s): # TẮT ĐI BẬT LẠI
    s.set(C,x=.9,y=-6.6,z=1.95,tx=.75,ty=0,tz=1.35,lens=40,f=9); s.set(S_,x=2.66,y=-.15,rz=-90,hx=10,hz=0,rx=0,jaw=8,lid=-30,browr=14,brow=0,gx=0,gz=0,sq=1); s.set(J,x=-2.3,y=-.3,rz=50,hz=10,hx=0,jaw=10,lid=-65)
    s.k(S_,.15,.22,x=2.505,hx=18); s.k(S_,.38,.06,jaw=0); s.k(PW,.44,.001,"hold",hold=1); s.fx(.42,"snip"); s.k(S_,.5,.3,sq=.9); s.osc(S_,"rz",.5,.95,4,7); s.k(S_,.95,.10,"out",x=2.86,hx=2,sq=1.1,rx=-8); s.k(S_,1.05,.2,"back",sq=1,rx=0); s.fx(.97,"unplug")
    s.k(N,.98,.02,"hold",m=2,shk=0); s.k(W,.98,.05,mon=0,key=62,sun=.7,amb=.15,alarm=0); s.look(J,1.05,.1,hx=-10,lid=-75,pup=.75,jaw=26,brow=.06)
    s.k(S_,1.35,.25,hz=58,hx=-4,rz=-62,lid=0,browr=0); s.fx(1.4,"cricket"); s.k(S_,1.95,.05,lid=55); s.k(S_,2.05,.05,lid=0)
    s.k(S_,2.35,.2,hz=0,hx=2,rz=-90,lid=-20); s.k(S_,2.6,.09,"in",x=2.505,hx=18); s.fx(2.69,"click"); s.k(PW,2.70,.001,"hold",hold=0); s.k(N,2.72,.02,"hold",m=0); s.k(N,2.85,.5,"back",ant=0); s.k(N,3.2,.3,wav=1); s.fx(2.72,"bootup")
    s.k(W,2.72,.12,mon=70,key=230,sun=4,amb=.33,monr=.3,mong=1,monb=.45); s.k(S_,2.8,.25,x=2.72,hx=-4,jaw=0); s.fx(3.35,"success",.8); s.k(J,3.1,.2,pup=1.2,brow=.05,rz=25,hz=20); s.hop(J,3.4,.28,.4,"quackj"); s.hop(J,3.8,.28,.4,"quackj")
    s.k(S_,3.3,.35,rz=-30,hz=12,hx=-6,brow=.03); s.k(S_,4.15,.35,hz=-34,hx=4,lid=10,browr=18,brow=0); s.fx(4.2,"evil"); s.k(J,4.45,.12,pup=.75,hz=40,jaw=0,sq=.92); s.k(J,4.6,.3,sq=1); s.fx(4.5,"gulp"); s.noblink|={S_,J}
def s18(s): # quản lý dây cáp
    s.set(C,x=-.12,y=-8.1,z=2.15,tx=-.12,ty=-.4,tz=1.46,lens=38,f=11); s.set("coil",show=1); s.set("sim",t=-1); calm(s); s.set(H,show=0,x=-.05,y=-1.2,z=.75,rz=0,rx=0,ry=0); s.set(W,key=300,sun=5,amb=.35,alarm=0,mon=60,monr=.4,mong=1,monb=.6); s.set(PL,x=-2.30,y=-1.78,z=.10,rz=118,rx=0,hold=0,src=1); s.set(N,sock=0)
    s.set(J,x=-1.95,y=-.75,z=.035,rz=10,hx=0,hz=0,hy=0,rx=0,jaw=0,lid=-35,pup=1,gx=0,gz=0,brow=.03,browr=-16,sq=1); s.set(S_,x=1.95,y=-.65,z=.035,rz=-8,hz=0,hx=0,hy=0,rx=0,lid=0,brow=0,browr=0,jaw=0,gx=0,gz=0,sq=1)
    s.osc(J,"hz",.25,.95,22,2.2); s.osc(J,"rz",.25,.95,7,4.4); s.osc(J,"hy",.25,.95,6,3); s.fx(.25,"squeak"); s.k(J,1.0,.2,hx=10,lid=5); s.fx(1.1,"sigh",.8); s.layer(J,"prop",lambda t:t*50)
    s.k(S_,1.3,.3,hz=-26,lid=-10); s.k(S_,1.9,.25,hz=0,hx=-3); s.set("shade",show=1,z=3.2); s.k("shade",2.05,.55,"bounce",z=0); s.fx(2.35,"deal"); s.k(S_,2.37,.07,sq=.93); s.k(S_,2.45,.25,"back",sq=1); s.k(S_,2.65,.3,hx=-9,brow=.03); s.k(S_,3.05,.25,hx=6); s.k(S_,3.35,.25,hx=-4)
    s.k(H,3.0,.02,"hold",show=1); s.k(H,3.05,.3,"back",z=1.16); s.fx(3.05,"pop"); s.osc(H,"ry",3.4,4.3,13,3); s.fx(3.42,"hello")
    s.look(J,3.95,.16,hx=12,hz=-26,rz=-14,gx=-10,gz=10,lid=-45); s.k(J,4.3,.12,"back",pup=1.35,lid=-75,brow=.07,browr=0,jaw=20,sq=1.07); s.fx(4.3,"bling"); s.k("bang",4.3,.16,"back",sc=1); s.k(J,4.45,.25,sq=1); s.k(S_,4.75,.3,hz=-32,hx=6); s.fx(4.8,"whip",.6); s.k(J,5.0,.5,rx=12,hx=6); s.layer(J,"prop",lambda t:max(0,t-4.3)**2*900); s.fx(5.3,"iris"); s.noblink|={J}
SHOTS=[("01_mo_dau",3.6,1,s01),("02_thay_day",3.6,1,s02),("02b_soi_day",1.5,2,s02b),("03_lac_dau",2.0,2,s03),("04_bien_cam",1.4,2,s04),("05_len_len",6.1,2,s05),("06_cu_nhay",2.2,1,s06),("07_cam_day",1.1,1,s07),("08_nhanh_gap_doi",3.9,1,s08),("09_goi_tin_la",3.4,2,s09),("10_phan_ung",1.7,2,s10),("11_go_phim",4.2,1,s11),("12_nguoc_len",2.1,2,s12),("13_bao_goi_tin",4.9,1,s13),("14_sep_goi",2.1,1,s14),("15_chat",5.2,2,s15),("16_y_tuong",1.7,2,s16),("17_tat_di_bat_lai",5.2,2,s17),("18_quan_ly_day",6.0,2,s18)]
END=3.2   # thẻ kết (giây)
def build():
    st={}
    for d in(J,S_): st.update({(d,c):v for c,v in DUCK0.items()})
    for w,kv in {C:dict(x=0,y=-10,z=3,tx=0,ty=0,tz=1,lens=40,f=8,shake=0),W:dict(clk=1,key=300,sun=5,amb=.35,alarm=0,mon=55,monr=.55,mong=.75,monb=1),N:dict(m=0,ant=0,wav=1,shk=0,sock=0),PL:dict(REST),PW:dict(hold=0),"coil":dict(show=0),P:dict(x=0,rz=0),H:dict(x=0,y=2.45,z=-30,rx=0,ry=0,rz=0,show=0),"shade":dict(show=0,z=0),"bang":dict(sc=0),"conf":dict(t=-1),"sim":dict(t=-1),"b0":dict(x=0,y=0,z=-40,rx=0,rz=0,on=0)}.items(): st.update({(w,c):v for c,v in kv.items()})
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
