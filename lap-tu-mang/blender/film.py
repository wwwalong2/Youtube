"""film.py <thư mục khung> [--pct 100] [--spp 12] [--every N] [--frames 1,2] [--range a,b] [--blend tệp.blend]
Dựng cảnh, gắn chuyển động theo timeline.py rồi render từng khung (tự bỏ qua khung đã có)."""
import sys, time, math, random, pathlib, argparse, os; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy; from mathutils import Vector, Matrix, Euler
import timeline as TL, parts as P
from parts import PI, U, FY, K, X, uz, obj
rng = random.Random(11); R = math.radians; V = Vector
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; P.materials()

# ---------------- hàm nhịp + ghi khoá
cl = lambda x: max(0., min(1., x)); io = lambda x: (lambda q: q * q * (3 - 2 * q))(cl(x)); out = lambda x: 1 - (1 - cl(x)) ** 3; inn = lambda x: cl(x) ** 2
lerp = lambda a, b, t: a + (b - a) * t
def key(idb, path, idx, pts, ip="LINEAR"):
    if idb.animation_data is None: idb.animation_data_create()
    if idb.animation_data.action is None: idb.animation_data.action = bpy.data.actions.new(idb.name + "_a")
    fc = idb.animation_data.action.fcurve_ensure_for_datablock(idb, path, index=idx); n = len(pts)
    keep = [p for i, p in enumerate(pts) if i in (0, n - 1) or not (abs(p[1] - pts[i - 1][1]) < 1e-7 and abs(p[1] - pts[i + 1][1]) < 1e-7)]
    fc.keyframe_points.clear(); fc.keyframe_points.add(len(keep)); fc.keyframe_points.foreach_set("co", [q for p in keep for q in p])
    for k in fc.keyframe_points: k.interpolation = ip
    fc.update()
def anim(o, path, fn, a, b): v = [(f, fn(f)) for f in range(a, b + 1)]; [key(o, path, i, [(f, q[i]) for f, q in v]) for i in range(len(v[0][1]))]
def vis(o, *iv):
    """chỉ hiện trong các đoạn [a, b)"""
    pts = [(-1, float(not any(a <= -1 < b for a, b in iv)))]
    for f in range(0, TL.END + 1): pts.append((f, float(not any(a <= f < b for a, b in iv))))
    key(o, "hide_render", 0, pts, "CONSTANT")
def glow(name, pts):                                                       # pts: [(khung, cường độ)]
    nt = K[name].node_tree; key(nt, nt.nodes["Principled BSDF"].inputs["Emission Strength"].path_from_id("default_value"), 0, pts, "CONSTANT")

# ---------------- tủ + thiết bị
s4 = TL.S["4_data"]; NOT4 = [(0, s4[0]), (s4[1], TL.END + 1)]
P.rack(X["A"], True, "rackA"); before = set(sc.objects); P.rack(X["B"], False, "rackB"); [vis(o, *NOT4) for o in set(sc.objects) - before]
def track(d, kind, t0, t1):
    """Độ lệch so với vị trí khớp: bay vào, khựng lại trước cửa rồi đẩy dứt khoát tới 'tách'."""
    def off(f):
        if kind == "hero":
            a = V((0, -1.25, .02)).lerp(V((0, -.47, 0)), out((f - t0) / 14)); return a if f < 95 else V((0, -.47 + .47 * (.90 * io((f - 95) / 13) + .10 * inn((f - 108) / (t1 - 108))), 0))
        q = cl((f - t0) / (t1 - t0)); g = io(q / .74); k = inn((q - .80) / .20); y = -(.055 + (1.30 - .055) * (1 - g)) * (1 - k); s = 1 - io(q / .55)
        return V((.95 * s, y, .06 * s)) if d == "B" else V((-.10 * s, y, .08 * s))
    return off
