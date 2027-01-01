"""Tự tổng hợp nhạc nền (đàn tranh/cổ cầm, sáo, trống, cồng) + tiếng động, rồi trộn với lồng tiếng -> build/mix.wav"""
import json, pathlib, numpy as np, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt, lfilter
ROOT = pathlib.Path(__file__).parent; B = ROOT/"build"; SR = 48000
T = json.loads((B/"timeline.json").read_text()); L = {l["id"]: l for l in T["lines"]}
N = int((T["total"]+1)*SR); rng = np.random.default_rng(7)
dry = np.zeros((N, 2)); wet = np.zeros((N, 2))           # nhạc: kênh khô / kênh vào vang
fxd = np.zeros((N, 2)); fxw = np.zeros((N, 2))           # tiếng động
st = lambda i: L[i]["start"]
en = lambda i: L[i]["start"]+L[i]["dur"]
# ngũ cung Rê thứ: D F G A C
def hz(n):                                                # "D4" -> Hz
    names = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11); return 440*2**((names[n[0]]+12*(int(n[-1])+1)-69)/12)
def filt(x, lo=None, hi=None, o=2):
    if lo and hi: return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)
    return sosfilt(butter(o, lo or hi, "high" if lo else "low", fs=SR, output="sos"), x)
def put(x, t, g=1., pan=0., rev=.35, d=dry, w=wet):
    i = int(t*SR)
    if i < 0: x = x[-i:]; i = 0
    x = x[:max(0, N-i)]; l, r = np.cos((pan+1)*np.pi/4), np.sin((pan+1)*np.pi/4)
    s = np.stack([x*l, x*r], 1)*g; d[i:i+len(x)] += s; w[i:i+len(x)] += s*rev
def env(n, a, r):
    e = np.ones(n); a = int(a*SR); r = int(r*SR); e[:a] = np.linspace(0, 1, a)**1.5; e[-r:] *= np.linspace(1, 0, r)**1.5; return e
def pluck(f, dur=3.2, bright=.5):                          # Karplus-Strong + luyến nhẹ cuối nốt
    n = int(dur*SR); p = int(SR/f); frac = SR/f-p; ex = rng.uniform(-1, 1, p); ex = lfilter([bright], [1, -(1-bright)], ex); ex -= ex.mean()
    x = np.zeros(n); x[:p] = ex; c = .9975 if f < 300 else .9955
    a = np.zeros(p+3); a[0] = 1; a[p] = -c*.5*(1-frac); a[p+1] = -c*.5; a[p+2] = -c*.5*frac
    y = lfilter([1], a, x); y *= np.exp(-np.arange(n)/SR*1.1); return y/np.abs(y).max()*env(n, .001, .3)
def flute(notes, vib=5.2):                                 # [(nốt, giây)] luyến liền
    f = np.concatenate([np.full(int(d*SR), hz(n)) for n, d in notes]); k = int(.045*SR)
    f = np.convolve(np.pad(f, (k, k), "edge"), np.hanning(k)/np.hanning(k).sum(), "same")[k:-k]; n = len(f); t = np.arange(n)/SR
    depth = np.minimum(1, t/1.2)*.006; ph = 2*np.pi*np.cumsum(f*(1+depth*np.sin(2*np.pi*vib*t)))/SR
    y = np.sin(ph)+.32*np.sin(2*ph)+.14*np.sin(3*ph)+.05*np.sin(4*ph)
    br = filt(rng.normal(0, 1, n), 1800, 5200)*.10; amp = np.concatenate([.55+.45*np.sin(np.pi*np.linspace(0.08, .95, int(d*SR))) for _, d in notes])[:n]
    return (y+br)*amp*env(n, .12, .35)*.5
def pad(ns, dur, cut=900, a=2., r=2.5):
    n = int(dur*SR); t = np.arange(n)/SR; y = np.zeros(n)
    for m in ns:
        for d in (-.005, .0, .0043): 
            f = hz(m)*(1+d); ph = f*t+rng.random(); y += sum(np.sin(2*np.pi*k*ph)/k**1.5 for k in range(1, 7))
    return filt(y/len(ns)/3, hi=cut)*env(n, a, r)*(1+.12*np.sin(2*np.pi*.13*t))
