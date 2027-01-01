# nhạc nền + tiếng động, tất cả tự tổng hợp; trộn với giọng
import numpy as np,json,wave,subprocess
SR=48000;D=json.load(open('data.json'));DUR=D['dur'];N=int(DUR*SR);L=D['lines'];c=lambda i,j=0:L[i]['t'][j];rng=np.random.default_rng(7)
def rd(a): return np.frombuffer(subprocess.run(['ffmpeg','-v','error',*a,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).copy()
def T(d): return np.arange(int(d*SR))/SR
def lp(x,f):
    X=np.fft.rfft(x);q=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(X/(1+(q/f)**4),len(x))
def hp(x,f):
    X=np.fft.rfft(x);q=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(X*(q/f)**4/(1+(q/f)**4),len(x))
def put(b,t,x,g=1.):
    i=int(t*SR); 
    if i<0 or i>=len(b): return
    n=min(len(x),len(b)-i); b[i:i+n]+=x[:n]*g
hz=lambda m:440*2**((m-69)/12)
def mar(m,d=.5): # marimba
    t=T(d);f=hz(m);return (np.sin(2*np.pi*f*t)*np.exp(-t*7)+.32*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*22)+.1*np.sin(2*np.pi*f*9.2*t)*np.exp(-t*50))*np.minimum(1,t/.003)
def bas(m,d=.42):
    t=T(d);f=hz(m);return np.tanh(1.4*(np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t)))*np.exp(-t*4.2)*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.03)
def pad(ms,d):
    t=T(d);x=sum(np.sin(2*np.pi*hz(m)*t+k)+.5*np.sin(2*np.pi*hz(m)*1.004*t) for k,m in enumerate(ms));return lp(x,1400)*np.minimum(1,t/.25)*np.minimum(1,(d-t)/.3)