SM = P.screw_mesh(); DV = {}
for name, rk, u, kind, t0, t1 in TL.DEV:
    D = P.build(name, rk, u, kind); DV[name] = D; off = track(rk, kind, t0, t1); iv = [(t0, TL.END + 1)] if rk == "A" else [(t0, s4[0]), (s4[1], TL.END + 1)]
    anim(D.ob, "location", lambda f: D.pos + off(f), t0, t1 + 1)
    if kind != "rails": s_ = rng.choice((-1, 1)); anim(D.ob, "rotation_euler", lambda f: (R(5) * (1 - io((f - t0) / ((t1 - t0) * .6))), 0, R(7 * s_) * (1 - io((f - t0) / ((t1 - t0) * .6)))), t0, t1)
    for o in [D.ob, *D.ob.children_recursive]: vis(o, *iv)
    if kind in ("rails", "brush"): continue
    for i, (sx, z) in enumerate(P.holes(D.hu)):
        o = obj("screw", SM); base = D.pos + V((sx * .2325, -.0012, z)); d = i % 3
        def sp(f, base=base, d=d): return base + off(f) + V((0, -.105 * (1 - io((f - t1 - d) / TL.SCREW)) - .02 * d * (f < t1), 0))
        anim(o, "location", sp, t0, t1 + TL.SCREW + 3); anim(o, "rotation_euler", lambda f, d=d: (0, 14 * io((f - t1 - d) / TL.SCREW), 0), t0, t1 + TL.SCREW + 3); vis(o, *iv)
H = DV["srv3"]; a, b = TL.LID; h0 = H.lid.location.copy()
anim(H.lid, "location", lambda f: h0 + V((.04, -.34, .46)) * (1 - io((f - a) / (b - a - 5))) + V((0, -.05, .0)) * (1 - inn((f - b + 5) / 5)), a - 2, b + 1); anim(H.lid, "rotation_euler", lambda f: (R(-14) * (1 - io((f - a) / (b - a - 5))), 0, 0), a - 2, b + 1); vis(H.lid, (a - 2, TL.END + 1)); [vis(c, (a - 2, TL.END + 1)) for c in H.lid.children]

# ---------------- dây nhảy
PL = {k: P.plug_mesh(k) for k in ("cb", "cy", "cr")}; CAB = {}
def plug_off(f, T, n, dx, dz, hero=False):
    if hero:
        q = cl((f - 118) / (T - 118)); return V((.010 * (1 - io(q / .6)), -.004 - .070 * (1 - io(q / .78)), .006 * (1 - io(q / .6)))) * (1 - inn((q - .88) / .12))
    q = cl((f - (T - n)) / n); return V((dx, -.24, dz)) * (1 - out(q / .72)) + V((0, -.034, 0)) * (1 - inn((q - .80) / .20))
def curve_pts(a, b, s):
    o = V((0, -1, 0)); return [a + o * .030, a + o * .040, a + o * (.056 + s) + V((0, 0, -.004)), a.lerp(b, .33) + o * (.066 + s), a.lerp(b, .67) + o * (.066 + s), b + o * (.056 + s) + V((0, 0, .004)), b + o * .040, b + o * .030]
for w, i, j, col, ta, tb in TL.cables():
    pd, sd = DV["patch" + w], DV["switch" + w]; x, z = P.PP[i]; A0 = pd.pos + V((x, -.0046, z)); x, z, fl = P.SWP[j]; B0 = sd.pos + V((x, -.0046, z)); he = w == "A" and i == TL.HERO_PORT
    s = rng.uniform(0, .007); dx = rng.uniform(-.10, .10); n = 17; f0 = 118 if he else ta - n; f1 = tb + 1
    fa = lambda f: A0 + plug_off(f, ta, n, dx, -.46, he)
    def fb(f):
        if he: return B0 + (V((.02, -.05, -.22)) if f < 166 else V((0, -.034, 0)) * (1 - inn((f - 166) / 4)))
        return B0 + plug_off(f, tb, n, dx * .6, -.52)
    pa, pb, cu = obj("plug", PL[col]), obj("plug", PL[col]), P.cable(col); pb.rotation_euler = (0, 0 if fl == 1 else PI, 0); CAB[(w, i)] = [q.copy() for q in curve_pts(A0, B0, s)]
    anim(pa, "location", fa, f0, f1); anim(pb, "location", fb, f0, f1); fr = [(f, curve_pts(fa(f), fb(f), s)) for f in range(f0, f1 + 1)]
    for m in range(8):
        for c in range(3): key(cu.data, f"splines[0].points[{m}].co", c, [(f, q[m][c]) for f, q in fr])
    for o in (pa, pb, cu): vis(o, (f0 + (0 if he else 1), TL.END + 1))

