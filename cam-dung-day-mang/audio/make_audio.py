"""Tổng hợp toàn bộ âm thanh bằng numpy (không dùng mẫu có bản quyền):
nhạc nền kiểu phim câm + hiệu ứng, khớp với các mốc fx() trong blender/story.py -> audio/mix.wav"""
import sys, pathlib, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "blender")); import story
SR = 48000; rng = np.random.default_rng(5); TAU = 2 * np.pi
T = lambda d: np.arange(int(d * SR)) / SR
def env(d, a=.005, r=.05):
    n = int(d * SR); e = np.ones(n); na, nr = min(n, max(1, int(a * SR))), min(n, max(1, int(r * SR))); e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e
def exp(d, k): return np.exp(-T(d) * k)
def filt(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, "hp", fs=SR, output="sos"), x)
    if hi: x = sosfilt(butter(o, hi, "lp", fs=SR, output="sos"), x)
    return x
def noise(d): return rng.standard_normal(int(d * SR))
def sweep(f0, f1, d, shape=1.0, wave="sin"):
    f = f0 + (f1 - f0) * (T(d) / d) ** shape; ph = TAU * np.cumsum(f) / SR
    return np.sin(ph) if wave == "sin" else (2 * ((ph / TAU) % 1) - 1 if wave == "saw" else np.sign(np.sin(ph)))
def note(m): return 440 * 2 ** ((m - 69) / 12)
def place(buf, x, t, g=1.0):
    i = int(t * SR)
    if i < 0 or i >= len(buf): return
    x = x[:len(buf) - i]; buf[i:i + len(x)] += x * g
def seq(parts, d):
    b = np.zeros(int(d * SR))
    for t, x, g in parts: place(b, x, t, g)
    return b

# ---------- nhạc cụ ----------
def pizz(m, d=.45):
    f = note(m); t = T(d); x = sum(np.sin(TAU * f * k * t) * np.exp(-t * (7 + 5 * k)) / k ** 1.1 for k in range(1, 8)); return x * env(d, .002, .05) + filt(noise(d), 800, 4000) * exp(d, 120) * .15
def bass(m, d=.35):
    f = note(m); t = T(d); return (np.sin(TAU * f * t) + .45 * np.sin(TAU * 2 * f * t) + .2 * np.sin(TAU * 3 * f * t)) * np.exp(-t * 6) * env(d, .004, .05)
def clar(m, d, vib=5.5):
    f = note(m); t = T(d); ph = TAU * f * t + .18 * np.sin(TAU * vib * t) * np.minimum(1, t / .2); return sum(np.sin(k * ph) / k ** 1.25 for k in (1, 3, 5, 7)) * env(d, .025, .06) * .8
def glock(m, d=.9):
    f = note(m); t = T(d); return (np.sin(TAU * f * t) * np.exp(-t * 4) + .4 * np.sin(TAU * f * 2.76 * t) * np.exp(-t * 9) + .2 * np.sin(TAU * f * 5.4 * t) * np.exp(-t * 16)) * env(d, .001, .1)
def strg(m, d, trem=0):
    f = note(m); t = T(d); x = sum(2 * (((f * (1 + dt) * t + p) % 1)) - 1 for dt, p in ((0, 0), (.004, .3), (-.0045, .6))); x = filt(x, 90, 1900) * env(d, .06, .12)
    return x * (1 - .6 * (.5 + .5 * np.sin(TAU * trem * t))) if trem else x
def brass(m, d):
    f = note(m); t = T(d); x = sum(np.sin(TAU * f * k * t) * np.exp(-((k - 1) * .28) * (1 + 2 * np.exp(-t * 18))) for k in range(1, 12)); return x * env(d, .02, .08) * .6
def hat(d=.05): return filt(noise(d), 7000) * exp(d, 80)
def brush(d=.12): return filt(noise(d), 1500, 7000) * exp(d, 32)
def kick(d=.22): return sweep(120, 45, d, .4) * exp(d, 16)
def wood(f=900, d=.09): return np.sin(TAU * f * T(d)) * exp(d, 55) + .5 * np.sin(TAU * f * 2.4 * T(d)) * exp(d, 90)