def taiko(f=62, dur=1.8):
    n = int(dur*SR); t = np.arange(n)/SR; fr = f*(1+1.1*np.exp(-t*28)); y = np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t*4.2)
    return np.tanh(1.6*(y+filt(rng.normal(0, 1, n), hi=900)*np.exp(-t*42)*.9))
def gong(f=74, dur=8.):
    n = int(dur*SR); t = np.arange(n)/SR; y = np.zeros(n)
    for r, a, d in ((1, 1, .45), (1.48, .6, .55), (2.09, .7, .7), (2.56, .45, .9), (3.39, .4, 1.1), (4.17, .3, 1.5), (5.43, .22, 2), (6.8, .15, 2.6)):
        y += a*np.sin(2*np.pi*f*r*t*(1+.0012*np.sin(2*np.pi*.7*t))+rng.random()*6)*np.exp(-t*d)
    return y/3*np.minimum(1, t/.02)
def bell(f, dur=5.):
    n = int(dur*SR); t = np.arange(n)/SR
    return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*d) for r, a, d in ((1, 1, .9), (2.76, .5, 1.6), (5.4, .25, 2.8), (8.93, .12, 4)))/1.8
def ring(f=2300, dur=2.6):                                 # kiếm ngân
    n = int(dur*SR); t = np.arange(n)/SR; y = sum(a*np.sin(2*np.pi*f*r*t+rng.random()*6)*np.exp(-t*d) for r, a, d in ((1, 1, 1.7), (1.51, .7, 2.2), (2.03, .5, 2.9), (2.74, .35, 3.6), (1.007, .8, 1.8)))
    return y/3.3+filt(rng.normal(0, 1, n), 4000, 12000)*np.exp(-t*30)*.5
def whoosh(dur=.9, lo=300, hi=5000, peak=.55):
    n = int(dur*SR); x = rng.normal(0, 1, n); k = np.linspace(0, 1, n); out = np.zeros(n); e = np.exp(-((k-peak)/.17)**2)
    for i in range(6):
        c = lo*(hi/lo)**(i/5); out += filt(x, c*.75, min(c*1.3, 20000))*np.exp(-((e*5-i)/1.3)**2)
    return out*e*2
def wind(dur, g=1.):
    n = int(dur*SR); t = np.arange(n)/SR; x = rng.normal(0, 1, n); m = .5+.5*np.sin(2*np.pi*.11*t+rng.random()*6)*np.sin(2*np.pi*.047*t+1)
    return (filt(x, 180, 520)*(1-m)+filt(x, 400, 1100)*m*.8)*(.5+.5*m)*env(n, 1.5, 1.5)*g
def riser(dur):
    n = int(dur*SR); k = np.linspace(0, 1, n); x = rng.normal(0, 1, n); y = sum(filt(x, 200*2**i, 330*2**i)*np.clip(1-abs(k*6-i)/2, 0, 1) for i in range(6))
    t = np.arange(n)/SR; return (y*.8+np.sin(2*np.pi*np.cumsum(80+240*k**2)/SR)*.35)*k**2.2
def boom():
    n = int(5*SR); t = np.arange(n)/SR; return np.tanh(2*(np.sin(2*np.pi*np.cumsum(34+70*np.exp(-t*9))/SR)*np.exp(-t*1.1)+filt(rng.normal(0, 1, n), hi=260)*np.exp(-t*1.8)*1.4))
fx = lambda x, t, g=1., pan=0., rev=.35: put(x, t, g, pan, rev, fxd, fxw)
def gt(t, seq, g=.2, pan=-.15, step=.5, br=.5):            # chuỗi nốt đàn
    for i, s in enumerate(seq.split()):
        if s != "-": put(pluck(hz(s), 3.6, br), t+i*step+rng.normal(0, .008), g*(1 if i % 4 == 0 else .78), pan+.1*np.sin(i), .45)

