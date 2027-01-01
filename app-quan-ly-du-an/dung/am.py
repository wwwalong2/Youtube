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
m=np.zeros(N);B=60/114;bar=4*B
CH=[[(48,[60,64,67,71]),(45,[60,64,67,69]),(41,[60,65,69,72]),(43,[59,62,67,71])],[(45,[60,64,69,72]),(41,[60,65,69,72]),(48,[60,64,67,72]),(43,[59,62,67,74])],[(50,[62,65,69,72]),(43,[59,65,67,71]),(48,[60,64,67,71]),(45,[61,64,67,69])]]
PT=[[0,2,1,3,2,1,3,2],[0,-1,2,3,-1,1,2,-1],[3,2,-1,1,0,-1,1,2],[0,1,2,-1,3,-1,2,1]]
st=[L[i]['start']-.15 for i in (0,3,4,8,9,11,13,15,17,19,20)]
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
for i in (0,1,2,3,4,5,6,7,8,9,11,13,14,15,17,18,19): W(L[i]['start']-.14)
K(.06,79)
S(c(0)+.2,.2);W(c(0,1)-.1,.2);S(c(0,1)+.22,.16);P(c(0,2)-.05,360,.2)
for i in range(5): S(c(1,i)-.02,.24)
for i in range(9): put(fx,c(2)-.05+i*.25,tick(),.34);put(fx,c(2)+.02+i*.25,giay(),.05)
for i in range(7): put(fx,c(2)+i*.34,tick(),.16)
S(c(2,2),.24);put(fx,c(2,2)+.05,sai(),.06)
P(c(3));S(c(3,1)+.32,.24);S(c(3,1)+.67,.28)
W(c(3,2)-.15,.22)
for i in range(4):
    for j in range(6): P(c(3,3)-.02+i*.1+j*.045,420+i*60+j*40,.045)
K(c(3,3)+.55,86)
def chan(a,d,g=.05):
    for i in range(int(d/.185)): put(fx,a+i*.185,pop(300+40*(i%2),.05),g)
P(c(4,2)-.05,460);cham(c(4,3)+.25);K(c(4,3)+.3,81,.06)
P(c(5,2)-.05,460);cham(c(5,3)+.45);K(c(5,3)+.5,83,.06)
W(c(6,1)+.25,.2);S(c(6,1)+.74,.24)
for i,a in enumerate((c(6,2)+.1,c(6,3)-.05,c(6,3)+.2)): P(a,440+i*90);P(c(6,4)+.05+i*.1,700+i*80,.11)
K(c(6,4)+.3,84)
q=c(7,1)+1.35;cham(q);put(fx,q,stamp(),.12)
for i in range(4): put(fx,q+.18+i*.09,tick(),.3)
W(c(7,2)-.3,.22);S(c(7,2)+.02,.34);K(c(7,2)+.1,88,.11);K(c(7,2)+.2,91,.06)
P(c(8));S(c(8,2)-.03,.34)
for i in range(5): P(c(8,2)+.1+i*.1,420+i*80,.13)
chan(c(8)-.1,2.1)
for i in range(4): P(c(9,1)+.3+i*.34,380,.1);P(c(9,1)+.5+i*.34,640+i*40,.12)
put(fx,c(9,1),lp(whoosh(1.4),2500),.1)
for i in range(4):
    for j in range(6): P(c(9,3)-.05+i*.14+j*.05,420+i*60+j*40,.045)
K(c(9,3)+.75,86)
for i,a in enumerate((c(10,1)-.02,c(10,1)+.42)): put(fx,a,giay(),.14);S(a+.2,.15)
for i in range(9): put(fx,c(10,2)+.05+i*.08,tick(),.26)
K(c(10,2)+.82,86);S(c(10,3),.24)
P(c(11,2)+.25);P(c(11,2)+.8,620)
for i in range(5): put(fx,c(11,3)-.05+i*.2,giay(),.12);put(fx,c(11,3)+.2+i*.2,mar(67+[0,2,4,7,9][i],.5),.11)
put(fx,c(12,1),giay(),.14);S(c(12,1)+.1,.24);put(fx,c(12,1)+.45,giay(),.12);K(c(12,1)+.8,84)
S(c(13,1)-.06,.22)
for i in range(4): P(c(13,2)+i*.1,420+i*70,.14);put(fx,c(13,3)+i*.13,giay(),.12);P(c(13,3)+.25+i*.13,560+i*70,.12)
K(c(13,3)+.85,86)
def may(a,d): # máy in chạy
    t=T(d);put(fx,a,(lp(nz[:len(t)],1500)*.5+.3*np.sin(2*np.pi*190*t))*(.55+.45*np.sign(np.sin(2*np.pi*13*t)))*np.minimum(1,t/.04)*np.minimum(1,(d-t)/.06),.05)
for i in range(3): may(c(14,1)+.1+i*.85,.68);S(c(14,1)+.78+i*.85,.12)
P(c(14,2)+.25);P(c(14,3)-.1,600);S(c(14,3)+.25,.26);K(c(14,3)+.35,86)
W(c(15,1)-.05,.16);X(c(15,2),.1);W(c(15,3)-.15,.2);P(c(15,3)+.28,600,.2);S(c(15,3)+.35,.2);K(c(15,4),84)
cham(c(16,1)+.12);P(c(16,1)+.18,440,.12);cham(c(16,3)+.3);put(fx,c(16,3)+.45,giay(),.14);K(c(16,3)+.9,86)
P(c(17)+.05);P(c(17)+.3,420);P(c(17,1)-.05,560);P(c(17,1)+.3,680);K(c(17,1)+.4,84)
for i in range(4): P(c(18)+.45+i*.34,560+i*70,.14)
S(c(18,2)+.15,.3);K(c(18,2)+.25,86)
for i in range(4): put(fx,L[19]['start']+.05+i*.14,giay(),.1)
S(c(19)+.85,.18)
for i in range(5): P(c(19)+.95+i*.1,480+i*50,.09)
K(c(19,1)+.05,84,.07)
S(c(20)-.03,.28);P(c(20,1)-.05,560);P(c(20,1)+.3,420);S(c(20,2)-.03,.2);cham(c(20,2)+.95);K(c(20,2)+1.0,88);chan(c(20),.9)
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