# ---------------- điện + đèn
def leds():
    for n, D in DV.items():
        if n not in TL.POWER: continue
        t0 = TL.POWER[n]
        for k, g, bl in D.leds:
            lcd = k.endswith("_lcd"); amb = "_a" in k[len(n):]; on = t0 + g + (TL.LINK if "_g" in k[len(n):] and D.kind == "switch" else 0); S = 2.0 if lcd else 11 if amb else 13; r = random.Random(k); pts = [(0, .001), (on, S)]; f = on + 3
            while bl and f < TL.END:
                if bl == 1: f += r.randint(4, 15); pts += [(f, S * .12), (f + 2, S)]; f += 2
                else: f += r.randint(2, 7); pts.append((f, S if pts[-1][1] < 1 else .02))
            glow(k, pts)
        for fan in D.fans: p0 = rng.random() * 360; key(fan, "rotation_euler", 1, [(f, R(p0 + 23 * max(0, (f - t0) if f - t0 > 14 else (f - t0) ** 2 / 28 + (0 if f > t0 else 0)) - (161 if f - t0 > 14 else 0) * 1.0) if f > t0 else R(p0)) for f in range(0, TL.END + 1)])
leds(); glow("ups_lcd", [(0, .001), (TL.LCD_ON, .7), (TL.LCD_ON + 1, .05), (TL.LCD_ON + 2, 2.1)]); glow("ups_btn", [(0, .02), (TL.PRESS + 2, 9)]); B = DV["ups"].btn; by = B.location.y
key(B, "location", 1, [(TL.PRESS - 5, by), (TL.PRESS, by + .0035), (TL.PRESS + 3, by + .0035), (TL.PRESS + 7, by + .0008)])

# ---------------- cảnh 4: đường dữ liệu
K["flow"] = P.mat("flow", (.0, .28, 1), .4, em=1.1); P.mat("arw", (.02, .85, 1), .4, em=3.2); P.mat("arr", (.25, 1, .45), .4, em=6); AR = P.arrow_mesh("arw"); GR = P.globe(); GR.location = (.0, -.50, 2.27); vis(GR, s4); [vis(c, s4) for c in GR.children]; anim(GR, "rotation_euler", lambda f: (.25, 0, .05 * (f - s4[0])), *s4)
def spline(pts, n=90):
    """điểm đi qua đều theo chiều dài (Catmull-Rom)"""
    q = [pts[0] * 2 - pts[1], *pts, pts[-1] * 2 - pts[-2]]; o = []
    for i in range(1, len(q) - 2):
        for s in range(24): t = s / 24; a, b, c, d = q[i - 1:i + 3]; o.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    o.append(pts[-1]); L = [0]
    for a, b in zip(o, o[1:]): L.append(L[-1] + (b - a).length)
    r = []; k = 0
    for i in range(n):
        d = L[-1] * i / (n - 1)
        while k < len(o) - 2 and L[k + 1] < d: k += 1
        r.append(o[k].lerp(o[k + 1], (d - L[k]) / max(1e-9, L[k + 1] - L[k])))
    return r, L[-1]
def wire(pts, k, r, iv, grow=None, name="wire"):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 4; s = c.splines.new("POLY"); q, _ = spline(pts, 70); s.points.add(69); s.use_smooth = True
    for p, v in zip(s.points, q): p.co = (*v, 1)
    c.materials.append(K[k]); o = obj(name, c); vis(o, iv)
    if grow: key(c, "bevel_factor_end", 0, [(f, io((f - grow[0]) / (grow[1] - grow[0]))) for f in range(grow[0], grow[1] + 1)])
    return o
def stream(pts, t0, every=9, speed=.019, size=1.0, toward=V((0, -.012, 0)), end=s4[1]):
    q, L = spline(pts, 140); n = L / speed; t = t0
    while t < end:
        o = obj("arw", AR); t2 = min(end, math.ceil(t + n)); F = []
        for f in range(t, t2 + 1):
            u = cl((f - t) / n); x = u * 139; i = min(138, int(x)); p = q[i].lerp(q[i + 1], x - i); z = (q[min(139, i + 3)] - q[max(0, i - 3)]).normalized(); y = V((0, 1, 0)); y = y - z * y.dot(z); y = y.normalized() if y.length > .15 else V((0, 0, 1)); xx = y.cross(z).normalized(); e = Matrix((xx, y, z)).transposed().to_euler(); s = size * min(1, 6 * u + .05, 6 * (1 - u) + .05); F.append((f, p + toward, e, s))
        for a in range(3): key(o, "location", a, [(f, p[a]) for f, p, e, s in F]); key(o, "scale", a, [(f, s) for f, p, e, s in F]); 
        pe = None; E = []
        for f, p, e, s in F: e = Matrix.Identity(3).to_euler() if e is None else e; e = e.copy(); (e.make_compatible(pe) if pe else None); pe = e; E.append((f, e))
        for a in range(3): key(o, "rotation_euler", a, [(f, e[a]) for f, e in E])
        vis(o, (t, t2)); t += every