nz=rng.standard_normal(SR*2)
shk=hp(nz[:int(.07*SR)],6000)*np.exp(-T(.07)*60); t=T(.16);kick=np.sin(2*np.pi*(52*t+55*(1-np.exp(-t*38))/38*1.2))*np.exp(-t*20); t=T(.11);rim=(np.sin(2*np.pi*820*t)*.6+lp(nz[:len(t)],3500)*.35)*np.exp(-t*55)
# ---- nhạc: 114 nhịp/phút, vòng 4 hợp âm, đổi sắc theo từng bước
m=np.zeros(N);B=60/112;bar=4*B
CH=[[(48,[60,64,67,71]),(45,[60,64,67,69]),(41,[60,65,69,72]),(43,[59,62,67,71])],[(45,[60,64,69,72]),(41,[60,65,69,72]),(48,[60,64,67,72]),(43,[59,62,67,74])],[(50,[62,65,69,72]),(43,[59,65,67,71]),(48,[60,64,67,71]),(45,[61,64,67,69])]]
PT=[[0,2,1,3,2,1,3,2],[0,-1,2,3,-1,1,2,-1],[3,2,-1,1,0,-1,1,2],[0,1,2,-1,3,-1,2,1]]
st=[L[i]['start']-.15 for i in (0,1,3,5,6,8,10,12,14,15,17,19)]
k=0;t0=1.1-bar*.0
while t0<DUR-2.2:
    s=max([i for i,x in enumerate(st) if x<=t0+.2] or [0]);ch=CH[s%3][k%4];pt=PT[(s+k//4)%4]
    put(m,t0,pad(ch[1],bar*1.02),.022)
    for b,o in ((0,0),(1.5,0),(2,7 if k%2 else 0),(3.5,-5 if k%4==3 else 0)): put(m,t0+b*B,bas(ch[0]-12+12*(ch[0]<43)+o-0),.17)
    for e in range(8):
        q=pt[(e+k)%8]
        if q>=0: put(m,t0+e*B/2+(.018 if e%2 else 0),mar(ch[1][q]+12*(s%2)),.13*(1 if e%2==0 else .72))
        put(m,t0+e*B/2+(.018 if e%2 else 0),shk,.05 if e%2 else .028)
    for b in (0,2,2.5): put(m,t0+b*B,kick,.2)
    for b in (1,3): put(m,t0+b*B,rim,.07)
    k+=1;t0+=bar
# nốt kết
for j,q in enumerate((60,64,67,72)): put(m,DUR-1.75+j*.07,mar(q,1.4),.16)
# ---- tiếng động
fx=np.zeros(N)
def pop(f=520,d=.11): t=T(d);return np.sin(2*np.pi*(f*t+f*1.1*t*t/d*.5))*np.exp(-t*34)*np.minimum(1,t/.002)
def whoosh(d=.34): t=T(d);x=nz[:len(t)];a=lp(x,900);b=lp(x,3800);w=np.sin(np.pi*t/d)**2;return (a*(1-t/d)+b*t/d)*w*.55
def ding(a=84,d=.7): t=T(d);return (np.sin(2*np.pi*hz(a)*t)+.45*np.sin(2*np.pi*hz(a+7)*t)+.2*np.sin(2*np.pi*hz(a+12)*t))*np.exp(-t*6.5)*np.minimum(1,t/.003)
def stamp(): t=T(.17);return np.sin(2*np.pi*(95*t-140*t*t))*np.exp(-t*24)+lp(nz[:len(t)],1600)*np.exp(-t*60)*.5
def sai(): t=T(.3);x=np.sign(np.sin(2*np.pi*165*t))*.5;return lp(x,900)*(((t<.11)|(t>.15))*1.)*np.exp(-t*3)*np.minimum(1,t/.004)
def tick(): t=T(.022);return hp(nz[rng.integers(0,9000):][:len(t)],2200)*np.exp(-t*210)
def giay(): t=T(.16);return hp(nz[500:500+len(t)],2600)*np.sin(np.pi*t/.16)*(.6+.4*np.sin(2*np.pi*31*t))
def oanh(): t=T(.5);return np.tanh(2*np.sin(2*np.pi*(70*t-45*t*t)))*np.exp(-t*8)+lp(nz[:len(t)],500)*np.exp(-t*10)
def go(a,d,n):  # gõ phím
    for i in range(n): put(fx,a+d*(i+rng.random()*.5)/n,tick(),.10+.05*rng.random())
P=lambda t,f=520,g=.17: put(fx,t,pop(f),g); W=lambda t,g=.16: put(fx,t,whoosh(),g); K=lambda t,a=84,g=.085: put(fx,t,ding(a),g); S=lambda t,g=.3: put(fx,t,stamp(),g); X=lambda t,g=.12: put(fx,t,sai(),g)
def cham(t): put(fx,t,pop(900,.06),.13)
a=lambda i:L[i]['start']-.1
for i in (1,2,3,4,5,6,7,8,10,11,12,13,14,15,17,18,19): W(a(i)-.05)
K(.06,79)
def quet(t,d,g): # tia quét: tiếng trượt cao dần
    x=T(d);put(fx,t,np.sin(2*np.pi*(260*x+230*x*x/d))*np.sin(np.pi*x/d)**.6*(.7+.3*np.sin(2*np.pi*17*x)),g)
def keng(t,g=.12): x=T(.3);put(fx,t,sum(np.sin(2*np.pi*f*x)*np.exp(-x*k) for f,k in ((1230,16),(1890,22),(2750,30)))*np.minimum(1,x/.001),g)
TEN='mo that vao doc kq day luu m3d tu mat tu3d rieng bp tdo rai rap bay excel vang het'.split();Q=lambda k,j=0:c(TEN.index(k),j);A=lambda k:a(TEN.index(k))
def bam(t): put(fx,t,tick(),.9);put(fx,t+.012,pop(1150,.05),.16);put(fx,t+.09,tick(),.45)
# mở: quăng bản vẽ, camera bung, khối lượng
W(Q('mo')+.1,.24);S(Q('mo')+.9,.2);z=Q('mo',1)+.28
for i in range(12): P(z+i*.055,420+i*45,.09)
K(z+.75,86,.08);W(Q('mo',2)-.15,.2);S(Q('mo',2)+.3,.3);K(Q('mo',2)+.5,88,.08)
S(Q('that')+.5,.32);P(A('that')+.2,360)
bam(Q('vao')+.74);P(Q('vao')+.36,620,.1);bam(Q('vao',1)+.62);W(Q('vao',2),.26);S(Q('vao',2)+.78,.3);K(Q('vao',2)+.82,84,.08)
# đọc bản vẽ: quét + đồng hồ
x=Q('doc',1)+.42;s0=A('doc')+.15;quet(s0,x-s0,.03)
for i in range(int((x-s0)/.16)): put(fx,s0+i*.16,tick(),.22)
K(x,88,.11)
for i in range(13): P(x+.03+i*.05,420+i*42,.1)
W(Q('doc',2)+.1,.18)
P(Q('doc',2)+.9,520,.14)
for k,n in (('kq',0),('kq',1),('kq',2)): S(Q(k,n)+.12,.32);K(Q(k,n)+.18,[81,84,88][n],.08)
P(A('day')+.35,600,.12);bam(Q('day',1)+.42);W(Q('day',2)-.35,.16);S(Q('day',2)+.22,.34);K(Q('day',2)+.3,88,.1);P(Q('day',2)+1.2,640,.1)
bam(Q('luu')+.22);bam(Q('luu',1)+.14);put(fx,Q('luu',1)+.3,giay(),.18);K(Q('luu',1)+.35,84,.08)
for i in range(4): W(Q('luu',2)-.1+i*.19,.1);S(Q('luu',2)+.2+i*.19,.14);P(Q('luu',2)+.22+i*.19,460+i*80,.12)
W(A('m3d')+.2,.2);K(Q('m3d',1),84,.08)
W(A('tu')+.1,.2);S(Q('tu',1)+.05,.22)
for k in range(3): W(Q('mat',k)-.1,.14);P(Q('mat',k),480+k*80,.15)
P(Q('mat',0)+.75,520,.15);W(Q('mat',0)+.6,.1)
# tủ rack 3D: tủ đáp, trượt thiết bị, cắm dây
S(A('tu3d')+.36,.4)
for i in range(6): put(fx,A('tu3d')+.44+i*.17,giay(),.14);keng(A('tu3d')+.74+i*.17,.06)
k0=Q('tu3d',1)-.1
for i in range(7): put(fx,k0+.9+i*.15,tick(),.9);P(k0+.9+i*.15,620+i*45,.12)
d0=Q('tu3d',2)-.2;S(d0+1.1,.16);K(d0+1.5,88,.11);K(d0+1.6,91,.06)
for i in range(12): put(fx,A('rieng')+.2+i*.125,giay(),.13);P(A('rieng')+.65+i*.125,380+i*32,.07)
K(A('rieng')+2.05,86,.08)
W(A('bp')+.2,.16);quet(Q('bp',1)-.3,1.5,.014);S(Q('bp',1)+.47,.3)
for i in range(9): put(fx,Q('bp',1)-.2+i*.13,tick(),.3)
bam(Q('rap',1)+.36);W(Q('rap',2),.22);S(Q('rap',2)+.74,.26);bam(Q('rap',3)+.95)
x=Q('bay',2)+.02;s0=A('bay')+.1;quet(s0,x-s0,.022)
for i in range(12): put(fx,A('bay')+.3+i*(x-A('bay')-.75)/12,giay(),.13);P(A('bay')+.78+i*(x-A('bay')-.75)/12,360+i*36,.09)
S(x+.32,.38);K(x+.34,88,.11);K(x+.44,91,.06)
for k in (0,2,3): W(Q('excel',k)-.12,.12);P(Q('excel',k),500+k*70,.16);put(fx,Q('excel',k),giay(),.1)
P(Q('excel',2)+.75,600,.16)
W(A('vang')+.1,.14);P(Q('vang')+.32,420,.18);S(Q('vang',2)+.68,.28);K(Q('vang',2)+.72,88,.1)
S(A('het')+.36,.3);S(A('het')+.5,.3);q=Q('het',1)-.05;P(Q('het'),520,.16);W(q,.22);S(q+.06,.24);K(q+.3,84,.1);K(q+.42,88,.1);K(q+.54,91,.07)
for i in range(7): P(A('het')+.5+i*.507,240,.09)
# tiến độ
P(A('tdo')+.75,600,.12);bam(Q('tdo',2)+.1);P(Q('tdo',2)+.38,460,.16)
for i in range(12): put(fx,Q('tdo',2)+.52+i*.055,tick(),.35)
K(Q('tdo',2)+1.2,86,.09)
k=Q('rai',1)-.15;n=[4,8,10,6,10,7]
for i in range(6):
    for j in range(0,n[i],2): P(k+i*.3+j*.035+.38,380+i*55+j*14,.085)
    S(k+i*.3+.42,.1)
K(k+2.2,88,.11);K(k+2.3,91,.06)
# ---- giọng đọc
V=rd(['-i','voice.wav']);V=np.pad(V,(0,max(0,N-len(V))))[:N]
rms=lambda x:np.sqrt((x[np.abs(x)>.01]**2).mean());V*=.14/rms(V)
# nhạc lùi khi có tiếng nói
e=np.sqrt(np.convolve(V[::48]**2,np.ones(160)/160,'same'));e=np.clip(e/.05,0,1);e=np.convolve(e,np.ones(220)/220,'same');g=1-.5*np.repeat(e,48)[:N]
tt=np.arange(N)/SR
def vang(x,d=.0):
    w=x.copy()
    for a,b in ((.031,.16),(.047,.12),(.071,.08),(.103,.05)): q=int(a*SR);w[q:]+=x[:-q]*b
    return w
m*=np.minimum(1,tt/.2)*np.clip((DUR-tt)/.8,0,1);mu=vang(m)*g*.82
M=V+mu+fx*.9
wd=int(.011*SR);R=V+np.roll(mu,wd)*.97+np.roll(fx,int(.004*SR))*.9
o=np.stack([M,R],1);o=np.tanh(o*1.05)
with wave.open('tron.wav','wb') as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(o,-1,1)*32767).astype('<i2').tobytes())
db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
print('giọng',round(db(V),1),'nhạc',round(db(mu),1),'động',round(db(fx),1))
