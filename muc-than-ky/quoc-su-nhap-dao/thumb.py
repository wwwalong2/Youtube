"""Ảnh bìa 1280x720: trưởng thôn sau lưỡi kiếm | quốc sư (hình gốc, đã nâng nét) -> thumbnail.jpg"""
import cv2, numpy as np, pathlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter
P = pathlib.Path(__file__).parent; B = P/"build/clip"; W, H = 1280, 720
a = cv2.imread(str(B/"blade/0030.jpg")).astype(np.float32); b = cv2.imread(str(B/"face/0014.jpg")).astype(np.float32)
def place(im, z, cx, cy, x, y): s = W/1920*z; return cv2.warpAffine(im, np.float32([[s, 0, x-cx*s], [0, s, y-cy*s]]), (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
L = place(a, 1.06, 880, 470, 400, 300); R = place(b, 1.0, 960, 500, 960, 300)
R = R*np.float32([1.16, 1.0, .86])+np.float32([10, 2, 0])                              # ngả xanh lạnh, đối lại nửa vàng
xx = np.arange(W, dtype=np.float32); m = np.clip((xx-655)/50, 0, 1)[None, :, None]; im = L*(1-m)+R*m
yy = np.arange(H, dtype=np.float32)[:, None, None]; im *= 1-.82*np.clip((yy-400)/240, 0, 1); im = np.clip((im-128)*1.08+132, 0, 255).astype(np.uint8)
g = Image.fromarray(im[..., ::-1]).convert("RGBA"); F = lambda n, s: ImageFont.truetype(str(P/"fonts"/n), s)
T = [((W//2, 474), "CHỈ MỘT KIẾM", F("BeVietnamPro-SemiBold.ttf", 76), (255, 255, 255, 255), 6, (0, 0, 0, 210)), ((W//2, 592), "Quốc Sư Nhập Đạo", F("Charm-Bold.ttf", 146), (255, 214, 96, 255), 7, (190, 60, 0, 230))]
for xy, t, f, fill, st, glow in T[::-1]:
    o = Image.new("RGBA", (W, H)); ImageDraw.Draw(o).text(xy, t, font=f, fill=glow, anchor="mm", stroke_width=st+8, stroke_fill=glow); g = Image.alpha_composite(g, o.filter(ImageFilter.GaussianBlur(14)))
for xy, t, f, fill, st, glow in T: ImageDraw.Draw(g).text(xy, t, font=f, fill=fill, anchor="mm", stroke_width=st, stroke_fill=(20, 8, 4, 255))
g.convert("RGB").save(P/"thumbnail.jpg", quality=93)