# ---- 1. Mở đầu + tựa đề
title = en("h2")+.55
put(pad(["D2", "A2", "D3"], title+1, 420, 1.5, 1.), 0, .20); fx(wind(title+1), 0, .13, .2, .2)
gt(.5, "D3 - - A3 - - D4 - - C4 - - A3 - - -", .20)
for t in (.3, 3.4, 6.3, 9.3): put(taiko(55), t, .30, 0, .5)
fx(riser(1.9), title-1.9, .20); fx(ring(1900, 3.5), title-.05, .16, .3, .8); fx(boom(), title, .42, 0, .4); put(gong(73), title, .34, 0, .6)
put(flute([("A4", .9), ("D5", 1.3), ("C5", .45), ("A4", 1.5)]), title+.25, .15, .25, .8)
# ---- 2. Lầu thành, đại quân
a = st("a1")-.6; put(pad(["D3", "F3", "A3"], st("b1")-a+1, 620), a, .15); fx(wind(st("b1")-a+1.5), a, .15, -.3, .2)
gt(a+.3, "D3 A3 D4 F4 - A3 G3 - C3 G3 C4 D4 - A3 - -", .17, step=.52)
m = st("a2")-.2
for i in range(9): put(taiko(50 if i % 2 == 0 else 66), m+i*.5, .30 if i % 2 == 0 else .18, .2*(-1)**i, .5)
fx(filt(rng.normal(0, 1, int(5*SR)), 60, 210)*env(int(5*SR), .8, 1.5)*(1+.5*np.sign(np.sin(2*np.pi*5*np.arange(5*SR)/SR))), m, .22)
# ---- 3. Ông lão tới, nguyên khí hóa tay chân
b = st("b1"); put(pad(["D3", "G3", "A3"], st("c1")-b+1, 800), b-.3, .14)
put(flute([("D5", 1.1), ("C5", .5), ("A4", 1.6), ("G4", .7), ("A4", 2.2)]), b+.8, .10, .3, .9)
q = st("b2"); fx(whoosh(3.6, 200, 2600, .6), q-.3, .10, .2, .7)
for i, n in enumerate(("D5", "F5", "A5", "C6", "D6")): fx(bell(hz(n)), q+.3+i*.62, .055, -.4+.2*i, .9)
gt(st("b3")+.2, "G3 D4 - A3 - D4 F4 - C4 - A3 - G3 - A3 -", .16, step=.52)
k = en("b3")-.75; put(gong(98, 6), k, .16, 0, .7); fx(ring(2100, 3), k, .10, .2, .9)
# ---- 4. Một kiếm khai hoàng
y = st("b4"); fx(whoosh(1.4, 120, 1800, .5), y-.9, .16, 0, .4); fx(boom(), y-.3, .22, 0, .5); put(pad(["D2", "A2", "D3", "F3"], st("c1")-y+.6, 500, .6, .8), y-.3, .15)   # thời trẻ
c = st("c1"); put(pad(["D2", "D3"], 8, 300, .5, .5), c, .18)
d = st("c2"); fx(ring(2600, 2.2), en("c1")+.25, .13, -.2, .8); fx(riser(1.5), d-1.5, .20); fx(whoosh(1., 400, 7000, .5), d-.35, .32, 0, .5); fx(boom(), d+.1, .40, 0, .4)
put(pad(["D3", "F3", "A3", "D4"], st("d1")-d+.5, 1500, .3, 1.5), d, .24)
for i in range(22): put(taiko(48 if i % 4 == 0 else 70, 1.2), d+.1+i*.5, .34 if i % 4 == 0 else .15, .3*(-1)**i, .4)
for i in range(26): fx(whoosh(.5+.3*rng.random(), 900, 8000, .5), d+.5+i*.37+rng.random()*.2, .05+.03*rng.random(), rng.uniform(-.9, .9), .5)
for i in range(12): fx(ring(rng.uniform(1700, 3400), 1.4), d+1+i*.75, .018, rng.uniform(-.9, .9), .9)
put(flute([("D5", .75), ("F5", .75), ("G5", .5), ("A5", 1.5), ("G5", .5), ("F5", .5), ("D5", 1.8)]), d+2.4, .15, .1, .8)
# ---- 5. Đối thoại: thưa, nhiều khoảng lặng
e = st("d1"); fx(wind(st("e1")-e+2), e-.8, .11, .3, .2); put(pad(["D2", "A2"], st("e1")-e, 380), e, .13)
for s, t in (("D3", e+.1), ("A3", e+2.9), ("F3", st("d2")+2.6), ("D4", st("d3")+1.1), ("A2", st("d4")+.1), ("D3", st("d4")+3.2), ("C4", st("d5")+1.6), ("G3", st("d6")+2.8), ("A3", st("d6")+5)): put(pluck(hz(s), 4), t, .20, rng.uniform(-.3, .3), .7)
# ---- 6. Nhát kiếm chậm -> tâm cảnh
g = st("e1"); put(pad(["D2"], st("f1")-g, 200, 1, 1), g, .20)
for i in range(7): put(taiko(44, 1.4), g+i*1.25, .20+.02*i, 0, .3)         # nhịp tim
x = INNER = en("e2")+.5; fx(riser(2.2), x-2.2, .16); fx(whoosh(1.6, 200, 4000, .5), x-.8, .22, 0, .9); fx(bell(hz("D5"), 7), x, .17, 0, 1); put(gong(147, 7), x, .10, 0, 1)
f = st("f1"); z = st("g1"); put(pad(["D3", "A3", "D4", "F4"], z-f+1, 1100, 2.5, 2), f-.8, .15, 0, .8)
for i in range(11): fx(bell(hz(rng.choice(["D5", "F5", "A5", "C6", "D6"])), 5), f+1+i*3.1+rng.random(), .032, rng.uniform(-.8, .8), 1)
w = st("f4")-.3                                                                # chủ đề "bách tính": ấm, trưởng
put(pad(["F2", "C3", "A3", "C4"], 5.6, 1200, 1, 1.5), w, .16); put(pad(["G2", "D3", "G3", "D4"], 5.5, 1200, 1, 1.5), w+5.1, .16); 
gt(w, "F3 C4 F4 A4 G4 F4 C4 A3 F3 C4 G3 D4 G4 A4 G4 D4 C4 A3 G3 D4 F4 - D4 -", .16, step=.5)
put(flute([("A4", 1), ("C5", .5), ("D5", 1.5), ("C5", .5), ("A4", 1.5), ("G4", .5), ("A4", 1), ("D5", 2.6)]), w+1, .10, .25, .9)
# ---- 7. Vạn kiếm quy nhất -> chạm kiếm (lặng) -> bùng nổ
s = st("g1"); q = st("g3"); hit = en("g3")+.9
for i in range(18):
    t = s+i*.48
    if t < q-.5: put(taiko(50 if i % 4 == 0 else 74, 1.1), t, .12+.007*i, .3*(-1)**i, .4)
