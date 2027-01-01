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
ct(d,(256,100),"CẤM ĐỤNG",F(HAND,124),(190,20,20)); ct(d,(256,240),"DÂY",F(HAND,150),(25,25,35)); ct(d,(256,380),"MẠNG !!!",F(HAND,132),(190,20,20))
d.line([(70,452),(440,446)],fill=(190,20,20),width=8); d.line([(90,468),(425,464)],fill=(190,20,20),width=6)
im.save(T/"note.png")
# giấy nhớ phụ
im = Image.new("RGB",(512,512),(255,150,170)); d = ImageDraw.Draw(im)
ct(d,(256,200),"Uống nước!",F(HAND,100),(60,20,40)); ct(d,(256,330),"(không phải cà phê)",F(HAND,58),(60,20,40)); im.save(T/"note2.png")

# nhãn switch
im = Image.new("RGB",(1400,220),(16,40,92)); d = ImageDraw.Draw(im)
d.text((45,110),"VỊT-NET",font=F(XB,118),fill=(255,205,60),anchor="lm"); d.text((1355,110),"SWITCH 16 CỔNG",font=F(BOLD,76),fill=(255,255,255),anchor="rm"); im.save(T/"switch.png")
im = Image.new("RGB",(1024,220),(238,240,244)); d = ImageDraw.Draw(im); ct(d,(512,108),"ROUTER WIFI",F(XB,120),(40,60,110)); im.save(T/"router.png")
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

# mặt gói tin
for k,(bg,fg) in enumerate((((196,142,88),(70,40,20)),)):
    im = Image.new("RGB",(512,512),bg); d = ImageDraw.Draw(im)
    for _ in range(2600): x,y=random.randrange(512),random.randrange(512); q=random.randint(-9,9); d.line([(x,y),(x+random.randint(4,18),y)],fill=tuple(c+q for c in bg))
    d.rectangle((216,0,296,512),fill=(228,196,140)); d.rounded_rectangle((70,300,442,450),18,fill=(250,248,240),outline=(200,40,40),width=8); ct(d,(256,372),"GÓI TIN",F(XB,84),(200,40,40)); im.save(T/"packet.png")
# biển cuối phim
im = Image.new("RGB",(1024,640),(250,248,240)); d = ImageDraw.Draw(im); red=(205,25,30)
d.rectangle((14,14,1010,626),outline=red,width=14); d.rectangle((14,14,1010,150),fill=red); ct(d,(512,80),"QUẢN LÝ DÂY CÁP",F(XB,92),(255,255,255))
ct(d,(512,265),"ĐÃ BUỘC GỌN",F(XB,122),(30,30,40)); ct(d,(512,400),"CẤM THÁO!",F(XB,112),red); ct(d,(512,540),"(kể cả khi nó kêu quạc quạc)",F(MED,54),(70,70,80)); im.save(T/"tag.png")
# cốc (quấn quanh thân)
im = Image.new("RGB",(1024,640),(240,238,232)); d = ImageDraw.Draw(im)
for cx in (512,):
    ct(d,(cx,190),"TẮT ĐI",F(XB,135),(210,60,40)); ct(d,(cx,335),"BẬT LẠI",F(XB,135),(35,35,45)); ct(d,(cx,465),"[ NETWORK ADMIN ]",F(MED,58),(90,90,100))
im.save(T/"mug.png")
# ổ cứng
im = Image.new("RGB",(700,1000),(226,229,233)); d = ImageDraw.Draw(im); d.rectangle((0,0,700,170),fill=(20,90,60)); ct(d,(350,85),"Ổ CỨNG",F(XB,110),(255,255,255)); ct(d,(350,330),"8 TB",F(XB,170),(30,30,40)); ct(d,(350,500),"Ảnh công ty",F(BOLD,66),(70,70,80)); ct(d,(350,590),"(cấm làm rơi)",F(MED,60),(200,40,40))
for k in range(46): d.rectangle((70+k*12,720,70+k*12+random.choice((3,5,8)),900),fill=(20,20,20))
im.save(T/"hdd.png")