# ---------- hiệu ứng ----------
def quack(f0=430, d=.20, bend=-.25, n=1, gap=.05):
    out = []
    for i in range(n):
        t = T(d); f = f0 * (1 + .12 * np.sin(np.pi * t / d) + bend * t / d) * (1 - .05 * i); ph = np.cumsum(f) / SR; src = (2 * (ph % 1) - 1) * (1 + .5 * np.sign(np.sin(TAU * 62 * t)))
        x = sum(filt(src, a, b) * g for a, b, g in ((850, 1300, 1.0), (1900, 2700, .9), (3000, 3800, .35))); out += [x * env(d, .012, .07), np.zeros(int(gap * SR))]
    x = np.concatenate(out); return np.tanh(x * 2.2) * .6
def boing(f=150, d=.75, up=True):
    t = T(d); return np.sin(TAU * np.cumsum(f * (1 + (1.3 if up else -.4) * t / d) * (1 + .30 * np.sin(TAU * (11 + 9 * t) * t))) / SR) * np.exp(-t * 4) * env(d, .004, .1)
def crash(d=1.2): return filt(noise(d), 2500) * exp(d, 4.5)
def typing(d=2.75):
    b = np.zeros(int((d + .3) * SR)); t = 0.0
    while t < d: k = filt(noise(.05), 1200, 6500) * exp(.05, 95) + .7 * np.sin(TAU * rng.uniform(170, 260) * T(.05)) * exp(.05, 70); place(b, k, t, rng.uniform(.6, 1)); t += 1 / (4.0 + 1.1 * t) * rng.choice([.5, 1, .5])
    return b
def rain(d=4.7):
    b = np.zeros(int((d + .6) * SR))
    for i in range(127):
        u = i / 126; t = .10 + 3.75 * u ** .72 + .55 + rng.uniform(-.05, .05); f = rng.uniform(140, 420); th = (np.sin(TAU * f * T(.14)) * exp(.14, 42) + filt(noise(.14), 250, 2600) * exp(.14, 60) * .8); place(b, th, t, rng.uniform(.25, .8))
        if rng.random() < .22: place(b, np.sin(TAU * np.cumsum(np.linspace(rng.uniform(700, 1100), rng.uniform(1300, 1900), int(.09 * SR))) / SR) * env(.09, .01, .03), t + .02, .18)
    return b
def alarm(d=4.7): t = T(d); return np.tanh(2 * np.sin(TAU * np.cumsum(620 + 260 * np.sign(np.sin(TAU * 1.35 * t))) / SR)) * env(d, .05, .35) * .5
def ring(d=.85):
    t = T(d); x = (np.sin(TAU * 1180 * t) + np.sin(TAU * 1480 * t)) * (np.sin(TAU * 13 * t) > -.2); return (x * .4 + filt(np.sign(np.sin(TAU * 84 * t)), 60, 420) * .7) * env(d, .01, .05)