fw, sw, pt = DV["fw"].pos, DV["switchA"].pos, DV["patchA"].pos; x0, x1 = P.FWP[0], P.FWP[-1]
p1 = [V((-.01, -.50, 2.16)), V((-.035, -.49, 2.06)), V((x0 - .01, -.485, 1.95)), fw + V((x0, -.060, .030)), fw + V((x0, -.034, .0195))]; f_ = TL.FLOW
p2 = [fw + V((x1, -.034, .0195)), fw + V((x1 + .012, -.060, .010)), fw + V((.14, -.075, -.018)), fw + V((.218, -.070, -.060)), fw + V((.226, -.066, -.12)), sw + V((.212, -.060, .030)), sw + V((.1885, -.036, .0308))]
PM = P.plug_mesh("cy"); PB = PL["cb"]
wire(p1, "cy", .0032, s4); wire(p1, "flow", .0040, s4, f_["globe"]); stream(p1, s4[0] + 2, size=1.7); wire(p2, "cb", .0032, (240, TL.END + 1)); wire(p2, "flow", .0045, s4, f_["fw"]); stream(p2, f_["fw"][0], size=1.6)
for m, at, iv in ((PM, fw + V((x0, -.0046, .0195)), s4), (PB, fw + V((x1, -.0046, .0195)), (240, TL.END + 1))): o = obj("plug", m, at); vis(o, iv)
o = obj("sfpplug", PB, sw + V((.1885, -.0046, .0308))); o.scale = (.95, 1, .9); vis(o, (240, TL.END + 1))
for n_, i in enumerate((1, 4, 7, 10, 13, 16, 19, 22)): stream(list(reversed(CAB[("A", i)])), f_["sw"][0] + n_, every=10, speed=.012, size=1.15, toward=V((0, -.010, 0)))
GP = {"ap": V((.76, -.34, 1.80)), "cam": V((.80, -.34, 1.40)), "pc": V((.78, -.30, 1.02)), "phone": V((.76, -.34, .56))}; GM = P.gear()
for n_, (g, on) in enumerate(TL.GEAR):
    me, ms, pl = GM[g]; o = obj(g, me); o.scale = (1.18,) * 3; bob = lambda f: GP[g] + V((0, 0, .006 * math.sin(f * .11 + n_ * 1.7))); anim(o, "location", bob, *s4); o.rotation_euler = {"ap": (.12, 0, -.30), "cam": (.05, 0, -.75), "pc": (0, 0, -.16), "phone": (0, 0, -.22)}[g]; vis(o, s4)
    glow(ms[0], [(0, .001), (on, 9 if g in ("ap",) else 5 if g == "cam" else 1.7)]); ry = pt.y + .05 + n_ * .012; z = pt.z + .030 - n_ * .006
    e = GP[g] + V(pl) * 1.18; p4 = [V((.02 + .05 * n_, pt.y + .035, z)), V((.06 + .05 * n_, ry + .05, z)), V((.20, ry + .07, z)), V((.33, ry + .06, z - .004)), V((.44 + .012 * n_, ry + .04, lerp(z, e.z, .22))), V((.49 + .01 * n_, e.y + (.03 if g == "pc" else 0), lerp(z, e.z, .80))), V((.58, e.y + (.05 if g == "pc" else 0), e.z)), e]
    wire(p4, "cb", .0032, s4); wire(p4, "flow", .0045, s4, (f_["out"][0], on)); stream(p4, f_["out"][0], every=11, speed=.026, size=2.1, toward=V((0, -.02, 0)))

# ---------------- cửa kính
for rk, side in (("A", -1), ("B", 1)): d = P.door(X[rk], side); a, b = TL.DOOR[rk]; anim(d, "rotation_euler", lambda f: (0, 0, side * R(104) * (1 - io((f - a) / (b - a)) ** 1.25)), a, b); vis(d, (s4[1], TL.END + 1))