put(pad(["D3", "G3", "A3", "D4"], q-s+.2, 1700, 1, .25), s, .20); fx(riser(q-s), s, .15)
for i in range(16): fx(ring(1500+110*i, 1.3), s+.2+i*(q-s-.6)/16, .02+.001*i, rng.uniform(-.9, .9), .8)
fx(bell(hz("D6"), 5), q+.05, .04, 0, 1)                                        # im lặng, chỉ một tiếng ngân mảnh
fx(boom(), hit, .62, 0, .5); fx(ring(1750, 4), hit, .16, 0, 1); put(gong(73, 9), hit, .42, 0, .6); fx(whoosh(2.4, 150, 6000, .25), hit-.3, .34, 0, .6)
put(pad(["D2", "D3", "A3", "D4", "F4"], st("i1")-hit+1.5, 2000, .1, 2), hit, .28)
put(flute([("A5", .8), ("D5", .4), ("F5", .4), ("G5", .4), ("A5", 1.6), ("G5", .4), ("F5", .4), ("D5", 1.8)]), hit+.3, .17, .1, .8)
for i in range(6): put(taiko(48), hit+i*.8, .34-.04*i, 0, .5)
# ---- 8. Bái tạ, chia tay, kết
h = st("i1"); put(pad(["D3", "A3", "D4"], 9, 800), h-.5, .13); put(pad(["F2", "C3", "A3"], 9, 800), h+7.5, .13); put(pad(["G2", "D3", "G3"], 7, 800), h+15, .12)
gt(h, "D3 - A3 - D4 - F4 - A3 - C4 - D4 - - - F3 - C4 - A4 - G4 - F4 - C4 - A3 - G3 - D4 - G4 - -", .14, step=.52)
j = st("j1"); fx(wind(T["total"]-j), j-.5, .13, .3, .2); put(pad(["D3", "F3", "A3"], 10.5, 800), j-.4, .14); put(pad(["D2", "A2", "D3", "A3"], T["total"]-j-9, 900, 1.5, 3), j+9, .17)
put(flute([("D5", 1), ("C5", .5), ("A4", 1.5), ("G4", .5), ("A4", .5), ("C5", 1), ("A4", 2), ("F4", .6), ("G4", .6), ("A4", 2.4)]), j+.3, .09, .25, .9)
o = en("k1")+.5; gt(st("k1")-.6, "D3 A3 D4 F4 A4 - G4 F4 D4 - C4 - D4 - - -", .17, step=.5); put(flute([("A4", .8), ("C5", .4), ("D5", 2.6)]), o, .13, .2, .9); put(gong(73), o+1, .15, 0, .7)

