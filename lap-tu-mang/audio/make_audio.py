"""Âm thanh cơ khí khớp hình, tổng hợp 100% bằng numpy (không nhạc, không mẫu thu sẵn) -> audio/mix.wav
Mốc thời gian lấy từ blender/timeline.py. Thêm --check để in mức âm của từng cảnh."""
import sys, pathlib, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / "blender")); import timeline as TL
SR = 48000; TAU = 2 * np.pi; rng = np.random.default_rng(7); DUR = TL.END / TL.FPS; Nn = int((DUR + .5) * SR)
DRY, WET = np.zeros((Nn, 2)), np.zeros((Nn, 2))
T = lambda d: np.arange(int(d * SR)) / SR
noise = lambda d: rng.standard_normal(int(d * SR))
def filt(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, "hp", fs=SR, output="sos"), x)
    if hi: x = sosfilt(butter(o, hi, "lp", fs=SR, output="sos"), x)
    return x
def env(n, a, r): e = np.ones(n); a, r = min(n, max(1, int(a * SR))), min(n, max(1, int(r * SR))); e[:a] = np.linspace(0, 1, a); e[-r:] *= np.linspace(1, 0, r); return e
def put(x, f, g=1., pan=0., wet=.25):
    """đặt tiếng x sao cho bắt đầu ở khung f; pan -1 trái .. 1 phải"""
    i = int(f / TL.FPS * SR); k = 0
    if i < 0: k = -i; i = 0
    x = x[k:k + Nn - i]; l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4); s = np.stack([x * l, x * r], 1) * g; DRY[i:i + len(x)] += s; WET[i:i + len(x)] += s * wet
def modes(fs, ks, gs, d): t = T(d); return sum(g * np.sin(TAU * f * t + p) * np.exp(-t * k) for f, k, g, p in zip(fs, ks, gs, rng.uniform(0, 6, len(fs))))

# ---------- bộ tiếng
def slide(d, heavy=0.):
    """ray trượt kim loại: tiếng xì nhám + bi lăn, to dần về cuối"""
    t = T(d); u = t / d; x = filt(noise(d), 900 - 500 * heavy, 5200 - 2200 * heavy) * (.25 + .75 * u ** 2); bi = np.zeros(len(t)); s = .0
    while s < d - .01: i = int(s * SR); c = filt(noise(.006), 2500) * np.exp(-T(.006) * 700); bi[i:i + len(c)] += c[:len(bi) - i] * rng.uniform(.3, 1); s += .026 - .012 * s / d
    rumble = filt(noise(d), 60, 260) * heavy * 1.6; return (x * .5 + bi * .55 + rumble) * env(len(t), d * .35, .02)
def whoosh(d, lo=250, hi=1800): t = T(d); return filt(noise(d), lo, hi) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2.2
def lock(w=.5):
    """thiết bị khớp vào tủ: thịch trầm + cạch kim loại. w = nặng"""
    d = .42; t = T(d); f = 150 - 80 * w; th = np.sin(TAU * (f * t + 28 * (1 - np.exp(-t * 40)) / 40)) * np.exp(-t * (26 - 10 * w)) * (.5 + .9 * w)
    m = modes([740, 1180, 1910, 2870, 4300], [38, 46, 58, 80, 110], [.5, .42, .34, .24, .18], d) * (1 - .35 * w); c = filt(noise(d), 1500) * np.exp(-t * 170); return th + m * .55 + c * .75
def screw(d=.27):
    """tuốc nơ vít điện: rẹt + tạch lúc siết chặt"""
    t = T(d); f = np.linspace(210, 330, len(t)); x = (np.cumsum(f) / SR % 1 - .5) * .6 + filt(noise(d), 2500) * .22 * (np.sin(TAU * 62 * t) > 0); x = filt(x, 500, 5200) * env(len(t), .02, .03); c = filt(noise(.03), 1800) * np.exp(-T(.03) * 190); x[-len(c):] += c * .9; return x
