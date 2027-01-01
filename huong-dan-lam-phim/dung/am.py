# nhạc nền + tiếng động, tất cả tự tổng hợp; trộn với giọng và đoạn ví dụ có tiếng thật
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
# ---- nhạc: 108 nhịp/phút, vòng 4 hợp âm, đổi sắc theo từng bước
m=np.zeros(N);B=60/108;bar=4*B
CH=[[(48,[60,64,67,71]),(45,[60,64,67,69]),(41,[60,65,69,72]),(43,[59,62,67,71])],[(45,[60,64,69,72]),(41,[60,65,69,72]),(48,[60,64,67,72]),(43,[59,62,67,74])],[(50,[62,65,69,72]),(43,[59,65,67,71]),(48,[60,64,67,71]),(45,[61,64,67,69])]]
PT=[[0,2,1,3,2,1,3,2],[0,-1,2,3,-1,1,2,-1],[3,2,-1,1,0,-1,1,2],[0,1,2,-1,3,-1,2,1]]
st=[L[i]['start']-.15 for i in (0,3,5,9,13,17,20,25,28,34,36,38)]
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
for i in (0,1,3,5,9,13,16,17,20,21,25,26,27,28,29,31,33,34,35,36,37): W(L[i]['start']-.14)
K(.06,79);S(c(0)+.15,.24);P(c(0,1)+.05);W(c(0,2)-.1,.2);X(c(1,0)+.55);X(c(1,1)+.55);go(c(1,2),.8,10);K(c(1,2)+.85)
S(c(2)-.05,.26)
for i in range(8): P(c(2)+.5+i*.11,420+i*55,.15)
for t,a in ((c(3,2)+.55,81),(c(3,3)+.75,83),(c(4,2)+.35,86)): K(t,a)
P(c(3,1));P(c(3,3));P(c(4,0));go(c(5)+.5,3.0,34)
for i in range(4): P(c(6,i),440+i*90,.19)
go(c(7,1)+.1,1.7,18);P(c(7,3)+.1,400)
for i in range(5): P(c(7,3)+.3+i*.1,500+i*60,.12)
put(fx,c(8)+.3,giay(),.16);S(c(8)+.75,.2);K(c(8,1)+.2,86)
go(c(9,1),1.2,13);P(c(9,1)+1.3,330);X(c(9,2)+.25);go(c(10),1.2,15)
for i in range(4): P(c(10)+.3+i*.12,440+i*70,.14)
K(c(10,1)+.55,86)
for i in range(5): put(fx,c(11)+.05+i*.1,giay(),.11)
for i in (1,2,3): W(c(11,i)-.1,.2);S(c(11,i)+.15,.16);P(c(11,i)+.5,600)
for i in range(10): P(c(12)-.1+i*.07,380+i*40,.09)
S(c(12,2)-.02,.3)



go(c(13,2)+.35,.7,8);P(c(13,3)+.1,380);P(c(14),360);P(c(14,2)+.85,760,.2);K(c(14,2)+.95,84)
for q in L[15]['words']: P(q[1]-.03,560,.07)
X(c(16)+.5,.08);go(c(16,1)+.2,1.6,17);K(c(16,3)+.75,86)
go(c(17,1)-.2,3.4,46);P(c(17,1)+.6);P(c(18,0)+.1,600);P(c(18,1)+.2,720)
for i,a in enumerate((72,76,79,84,88)): put(fx,c(18,2)+i*.09,mar(a,.6),.11)
for i in range(3): S(c(18,3)+.02+i*.2,.2)
n=26
for i in range(n): put(fx,c(19)+(c(19,2)-c(19))*(i/n)**1.6,tick(),.2)
K(c(19,2)+.05,88);S(c(20,1),.26);P(c(20,2));P(c(20,2)+.55,640);P(c(20,2)+.95,760)
go(c(21,1)-.1,1.3,13);X(c(21,1)+1.45)
for i in range(4): P(c(21,2)+.35+i*.16,360-i*25,.14)
go(c(22)+.3,2.2,24);P(c(22,1)+.1);P(c(22,1)+.55,600);P(c(22,2)+.4,680);K(c(22,2)+.95,86)
go(c(23)+.2,2.2,22);put(fx,c(23,2)-.02,oanh(),.24);put(fx,c(23,2)+.28,oanh(),.24);put(fx,c(23,3)+.1,oanh(),.05);K(c(23,3)+.4,86)
for i in (1,2,3): S(c(24,i)-.02,.25)
P(c(25,1));P(c(25,1)+.6,640);S(c(25,2)+.27,.28)
for i in range(0,48,2): put(fx,c(26,1)+i*.026,stamp(),.1)
K(c(26,1)+1.3,79);S(c(27,1),.16);K(c(27,1)+.35,84);W(c(27,2)-.1,.14);X(c(27,3)+.1)
P(c(28)+.2);P(c(28,1),460);S(c(28,2)+.2,.22);P(c(28,3)+.05,600);P(c(28,3)+.8,700)
def cham(t): put(fx,t,pop(900,.06),.13)
go(c(29,1)-.1,.95,10);P(c(29,1)+1.05,500);cham(c(29,2)+.45);K(c(29,2)+.63,84)
P(c(30),440);cham(c(30,1)+.7)
for j in (2,3): W(c(30,j)-.1,.14);K(c(30,j)+.45,81+j*2,.07)
S(c(30,3)+.75,.16);P(c(31),440);go(c(31,1),1.5,26);cham(c(31,3)+.05);P(c(31,3)+.2,620);cham(c(31,3)+.67)
P(c(32),440);go(c(32)+.1,.5,9);cham(c(32)+.85);cham(c(32,1)+.12);W(c(32,1)+.35,.15);K(c(32,2)+.4,88)
go(c(33)+.35,1.6,20);P(c(33,2)+.1,380);P(c(33,2)+.4,600);P(c(33,2)+.65,700);S(c(33,2)+1,.16)
go(c(34,1)+.1,2.6,32)
for i in range(21): P(c(34,3)+i*.06,420+i%3*120,.06)
P(c(35)+.15,420);K(c(35,1)+.38,88,.1)
for i in range(3): P(c(35,2)+.25+i*.2,300-i*30,.11)
for i in range(24): put(fx,c(36,1)-.1+(c(36,3)+.35-c(36,1))*(1-(1-i/24)**.67),giay(),.07)
S(c(36,3)+.22,.28);K(c(36,3)+.4,86)
for i in range(7): P(c(36,3)+.35+i*.07,560+i*50,.07)
for i in range(5): P(c(37)+.1+i*.1,380+i*50,.11)
for i in range(6): put(fx,c(37)+.3+i*.5,tick(),.3)
for i in range(5): P(c(37,2)-.05+i*.1,600-i*40,.09)
for i in range(8): put(fx,L[38]['start']+i*.1,giay(),.09)
K(c(38,1),84,.07);S(c(39)-.05,.26);P(c(39,1)-.05,560);P(c(39,1)+.3,420);P(c(39,2)-.05,660);cham(c(39,2)+.95);K(c(39,2)+1.0,88)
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
