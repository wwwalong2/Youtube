"""Dựng hình: ảnh + bản đồ chiều sâu -> máy quay 2.5D, sương, hạt, kiếm quang, phụ đề -> build/video.mp4
  python render.py                 dựng toàn bộ (song song 4 tiến trình)
  python render.py --still 12.5    xuất 1 khung hình tại giây 12.5 -> build/still_12.5.jpg
"""
import json, math, os, pathlib, subprocess, sys, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
ROOT = pathlib.Path(__file__).parent; B = ROOT/"build"; W, H, FPS = 1920, 1080, 24
TL = json.loads((B/"timeline.json").read_text()); CUE = json.loads((B/"cues.json").read_text())
LN = {l["id"]: l for l in TL["lines"]}; TOTAL = TL["total"]
st = lambda i: LN[i]["start"]
en = lambda i: LN[i]["start"]+LN[i]["dur"]
smooth = lambda x: (lambda x: x*x*(3-2*x))(min(1., max(0., x)))
GOLD, CYAN, RED, WHITE = (120, 200, 255), (255, 225, 130), (60, 50, 255), (255, 250, 245)   # BGR

# ---------------------------------------------------------------- bảng phân cảnh
# (bắt đầu, ảnh, zoom đầu->cuối, tâm nhìn x,y đầu->cuối (0..1), độ sâu parallax px, hiệu ứng)
def shots():
    s = []
    def add(t, img, z=(1.04, 1.12), c=((.5, .5), (.5, .5)), par=26, fx=(), cut=.5): s.append(dict(t=t, img=img, z=z, c=c, par=par, fx=fx, cut=cut))
    def clip(t, name, r=(0, 1), fx=(), cut=.35, z=None, c=(.5, .5)): s.append(dict(t=t, img=name, clip=r, z=z or (1, 1), c=(c, c), par=0, fx=fx, cut=cut))   # r: phần đầu-cuối đoạn trailer
    w4 = [st("f4")+next((w[0] for w in LN["f4"]["words"] if w[2].lower().startswith(k)), d) for k, d in (("đưa", 1.3), ("đứa", 2.3), ("không", 3.9))]
    h2, b2, b3, b4, c3, f2, g1, g2, sw = st("h2"), st("b2"), st("b3"), st("b4"), st("c3"), st("f2"), st("g1"), st("g2"), CUE["sword"]
    word = lambda i, k, d: st(i)+next((w[0] for w in LN[i]["words"] if w[2].lower().startswith(k)), d)
    # mở đầu
    clip(0, "rain", cut=.8)
    clip(st("h1")+2.75, "face", (.15, 1))
    clip(h2-.35, "chief", (0, .8))
    add(h2+2.6, "chief_dark", (1.5, 1.62), ((.5, .33), (.5, .31)), fx=("dust",))
    add(CUE["title"]-.05, "title_bg", (1.02, 1.10), fx=("fog", "ember", "title"), cut=.12)
    # lầu thành
    clip(st("a1")-.6, "fort", cut=.9)
    add(st("a1")+3.0, "pre_tower", (1.12, 1.04), fx=("dust", "name_pre"))
    clip(st("a2")-.3, "army")
    # trưởng thôn ngưng tụ tay chân, đứng dậy khỏi xe
    add(st("b1")-.4, "chief_float", (1.02, 1.10), fx=("fog", "dust"))
    add(st("b1")+3.3, "poster_xe", (1.02, 1.14), ((.5, .5), (.5, .44)), 10, ("mote_g",), .7)
    clip(b2-.2, "arm", fx=("mote_g",), cut=.6)
    clip(word("b2", "đôi", 5.0)+.9, "stand", cut=.3)
    # thời trẻ
    add(b3-.1, "village", (1.03, 1.10), ((.45, .5), (.55, .5)), fx=("fog", "firefly"), cut=.8)
    clip(b3+3.5, "y_sea", fx=("ember",), cut=.8)
    clip(word("b3", "kiếm", 6.6)-.9, "y_face", fx=("ember",), cut=.4)
    clip(b4-.25, "y_walk", fx=("ember",), cut=.4)
    clip(b4+2.5, "y_eyes", fx=("ember", "name_young"), cut=.25)
    # một kiếm Khai Hoàng
    clip(st("c1")-.35, "look", fx=("name_chief",), cut=.5)
    clip(sw-.12, "beam", fx=("slash",), cut=.03)
    clip(sw+.95, "ink_a", cut=.3)
    clip(c3-.2, "ink_b", cut=.25)
    clip(c3+2.9, "moon", cut=.12)
    clip(c3+4.3, "ink_c", (0, .9), cut=.2)
    # hỏi đáp
    add(st("d1")-.3, "pre_cu", (1.03, 1.09), par=18, fx=("mote_g",), cut=.5)
    clip(st("d2")-.3, "float", cut=.3)
    add(st("d3")-.3, "pre_cu", (1.13, 1.20), ((.5, .45), (.5, .42)), 18, ("mote_g",), .3)
    add(st("d4")-.5, "two", (1.03, 1.10), fx=("fog", "dust"))
    add(st("d6")-.3, "chief_cu2", (1.04, 1.16), ((.5, .48), (.5, .44)), 18, ("mote_g",), .3)
    clip(st("e1")-.3, "blade", cut=.5)
    add(st("e1")+2.7, "thrust", (1.04, 1.14), fx=("dust", "tipglow"), cut=.35)
    # tâm cảnh
    clip(st("e2")-.25, "worlds", cut=.7)
    clip(CUE["inner"]-.15, "bridge", fx=("flash_in",), cut=.25)
    clip(st("f1")+3.5, "ring", cut=.7)
    clip(f2-.4, "giant", cut=.7)
    clip(st("f3")-.5, "face", (0, 1), cut=.3)
    add(st("f4")-.35, "farmer", (1.03, 1.10), ((.45, .5), (.55, .5)), fx=("mote_g",), cut=.5)
    add(w4[0]-.25, "ferry", (1.10, 1.03), ((.55, .5), (.45, .5)), fx=("fog", "mote_g"), cut=.4)
    add(w4[1]-.25, "reading", (1.03, 1.12), fx=("firefly",), cut=.4)
    clip(w4[2]-.2, "god", cut=.4)
    add(st("f5")-.3, "people", (1.12, 1.03), fx=("firefly", "mote_g"), cut=.6)
    add(st("f6")-.4, "poster", (1.02, 1.08), ((.5, .5), (.5, .46)), 10, ("mote_g", "pulse"), .6)
    add(st("f6")+1.7, "draw", (1.03, 1.12), fx=("mote_c", "tipglow"), cut=.4)
    # nhập đạo
    clip(g1-.4, "rain", cut=.4)
    clip(g1+1.35, "vortex", cut=.5)
    clip(g2-.2, "ring2", cut=.4)
    clip(g2+2.1, "light", cut=.4)
    clip(g2+4.0, "tip", cut=.2)
    clip(CUE["touch"]-.3, "bridge", (.35, 1), ("mote_w",), .3, (1.5, 2.3), (.505, .727))
    add(CUE["hit"], "burst", (1.16, 1.03), par=40, fx=("flash_hit", "ring", "mote_g", "shake0"), cut=.02)
    add(CUE["hit"]+1.75, "dao", (1.03, 1.10), fx=("mote_g", "ring2", "dao"), cut=.6)
    # chia tay
    add(st("i1")-.5, "bow", (1.03, 1.10), fx=("fog", "mote_g"), cut=.9)
    add(st("i2")-.35, "chief_smile", (1.03, 1.10), par=18, fx=("mote_g",))
    add(st("i2")+5.2, "bow", (1.34, 1.24), ((.52, .48), (.5, .48)), fx=("fog", "mote_g"), cut=.7)
    clip(st("j1")-.5, "back", cut=.9)
    add(st("j1")+1.35, "leave", (1.10, 1.02), fx=("fog", "mote_g"), cut=.7)
    add(st("j2")-.3, "pre_watch", (1.02, 1.10), fx=("fog", "mote_g"), cut=.9)
    add(st("k1")-.6, "title_bg", (1.12, 1.03), fx=("fog", "mote_g", "endcard"), cut=1.)
    for a, b in zip(s, s[1:]): a["end"] = b["t"]+b["cut"]/2
    s[-1]["end"] = TOTAL+1
    return s
