"""Âm thanh khớp hình cho video đấu nối 3 tủ -> audio/mix.wav. Mốc lấy từ blender/tl.py. --check để in mức âm."""
from sfx import *
S = TL.S
def creak(d=.5): t = T(d); return filt(noise(d), 300, 1400) * (.3 + .7 * (np.sin(TAU * 23 * t) > .2)) * env(len(t), .05, .15) * .5
def bell(d): t = T(d); hit = (t * 21) % 1; return sum(g * np.sin(TAU * f * t) for f, g in ((1710, 1), (2280, .7), (3960, .4), (5300, .25))) * np.exp(-hit * 2.6) * env(len(t), .01, .25) * .35
def hum(d, f=50): t = T(d); return (np.sin(TAU * f * t) + .5 * np.sin(TAU * 2 * f * t) + .25 * np.sin(TAU * 4 * f * t)) * env(len(t), .3, .3)
def toggle(): return relay() * .8 + np.pad(snap(.55), (0, max(0, len(relay()) - len(snap(.55)))))[:len(relay())] * .8
def whir(d): t = T(d); f = np.linspace(95, 150, len(t)); return filt(((np.cumsum(f) / SR) % 1 - .5) * .8 + noise(d) * .12, 200, 3200) * env(len(t), .04, .06)
# mở đầu: ba cửa bật mở
for n, pan in (("db", -.45), ("rk", 0), ("ac", .45)): a, b = TL.OPEN[n]; put(snap(.6), a - .5, .9, pan, .35); put(whoosh((b - a) / TL.FPS, 150, 1100), a, .45, pan); put(creak(), a + 4, .16, pan); put(lock(.5), b - 1, .34, pan, .4)
put(hum(3.5), 0, .035)
# 1. tủ điện
put(whoosh(.5), S["b1"][0] - 4, .30)
for i, t in enumerate((100, 104)): put(lock(.35), t - .1, .42, -.3 + .6 * i)
for i, (n, p, tag, r, t) in enumerate(TL.MODS): pan = -.5 + i / 6; put(whoosh(.35, 300, 1800), t - 11, .15, pan); put(lock(.30), t - .1, .62, pan, .3); put(snap(.75), t + .4, .50, pan, .25)
for i in range(39): f = TL.WIRE0 + i * TL.WIRE_STEP + TL.WIRE_DUR; put(snap(rng.uniform(.8, 1.2)), f - .3, rng.uniform(.14, .26), rng.uniform(-.5, .5), .2)
put(whoosh(2.3, 400, 2600), S["b2"][0], .16); put(slide(.35, .05), TL.HERO_IN - 8, .16); put(snap(.7), TL.HERO_IN - .2, .75)
a, b = TL.HERO_SCREW; put(whir((b - a) / TL.FPS), a, .34, .2, .2); put(lock(.1), b - .4, .45, .2)
for t, g in ((260, .55), (263, .6), (TL.HERO_ON, 1.15), (269, .6), (271, .55)): put(toggle(), t - .3, g, 0, .35)
# 2. tủ rack
put(whoosh(.55), S["c1"][0] - 4, .32); put(snap(1.15), TL.FIB[0] - .2, .85, -.1); put(snap(1.05), TL.FIB[1] - .2, .95, .2)
for k, f in enumerate(range(TL.FIB_ON, S["c1"][1], 6)): put(blip([880, 1175, 1319, 1568][k % 4]), f, .22, .2, .6)
for i, k, ta, tb in TL.cords(): pan = (i - 11.5) / 14; put(snap(rng.uniform(.9, 1.15)), ta - .2, rng.uniform(.42, .60), pan, .2); put(snap(rng.uniform(.8, 1)), tb - .2, rng.uniform(.28, .42), pan, .2)
put(whoosh(.5), S["c3"][0] - 4, .26)
for i, t in enumerate(TL.PDU_IN): put(lock(.45), t - .1, .55, -.1 + .1 * i)
put(screw(.26), TL.PE_LUG - 2, .16, -.5); put(relay(), TL.UPS_ON - 2.3, 1., .1, .35); put(beep(2050, .11), TL.UPS_ON + 3, .26, .1); put(beep(2750, .16), TL.UPS_ON + 7, .26, .1)
# 3. tủ access control
put(whoosh(.55), S["d1"][0] - 4, .30)
for n, w, p in (("psu", .5, -.3), ("bat", .95, -.35), ("ctl", .25, .3), ("rly", .2, .1), ("fuse", .05, 0)): put(whoosh(.35), TL.AC[n] - 11, .18, p); put(lock(w), TL.AC[n] - .1, .50 + .3 * w, p, .3)
for i in range(20): put(snap(rng.uniform(.9, 1.2)), TL.DOT[0] + 48 * i / 19 + 11.5, .24, rng.uniform(-.4, .5), .2)
put(relay(), TL.CTL_ON - .3, .6, .2)
for i in range(7): put(tick(1500 + 160 * i), TL.CTL_ON + i * 1.2, .22, .3, .5)
for k, f in enumerate(range(TL.LOCK_FLOW, S["d2"][1], 4)): put(blip([659, 784, 988, 1175][k % 4]), f, .15, -.2 + .08 * k, .6)
# quẹt thẻ
put(whoosh(.5), S["d3"][0] - 4, .26); put(beep(1960, .10), TL.TAP, .42, .35, .4); put(beep(2620, .16), TL.TAP + 3, .42, .35, .4); put(relay(), TL.REL1 - .2, 1.0, .1, .5); put(creak(.9), TL.SW1[0] + 2, .14); put(whoosh(1.1, 110, 700), TL.SW1[0], .48)
# báo cháy
put(whoosh(.4), S["d4"][0] - 3, .22); n = S["d4"][1] - TL.FIRE; put(bell(n / TL.FPS), TL.FIRE, .50, .3, .45); put(lock(.9), TL.REL2 - .2, 1.0, .1, .5); put(relay(), TL.REL2 - .2, .9, .1, .4); put(whoosh(1.2, 110, 800), TL.SW2[0], .55)
# kết
e = S["e"][0]; put(whoosh(.7, 300, 3000), e - 3, .36)
for k, f in enumerate(range(e + 2, TL.CLOSE["db"][0], 4)): put(blip([440, 659, 554, 880, 740, 988][k % 6]), f, .13, .6 * np.sin(k * 1.7), .7)
put(hum(4.2), e, .05); d = 4.2; t = T(d); fan = filt(noise(d), 140, 2000) * .10 + .05 * np.sin(TAU * 176 * t); put(fan * env(len(t), .5, .6), e, .55, 0, .1)
for n, pan in (("db", -.45), ("ac", .45), ("rk", 0)): a, b = TL.CLOSE[n]; put(whoosh((b - a) / TL.FPS, 120, 900), a, .40, pan); put(lock(.85), b - .1, .85, pan, .45); put(snap(.6), b + 2, .40, pan, .3)
t = T(1.1); put(np.sin(TAU * 48 * t) * np.exp(-t * 2.8) * env(len(t), .01, .3), TL.CLOSE["rk"][1], .5, 0, .2)
# phòng vang nhẹ + cân mức
n = int(.9 * SR); t = np.arange(n) / SR; ir = np.stack([filt(rng.standard_normal(n), 250, 5200) * np.exp(-t * 7.5) for _ in range(2)], 1); ir[:int(.008 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0))
mix = DRY + np.stack([fftconvolve(WET[:, c], ir[:, c])[:Nn] for c in range(2)], 1) * .9 + (filt(rng.standard_normal(Nn), 40, 180) * .010)[:, None]; mix = mix[:int(DUR * SR)]; mix[-int(.15 * SR):] *= np.linspace(1, 0, int(.15 * SR))[:, None]; mix = np.tanh(mix * 1.15); mix *= .89 / np.abs(mix).max(); sf.write(ROOT / "audio/mix.wav", mix, SR, subtype="PCM_24")
if "--check" in sys.argv:
    for nm, a, b in TL.SHOTS: x = mix[int(a / TL.FPS * SR):int(b / TL.FPS * SR)]; print(f"{nm:3s} rms {20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9):6.1f}  đỉnh {20 * np.log10(np.abs(x).max() + 1e-9):6.1f} dB")
print("Xong", round(len(mix) / SR, 2), "s")