def zap(d=.16): return np.tanh(3 * sweep(2400, 300, d, .5, "saw")) * exp(d, 16)
def chord(ms, d, f=glock): return sum(f(m, d) for m in ms)
def fanfare(): return seq([(0, brass(67, .13), .8), (.14, brass(72, .13), .8), (.28, brass(76, .13), .8), (.42, chord((72, 76, 79, 84), .9, brass), .5), (.42, glock(96), .5), (.42, crash(1.2), .25)], 1.7)
def whoosh(d=.35, lo=400, hi=3500): n = filt(noise(d), lo, hi); return n * np.sin(np.pi * T(d) / d) ** 2
def cricket(): return seq([(k * .38 + j * .035, np.sin(TAU * 4300 * T(.022)) * env(.022, .004, .008), .6) for k in range(2) for j in range(4)], .9)
FX = {
 "title": lambda: seq([(0, chord((60, 64, 67, 72), .5, brass), .5), (0, kick(), 1), (0, crash(.9), .3), (.02, glock(84), .5)], 1.2),
 "tick": lambda: seq([(0, wood(1500), .8), (.09, wood(1100), .6)], .25), "hop": lambda: boing(210, .28) * .6, "tip": lambda: pizz(76, .18),
 "quackj": lambda: quack(560, .15, -.15, 2, .03), "quackp": lambda: quack(640, .17, .25, 3, .03), "quackq": lambda: quack(470, .24, .35), "no": lambda: quack(215, .20, -.35),
 "bling": lambda: seq([(0, glock(88, .7), .7), (.07, glock(93, .8), .7), (.14, glock(100, .9), .6)], 1.1), "whirr": lambda: filt(sweep(40, 170, 1.4, 1.6, "saw"), 80, 1400) * env(1.4, .2, .25) * .35,
 "whoosh": whoosh, "sting": lambda: seq([(0, chord((48, 51, 54, 60), 1.1, brass), .55), (0, kick(.4), 1.1), (0, crash(1.0), .22)], 1.3),
 "whip": lambda: seq([(0, whoosh(.16, 1200, 7000), 1.5), (.13, filt(noise(.06), 1800) * exp(.06, 70), 1.2)], .25),
 "whistle": lambda: seq([(t, np.sin(TAU * np.cumsum(note(m) * (1 + .008 * np.sin(TAU * 6 * T(d)))) / SR) * env(d, .03, .05), .5) for t, m, d in ((0, 84, .17), (.2, 88, .17), (.4, 86, .17), (.6, 91, .38))], 1.1),
 "wiggle": lambda: seq([(k * .091, pizz(60 + 2 * k, .12), .8) for k in range(9)], 1.0), "gasp": lambda: seq([(0, whoosh(.22, 900, 5000), .8), (.05, quack(300, .22, .5), .7)], .4), "boing": lambda: boing(150, .8),
 "slowmo": lambda: seq([(0, filt(sweep(70, 36, 2.1, 1, "saw"), 30, 260) * env(2.1, .3, .2), 1.0), (0, whoosh(2.0, 150, 900), .5), (.35, quack(105, 1.3, -.35), .55)] + [(.3 + k * .5, kick(.3), 1.2) for k in range(4)], 2.25),
 "slam": lambda: seq([(0, kick(.35), 1.3), (0, filt(noise(.2), 80, 900) * exp(.2, 22), .9)], .5), "click": lambda: seq([(0, filt(noise(.03), 2000) * exp(.03, 160), 1.6), (.045, wood(2300, .05), .9), (.05, kick(.12), .7)], .25),
 "snip": lambda: seq([(0, wood(1700, .05), .8), (.04, filt(noise(.03), 2500) * exp(.03, 150), .8)], .12), "progress": lambda: seq([(k * .135, glock(67 + k, .25), .28) for k in range(12)], 1.9), "success": fanfare,
 "pop": lambda: sweep(280, 950, .09, .7) * env(.09, .004, .03), "boingb": lambda: boing(330, .45), "hello": lambda: seq([(k * .11, sweep(900, 1500, .08) * env(.08, .01, .03), .45) for k in (0, 1, 3, 4, 6)], .9),
 "uhoh": lambda: seq([(0, clar(58, .28), .7), (.34, clar(52, .55), .8)], 1.0), "sigh": lambda: seq([(0, filt(noise(.8), 300, 1500) * env(.8, .15, .5), .35), (.1, sweep(330, 190, .6) * env(.6, .1, .3), .2)], .9),
 "typing": typing, "blip": zap, "tok": lambda: seq([(0, wood(620, .14), 1.3), (.16, boing(420, .25), .3)], .5), "rumble": lambda: filt(noise(1.2), 25, 110, 3) * np.linspace(0, 1, int(1.2 * SR)) ** 1.5 * 5,
 "gulp": lambda: seq([(0, sweep(420, 130, .11) * env(.11, .01, .03), .9), (.12, sweep(140, 270, .09) * env(.09, .01, .04), .7)], .25), "rain": rain, "alarm": alarm,
 "wilt": lambda: sum(seq([(k * .05, sweep(880 - 90 * k, 120, .75, .8) * env(.75, .02, .2), .3)], 1.0) for k in range(4)), "ring": ring,
 "msgin": lambda: seq([(0, glock(79, .3), .7), (.09, glock(74, .5), .8)], .6), "msgout": lambda: seq([(0, sweep(500, 1100, .10) * env(.1, .01, .04), .6), (.08, glock(91, .3), .5)], .45),
 "idea": lambda: seq([(0, glock(96, 1.1), .9), (.03, glock(103, 1.1), .5)], 1.2), "unplug": lambda: seq([(0, sweep(300, 1300, .05) * env(.05, .002, .02), 1.2), (.03, filt(sweep(260, 28, 1.0, .5, "saw"), 40, 900) * env(1.0, .005, .5), .9)], 1.1), "cricket": cricket,
 "bootup": lambda: seq([(0, filt(sweep(50, 420, .6, 1.5, "saw"), 60, 1600) * env(.6, .05, .1), .45)] + [(.12 + k * .08, glock(m, .5), .5) for k, m in enumerate((72, 76, 79, 84, 88))], 1.1),
 "evil": lambda: seq([(0, strg(39, 1.1, 9), .5), (0, strg(45, 1.1, 9), .45), (.1, clar(51, .9), .25)], 1.2), "squeak": lambda: seq([(k * .17, sweep(900 + 200 * (k % 2), 1500 - 250 * (k % 2), .11) * env(.11, .02, .04) * (1 + .5 * np.sin(TAU * 45 * T(.11))), .3) for k in range(4)], .8),
 "deal": lambda: seq([(0, kick(.3), 1.2), (0, brush(.2), .6), (.0, chord((43, 50, 55, 59), .5, brass), .35), (.5, chord((48, 55, 60, 64), .9, brass), .4)], 1.5), "iris": lambda: seq([(0, sweep(1400, 180, .7, .7) * env(.7, .02, .1), .35)], .8),
}
GAIN = {"alarm": .16, "rain": .75, "quackj": .42, "quackp": .40, "no": .55, "slowmo": .55, "title": .6, "sting": .7, "success": .55, "typing": .55, "ring": .42, "blip": .22, "boing": .6, "hop": .45, "tip": .45, "rumble": .8, "cricket": .5, "click": .9, "unplug": .8, "evil": .38, "whistle": .30, "uhoh": .24, "sigh": .28, "hello": .32, "deal": .45, "bling": .4, "idea": .45, "squeak": .3, "bootup": .5, "msgin": .5, "msgout": .45, "gasp": .45, "whirr": .3, "iris": .35, "wilt": .5}