# ---------------- phòng chụp, đèn
def strip(x, iv):
    """Thanh LED gắn trong khung tủ, sáng dần khi có điện."""
    for s in (-1, 1):
        l = bpy.data.lights.new("strip", "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = .03, 1.8; l.color = (.62, .82, 1); o = obj("strip", l, (x + s * .262, -P.RD / 2 + .045, 1.06)); o.visible_camera = False
        z = V((s * .55, -.83, 0)).normalized(); y = V((0, 0, 1)); o.rotation_euler = Matrix((y.cross(z), y, z)).transposed().to_euler(); key(l, "energy", 0, [(0, 0)] + [(286 + k, 5.0 * io(k / 14)) for k in range(15)]); vis(o, *iv)
def plane(s, loc, rot, k): m = P.MB(); m.quad([(-s[0] / 2, -s[1] / 2, 0), (s[0] / 2, -s[1] / 2, 0), (s[0] / 2, s[1] / 2, 0), (-s[0] / 2, s[1] / 2, 0)], k); o = obj("plane", m.mesh("plane", 0, False), loc); o.rotation_euler = rot; return o
strip(X["A"], [(0, TL.END + 1)]); strip(X["B"], NOT4)
plane((16, 16), (0, 0, 0), (0, 0, 0), "floor"); plane((16, 6), (0, 1.7, 2.5), (PI / 2, 0, 0), "wall"); plane((10, 6), (-2.8, 0, 2.5), (PI / 2, 0, PI / 2), "wall"); plane((2.6, 1.5), (.35, -.5, 2.95), (PI, 0, 0), "panel")
LUX = {"1_lap": 1, "2a_cam": .42, "2b_day": .55, "3a_ups": .50, "3b_den": .20, "4_data": .60, "5_dong": .85}
def lux(f): n = next((n for n, a, b in TL.SHOTS if a <= f < b), "5_dong"); return LUX[n] * (1 + 1.9 * io((f - 284) / 26) if n == "3b_den" else 1) * (1 - .42 * io((f - 444) / 24))
def area(name, loc, to, s, e, c=(1, 1, 1)):
    l = bpy.data.lights.new(name, "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = s; l.color = c; o = obj(name, l, loc); o.rotation_euler = (V(to) - V(loc)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False
    key(l, "energy", 0, [(f, e * lux(f)) for f in range(TL.END + 1)], "CONSTANT")   # cuối phim đèn phòng hạ xuống, nhường chỗ cho đèn LED
area("trai", (-1.8, -2.3, 1.5), (.1, -.4, 1.1), (1.1, 2.4), 190, (.92, .96, 1)); area("phai", (2.9, -1.2, 1.5), (.4, 0, 1), (.6, 2.4), 210, (1, .95, .88)); area("sau", (.35, 1.5, 1.7), (.35, -.2, 1.2), (2.4, 1.6), 50, (.70, .86, 1)); area("truoc", (.3, -2.9, 2.6), (.2, -.4, 1.1), (1.8, .7), 80); area("nen", (.33, .95, 1.1), (.33, 2, 1.25), (1.6, 1.8), 16, (.45, .68, 1))
nt = K["panel"].node_tree; key(nt, nt.nodes["Principled BSDF"].inputs["Emission Strength"].path_from_id("default_value"), 0, [(0, 3)] + [(444 + k, 3 - 2.1 * io(k / 24)) for k in range(25)])
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.018, .02, .024, 1)

# ---------------- máy quay: (vị trí đầu, cuối, điểm nhìn đầu, cuối, ống kính đầu, cuối, khẩu độ, nhịp)
lin = lambda x: x; soft = lambda x: .35 * x + .65 * io(x)
CAMS = {
 "1_lap": ((1.95, -3.35, 1.32), (1.30, -3.45, 1.72), (.27, -.15, 1.06), (.30, -.15, 1.06), 41, 41, 5.6, lin),
 "2a_cam": ((-.145, -.560, 1.815), (-.128, -.545, 1.800), (-.062, -.420, 1.757), (-.064, -.415, 1.757), 62, 66, 7, lin),
 "2b_day": ((-.44, -1.10, 1.84), (.02, -1.14, 1.80), (-.13, -.42, 1.615), (.055, -.42, 1.615), 58, 56, 5.6, soft),
 "3a_ups": ((.36, -.95, .47), (.30, -.90, .45), (.094, -.40, .318), (.098, -.40, .308), 50, 56, 5.6, lin),
 "3b_den": ((1.15, -2.35, .62), (1.02, -2.45, 1.78), (.30, -.35, .62), (.30, -.35, 1.46), 34, 34, 5.6, soft),
 "4_data": ((.10, -2.15, 1.98), (.50, -3.55, 1.60), (.03, -.42, 1.88), (.37, -.38, 1.31), 42, 40, 8, None),
 "5_dong": ((1.28, -3.25, 1.50), (1.55, -3.95, 1.42), (.33, -.2, 1.05), (.31, -.15, 1.08), 37, 37, 6, soft)}
for n, (l0, l1, t0_, t1_, z0, z1, fs, e) in CAMS.items():
    a, b = TL.S[n]; c = bpy.data.cameras.new(n); o = obj("CAM_" + n, c); c.clip_start = .01; c.dof.use_dof = True; c.dof.aperture_fstop = fs; e = e or (lambda x: io((x - .16) / .62))
    st = []
    for f in range(a - 1, b + 1): k = e((f - a) / (b - a)); l = V(l0).lerp(V(l1), k); t = V(t0_).lerp(V(t1_), k); st.append((f, l, (t - l).to_track_quat("-Z", "Y").to_euler(), (t - l).length, lerp(z0, z1, k)))
    for i in range(3): key(o, "location", i, [(s[0], s[1][i]) for s in st]); key(o, "rotation_euler", i, [(s[0], s[2][i]) for s in st])
    key(c, "lens", 0, [(s[0], s[4]) for s in st]); key(c, "dof.focus_distance", 0, [(s[0], s[3] - (.30 if n in ("1_lap", "5_dong", "3b_den") else 0)) for s in st])

r = sc.render; r.engine = "CYCLES"; c = sc.cycles; c.device = "CPU"; c.use_adaptive_sampling = False; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.use_light_tree = False; c.use_animated_seed = False
c.max_bounces = 4; c.diffuse_bounces = 1; c.glossy_bounces = 3; c.transparent_max_bounces = 10; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 12; c.caustics_reflective = c.caustics_refractive = False; r.use_persistent_data = True; c.use_fast_gi = True; c.ao_bounces_render = 2
r.resolution_x, r.resolution_y = 720, 1280; r.fps = TL.FPS; sc.frame_start, sc.frame_end = 0, TL.END - 1; r.use_motion_blur = True; r.motion_blur_shutter = .45; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = .45; r.image_settings.file_format = "PNG"; r.image_settings.compression = 20
for n, a, b in TL.SHOTS: m = sc.timeline_markers.new(n, frame=a); m.camera = bpy.data.objects["CAM_" + n]

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("out"); p.add_argument("--pct", type=int, default=100); p.add_argument("--spp", type=int, default=12); p.add_argument("--every", type=int, default=1); p.add_argument("--frames", default=""); p.add_argument("--range", default=""); p.add_argument("--blend", default=""); a = p.parse_args()
    od = pathlib.Path(a.out).resolve(); od.mkdir(parents=True, exist_ok=True); r.resolution_percentage = a.pct; c.samples = a.spp
    if a.blend: bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=str(pathlib.Path(a.blend).resolve()), compress=True); print("SAVED", a.blend); sys.exit()
    lo, hi = map(int, a.range.split(",")) if a.range else (0, TL.END); todo = [int(x) for x in a.frames.split(",")] if a.frames else range(lo, hi, a.every); t0 = time.time(); n = 0
    for f in todo:
        fp = od / f"{f:05d}.png"
        if fp.exists(): continue
        sc.camera = next(bpy.data.objects["CAM_" + q] for q, x, y in TL.SHOTS if x <= f < y); sc.frame_set(f); tmp = od / f".tmp_{f:05d}.png"; r.filepath = str(tmp); bpy.ops.render.render(write_still=True); os.replace(tmp, fp); n += 1
        if n % 10 == 0 or a.frames or a.every > 1: print(f"KHUNG {f} ({n}/{len(todo)}) tb {(time.time() - t0) / n:.2f}s", flush=True)
    print("XONG", n, round(time.time() - t0), "s", flush=True)
