"""Vẽ các màn hình nhỏ: LCD của UPS, LCD firewall, màn hình máy tính, điện thoại IP."""
import pathlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = pathlib.Path(__file__).resolve().parent; T = R / "tex"; T.mkdir(exist_ok=True)
F = lambda n, s: ImageFont.truetype(str(R / "fonts" / n), s); B, M, J = "BeVietnamPro-Bold.ttf", "BeVietnamPro-Medium.ttf", "JetBrainsMono.ttf"
def ups():
    im = Image.new("RGB", (880, 500), (8, 46, 92)); d = ImageDraw.Draw(im); w = (215, 240, 255)
    d.text((40, 24), "ON LINE", font=F(B, 78), fill=w); d.text((840, 34), "50.0 Hz", font=F(J, 52), fill=(140, 200, 245), anchor="ra"); d.line((40, 130, 840, 130), fill=(60, 130, 190), width=4)
    for i, (a, b) in enumerate((("VÀO", "221 V"), ("RA", "220 V"), ("TẢI", "38 %"))): x = 40 + i * 275; d.text((x, 150), a, font=F(M, 40), fill=(140, 200, 245)); d.text((x, 200), b, font=F(J, 72), fill=w)
    d.text((40, 318), "PIN", font=F(M, 40), fill=(140, 200, 245)); d.rounded_rectangle((40, 380, 690, 456), 12, outline=w, width=5)
    for i in range(10): d.rectangle((54 + i * 63, 394, 54 + i * 63 + 52, 442), fill=(90, 235, 140))
    d.text((840, 384), "100%", font=F(J, 60), fill=w, anchor="ra"); im.save(T / "ups.png")
def fw():
    im = Image.new("RGB", (540, 170), (6, 40, 74)); d = ImageDraw.Draw(im); d.text((24, 12), "WAN  1 Gbps", font=F(J, 50), fill=(215, 240, 255)); d.text((24, 86), "BẢO VỆ: BẬT", font=F(B, 50), fill=(100, 240, 150)); im.save(T / "fw.png")
def pc():
    W, H = 1600, 900; im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H): k = y / H; d.line((0, y, W, y), fill=(int(8 + 14 * k), int(34 + 40 * k), int(84 + 70 * k)))
    gl = Image.new("RGB", (W, H)); g = ImageDraw.Draw(gl); g.ellipse((500, 60, 1100, 560), fill=(20, 110, 150)); im = Image.blend(im, Image.composite(gl.filter(ImageFilter.GaussianBlur(120)), im, Image.new("L", (W, H), 255)), .35); d = ImageDraw.Draw(im)
    cx, cy = W // 2, 330
    for r in (230, 155, 80): d.arc((cx - r, cy - r, cx + r, cy + r), 222, 318, fill=(90, 245, 170), width=34)
    d.ellipse((cx - 28, cy - 6, cx + 28, cy + 50), fill=(90, 245, 170))
    d.text((cx, 500), "ĐÃ KẾT NỐI", font=F(B, 150), fill=(255, 255, 255), anchor="mm"); d.text((cx, 640), "1 Gbps  ·  2 ms", font=F(J, 76), fill=(150, 215, 255), anchor="mm")
    d.rectangle((0, H - 74, W, H), fill=(10, 18, 34))
    for i, c in enumerate(((60, 150, 255), (255, 190, 50), (90, 220, 130), (240, 90, 80))): d.rounded_rectangle((640 + i * 84, H - 62, 690 + i * 84, H - 12), 12, fill=c)
    im.save(T / "pc.png")
def phone():
    im = Image.new("RGB", (480, 300), (10, 52, 98)); d = ImageDraw.Draw(im); d.text((240, 92), "Lễ tân", font=F(B, 78), fill=(255, 255, 255), anchor="mm"); d.text((240, 196), "Máy lẻ 101", font=F(M, 54), fill=(150, 215, 255), anchor="mm"); im.save(T / "phone.png")
ups(); fw(); pc(); phone(); print("ok")