def snap(p=1.):
    """đầu RJ45 vào cổng: 'tách' = chạm nhựa + lẫy bật"""
    d = .12; t = T(d); a = filt(noise(d), 1400, 9000) * np.exp(-t * 420) * .8; b = np.zeros(len(t)); i = int(.017 * SR); tt = t[:-i]; b[i:] = filt(noise(d)[:-i], 2600) * np.exp(-tt * 300) * 1.15 + .6 * np.sin(TAU * 2350 * p * tt) * np.exp(-tt * 150) + .35 * np.sin(TAU * 3900 * p * tt) * np.exp(-tt * 210); return a + b + .25 * np.sin(TAU * 320 * t) * np.exp(-t * 90)
def beep(f, d=.09): t = T(d); return (np.sin(TAU * f * t) + .18 * np.sin(TAU * 3 * f * t)) * env(len(t), .004, .03)
def relay(): d = .2; t = T(d); return np.sin(TAU * 95 * t) * np.exp(-t * 34) * 1.1 + filt(noise(d), 1100) * np.exp(-t * 230) + .4 * modes([1300, 2100], [60, 80], [1, .7], d)
def tick(f): d = .05; t = T(d); return np.sin(TAU * f * t) * np.exp(-t * 95) + .3 * filt(noise(d), 4000) * np.exp(-t * 400)
def blip(f): d = .16; t = T(d); return np.sin(TAU * (f * t + f * .25 * t * t / d)) * np.exp(-t * 26) * env(len(t), .004, .03)

# ---------- cảnh 1: lắp thiết bị
HEAVY = {"rails": .1, "patch": .15, "brush": .05, "switch": .3, "firewall": .3, "fan": .35, "server": .65, "storage": .95, "ups": 1., "hero": .7}
for name, rk, u, kind, t0, t1 in TL.DEV:
    w = HEAVY[kind]; pan = -.35 if rk == "A" else .4; a = 95 if kind == "hero" else t0 + (t1 - t0) * .52; d = (t1 - a) / TL.FPS
    put(whoosh(.34, 220, 1500 - 600 * w), t0 + 1, .12 + .16 * w, pan); put(slide(d, w), a, .10 + .16 * w, pan); put(lock(w), t1 - .1, .30 + .50 * w if kind != "rails" else .26, pan, .32)
    if kind not in ("rails", "brush") and t1 % 2 == 0: put(screw(rng.uniform(.22, .29)), t1 + .6, .13, pan, .3)
put(whoosh(.5, 400, 2600), TL.LID[0], .22, -.3); put(slide(.24, .2), TL.LID[1] - 6, .30, -.3); put(lock(.28), TL.LID[1] - .1, .55, -.3)

# ---------- cảnh 2: cắm dây
t = T(.9); put(filt(noise(.9), 1800, 7000) * np.linspace(0, 1, len(t)) ** 2 * .5 * env(len(t), .2, .03), TL.HERO_IN - 21.5, .22, 0, .15); put(snap(.92), TL.HERO_IN - .2, 1.45, 0, .22); put(lock(.1), TL.HERO_IN - .2, .28, 0, .2)
for w, i, j, c, ta, tb in TL.cables():
    pan = (i - 11.5) / 14
    if i != TL.HERO_PORT or w == "B": put(snap(rng.uniform(.9, 1.15)), ta - .2, rng.uniform(.42, .60), pan, .2)
    put(snap(rng.uniform(.8, 1.0)), tb - .2, rng.uniform(.28, .42), pan, .2)
put(whoosh(1.3, 300, 2400), 164, .30)

