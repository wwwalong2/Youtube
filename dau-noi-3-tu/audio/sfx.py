"""Bộ tiếng cơ khí tổng hợp bằng numpy (kế thừa từ ../lap-tu-mang/audio). put(tiếng, khung, độ to, trái/phải, độ vang)"""
import sys, pathlib, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / "blender")); import tl as TL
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

