"""Hậu kỳ: khung hình Blender -> video dọc 1080x1920, 24 khung/giây (chỉnh màu, hào quang đèn LED, tối góc, hạt phim, ghép tiếng).
compose.py <thư mục khung> <video ra> [crf] [--every N] [--khong-chu]   (--every: khung nháp render cách N khung)"""
import sys, re, subprocess, pathlib, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageFilter, ImageDraw, ImageFont
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / "blender")); import tl as TL
A = [a for a in sys.argv[1:] if not a.startswith("--")]; EV = int(sys.argv[sys.argv.index("--every") + 1]) if "--every" in sys.argv else 1
if EV > 1: A.remove(str(EV))
SRC, OUT, CRF = pathlib.Path(A[0]), A[1], A[2] if len(A) > 2 else "17"; W, H = 1080, 1920
yy, xx = np.mgrid[0:H, 0:W].astype("f4"); VIG = (1 - .34 * np.clip(np.hypot((xx - W / 2) / (W * .72), (yy - H / 2) / (H * .60)) - .45, 0, 1) ** 1.4)[..., None]
rng = np.random.default_rng(1); GRAIN = [rng.normal(0, 1.5, (H, W, 1)).astype("f4") for _ in range(6)]
GLOW = {"c1": .5, "c3": .5, "d2": .4, "d3": .5, "d4": .6, "e": .5, "a": .4}
FD = ROOT.parent / "lap-tu-mang/assets/fonts"; font = lambda n, z: ImageFont.truetype(str(FD / n), z)
def caption(title="", sub=""):
    """chữ đầu khung: tên tủ (kèm nền tối mờ dần) hoặc một dòng giải thích"""
    L = Image.new("RGBA", (W, H))
    if title: g = np.zeros((H, W, 4), "u1"); yv = np.arange(H) / H; g[..., 3] = (np.clip(1 - np.abs(yv - .135) / .135, 0, 1) ** .8 * 175).astype("u1")[:, None]; L.alpha_composite(Image.fromarray(g, "RGBA"))
    d = ImageDraw.Draw(L); pick = lambda ch, fn, z: font("JetBrainsMono.ttf" if ch in "→" else fn, z)          # phông chữ Việt không có dấu mũi tên
    def line(t, y, fn, z, c):
        part = re.findall("→|[^→]+", t); wid = lambda z: [d.textlength(q, font=pick(q, fn, z)) for q in part]
        while sum(wid(z)) > W - 120: z -= 1
        sh = Image.new("RGBA", (W, H)); ds = ImageDraw.Draw(sh); x = (W - sum(wid(z))) / 2; pos = []
        for q, w in zip(part, wid(z)): pos.append((x, q)); x += w
        for x, q in pos: ds.text((x, y + 2), q, font=pick(q, fn, z), fill=(0, 0, 0, 255), anchor="lm", stroke_width=3)
        L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7))); [d.text((x, y), q, font=pick(q, fn, z), fill=c, anchor="lm") for x, q in pos]
    if title: line(title, 216, "BeVietnamPro-Bold.ttf", 76, (255, 255, 255, 255)); d.rounded_rectangle((W / 2 - 46, 286, W / 2 + 46, 292), 3, fill=(40, 200, 255, 255))
    if sub: line(sub, 338, "BeVietnamPro-Medium.ttf", 46, (215, 236, 246, 255))
    a = np.asarray(L, "f4"); return a[..., :3], a[..., 3:] / 255
CAPS = {}
if "--khong-chu" not in sys.argv:
    for i, (n, t, u) in enumerate(TL.CAP): CAPS[n] = (caption(t), caption(sub=u), i == 0 or TL.CAP[i - 1][1] != t, i == len(TL.CAP) - 1 or TL.CAP[i + 1][1] != t)   # hai cảnh liền nhau cùng tên tủ: tên đứng yên
def grade(f):
    fp = SRC / f"{f // EV * EV:05d}.png"; name = next(n for n, a, b in TL.SHOTS if a <= f < b)
    if not fp.exists(): return None
    im = Image.open(fp).convert("RGB"); lo = np.asarray(im.resize((270, 480), Image.BILINEAR), "f4") / 255
    a = np.asarray(im.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.8, 60, 2)), "f4") / 255
    # hào quang: chỉ lấy phần màu rực và sáng (đèn LED, mũi tên), bỏ mảng trắng của đèn trần
    mx, mn = lo.max(2, keepdims=True), lo.min(2, keepdims=True); hot = lo * np.clip((mx - .62) / .3, 0, 1) * np.clip((mx - mn - .14) / .25, 0, 1); hi = Image.fromarray((np.clip(hot, 0, 1) * 255).astype("u1"))
    bl = sum(np.asarray(hi.filter(ImageFilter.GaussianBlur(r)).resize((W, H), Image.BILINEAR), "f4") / 255 * w for r, w in ((3, .9), (9, .9), (24, .8)))
    a = np.clip((a - .016) / .984, 0, 1); lum = a @ np.array([.2126, .7152, .0722], "f4"); a = lum[..., None] + (a - lum[..., None]) * 1.20; a = np.clip(a, 0, 1)
    s = a * a * (3 - 2 * a); a = a * .55 + s * .45; a = a * 1.06; a = 1 - (1 - np.clip(a, 0, 1)) * (1 - np.clip(bl * GLOW.get(name, .25), 0, 1))
    fade = 1.0 if f < TL.END - 9 else 1 - ((f - TL.END + 10) / 10) ** 1.5
    a = a * 255 * VIG
    if name in CAPS:
        p, q = next((p, q) for n, p, q in TL.SHOTS if n == name); T, U, first, last = CAPS[name]; kin, kout = min(1, (f - p + 1) / 7), max(0, min(1, (q - f) / 5))
        for (c, al), k in ((T, (kin if first else 1) * (kout if last else 1)), (U, kin * kout)): a = a * (1 - al * k) + c * al * k
    return np.clip(a * fade + GRAIN[f % 6], 0, 255).astype("u1").tobytes()
def main():
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(TL.FPS), "-i", "-", "-i", str(ROOT / "audio/mix.wav"), "-c:v", "libx264", "-preset", "medium", "-crf", CRF, "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "224k", "-af", "loudnorm=I=-16:TP=-2:LRA=14,alimiter=limit=0.75:level=false", "-ar", "48000", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    miss, last = 0, bytes(W * H * 3)
    with ThreadPoolExecutor(4) as ex:
        for i in range(0, TL.END, 16):
            for b in ex.map(grade, range(i, min(TL.END, i + 16))):
                if b is None: miss += 1
                else: last = b
                p.stdin.write(last)
    p.stdin.close(); print("Xong", OUT, "| thiếu khung:", miss, "| mã ffmpeg:", p.wait())
if __name__ == "__main__": main()
