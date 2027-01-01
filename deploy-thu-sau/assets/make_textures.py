"""Vẽ các texture tĩnh: giấy nhớ, nhãn nút, đồng hồ, điện thoại, nhãn thùng hàng, cốc..."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import pathlib, random
H = pathlib.Path(__file__).parent; T = H/"tex"; T.mkdir(exist_ok=True)
def F(n, s): return ImageFont.truetype(str(H/"fonts"/n), s)
HAND, BOLD, XB, MED, BANG = "PatrickHand-Regular.ttf","BeVietnamPro-Bold.ttf","BeVietnamPro-ExtraBold.ttf","BeVietnamPro-Medium.ttf","Bangers-Regular.ttf"
def ct(d, xy, t, f, fill, **k): d.text(xy, t, font=f, fill=fill, anchor="mm", **k)

# giấy nhớ
im = Image.new("RGB",(512,512),(255,214,64)); d = ImageDraw.Draw(im)
for y in range(512):
    c = 1-0.10*(y/512); d.line([(0,y),(512,y)], fill=(int(255*c),int(212*c),int(62*c)))
ct(d,(256,110),"CẤM",F(HAND,150),(190,20,20)); ct(d,(256,250),"DEPLOY",F(HAND,142),(25,25,35)); ct(d,(256,385),"THỨ 6 !!!",F(HAND,128),(190,20,20))
d.line([(70,452),(440,446)],fill=(190,20,20),width=8); d.line([(90,468),(425,464)],fill=(190,20,20),width=6)
im.save(T/"note.png")
# giấy nhớ phụ
im = Image.new("RGB",(512,512),(255,150,170)); d = ImageDraw.Draw(im)
ct(d,(256,200),"Uống nước!",F(HAND,100),(60,20,40)); ct(d,(256,330),"(không phải cà phê)",F(HAND,58),(60,20,40)); im.save(T/"note2.png")

# mặt trước nút DEPLOY: sọc cảnh báo + chữ
W,Hh = 1024,300; im = Image.new("RGB",(W,Hh),(245,190,20)); d = ImageDraw.Draw(im)
for x in range(-400,W+400,110): d.polygon([(x,0),(x+55,0),(x+55-300,Hh),(x-300,Hh)],fill=(22,22,24))
d.rounded_rectangle((130,45,W-130,Hh-45),26,fill=(20,20,22)); ct(d,(W/2,Hh/2-6),"DEPLOY",F(XB,170),(255,255,255)); im.save(T/"deploy.png")

# đồng hồ
for n,t in (("clock1","16:58"),("clock2","16:59")):
    im = Image.new("RGB",(1024,420),(4,4,6)); d = ImageDraw.Draw(im)
    g = Image.new("RGB",im.size,(0,0,0)); gd = ImageDraw.Draw(g)
    for dd in (gd,):
        ct(dd,(512,95),"THỨ SÁU",F(XB,92),(255,70,40)); ct(dd,(512,270),t,F(XB,235),(255,120,50))
    im = Image.composite(g,im,g.convert("L").point(lambda v:255 if v>8 else 0)); b = g.filter(ImageFilter.GaussianBlur(14))
    im = ImageChops.screen(g,b); im.save(T/f"{n}.png")

# điện thoại
W,Hh = 720,1480; im = Image.new("RGB",(W,Hh)); d = ImageDraw.Draw(im)
for y in range(Hh): k=y/Hh; d.line([(0,y),(W,y)],fill=(int(70-40*k),int(18+10*k),int(40+40*k)))
ct(d,(W/2,120),"16:59",F(BOLD,64),(255,255,255)); ct(d,(W/2,240),"Cuộc gọi đến…",F(MED,52),(230,210,220))
d.ellipse((190,350,530,690),fill=(250,205,70)); d.ellipse((270,450,320,515),fill=(20,20,20)); d.ellipse((400,450,450,515),fill=(20,20,20))
d.line([(245,415),(330,455)],fill=(20,20,20),width=20); d.line([(475,415),(390,455)],fill=(20,20,20),width=20); d.arc((285,560,435,660),180,360,fill=(20,20,20),width=18)
ct(d,(W/2,800),"SẾP",F(XB,140),(255,255,255)); d.rounded_rectangle((100,900,W-100,1010),55,fill=(225,40,50)); ct(d,(W/2,953),"99 cuộc gọi nhỡ",F(BOLD,56),(255,255,255))
d.ellipse((90,1170,290,1370),fill=(230,45,50)); d.ellipse((430,1170,630,1370),fill=(40,190,90))
for cx,a in ((190,135),(530,0)):
    q = Image.new("RGBA",(140,140),(0,0,0,0)); qd = ImageDraw.Draw(q); qd.arc((18,18,160,160),170,280,fill="white",width=26); q=q.rotate(a); im.paste(q,(cx-70,1200),q)
im.save(T/"phone.png")

# nhãn thùng hàng
im = Image.new("RGB",(1024,640),(250,248,240)); d = ImageDraw.Draw(im); red=(205,25,30)
d.rectangle((14,14,1010,626),outline=red,width=14); d.rectangle((14,14,1010,120),fill=red); ct(d,(512,64),"CONTAINER #01",F(XB,76),(255,255,255))
ct(d,(512,235),"HÀNG DỄ BUG",F(XB,118),red); ct(d,(512,345),"XIN NHẸ TAY",F(BOLD,66),(30,30,30))
d.line([(60,410),(964,410)],fill=(60,60,60),width=4)
d.text((70,435),"Gửi đến: KHÁCH HÀNG",font=F(BOLD,52),fill=(30,30,30)); d.text((70,515),"Bên trong: máy của em (vẫn chạy)",font=F(MED,46),fill=(30,30,30))
im.save(T/"label.png")
# ký hiệu mũi tên lên trên thùng
im = Image.new("RGBA",(512,512),(0,0,0,0)); d = ImageDraw.Draw(im); k=(70,40,20,255)
for x in (150,362): d.polygon([(x,60),(x+80,190),(x+30,190),(x+30,400),(x-30,400),(x-30,190),(x-80,190)],fill=k)
d.rectangle((60,430,452,460),fill=k); im.save(T/"arrows.png")
# cốc (quấn quanh thân)
im = Image.new("RGB",(1024,640),(240,238,232)); d = ImageDraw.Draw(im)
for cx in (512,):
    ct(d,(cx,200),"99% CÀ PHÊ",F(XB,120),(35,35,45)); ct(d,(cx,340),"1% CODE",F(XB,120),(210,60,40)); ct(d,(cx,460),"{ SENIOR DEV }",F(MED,60),(90,90,100))
im.save(T/"mug.png")
# sticker laptop
im = Image.new("RGB",(900,560),(150,154,160)); d = ImageDraw.Draw(im)
d.rounded_rectangle((60,70,500,300),40,fill=(255,255,255)); ct(d,(280,150),"IT WORKS ON",F(XB,54),(30,30,30)); ct(d,(280,225),"MY MACHINE",F(XB,58),(220,40,40))
d.ellipse((600,80,800,280),fill=(250,205,70)); ct(d,(700,178),":D",F(XB,110),(30,30,30)); d.rounded_rectangle((250,360,700,490),30,fill=(30,120,220)); ct(d,(475,422),"<Fresher/>",F(BOLD,66),(255,255,255)); im.save(T/"laptop.png")
