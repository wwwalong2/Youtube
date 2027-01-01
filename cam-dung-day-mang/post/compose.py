"""Hậu kỳ: khung hình Blender -> video 1080p24 (chỉnh màu, zoom nhẹ, tên phim, vòng tròn khép kiểu phim câm, thẻ kết, ghép âm thanh).
compose.py <thư mục khung> <video ra>"""
import sys, subprocess, pathlib, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / "blender")); import story
SRC, OUT = pathlib.Path(sys.argv[1]), sys.argv[2]; W, H = 1920, 1080; FPS = 24
F = lambda n, s: ImageFont.truetype(str(ROOT / "assets/fonts" / n), s); rng = np.random.default_rng(1)
ZOOM = {"03": .035, "04": .07, "09": .03, "10": .04, "12": .06, "15": .025, "16": .04, "18": .05}   # đẩy máy nhẹ cho cảnh máy tĩnh
yy, xx = np.mgrid[0:H, 0:W].astype("f4"); VIG = 1 - .30 * np.clip(np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)) - .55, 0, 1)[..., None] ** 1.5
GRAIN = [rng.normal(0, 2.1, (H, W, 1)).astype("f4") for _ in range(6)]
def grade(im, k):
    a = np.asarray(im, "f4"); lum = a.mean(2, keepdims=True); a = lum + (a - lum) * 1.14; x = np.clip(a / 255, 0, 1); x = x + .10 * (x * x * (3 - 2 * x) - x) + .045 * x * (1 - x) * 4; return np.clip(x * 255 * VIG + GRAIN[k % 6], 0, 255).astype("u1")
def text_layer(lines):
    """lines: (chữ, font, cỡ, màu, y) -> lớp RGBA có viền + bóng"""
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for t, f, s, c, y in lines: d.text((W / 2, y), t, font=F(f, s), fill=c, anchor="mm", stroke_width=max(4, s // 13), stroke_fill=(18, 20, 40, 255))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(L.getchannel("A").filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * .6))); o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); o.alpha_composite(sh, (0, 12)); o.alpha_composite(L); return o
def pop(base, layer, k, cx=W / 2, cy=H / 2, ang=0):
    if k <= .01: return base
    l = layer.rotate(ang, Image.BICUBIC, center=(cx, cy)) if ang else layer
    if abs(k - 1) > .002: l = l.transform((W, H), Image.AFFINE, (1 / k, 0, cx - cx / k, 0, 1 / k, cy - cy / k), Image.BICUBIC)
    b = base.convert("RGBA"); b.alpha_composite(l); return b.convert("RGB")
def iris(im, cx, cy, r):
    m = Image.new("L", (W // 2, H // 2), 0); ImageDraw.Draw(m).ellipse([(cx - r) / 2, (cy - r) / 2, (cx + r) / 2, (cy + r) / 2], fill=255); m = m.resize((W, H), Image.BICUBIC); return Image.composite(im, Image.new("RGB", (W, H), (10, 8, 12)), m)
TITLE = text_layer([("CẤM ĐỤNG VÀO", "Bangers-Regular.ttf", 150, (255, 255, 255, 255), 345), ("DÂY MẠNG!", "Bangers-Regular.ttf", 260, (255, 205, 50, 255), 615)])
def endcard(t, bg):
    im = bg.copy(); e = story.ease; A = text_layer([("1 sợi dây + 1 con vịt", "BeVietnamPro-ExtraBold.ttf", 104, (255, 255, 255, 255), 370)]); B = text_layer([("= SẬP CẢ CÔNG TY", "Bangers-Regular.ttf", 210, (255, 205, 50, 255), 610)]); C = text_layer([("Theo dõi kênh để xem thêm chuyện dân IT", "BeVietnamPro-Bold.ttf", 52, (200, 225, 255, 255), 800)])
    return im, [(A, .10), (B, .55), (C, 1.15)]
def main():
    shots, n = story.build(); cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(ROOT / "audio/mix.wav"), "-c:v", "libx264", "-preset", "medium", "-crf", CRF, "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "224k", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-ar", "48000", "-movflags", "+faststart", "-shortest", OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE); miss = 0; last = None; cache = (None, None)
    for s in shots:
        nm = s.name.split("_")[0]
        for k in range(s.n):
            f = s.f0 + k // s.step * s.step; fp = SRC / f"{f:05d}.png"; t = k / FPS
            if fp.exists():
                if cache[0] != f: cache = (f, Image.open(fp).convert("RGB").resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.0, 55, 2)))
                last = cache[1]
            else: miss += 1
            im = last if last is not None else Image.new("RGB", (W, H)); z = ZOOM.get(nm, 0) * story.ease("io", t / s.dur)
            if z: w, h = W / (1 + z), H / (1 + z); im = im.resize((W, H), Image.BICUBIC, box=((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2))
            g = Image.fromarray(grade(im, s.f0 + k))
            if nm == "01" and .2 < t < 2.9: q = story.ease("back", min(1, (t - .2) / .35)) * (1 if t < 2.65 else 1 - story.ease("in", (t - 2.65) / .25)); g = pop(g, TITLE, q, W / 2, 500, 3 * math.sin(t * 5) * .5 - 2)
            if nm == "01" and t < .5: g = iris(g, W / 2, H / 2, 1150 * story.ease("io", t / .5))
            if nm == "18" and t > s.dur - .70: u = min(1, (t - (s.dur - .70)) / .45); r = 1700 + (215 - 1700) * story.ease("out", u); r = r if t < s.dur - .13 else 215 * max(0, (s.dur - t) / .13); g = iris(g, IX, IY, r)
            p.stdin.write(g.tobytes())
    bg = Image.new("RGB", (W, H), (20, 34, 66)); d = ImageDraw.Draw(bg); R0 = math.hypot(W, H)
    for k in range(18): a0, a1 = k * 20, k * 20 + 10; d.pieslice([W / 2 - R0, H / 2 - R0, W / 2 + R0, H / 2 + R0], a0, a1, fill=(26, 44, 84))
    bg, Ls = endcard(0, bg); N = round(story.END * FPS)
    for k in range(N):
        t = k / FPS; im = bg
        for l, t0 in Ls:
            if t > t0: im = pop(im, l, story.ease("back", min(1, (t - t0) / .3)), W / 2, 560)
        if t < .3: im = iris(im, W / 2, H / 2, 1150 * story.ease("io", t / .3))
        if k >= N - 8: im = Image.blend(im, Image.new("RGB", (W, H)), (k - (N - 8) + 1) / 8)
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait(); print("Xong", OUT, "| thiếu khung:", miss)
CRF = sys.argv[3] if len(sys.argv) > 3 else "18"
IX, IY = 415, 590   # tâm vòng tròn khép: mặt Fresher ở cảnh cuối
if __name__ == "__main__": main()