SH = shots()

# ---------------------------------------------------------------- tài nguyên
PW, PH = int(W*1.02), int(H*1.02)
@functools.lru_cache(4)
def plate(name):
    if os.environ.get("DRAFT") and not (B/"img"/f"{name}.png").exists(): name = os.environ["DRAFT"]          # xem nháp khi ảnh chưa vẽ xong
    im = cv2.imread(str(B/"img"/f"{name}.png")); d = cv2.imread(str(B/"depth"/f"{name}.png"), 0)
    im = cv2.resize(im, (PW, PH), interpolation=cv2.INTER_LANCZOS4)
    bl = cv2.GaussianBlur(im, (0, 0), 1.6); im = cv2.addWeighted(im, 1.45, bl, -.45, 0)
    d = cv2.resize(d, (PW//4, PH//4)).astype(np.float32)/255; d = cv2.GaussianBlur(cv2.dilate(d, np.ones((5, 5))), (0, 0), 3.5)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.float32)/255                   # vùng sáng rực: cho thở sáng
    m = np.clip((hsv[..., 2]-.72)*4, 0, 1)*np.clip(hsv[..., 1]*1.6+.15, 0, 1); gl = cv2.GaussianBlur(cv2.resize(im*m[..., None]/255., (PW//4, PH//4)), (0, 0), 7).astype(np.float32)
    return im, d, gl
CLIPS = pathlib.Path(os.environ.get("CLIPS", B/"clip"))
@functools.lru_cache(4)
def clip_frame(name, i): return cv2.imread(str(CLIPS/name/f"{i:04d}.jpg"))
@functools.lru_cache(4)
def clip_len(name): return len(list((CLIPS/name).glob("*.jpg")))
DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
@functools.lru_cache(2)
def clip_flow(name, i):
    a, b = [cv2.cvtColor(cv2.resize(clip_frame(name, k), (576, 324), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for k in (i, i+1)]; d = float(np.abs(a.astype(np.int16)-b).mean())
    return (DIS.calc(a, b, None), DIS.calc(b, a, None)) if d < 34 else None                 # khác quá nhiều: cắt cảnh, không nội suy
GY, GX = np.mgrid[0:H, 0:W].astype(np.float32); TRAILER = {"rain", "face", "chief", "fort", "army", "moon", "bridge", "ring", "ring2", "god"}
def clip_at(S, u):
    n = clip_len(S["img"]); a, b = S["clip"]; x = (a+(b-a)*u)*(n-1); i = min(int(x), n-2); k = x-i; A, C = clip_frame(S["img"], i), clip_frame(S["img"], i+1); fl = clip_flow(S["img"], i) if .02 < k < .98 else None
    if fl is None: f = A if k < .5 else C
    else:
        up = lambda q: cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR)*(W/576); f0, f1 = up(fl[0]), up(fl[1])
        wa = cv2.remap(A, GX-f0[..., 0]*k, GY-f0[..., 1]*k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); wb = cv2.remap(C, GX-f1[..., 0]*(1-k), GY-f1[..., 1]*(1-k), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); f = cv2.addWeighted(wa, 1-k, wb, k, 0)
        if S["img"] in TRAILER:
            for y0, y1, x0, x1 in ((40, 140, 1660, 1867), (937, 1060, 1650, 1900)): f[y0:y1, x0:x1] = A[y0:y1, x0:x1]   # logo đứng yên
    if S["z"][1] > 1: z = S["z"][0]+(S["z"][1]-S["z"][0])*smooth(u); cx, cy = S["c"][0]; f = cv2.warpAffine(f, np.float32([[z, 0, W*(.5-cx*z)], [0, z, H*(.47-cy*z)]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
    g = np.exp(-((np.arange(H)-988)/62.)**2)[:, None, None]*.42; return f.astype(np.float32)*(1-g*CH_X)
CH_X = np.exp(-((np.arange(W)-W/2)/470.)**4).astype(np.float32)[None, :, None]
def _noise(seed, w, h, oct=5):
    r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32)
    for k in range(oct):
        g = r.random((3*2**k, 4*2**k), np.float32); g = np.concatenate([g, g[:, :1]], 1); o += cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)/2**k
    o -= o.min(); return o/o.max()
FOG = _noise(3, 1920, 270); FOG = np.concatenate([FOG, FOG], 1)
yy, xx = np.mgrid[0:H//4, 0:W//4].astype(np.float32); LX, LY = xx/(W/4)-.5, yy/(H/4)-.5
FLASH = np.array([236, 248, 255], np.float32)
VIG = cv2.resize(1-.55*np.clip((LX**2*1.5+LY**2*1.9), 0, 1), (W, H))[..., None].astype(np.float32)
GRAIN = [np.random.default_rng(i).normal(0, 3.0, (H, W, 1)).astype(np.float32) for i in range(6)]
R = np.random.default_rng(11); P = R.random((1400, 6)).tolist()

def sprite(layer, x, y, r, col, a):
    if a > .01 and -20 < x < layer.shape[1]+20 and -20 < y < layer.shape[0]+20: cv2.circle(layer, (int(x*16), int(y*16)), max(4, int(r*16)), [float(c/255*a) for c in col], -1, cv2.LINE_AA, 4)
def streak(layer, x0, y0, x1, y1, w, col, a):
    cv2.line(layer, (int(x0), int(y0)), (int(x1), int(y1)), [float(c/255*a) for c in col], max(1, int(w)), cv2.LINE_AA)
def blade(layer, x, y, ang, L, w, col, a):                       # một thanh kiếm quang
    c, s = math.cos(ang), math.sin(ang); pts = np.array([[L*.5, 0], [L*.34, w], [-L*.28, w*.8], [-L*.28, w*2.4], [-L*.33, w*2.4], [-L*.33, w*.5], [-L*.5, w*.5], [-L*.5, -w*.5], [-L*.33, -w*.5], [-L*.33, -w*2.4], [-L*.28, -w*2.4], [-L*.28, -w*.8], [L*.34, -w]])
    q = np.stack([x+pts[:, 0]*c-pts[:, 1]*s, y+pts[:, 0]*s+pts[:, 1]*c], 1); cv2.fillPoly(layer, [(q*16).astype(np.int32)], [float(v/255*a) for v in col], cv2.LINE_AA, 4)
hw, hh = W//2, H//2

def effects(S, t, u):
    """Trả về lớp cộng sáng nửa độ phân giải, (fog alpha), rung máy, chớp sáng"""
    L = np.zeros((hh, hw, 3), np.float32); core = np.zeros_like(L); flash = 0.; shake = (0., 0.); fx = S["fx"]; dur = S["end"]-S["t"]
    def motes(col, n, vy, r0, r1, sway, a, tw=1.3):
        for i in range(n):
            p = P[i]; z = .35+.65*p[2]; x = (p[0]+.02*sway*math.sin(t*.7*z+p[3]*9)+t*.008*sway*z) % 1; y = (p[1]+vy*t*z) % 1
            sprite(core, x*hw, y*hh, (r0+(r1-r0)*p[4])*z, col, a*(.45+.55*math.sin(t*tw*(1+p[5])+p[3]*20))*z)
    if "ember" in fx: motes((70, 130, 255), 90, -.045, .8, 2.2, 2.2, .9, 2.2)
    if "mote_c" in fx: motes(CYAN, 80, -.03, .7, 2., 1.3, .7)
    if "mote_w" in fx: motes((240, 240, 235), 60, -.012, .6, 1.6, 1.6, .5)
    if "dust" in fx: motes((120, 185, 235), 110, -.006, .5, 1.5, 5., .55, .9)
    if "bluerain" in fx or "bluerain_r" in fx:                      # mưa kiếm quang
        half = "bluerain_r" in fx
        for i in range(95):
            p = P[i+1000]; z = .25+.75*p[2]**1.5; k = (p[1]+t*(.10+.22*z)) % 1; x = (.56+.44*p[0]) if half else p[0]; y = -.35+1.5*k; l = (.10+.26*p[3])*z; a = .85*z*min(1, (1-k)*4)
            if half: a *= .7
            for q in range(4): streak(L if q < 3 else core, x*hw, (y-l*(1-q/4.))*hh, x*hw, (y-l*(.75-q/4.))*hh, 1 if z < .7 else 2, (255, 190, 90), a*(.25+.25*q))
            sprite(core, x*hw, y*hh, .8+1.3*z, (255, 240, 215), a)
    if "mote_g" in fx: motes(GOLD, 95, -.028, .7, 2.1, 1.3, .75)
    if "firefly" in fx: motes((110, 230, 255), 38, -.012, 1.4, 3., 2.6, 1., 1.9)
    if "stars" in fx: motes((255, 235, 215), 150, -.002, .5, 1.2, .2, .55, 1.6)
    if "snow" in fx:
        for i in range(150):
            p = P[i+200]; z = .3+.7*p[2]; x = (p[0]+t*.05*z+.012*math.sin(t*1.1+p[3]*9)) % 1; y = (p[1]+t*.075*z) % 1; sprite(core, x*hw, y*hh, .7+1.7*p[4]*z, (255, 245, 238), .42*z)
    if "swirl" in fx:
        for i in range(70):
            p = P[i+400]; k = (p[0]+t*.28*(1+.4*p[1])) % 1; rad = (1-k)*(.34+.22*p[2]); an = p[3]*6.28+k*7
            x, y = .5+rad*math.cos(an)*.62, .60+rad*math.sin(an)*.9; an2 = an+.10; x2, y2 = .5+rad*1.03*math.cos(an2-.2)*.62, .60+rad*1.03*math.sin(an2-.2)*.9
            streak(core, x*hw, y*hh, x2*hw, y2*hh, 1+1.4*p[4], GOLD, .75*math.sin(math.pi*k))
    if "sword_rain" in fx:                                          # mỗi đạo kiếm quang một kiểu chuyển động
        for i in range(120):
            p = P[i+500]; k = ((t-S["t"])*(.32+.42*p[0])+p[1]) % 1; z = .25+.75*p[2]**1.4; mode = i % 4; x0 = p[3]*1.3-.15; an = 1.25+.75*(p[4]-.5)
            if mode == 0: x, y = x0+.5*k*math.cos(an), -.15+1.3*k
            elif mode == 1: an = 1.2+2.2*(k-.5)*(1 if p[5] > .5 else -1); x, y = x0+.22*math.sin(k*5+p[5]*6), 1.1-1.3*k; an = -an
            elif mode == 2: an = k*5+p[5]*6; x, y = .5+(.15+.5*p[3])*math.cos(an), .45+(.1+.38*p[4])*math.sin(an); an += math.pi/2
            else: an = (p[5]-.5)*.7+(math.pi if p[4] > .5 else 0); x, y = (-.15+1.3*k) if p[4] <= .5 else (1.15-1.3*k), .1+.8*p[3]+.1*math.sin(k*6)
            a = math.sin(math.pi*k)*(.35+.65*z); col = WHITE if i % 3 else (130, 130, 255); c, s = math.cos(an), math.sin(an); l = 26+64*z
            blade(core, x*hw, y*hh, an, l, 1.1+1.7*z, col, a); streak(L, x*hw, y*hh, (x*hw-c*l*2.4), (y*hh-s*l*2.4), 1+2*z, (90, 80, 255), .5*a)
    if "sword_in" in fx:                                            # vạn kiếm hội về tâm
        for i in range(150):
            p = P[i+700]; k = ((t-S["t"])*(.30+.22*p[0])+p[1]) % 1; an = p[3]*6.2832; rad = (1-k)**1.5*.95+.015; x, y = .5+rad*math.cos(an)*.85, .47+rad*math.sin(an); a = min(1, k*4)*min(1, (1-k)*7)
            l = (14+70*p[2])*(rad+.12); blade(core, x*hw, y*hh, an+math.pi, l, .9+2.2*rad, WHITE if i % 3 else CYAN, a*.95); streak(L, x*hw, y*hh, x*hw+math.cos(an)*l*2, y*hh+math.sin(an)*l*2, 1.5, (255, 190, 90), .5*a)
        g = .32+.08*math.sin(t*7); r2 = (LX**2*3.16+(LY+.03)**2); L += cv2.resize(np.exp(-r2/.008)*g*u+np.exp(-r2/.05)*.16*u, (hw, hh))[..., None]*np.array([1., .9, .78], np.float32)
    if "slash" in fx:
        k = (t-CUE["sword"])/.42
        if -.2 < k < 5:
            e = smooth(k); a = 1 if k < 1 else max(0, 1-(k-1)/2.6); th = np.linspace(-2.75, -2.75+2.9*max(.02, e), 60); cx, cy, rx, ry = .50*hw, .78*hh, .60*hw, .66*hh
            o = np.stack([cx+rx*np.cos(th), cy+ry*np.sin(th)], 1); tk = np.sin(np.linspace(0, math.pi, 60))**.8*(.17 if k < 1 else .17*(a**.5)); i_ = np.stack([cx+rx*(1-tk)*np.cos(th), cy+ry*(1-tk)*np.sin(th)], 1)
            poly = np.concatenate([o, i_[::-1]]); cv2.fillPoly(core, [(poly*16).astype(np.int32)], (a, a*.96, a*.93), cv2.LINE_AA, 4); cv2.fillPoly(L, [(poly*16).astype(np.int32)], (a*.45, a*.4, a*1.3), cv2.LINE_AA, 4)
            flash = max(flash, .75*math.exp(-max(0, k-.6)*1.6) if k > .6 else 0)
    if "tipglow" in fx:
        g = .20+.10*math.sin(t*3.1)+.35*smooth(u*1.1-.2); x, y = S.get("tip", TIP.get(S["img"], (.5, .5))); r2 = ((LX+.5-x)**2*3.16+(LY+.5-y)**2); c = np.exp(-r2/.0016)*g*1.5+np.exp(-r2/.02)*g*.55+np.exp(-np.abs(LY+.5-y)/.004)*np.exp(-(LX+.5-x)**2/.05)*g*.8
        L += cv2.resize(c.astype(np.float32), (hw, hh))[..., None]*np.array([1., .93, .82], np.float32)
    for nm, t0, cx, cy, sp in (("ring", CUE["hit"], .5, .5, .95), ("ring2", S["t"]+.2, .5, .5, .5)):
        if nm in fx:
            for j in range(3):
                k = (t-t0-j*.28)*sp
                if 0 < k < 1.6:
                    rr = np.sqrt((LX+.5-cx)**2*3.16+(LY+.5-cy)**2); L += cv2.resize(np.exp(-((rr-k)/(.012+.05*k))**2)*(1-k/1.6)*.75, (hw, hh))[..., None]*np.array([.75, .92, 1.], np.float32)
    if "flash_hit" in fx: flash = max(flash, 1.35*math.exp(-(t-CUE["hit"])*2.6))
    if "flash_in" in fx: flash = max(flash, 1.1*math.exp(-max(0, t-CUE["inner"]+.1)*2.2))
    if "shake0" in fx:
        k = t-(CUE["hit"] if "ring" in fx else CUE["sword"]+.15)
        if k > 0: a = 20*math.exp(-k*2.6); shake = (a*math.sin(k*61), a*math.cos(k*53+1))
    if "shake1" in fx: shake = (2.6*math.sin(t*23), 2.2*math.cos(t*19+1))
    glow = cv2.resize(cv2.GaussianBlur(cv2.resize(core*1.1+L, (hw//2, hh//2), interpolation=cv2.INTER_AREA), (0, 0), 5), (hw, hh)); return core+L*.55+glow*.95, flash, shake
TIP = {"thrust": (.5, .5), "tips": (.5, .5), "draw": (.5, .5)}
if (ROOT/"tips.json").exists(): TIP.update({k: tuple(v) for k, v in json.loads((ROOT/"tips.json").read_text()).items()})

def shot_frame(S, t):
    if "clip" in S:
        add, flash, _ = effects(S, t, 0); u = min(1, max(0, (t-S["t"]+S["cut"]/2)/max(.1, S["end"]-S["t"]+S["cut"]/2))); f = clip_at(S, u); return (f+cv2.resize(add, (W, H))*255 if S["fx"] else f), flash
    im, d, gl = plate(S["img"]); D = max(.1, S["end"]-S["t"]); u = min(1, max(0, (t-S["t"])/D)); e = u+.06*math.sin(u*math.pi*2-math.pi/2)*0
    add, flash, (sx, sy) = effects(S, t, u); z = S["z"][0]+(S["z"][1]-S["z"][0])*e; cx = S["c"][0][0]+(S["c"][1][0]-S["c"][0][0])*e; cy = S["c"][0][1]+(S["c"][1][1]-S["c"][0][1])*e
    vw, vh = W/z, H/z                                              # cửa sổ nhìn trên ảnh gốc
    x0 = float(min(max(cx*PW-vw/2, 0), PW-vw)); y0 = float(min(max(cy*PH-vh/2, 0), PH-vh)); mx = x0+(LX+.5)*vw+sx; my = y0+(LY+.5)*vh+sy
    ds = cv2.remap(d, mx/4, my/4, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); ph = (u-.5)*2; dirx = 1 if sum(map(ord, S["img"])) % 2 else -1
    mx = mx+(ds-.5)*S["par"]*ph*dirx+ds*1.6*np.sin(t*1.25+my*.011); my = my-(ds-.5)*S["par"]*.35*ph+ds*1.3*np.sin(t*1.0+mx*.008)   # parallax + hơi thở
    f = cv2.remap(im, cv2.resize(mx, (W, H), interpolation=cv2.INTER_LINEAR), cv2.resize(my, (W, H), interpolation=cv2.INTER_LINEAR), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)
    amp = .30+.16*math.sin(t*2.4)+(.5*(.5+.5*math.sin(t*4.1)) if "pulse" in S["fx"] else 0); g = cv2.remap(gl, mx/4, my/4, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if "fog" in S["fx"]:
        o = int((t*26) % 1920); n1 = FOG[:, o:o+480]; o2 = int((t*-17+900) % 1920); n2 = FOG[::-1, o2:o2+480]; n = np.clip(n1*.6+n2*.6-.42, 0, 1)*(1-ds)*np.clip(.55+LY*1.5, .12, 1)*.62
        a = cv2.resize(n, (W, H))[..., None]; f = f*(1-a)+a*(f.mean((0, 1))*.45+118)
    f += cv2.resize(add+cv2.resize(g, (hw, hh))*amp, (W, H))*255
    return f, flash

# ---------------------------------------------------------------- chữ
font = lambda n, s: ImageFont.truetype(str(ROOT/"fonts"/n), s)
def text_layer(items, blur=10, glow=(0, 0, 0), ga=1.6):
    """items: (x,y,anchor,text,font,fill RGB, stroke) -> (bgr, alpha) vùng nhỏ"""
    im = Image.new("RGBA", (W, H)); dr = ImageDraw.Draw(im); m = Image.new("L", (W, H)); dm = ImageDraw.Draw(m)
    for x, y, an, tx, fo, col, sw in items: dm.text((x, y), tx, font=fo, fill=255, anchor=an, stroke_width=sw+2); dr.text((x, y), tx, font=fo, fill=col+(255,), anchor=an, stroke_width=sw, stroke_fill=(12, 10, 14, 235))
    a = np.asarray(im).astype(np.float32); sh = np.clip(cv2.GaussianBlur(np.asarray(m).astype(np.float32)/255, (0, 0), blur)*ga, 0, 1); al = a[..., 3]/255
    out = al+sh*.8*(1-al); rgb = (a[..., :3]*al[..., None]+np.array(glow, np.float32)*(sh*.8*(1-al))[..., None])/np.maximum(out, 1e-4)[..., None]
    ys = np.where(out.max(1) > .004)[0]; y0, y1 = ys[0], ys[-1]+1; return y0, y1, rgb[y0:y1, :, ::-1].copy(), out[y0:y1, :, None].copy()
def blend(f, L, a, dy=0):
    y0, y1, c, al = L; y0 += dy; y1 += dy
    if a > .003: f[y0:y1] = f[y0:y1]*(1-al*a)+c*(al*a)
NAMECOL = {"nar": (255, 255, 255), "chief": (255, 220, 140), "pre": (165, 222, 255)}
def chunks(l):                                                       # cắt câu dài theo dấu câu, mốc theo từng từ
    toks = l["text"].split(); ws = l["words"]; out, cur, i0 = [], [], 0; n = len(toks)
    tm = lambda i: ws[min(len(ws)-1, round(i*len(ws)/n))][0]
    for i, k in enumerate(toks):
        cur.append(k); ln = len(" ".join(cur)); rest = len(" ".join(toks[i+1:]))
        if (k[-1] in ".!?:" and ln > 26 and rest > 12) or (k[-1] == "," and ln > 44 and rest > 14): out.append((i0, " ".join(cur))); cur = []; i0 = i+1
    if cur: out.append((i0, " ".join(cur)))
    return [(l["start"]+(tm(i) if i else 0), tx) for i, tx in out]
@functools.lru_cache(8)
def sub_layer(tx, who):
    fo = font("BeVietnamPro-SemiBold.ttf", 50); d = ImageDraw.Draw(Image.new("L", (8, 8))); ls = [tx]
    if d.textlength(tx, font=fo) > W*.78:
        w = tx.split(); best = min(range(1, len(w)), key=lambda i: abs(d.textlength(" ".join(w[:i]), font=fo)-d.textlength(" ".join(w[i:]), font=fo))-(520 if w[i-1][-1] in ",.:!?" else 600 if w[i] == "giống" else 0)); ls = [" ".join(w[:best]), " ".join(w[best:])]
    return text_layer([(W//2, 988-(len(ls)-1-i)*66, "mm", s, fo, NAMECOL[who], 3) for i, s in enumerate(ls)], 9)
SUBS = []
for l in TL["lines"]:
    c = chunks(l)
    for i, (a, tx) in enumerate(c): SUBS.append((a-.05, (c[i+1][0]-.05) if i+1 < len(c) else l["start"]+l["dur"]+.25, tx, l["who"]))
@functools.lru_cache(8)
def special(k):
    C, Lo, Be, Ma = (lambda s: font("Charm-Bold.ttf", s)), (lambda s: font("Lora-SemiBold.ttf", s)), (lambda s: font("BeVietnamPro-SemiBold.ttf", s)), (lambda s: font("MaShanZheng-subset.ttf", s))
    if k == "title": return text_layer([(W//2, 400, "mm", "Quốc Sư Nhập Đạo", C(188), (255, 240, 205), 3), (W//2, 585, "mm", "TRƯỞNG THÔN CHỈ ĐIỂM MỘT KIẾM", Be(50), (255, 255, 255), 2), (W//2, 675, "mm", "Mục Thần Ký  ·  phim ngắn người hâm mộ", Lo(36), (225, 210, 180), 2)], 26, (20, 8, 4), 1.9)
    if k == "name_pre": return text_layer([(150, 742, "ls", "Giang Bạch Khuê", C(96), (165, 222, 255), 2), (156, 806, "ls", "Duyên Khang quốc sư", Be(36), (255, 255, 255), 2)], 14)
    if k == "name_young": return text_layer([(150, 742, "ls", "Tô Mặc Già", C(96), (255, 200, 150), 2), (156, 806, "ls", "Kiếm Thần, thời trẻ", Be(36), (255, 255, 255), 2)], 14)
    if k == "name_chief": return text_layer([(150, 742, "ls", "Tô Mặc Già", C(96), (255, 220, 140), 2), (156, 806, "ls", "Trưởng thôn Tàn Lão Thôn", Be(36), (255, 255, 255), 2)], 14)
    if k == "dao": return text_layer([(972, 396, "mm", "道", Ma(470), (30, 18, 12), 0)], 34, (255, 232, 170), 1.3)
    if k == "end": return text_layer([(W//2, 330, "mm", "“Một chút còn thiếu”", C(132), (255, 240, 205), 3), (W//2, 470, "mm", "Viết câu trả lời của bạn dưới phần bình luận", Be(46), (255, 255, 255), 2), (W//2, 690, "mm", "Phim ngắn phi thương mại do người hâm mộ thực hiện  ·  Hình gốc: hoạt hình Mục Thần Ký © Bilibili", Lo(34), (225, 210, 180), 2), (W//2, 742, "mm", "Phỏng theo tiểu thuyết của tác giả Trạch Trư  ·  Lời thoại chuyển thể  ·  Cảnh bổ sung vẽ bằng AI", Lo(34), (225, 210, 180), 2)], 22, (16, 8, 6), 1.8)
fade = lambda t, a, b, i=.5, o=.5: smooth((t-a)/i)*smooth((b-t)/o)

@functools.lru_cache(1)
def _credit():
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); d.rounded_rectangle((92, 124, 520, 212), 14, fill=(14, 13, 16, 255)); d.text((306, 153), "Hình gốc: Mục Thần Ký", font=font("BeVietnamPro-SemiBold.ttf", 29), fill=(240, 226, 196, 255), anchor="mm"); d.text((306, 188), "© Bilibili", font=font("BeVietnamPro-SemiBold.ttf", 23), fill=(190, 186, 180, 255), anchor="mm")
    a = np.asarray(im).astype(np.float32)[116:220, 84:528]; return a[..., 2::-1].copy(), a[..., 3:]/255
def credit(f, a, right=0):
    if a < .01: return
    c, al = _credit(); y, x = (30, 1462) if right else (116, 84); r = f[y:y+104, x:x+444]; a *= .8 if right else 1; r[:] = r*(1-al*a)+c*al*a
def frame(n):
    t = n/FPS; i = max(k for k, s in enumerate(SH) if t >= s["t"]-s["cut"]/2 or k == 0); S = SH[i]; f, flash = shot_frame(S, t)
    if i and t < S["t"]+S["cut"]/2: k = smooth((t-S["t"]+S["cut"]/2)/S["cut"]); f0, fl0 = shot_frame(SH[i-1], t); f = f0*(1-k)+f*k; flash = max(flash, fl0*(1-k))
    lum = f.mean(2, keepdims=True); f = (lum+(f-lum)*1.06)*VIG; f = np.clip(f, 0, 400); f = np.where(f > 205, 205+50*np.tanh((f-205)/70), f)   # giữ chi tiết vùng sáng
    if flash > .01: f = f+(FLASH-f)*min(1, flash)
    k = smooth((t-S["t"]+S["cut"]/2)/S["cut"]) if i else 1.; al = {}                     # nhãn nguồn: trailer ở góc trái, hai video kia ở góc phải
    for q, w in ((S, k), (SH[i-1] if i else S, 1-k)):
        if "clip" in q or q["img"].startswith("poster"): o_ = 0 if q["img"] in TRAILER else 1; al[o_] = al.get(o_, 0)+w
    for o_, w in al.items(): credit(f, w, o_)
    T = CUE["title"]; a = fade(t, T, st("a1")-.9, .35, .6)
    if "title" in S["fx"] or a > 0: blend(f, special("title"), a) if a > .003 else None
    for nm in ("name_pre", "name_young", "name_chief"):
        for s in SH:
            if nm in s["fx"]: a = fade(t, s["t"]+.45, min(s["end"]-.15, s["t"]+5.2), .5, .5); blend(f, special(nm), a) if a > .003 else None
    for s in SH:
        if "dao" in s["fx"]: a = fade(t, s["t"]+.35, s["end"]-.35, .8, .6)*.94; blend(f, special("dao"), a) if a > .003 else None
    a = smooth((t-CUE["outro"]+.1)/.8); blend(f, special("end"), a) if a > .003 else None
    for a0, b0, tx, who in SUBS:
        if a0 <= t <= b0: blend(f, sub_layer(tx, who), fade(t, a0, b0, .14, .14))
    f += GRAIN[n % 6]; f *= smooth(t/1.0)*smooth((TOTAL-t)/1.6); return np.clip(f, 0, 255).astype(np.uint8)

def encode(a, b, out):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-threads", "2", "-pix_fmt", "yuv420p", "-g", "48", str(out)], stdin=subprocess.PIPE)
    for n in range(a, b): p.stdin.write(frame(n).tobytes())
    p.stdin.close(); assert p.wait() == 0
if __name__ == "__main__":
    A = sys.argv[1:]
    if A[:1] == ["--still"]:
        for x in A[1:]: cv2.imwrite(str(B/f"still_{float(x):06.2f}.jpg"), frame(int(float(x)*FPS)), [1, 92])
    elif A[:1] == ["--part"]: encode(int(A[1]), int(A[2]), B/A[3])
    elif A[:1] == ["--mux"]:
        k = int(A[1]); (B/"parts.txt").write_text("".join(f"file 'part_{i:02d}.mp4'\n" for i in range(k)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", B/"parts.txt", "-i", B/"mix.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", B/"video.mp4"], check=True)
    else:
        N, k = int(TOTAL*FPS), 12; ed = [N*i//k for i in range(k+1)]; from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(4) as ex: list(ex.map(lambda i: subprocess.run([sys.executable, __file__, "--part", str(ed[i]), str(ed[i+1]), f"part_{i:02d}.mp4"], check=True), range(k)))
        subprocess.run([sys.executable, __file__, "--mux", str(k)], check=True)