# ---- Vang + trộn
n = int(3.6*SR); t = np.arange(n)/SR; ir = np.stack([filt(rng.normal(0, 1, n)*np.exp(-t*2.1), 180, 6500) for _ in range(2)], 1); ir /= np.sqrt((ir**2).sum(0))
rev = lambda w: np.stack([fftconvolve(w[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
music = dry+.9*rev(wet); sfx = fxd+.9*rev(fxw)
vo = np.zeros(N)
for l in T["lines"]:
    x, _ = sf.read(B/"vo"/f"{l['id']}.wav"); x = x/np.sqrt((x[np.abs(x) > .02]**2).mean())*.125; i = int(l["start"]*SR); x = x[:N-i]; vo[i:i+len(x)] += x
vr = np.stack([fftconvolve(vo, ir[:, c])[:N] for c in (0, 1)], 1)
g = fftconvolve(np.abs(vo), np.ones(SR//5)/(SR//5), "same"); g = np.clip(fftconvolve((g > .006)*1., np.hanning(SR//3)/np.hanning(SR//3).sum(), "same"), 0, 1)   # hạ nhạc khi có lời
bed = (music*.95)*(1-.66*g)[:, None]+(sfx*.9)*(1-.76*g)[:, None]
need = np.ones(len(vo), np.float32)                         # câu nào giọng chưa hơn nền 8.5 dB thì hạ nền thêm đúng trong câu đó
for l in T["lines"]:
    a_, b_ = int(l["start"]*SR), int((l["start"]+l["dur"])*SR); rat = np.sqrt((vo[a_:b_]**2).mean())/np.sqrt((bed[a_:b_]**2).mean()); need[a_:b_] = min(1, rat/10**(8.5/20))
k_ = int(.3*SR); need = np.convolve(np.pad(need[::100], k_//100, mode="edge"), np.hanning(k_//100*2+1)/np.hanning(k_//100*2+1).sum(), "valid"); bed *= np.interp(np.arange(len(vo)), np.arange(len(need))*100, need).astype(np.float32)[:, None]
mix = vo[:, None]*1.0+vr*.05+bed
end = int(T["total"]*SR); mix = mix[:end]; f_ = int(2.2*SR); mix[-f_:] *= np.linspace(1, 0, f_)[:, None]**1.3
pk = np.abs(mix).max(); mix = np.tanh(mix*1.25)/np.tanh(1.25) if pk > .9 else mix
sf.write(B/"mix_raw.wav", mix/np.abs(mix).max()*.89, SR)
import subprocess
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", B/"mix_raw.wav", "-af", "loudnorm=I=-14.5:TP=-1.2:LRA=11", "-ar", str(SR), B/"mix.wav"], check=True)
json.dump({"title": title, "sword": d+.1, "inner": INNER, "hit": hit, "touch": q, "outro": o}, open(B/"cues.json", "w"))
r = lambda a, b: 20*np.log10(np.sqrt((mix[int(a*SR):int(b*SR)]**2).mean())+1e-9)
print("peak", pk, {k: round(v, 2) for k, v in json.load(open(B/"cues.json")).items()}); print("dB", [round(r(t, t+5), 1) for t in range(0, int(T["total"])-5, 5)])
v_ = np.sqrt((vo[vo != 0]**2).mean()); bg = bed
for l in T["lines"]:
    a_, b_ = int(l["start"]*SR), int((l["start"]+l["dur"])*SR); print(l["id"], "voice-bg dB", round(20*np.log10(np.sqrt((vo[a_:b_]**2).mean())/np.sqrt((bg[a_:b_]**2).mean()*1)), 1), end=" | ")