# ---------- cảnh 3: bật nguồn, quạt quay lên, đèn sáng dần
put(relay(), TL.PRESS - .3, 1.05, .1, .35); put(beep(2050, .11), TL.LCD_ON + 1, .30, .1); put(beep(2750, .16), TL.LCD_ON + 5, .30, .1)
ON = min(TL.POWER[k] for k in TL.POWER if k != "ups"); s0 = ON / TL.FPS; n = Nn - int(s0 * SR); t = np.arange(n) / SR; up = 1 - np.exp(-t / 1.1); rpm = 38 + 150 * up
fan = filt(rng.standard_normal(n), 140, 2100) * .30 * up ** 1.5 + .16 * np.sin(TAU * np.cumsum(rpm) / SR) * up + .07 * np.sin(TAU * np.cumsum(rpm * 2.02) / SR + 1) * up + .035 * np.sin(TAU * np.cumsum(rpm * 7) / SR) * up
duck = np.ones(n); cl = int((TL.DOOR["B"][1] / TL.FPS - s0) * SR); ramp = np.clip((np.arange(n) - cl + .35 * SR) / (.4 * SR), 0, 1); muf = filt(fan, 40, 420); fan = fan * (1 - ramp) + muf * ramp * 1.1       # cửa kính đóng -> tiếng quạt nghẹt lại
fan *= np.clip((DUR - s0 - t) / .5, 0, 1); i0 = int(s0 * SR); g = .34; rr = filt(rng.standard_normal(n), 300, 1800) * .05 * up
DRY[i0:i0 + n, 0] += fan * g + rr * (1 - ramp); DRY[i0:i0 + n, 1] += np.roll(fan, 311) * g + np.roll(rr, 977) * (1 - ramp)
for k, (nm, f) in enumerate(sorted(TL.POWER.items(), key=lambda q: q[1])):
    if nm != "ups": put(relay(), f - .2, .22, rng.uniform(-.4, .4)); put(tick(900 + 110 * k), f + 1, .26, rng.uniform(-.5, .5), .5)
for sw, pan in (("switchA", -.3), ("swB", .35), ("switchB", -.3)):
    for q in range(8): put(tick(2100 + 120 * q), TL.POWER[sw] + TL.LINK + q, .12, pan, .5)

# ---------- cảnh 4: dữ liệu chạy
F = TL.FLOW; put(whoosh(.55, 500, 4200), F["globe"][0], .34, -.1, .5)
for k, (nm, f) in enumerate((("globe", 440), ("fw", 554), ("sw", 659), ("patch", 740), ("out", 880))): put(blip(f), F[nm][0] + 1, .34, -.3 + .15 * k, .6)
for k, f in enumerate(range(F["sw"][0], TL.S["4_data"][1] - 4, 4)): put(blip([1318, 1568, 1760, 2093, 1568, 1760][k % 6]), f, .060, .5 * np.sin(k * 1.3), .7)
for (nm, f), h in zip(TL.GEAR, (988, 1175, 1319, 1568)): put(beep(h, .13), f, .15, .5, .55); put(tick(h * 2), f, .16, .5, .5)
# ---------- cảnh 5: đóng cửa
for rk, pan in (("A", -.35), ("B", .4)):
    a, b = TL.DOOR[rk]; put(whoosh((b - a) / TL.FPS + .1, 120, 900), a, .50, pan); put(lock(.85), b - .1, .95, pan, .45); put(snap(.6), b + 2.2, .42, pan, .3)
t = T(1.5); put(np.sin(TAU * 48 * t) * np.exp(-t * 2.6) * env(len(t), .01, .3), TL.DOOR["B"][1], .55, 0, .2)

# ---------- phòng kín vang nhẹ + cân mức
n = int(.9 * SR); t = np.arange(n) / SR; ir = np.stack([filt(rng.standard_normal(n), 250, 5200) * np.exp(-t * 7.5) for _ in range(2)], 1); ir[:int(.008 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0))
room = filt(rng.standard_normal(Nn), 40, 180) * .010
mix = DRY + np.stack([fftconvolve(WET[:, c], ir[:, c])[:Nn] for c in range(2)], 1) * .9 + room[:, None]; mix = mix[:int(DUR * SR)]; mix[-int(.12 * SR):] *= np.linspace(1, 0, int(.12 * SR))[:, None]; mix = np.tanh(mix * 1.15); mix *= .89 / np.abs(mix).max(); sf.write(ROOT / "audio/mix.wav", mix, SR, subtype="PCM_24")
if "--check" in sys.argv:
    for nm, a, b in TL.SHOTS: x = mix[int(a / TL.FPS * SR):int(b / TL.FPS * SR)]; print(f"{nm:8s} rms {20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9):6.1f} dB  đỉnh {20 * np.log10(np.abs(x).max() + 1e-9):6.1f} dB")
print("Xong", round(len(mix) / SR, 2), "s")