# ---------- nhạc nền ----------
def music(shots, total):
    b = np.zeros(int(total * SR)); tm = {s.name.split("_")[0]: ((s.f0 - 1) / 24, s.n / 24) for s in shots}
    def span(a, z): return tm[a][0], tm[z][0] + tm[z][1]
    def comic(t0, t1, root, bpm, mel, prog, busy=1.0, hats=True):
        q = 60 / bpm; k = 0
        while t0 + k * q < t1 - .08:
            t = t0 + k * q; c = prog[(k // 4) % len(prog)]
            if k % 2 == 0: place(b, bass(root - 12 + c + (0 if k % 4 == 0 else 7)), t, .55)
            else:
                for iv in (0, 4 if c not in (2, 9) else 3, 7): place(b, pizz(root + 12 + c + iv, .25), t, .16)
            if hats: place(b, brush() if k % 2 else kick(.16), t, .16 if k % 2 else .28); place(b, hat(), t + q / 2, .07)
            for j in range(2):
                m = mel[(k * 2 + j) % len(mel)]
                if m is not None and rng.random() < busy: place(b, clar(root + 12 + m, q * .42), t + j * q / 2, .17); place(b, pizz(root + 24 + m, .3), t + j * q / 2, .14)
            k += 1
    M1 = [0, None, 4, 7, 9, 7, 4, None, 2, None, 5, 9, 7, 5, 4, 2, 0, None, 4, 7, 12, 11, 9, 7, 5, 4, 2, 7, 0, None, None, None]; PR = [0, 9, 5, 7]
    a, z = span("01", "02b"); comic(a + .9, z, 60, 132, M1, PR)                                   # vui vẻ
    a, z = span("03", "03"); [place(b, bass(36 + k % 2 * 6), a + k * .42, .5) for k in range(5)]
    a, _ = span("05", "05"); steps = [0, None, 3, None, 6, None, 3, None, 7, None, 6, None, 3, None, 1, None]   # rón rén
    for k in range(11): place(b, pizz(48 + (steps[k % 16] or 0) if steps[k % 16] is not None else 43, .3), a + .1 + k * .205, .5)
    place(b, strg(71, 1.25, 11) + strg(72, 1.25, 11), a + 2.42, .10)
    for k in range(8): place(b, pizz(48 + (steps[k % 16] or 0) if steps[k % 16] is not None else 43, .3), a + 3.75 + k * .205 * (1 - .02 * k), .55)
    place(b, np.concatenate([strg(60 + i, .11) for i in range(6)]), a + 4.95, .16)
    a, z = span("08", "08"); comic(a + 1.95, z, 65, 168, M1, PR, 1.0)                              # ăn mừng
    a, _ = span("09", "09"); [place(b, pizz(50 + k, .4), a + .45 + k * .36, .4) for k in (0, 1, 2)]; place(b, strg(68, .7, 12) + strg(69, .7, 12), a + 2.75, .13)
    a, z = span("11", "11"); k = 0; t = a + .25                                                     # gấp gáp tăng dần
    while t < a + 2.95: place(b, bass(45 + [0, 0, 3, 0, 5, 3, 6, 5][k % 8] + (k // 8)), t, .5); place(b, strg(69 + [0, 1][k % 2] + k // 6, .11), t, .12); t += .21 - .0026 * k; k += 1
    a, z = span("13", "13"); t = a; k = 0                                                           # hỗn loạn
    while t < z - .9: place(b, kick(.2), t, .5); place(b, brass(48 + [0, 1, 0, 3, 0, 6, 5, 3][k % 8], .14), t, .26); place(b, strg(72 + [0, 1, 3, 1][k % 4], .15), t, .12); place(b, brush(), t + .09, .3); t += .18; k += 1
    place(b, chord((36, 42, 48), 1.0, brass), z - .85, .3)
    a, z = span("15", "15"); [place(b, pizz(43 + [0, 0, 1, 0, 3, 0, 1, 0][k % 8], .5), a + .2 + k * .44, .42) for k in range(10)]
    a, _ = span("17", "17"); [place(b, pizz(48 + k, .25), a + .05 + k * .11, .4) for k in range(8)]; comic(a + 3.5, a + 4.2, 60, 168, M1, PR)
    a, z = span("18", "18"); comic(a + .1, z + .0, 60, 112, [0, None, 3, 4, 7, None, 9, 7, 10, None, 9, 7, 4, 3, 0, None], [0, 0, 5, 7], .9); e = z  # swing kết
    for k, ms in enumerate(((60, 64, 67), (65, 69, 72), (67, 71, 74), (60, 67, 72, 76, 84))): place(b, chord(ms, .28 if k < 3 else 1.6, brass), e + .1 + k * .3, .34); place(b, chord(ms, .28 if k < 3 else 1.6, glock), e + .1 + k * .3, .2); place(b, kick(), e + .1 + k * .3, .5)
    place(b, crash(1.6), e + 1.0, .25); place(b, quack(430, .2, -.2), e + 2.45, .35); return b

STEM = {}
def main():
    shots, n = story.build(); total = n / 24 + story.END; fx = np.zeros(int(total * SR)); miss = set()
    for s in shots:
        for t, name, g in s.sfx:
            if name not in FX: miss.add(name); continue
            x = FX[name](); x = x / (np.abs(x).max() + 1e-9); place(fx, x, (s.f0 - 1) / 24 + t, g * GAIN.get(name, .5))
    assert not miss, miss
    mu = music(shots, total); lv = np.sqrt(np.maximum(1e-9, fftconvolve(mu ** 2, np.ones(int(.6 * SR)) / (.6 * SR), "same"))); mu = mu / (lv + .035) ** .72; mu = mu / np.percentile(np.abs(mu), 99.7); mu = np.tanh(mu * .9)
    # phòng vang nhẹ + hạ nhạc khi có hiệu ứng lớn
    ir = np.stack([rng.standard_normal(int(.45 * SR)) * np.exp(-T(.45) * 11) for _ in range(2)]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
    e = np.sqrt(np.maximum(0, fftconvolve(fx ** 2, np.ones(int(.12 * SR)) / (.12 * SR), "same"))); duck = 1 / (1 + 3.0 * e); dry = fx * .9 + mu * .34 * duck; STEM.update(fx=fx * .9, mu=mu * .34 * duck)
    st = np.stack([dry + fftconvolve(filt(dry, 250, 6000), ir[c])[:len(dry)] * .16 for c in range(2)], 1); st = np.tanh(st / np.abs(st).max() * 1.7) * .85; f = int(.4 * SR); st[-f:] *= np.linspace(1, 0, f)[:, None]
    sf.write(ROOT / "audio/mix.wav", st, SR); print("mix.wav", round(total, 2), "s | đỉnh", round(float(np.abs(st).max()), 2), "| hiệu ứng", sum(len(s.sfx) for s in shots))
main()
if "--check" in sys.argv:
    db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
    for s in story.build()[0]:
        a, b = int((s.f0 - 1) / 24 * SR), int((s.f0 - 1 + s.n) / 24 * SR); print(f"{s.name:20s} nhạc {db(STEM['mu'][a:b]):6.1f} dB   hiệu ứng {db(STEM['fx'][a:b]):6.1f} dB")
