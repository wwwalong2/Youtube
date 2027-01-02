"""film.py <thư mục khung> [--pct 100] [--spp 12] [--every N] [--frames 1,2] [--range a,b] [--blend tệp.blend]"""
import time, random, argparse, os, sys
from kit import *
import models as M
rng = random.Random(3); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; M.materials(); L2 = {q: TL.S[q] for q in TL.S}
CAB, DOOR = [(0, TL.S["d3"][0]), (TL.S["e"][0], END + 1)], [(TL.S["d3"][0], TL.S["d4"][1])]                # khi nào bối cảnh nào hiện
def leds(names, on, S=12, blink=0):
    for k in names:
        r = random.Random(k); pts = [(0, .001)]
        for a, b in on:
            pts.append((a, S)); f = a + 2
            while blink and f < b - 18: g = r.randint(3, 12); f += g; pts += [(f, S * .1), (f + 2, S)]; f += 2
            pts.append((b, .001))
        glow(k, sorted({p[0]: p for p in pts}.values()))
# ================= vỏ tủ, cửa, máng cáp
XD, XA = M.CX["db"], M.CX["ac"]; M.shell("db", XD, M.BZ, M.BW, M.BH, M.BD); M.shell("ac", XA, M.BZ, M.BW, M.BH, M.BD); M.rackbox(); OB = {}
for n, a in (("db", (XD, M.BZ, M.BW, M.BH, M.BD, -1, "TỦ ĐIỆN ELV")), ("ac", (XA, M.BZ, M.BW, M.BH, M.BD, 1, "KIỂM SOÁT CỬA")), ("rk", (0, M.RZ, M.RBW, M.RBH, M.RBD, -1, "TỦ RACK NHÁNH F2", True))):
    d = M.sdoor(*a); s = a[5]; o0, o1 = TL.OPEN[n]; c0, c1 = TL.CLOSE[n]; A = 142 if n != "rk" else 122; key(d, "rotation_euler", 2, [(f, s * R(A) * (io((f - o0) / (o1 - o0)) if f < 400 else 1 - io((f - c0) / (c1 - c0)) ** 1.2)) for f in (*range(0, 62), *range(c0 - 2, c1 + 2))])
m = MB(); [m.box((cx, -.010, M.BZ + M.BH / 2), (.364, .002, .464), "plate") for cx in (XD, XA)]; obj("plates", m.mesh("plates", 0)); m = MB()
for x, z0, z1, k in ((-.34, 0, M.BZ, "gbody"), (-.34, M.BZ + M.BH, M.RZ, "gbody"), (.34, M.BZ + M.BH, M.RZ, "duct"), (.16, M.RZ + M.RBH, 3, "duct"), (.34, 0, M.BZ, "duct")): m.box((x, -.030, (z0 + z1) / 2), (.060, .056, z1 - z0), k)
m.box((0, -.030, .475), (.14, .050, .050), "gbody"); obj("mang", m.mesh("mang", .002)); M.plate("ĐIỆN", (-.34, -.0590, .97), .052, .022, .0135, None, "sign"); M.plate("DỮ LIỆU", (.34, -.0590, .97), .056, .022, .0110, None, "cb", "white")
# ================= 1. TỦ ĐIỆN
gd = TL.G["db"]; yp = -.0112; RA = M.RAIL; obj("din", M.din(.31), (XD, yp, RA)); DM = M.duct(.31); [obj("duct", DM, (XD, yp, RA + s * .098)) for s in (1, -1)]; DV = M.duct(.40, .034)
for s in (-1, 1): o = obj("duct", DV, (XD + s * .174, yp, .672)); o.rotation_euler = (0, PI / 2, 0)
x = XD - .144; LV = {}; SB = []; yt = yp - .008 - .030
for name, n, tag, rate, t in TL.MODS:
    w = n * .018; c = x + w / 2; o, lv = M.module(n, {"main": "main", "spd": "spd", "byp": "byp"}.get(name, "mcb"), rate); fly(o, (c, yp - .008, RA), push((.05, -.42, .10), (0, -.030, .006)), gd, t - 15, t); LV[name] = lv
    tg = M.plate(tag, (c, yp - .0480 - .0012, RA - .098), w - .0025, .0185, .0112, sx=min(1, (w - .0055) / (len(tag) * .64 * .0112))); xs = [x + .009 + i * .018 for i in range(n)]; x += w
    if name == "byp": SB += [(q, 1, ("wl", "wn")[j % 2]) for j, q in enumerate(xs)] + [(xs[1], -1, "wl"), (xs[2], -1, "wn")]   # 2 nguồn vào, 1 tải ra
    else: SB += [(xs[0], 1, "wl"), (xs[1], 1, "wn")] + ([(xs[0], -1, "wl"), (xs[1], -1, "wn")] if name != "spd" else [])
    if name == "ups": hero = xs[0]
    if name == "spd": spdx = (xs[0] + xs[1]) / 2 + .009
FE = {k: M.ferr(k) for k in ("wl", "wn", "pe")}; SB.sort(key=lambda q: (q[0], -q[1])); i = 0
for bx, k, t in ((XD - .088, "bsock", "N"), (XD + .088, "zinc", "PE")):
    fly(obj("bar", M.bar(k)), (bx, yp, .535), push((0, -.35, -.05), (0, -.025, 0)), gd, 88, 100 if t == "N" else 104); M.plate(t, (bx - .0 - (.083 if t == "N" else -.083), yp - .012, .535), .022, .020, .0135, None, "cb" if t == "N" else "green", "white")
def stub(x, z0, z1, k, t, hold=None):
    """dây ngắn từ máng (z0) vào cực (z1), đầu có cos"""
    s = 1 if z0 > z1 else -1; w = wire([*([(x, yt + .003, z0)] if hold else []), (x, yt + .004, z0 if not hold else z0 - .030), (x, yt - .010, lerp(z0 - (.030 if hold else 0), z1, .45)), (x, yt, z1 + s * .010)], k, .0023, *((gd, t, t + TL.WIRE_DUR) if hold is None else ()), n=14); f = obj("fer", FE[k], (x, yt, z1 + s * .004)); f.rotation_euler = (0 if s > 0 else PI, 0, 0)
    if hold is None: vis(f, (0, gd), (t + TL.WIRE_DUR - 1, END + 1))
    return w, f
for x_, s, k in SB:
    z0, z1 = RA + s * .086, RA + s * .041
    if x_ == hero and s == 1: HW = stub(x_, z0 + .030, z1, k, 0, True); continue
    stub(x_, z0, z1, k, round(TL.WIRE0 + i * TL.WIRE_STEP)); i += 1
for c, k in ((XD - .088, "wn"), (XD + .088, "pe")):
    for j in range(6): t = round(TL.WIRE0 + i * TL.WIRE_STEP); i += 1; xb = c - .042 + j * .014; w = wire([(xb, yp - .024, RA - .122), (xb, yp - .034, .585), (xb, yp - .020, .547)], k, .0023, gd, t, t + TL.WIRE_DUR, n=14)
t = TL.WIRE0 + 16; wire([(spdx, yt, RA - .040), (spdx, yt - .012, RA - .066), (spdx + .002, yp - .060, RA - .100), (spdx + .03, yp - .050, RA - .150), (XD + .032, yp - .022, .547)], "pe", .0034, gd, t, t + 14)
h0, h1 = TL.S["b3"][0], TL.HERO_IN; hz = lambda f: V((0, -.006 * (1 - io((f - h0) / (h1 - h0 - 4))), .040 * (1 - io((f - h0) / (h1 - h0)) ** 1.3)))
for o in HW: r0 = o.location.copy(); vec(o, "location", [(0, r0), (h0 - 1, r0)] + [(f, r0 + hz(f)) for f in range(h0, h1 + 2)]); vis(o, (0, gd), (h0, END + 1))
D = obj("driver", M.driver()); s0, s1 = TL.HERO_SCREW; tip = V((hero, yp - .008 - .0452, RA + .0335)); vec(D, "location", [(f, tip + V((.03, -.10, .03)) * (1 - io((f - s0 + 9) / 8)) + V((.05, -.16, .05)) * io((f - s1 - 1) / 7)) for f in range(s0 - 10, s1 + 10)]); key(D, "rotation_euler", 1, [(f, 9.4 * io((f - s0) / (s1 - s0))) for f in range(s0 - 10, s1 + 10)]); vis(D, (s0 - 9, s1 + 8))
for n, t in (("main", 260), ("cbspd", 263), ("ups", TL.HERO_ON), ("acc", 269), ("fan", 271)):
    key(LV[n], "location", 2, [(0, .006), (gd - 1, .006), (gd, -.006), (t - 2, -.006), (t, .006)]); key(LV[n], "rotation_euler", 0, [(0, -.35), (gd - 1, -.35), (gd, .35), (t - 2, .35), (t, -.35)])
# ================= 2. TỦ RACK
gr = TL.G["rk"]; P.X["R"] = 0; RK = {}; RON = [(0, gr), (TL.UPS_ON + 4, END + 1)]
for n, u, k in (("patchR", 11, "patch"), ("brushR", 10, "brush"), ("swR", 9, "switch"), ("ups", 1, "ups")): d = P.build(n, "R", u, k); d.ob.location = (0, M.RFY, M.UZ(u)); d.pos = V(d.ob.location); RK[n] = d
SM = P.screw_mesh(); [obj("screw", SM, d.pos + V((s * .2325, -.0012, z))) for d in RK.values() if d.kind != "brush" for s, z in P.holes(d.hu)]
od, pd = M.odf(), M.pdu(); od.location = (0, M.RFY, M.UZ(13)); pd.location = (0, M.RFY, M.UZ(6)); b1, b2 = M.blank(1), M.blank(2)
for u, b in ((14, b1), (12, b1), (7, b2), (4, b2)): obj("blank", b, (0, M.RFY, M.UZ(u)))
leds([k for k, g, b in RK["swR"].leds], RON, 12, 1); glow("ups_lcd", [(0, 2), (gr, .001), (TL.UPS_ON, .7), (TL.UPS_ON + 1, .05), (TL.UPS_ON + 2, 2.1)]); leds(["ups_btn", "pdu_on"], [(0, gr), (TL.UPS_ON - 2, END + 1)], 8)
PLG = {k: P.plug_mesh(k) for k in ("cb", "aq", "pu")}; O = V((0, -1, 0))
def cord(A0, B0, ta, tb, mesh, mk, r, g, rotB=0, s=0., side=0., tail=.030, offs=((0, -.24, -.46), (0, -.24, -.52)), dup=(0,), n=17):
    """dây mềm hai đầu cắm: hai đầu bay vào riêng, thân dây uốn theo"""
    def po(f, T, d): q = cl((f - (T - n)) / n); return V(d) * (1 - out(q / .72)) + V((0, -.034, 0)) * (1 - inn((q - .80) / .20))
    def pts(a, b): x = V((side, 0, 0)); return [a + O * tail, a + O * (tail + .010), a + O * (tail + .026 + s) + x * .35 + V((0, 0, -.004)), a.lerp(b, .33) + O * (tail + .036 + s) + x, a.lerp(b, .67) + O * (tail + .036 + s) + x, b + O * (tail + .026 + s) + x * .35 + V((0, 0, .004)), b + O * (tail + .010), b + O * tail]
    pa, pb = obj("plug", mesh), obj("plug", mesh); pb.rotation_euler = (0, rotB, 0); fr = [(0, A0, B0), (g - 1, A0, B0), (g, A0 + po(0, ta, offs[0]), B0 + po(0, tb, offs[1]))] + [(f, A0 + po(f, ta, offs[0]), B0 + po(f, tb, offs[1])) for f in range(ta - n, tb + 2)]; iv = ((0, g), (ta - n + 1, END + 1))
    vec(pa, "location", [(f, a) for f, a, b in fr]); vec(pb, "location", [(f, b) for f, a, b in fr]); vis(pb, *iv)
    for dx in dup:
        cu = P.cable(mk, r=r); q = [(f, pts(a + V((dx, 0, 0)), b + V((dx, 0, 0)))) for f, a, b in fr]; vis(cu, *iv)
        for i in range(8): [key(cu.data, f"splines[0].points[{i}].co", c, [(f, p[i][c]) for f, p in q]) for c in range(3)]
    return pa, pts(A0, B0), iv
LCM = M.lc(); a, b = TL.FIB; FA = V((M.ODFX[9], M.RFY - .0068, M.UZ(13) + .0215)); FB = V((.1885, M.RFY - .0048, M.UZ(9) + .0308)); pa, fp, iv = cord(FA, FB, a, b, LCM, "fiber", .0013, gr, side=.062, tail=.025, offs=((-.05, -.16, .10), (.10, -.18, -.16)), dup=(-.0032, .0032)); vis(pa, *iv)
AR = {k: P.arrow_mesh("a_" + k) for k in ("fo", "da", "lk")}; stream(AR["da"], fp, TL.FIB_ON, TL.S["c1"][1], 6, .011, .62, (0, -.006, 0))
cnt = {}
for i, k, ta, tb in TL.cords():
    j = i * 2 + i % 2; x_, z_ = P.PP[i]; A0 = RK["patchR"].pos + V((x_, -.0046, z_)); x_, z_, fl = P.SWP[j]; B0 = RK["swR"].pos + V((x_, -.0046, z_)); pa, _, iv = cord(A0, B0, ta, tb, PLG[k], k, .0029, gr, 0 if fl == 1 else PI, rng.uniform(0, .005), offs=((rng.uniform(-.08, .08), -.24, -.46), (0, -.24, -.52)))
    nm = {"cb": "LAN", "aq": "AP", "pu": "CAM"}[k]; cnt[nm] = cnt.get(nm, 0) + 1; fl_ = M.plate("", (0, -.0755, -.033), .0125, .0345, .005, pa); q = label(f"F2-{nm}-{cnt[nm]:02d}", (0, -.0765, -.033), .0062, "hole", pa, "CENTER"); q.rotation_euler = (PI / 2, PI / 2, 0); vis(pa, *iv)
CP = M.cplug()
for i, t in enumerate(TL.PDU_IN):
    p = V((M.PDUX[i], M.RFY - .0045, M.UZ(6) + .022)); e = obj("cplug", CP); dz = i * .007; w = wire([(0, -.050, 0), (-.004, -.066, -.006), (-.05 - .4 * (p.x + .07), -.078, -.040 - dz), (-.262 - p.x - dz * .6, -.070, -.060 - dz), (-.272 - p.x - dz * .6, -.055, -.13), (-.272 - p.x - dz * .6, -.030, -.22), (-.272 - p.x - dz * .6, .02, -.25)], "wk", .0040); w.parent = e; fly(e, p, push((.02, -.30, -.12), (0, -.040, 0)), gr, t - 14, t)
for i in range(7): X0 = .256 + (i % 4) * .0068; Y0 = M.RFY - .012 - (i // 4) * .0066; wire([(X0, Y0, M.UZ(8.2)), (X0 + .001, Y0 - .001, M.UZ(5)), (X0, Y0, M.RZ + .016)], ["cb", "cb", "aq", "pu", "cb", "aq", "pu"][i], .0031, n=12)
m = MB(); [m.box((.2665, M.RFY - .0150, M.UZ(u)), (.034, .018, .010), "blk") for u in (7.2, 5.2, 3.2, 1.2)]; obj("velcro", m.mesh("velcro", .002))
M.plate("NGUỒN", (-.262, M.RFY - .002, M.UZ(7.6)), .054, .024, .0120, None, "sign"); M.plate("DỮ LIỆU", (.2645, M.RFY - .0262, M.UZ(6.2)), .050, .020, .0100, None, "cb", "white")
bz = M.UZ(4.55); bp = (-.2475, M.RFY - .004, bz); t = TL.PE_LUG; wire([(-.285, M.RFY - .012, M.RZ + .016), (-.284, M.RFY - .030, M.UZ(2.2)), (-.276, M.RFY - .034, M.UZ(3.9)), (-.2475, M.RFY - .012, bz - .016)], "pe", .0036, gr, t - 12, t); m = MB(); m.box((0, 0, -.006), (.011, .0018, .024), "copper"); m.cyl((0, -.003, 0), .0068, .005, "steel", 1, 6); o = obj("lug", m.mesh("lug", .0006)); fly(o, bp, push((0, -.10, 0), (0, -.02, 0)), gr, t - 6, t + 2); M.plate("PE", (-.2105, M.RFY - .004, bz), .028, .020, .0135, None, "green", "white")
# ================= 3. TỦ ACCESS CONTROL
ga = TL.G["ac"]; yq = -.0112; AP = {"psu": (XA - .090, yq, .838), "bat": (XA - .096, yq, .489), "ctl": (XA + .095, yq, .826), "rly": (XA + .030, yq, .640), "fuse": (XA + .006, yq - .030, .728)}
for n, mk in (("psu", M.psu), ("bat", M.battery), ("ctl", M.controller), ("rly", M.relay)): o = mk(); fly(o, AP[n], push((-.05 if n in ("psu", "bat") else .06, -.45, .10), (0, -.035, 0)), ga, TL.AC[n] - 15, TL.AC[n])
o = obj("fuse", M.fuse()); fly(o, AP["fuse"], push((0, -.25, .05), (0, -.02, 0)), ga, TL.AC["fuse"] - 12, TL.AC["fuse"]); M.plate("CẦU CHÌ 3A", (XA + .006, yq - .0012, .7455), .050, .0105, .0072)
ps = lambda i, z=.7720, y=-.040: V((AP["psu"][0] + M.PSX[i], yq + y, z)); ct = lambda i, z=.7620: V((AP["ctl"][0] + M.CTX[i], yq - .020, z)); gl = lambda i: V((XA - .010 + i * .0165, yq - .030, .424)); rl = lambda s, v: V((XA + .030 + s * .0085, yq - .026, .640 + v * .038)); v_ = lambda x, y, z: V((XA + x, yq - y, z)); fz = V(AP["fuse"])
lockA = [ps(3), ps(3, .752, -.045), v_(-.030, .050, .700), v_(.004, .044, .690), rl(-1, 1.25), rl(-1, 1)]; lockB = [rl(1, -1), rl(1, -1.35), v_(.062, .050, .590), v_(.098, .056, .625), v_(.140, .054, .700), ct(8, .742), ct(8)]; lockC = [ct(9), ct(9, .742), v_(.172, .050, .690), v_(.176, .050, .560), gl(10) + V((0, 0, .030)), gl(10)]
WR = [("wl", [v_(-.183, .030, .46), v_(-.180, .060, .60), v_(-.168, .062, .72), ps(0, .752, -.045), ps(0)]), ("wn", [v_(-.177, .030, .46), v_(-.173, .064, .60), v_(-.156, .066, .71), ps(1, .750, -.045), ps(1)]), ("pe", [v_(-.171, .030, .46), v_(-.166, .068, .60), v_(-.142, .070, .70), ps(2, .748, -.045), ps(2)]),
      ("wl", [ps(5), ps(5, .742, -.046), v_(-.070, .060, .690), v_(-.140, .064, .610), v_(-.154, .060, .570), v_(-.154, .050, .548)]), ("wk", [ps(6), ps(6, .738, -.046), v_(-.050, .060, .680), v_(-.040, .064, .610), v_(-.038, .060, .575), v_(-.038, .050, .548)]),
      ("wl", [ps(3) + V((.003, -.003, 0)), ps(3, .744, -.050), v_(-.040, .040, .730), fz + V((-.017, 0, 0))]), ("wl", [fz + V((.017, 0, 0)), fz + V((.026, -.002, .002)), ct(0, .736), ct(0)]), ("wk", [ps(4), ps(4, .738, -.048), v_(-.010, .056, .712), v_(.030, .052, .716), ct(1, .736), ct(1)]),
      ("wg", [gl(2), v_(.064, .040, .50), v_(.072, .042, .62), ct(2, .735), ct(2)]), ("ww", [gl(3), v_(.072, .042, .50), v_(.081, .044, .62), ct(3, .735), ct(3)]), ("wy", [gl(4), v_(.082, .040, .50), v_(.090, .042, .62), ct(4, .735), ct(4)]), ("wk", [gl(5), v_(.090, .042, .50), v_(.100, .044, .62), ct(5, .735), ct(5)]), ("cb", [gl(6), v_(.100, .040, .50), v_(.113, .042, .62), ct(6, .735), ct(6)]), ("ww", [gl(7), v_(.110, .042, .50), v_(.124, .044, .62), ct(7, .735), ct(7)]),
      ("cr", [gl(0), v_(-.008, .034, .48), v_(.006, .036, .56), rl(-1, -1.3), rl(-1, -1)]), ("wk", [ps(4) + V((.003, -.003, 0)), ps(4, .730, -.056), v_(.072, .070, .575), v_(.150, .060, .500), gl(9) + V((0, 0, .030)), gl(9)]),
      ("fiber", lockA), ("fiber", lockB), ("fiber", lockC), ("cb", [V((XA + .145, yq - .020, .893)), V((XA + .145, yq - .024, .906)), V((XA + .146, yq - .022, .9195))])]
a, b = TL.DOT
for i, (k, p) in enumerate(WR): t = round(a + (b - a - 12) * i / (len(WR) - 1)); wire(p, k, .0030 if k == "pe" or i == 19 else .0025 if k == "fiber" else .0019, ga, t, t + 12, n=34)
m = MB(); [m.cyl((gl(i).x, yq - .030, .4245), .0062, .012, "lever", 2, 16) for i in (0, 2.5, 4.5, 6.5, 9.5)]; obj("gland", m.mesh("gland", .0006))
for i, t in ((.0, "CHÁY"), (2.5, "ĐẦU ĐỌC"), (4.5, "EXIT"), (6.5, "CB CỬA"), (9.5, "KHÓA")): o = M.plate("", (gl(i).x, yq - .0365, .4520), .0118, .040, .005); q = label(t, (gl(i).x, yq - .0375, .4520), .0075, "hole", None, "CENTER"); q.rotation_euler = (PI / 2, PI / 2, 0)
e1 = TL.S["d2"][1]; [stream(AR["lk"], p, TL.LOCK_FLOW + 3 * i, e1, 7, .013, .72, (0, -.008, 0)) for i, p in enumerate((lockA, lockB, lockC))]; ACON = [(0, ga), (TL.CTL_ON, END + 1)]; leds(["psu_on", "rl_on"], ACON, 9); leds([f"ct{i}" for i in range(7)], ACON, 9, 1)
# ================= 4. CỬA
before = set(sc.objects); leaf, mag, bell, card, wx = M.doorset(); d3, d4 = TL.S["d3"], TL.S["d4"]
key(leaf, "rotation_euler", 2, [(f, R(40) * io((f - TL.SW1[0]) / (TL.SW1[1] - TL.SW1[0]))) for f in range(d3[0], d3[1])] + [(f, R(48) * io((f - TL.SW2[0]) / (TL.SW2[1] - TL.SW2[0]))) for f in range(d4[0], d4[1])])
tap = V((wx - .020, -.032, 1.200)); vec(card, "location", [(f, tap + V((.10, -.42, -.22)) * (1 - io((f - TL.TAP + 18) / 17)) + V((.14, -.40, -.16)) * io((f - TL.TAP - 6) / 15)) for f in range(TL.TAP - 20, TL.TAP + 24)]); key(card, "rotation_euler", 0, [(0, .25)])
glow("rd_r", [(0, 7), (TL.TAP, .001), (693, 7), (d4[0], 7), (TL.REL2, .001)]); glow("rd_g", [(0, .001), (TL.TAP + 1, 9), (693, .001)]); glow("mag_r", [(0, 7), (TL.REL1, .001), (d4[0], 7), (TL.REL2, .001)]); glow("mag_g", [(0, .001), (TL.REL1, 9), (d4[0], .001)])
fl = [(0, .02)] + [(f, 7 if ((f - TL.FIRE) // 5) % 2 == 0 else .15) for f in range(TL.FIRE, d4[1], 5)] + [(d4[1], .02)]; glow("strobe", fl); key(bell, "rotation_euler", 1, [(f, .05 * math.sin(f * 2.4) * (f >= TL.FIRE)) for f in range(d4[0], d4[1])]); key(bell, "rotation_euler", 0, [(f, .035 * math.sin(f * 3.1) * (f >= TL.FIRE)) for f in range(d4[0], d4[1])])
new = set(sc.objects) - before; [vis(o, *DOOR, deep=False) for o in new]; vis(card, (TL.TAP - 18, TL.TAP + 22))
# ================= 5. dòng điện + dữ liệu qua cả hệ thống
e0 = TL.S["e"][0]; eA = ((0, 72), (e0, END + 1))
for k, p, t in (("fo", [(-.34, -.20, .02), (-.34, -.20, .55), (-.34, -.20, .92), (-.300, -.47, 1.08), (-.290, -.47, 1.40)], 0), ("fo", [(-.20, -.20, .50), (.0, -.20, .475), (.20, -.20, .52)], 8), ("da", [(.16, -.47, 2.30), (.16, -.47, 2.0), (.16, -.47, 1.68)], 4), ("da", [(.285, -.47, 1.50), (.290, -.47, 1.12), (.34, -.20, .94), (.34, -.20, .72)], 12)): [stream(AR[k], p, s + t, x1, 9, .022, 2.0, (0, 0, 0)) for s, x1 in ((e0, TL.CLOSE["db"][0] + 4),)]
# ================= phòng, đèn
def plane(s, loc, rot, k): m = MB(); m.quad([(-s[0] / 2, -s[1] / 2, 0), (s[0] / 2, -s[1] / 2, 0), (s[0] / 2, s[1] / 2, 0), (-s[0] / 2, s[1] / 2, 0)], k); o = obj("plane", m.mesh("plane", 0, False), loc); o.rotation_euler = rot; return o
plane((14, 14), (1, -1, 0), (0, 0, 0), "floor"); vis(plane((5, 3.4), (-.81, 0, 1.7), (PI / 2, 0, 0), "wallc"), *CAB); hx = M.DX + .45; [vis(q, *DOOR) for q in (plane((4, 3.4), (hx, 2.6, 1.6), (PI / 2, 0, 0), "doorl"), plane((3, 3.4), (hx - 1.1, 1.5, 1.6), (PI / 2, 0, PI / 2), "doorl"), plane((4, 3), (hx, 1.4, 2.75), (PI, 0, 0), "wallc"), plane((.16, 1.9), (hx + .25, 1.5, 2.74), (PI, 0, 0), "warm"))]
LUX = {"a": .75, "b1": .48, "b2": .48, "b3": .36, "c1": .52, "c2": .52, "c3": .58, "d1": .48, "d2": .46, "d3": .9, "d4": .7, "e": .68}
def lux(f): n = next((n for n, a, b in TL.SHOTS if a <= f < b), "e"); return LUX[n] * (1 - .45 * io((f - 846) / 22)) * (1 - .45 * io((f - TL.FIRE) / 8) if n == "d4" else 1)
def area(name, loc, to, s, e, c, iv): l = bpy.data.lights.new(name, "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = s; l.color = c; o = obj(name, l, loc); o.rotation_euler = (V(to) - V(loc)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; key(l, "energy", 0, [(f, e * lux(f)) for f in range(END + 1)], "CONSTANT"); vis(o, *iv); return l
area("trai", (-1.5, -1.9, 1.9), (0, 0, 1.0), (.8, 1.6), 92, (.92, .96, 1), CAB); area("phai", (1.6, -1.5, 1.3), (0, 0, 1.0), (.5, 1.8), 74, (1, .95, .88), CAB); area("tren", (0, -1.3, 2.9), (0, -.1, .9), (1.6, .5), 56, (.95, .97, 1), CAB); area("vien", (0, -.10, 2.6), (0, -.25, 1.0), (1.8, .10), 22, (.55, .75, 1), CAB)
area("led_rk", (0, -M.RBD + .012, M.RZ + M.RBH - .03), (0, M.RFY - .01, 1.20), (.52, .02), 5.5, (.70, .86, 1), CAB); [area("led_" + n, (x_, -M.BD + .012, M.BZ + M.BH - .016), (x_, -.02, .60), (.34, .016), 1.5, (.92, .96, 1), CAB) for n, x_ in (("db", XD), ("ac", XA))]
area("ctrai", (M.DX - .9, -2.1, 2.1), (4.2, 0, 1.3), (.8, 1.6), 95, (.90, .95, 1), DOOR); area("hlang", (hx + .25, 1.5, 2.70), (hx + .25, 1.9, 0), (.16, 1.9), 170, (1, .74, .46), DOOR); area("cphai", (6.0, -1.9, 1.6), (4.4, 0, 1.4), (.5, 1.8), 60, (1, .95, .88), DOOR); l = area("chay", (wx - .05, -.55, 2.05), (4.1, 0, 1.2), (.15, .15), 1, (1, .04, .02), DOOR); key(l, "energy", 0, [(f, 34 * float(v > 1)) for f, v in fl], "CONSTANT")
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.018, .02, .024, 1)
# ================= máy quay
soft = lambda x: .35 * x + .65 * io(x); lin = lambda x: x; u = M.UZ
CAMS = {"a": ((.50, -3.05, 1.20), (.16, -2.45, 1.14), (.02, -.1, 1.19), (0, -.1, 1.20), 41, 41, 5.6, soft), "b1": ((.00, -1.00, .86), (-.15, -.95, .82), (XD, -.05, .715), (XD, -.05, .715), 50, 54, 7, lin), "b2": ((-.44, -.86, .82), (-.32, -.80, .75), (XD, -.05, .710), (XD, -.05, .698), 46, 47, 7, lin),
 "b3": ((hero - .130, -.34, RA + .130), (hero - .105, -.315, RA + .100), (hero + .003, -.062, RA + .020), (hero + .003, -.066, RA + .010), 58, 60, 9, lin), "c1": ((.44, -.93, 1.75), (.36, -.82, 1.62), (.150, M.RFY, 1.610), (.168, M.RFY, 1.555), 50, 52, 7, soft), "c2": ((-.30, -.98, 1.63), (.10, -.95, 1.60), (-.105, M.RFY - .03, 1.565), (.075, M.RFY - .03, 1.565), 52, 52, 6.3, soft),
 "c3": ((-.44, -1.16, 1.45), (-.24, -1.16, 1.36), (-.070, M.RFY, 1.325), (-.010, M.RFY, 1.300), 42, 37, 7, soft), "d1": ((.00, -1.04, .84), (.14, -.98, .80), (XA, -.05, .690), (XA, -.05, .690), 49, 51, 7, lin), "d2": ((.47, -.90, .80), (.37, -.74, .70), (XA + .005, -.05, .712), (XA + .035, -.05, .702), 41, 42, 7, soft),
 "d3": ((4.95, -2.60, 1.56), (4.80, -2.25, 1.52), (4.56, 0, 1.56), (4.58, 0, 1.54), 48, 48, 5.6, soft), "d4": ((4.05, -2.60, 1.36), (4.20, -2.40, 1.44), (4.50, 0, 1.62), (4.50, 0, 1.60), 46, 46, 5.6, soft), "e": ((-.42, -2.55, 1.24), (.06, -3.05, 1.18), (0, -.1, 1.19), (0, -.1, 1.19), 41, 43, 5.6, soft)}
for n, (l0, l1, t0_, t1_, z0, z1, fs, e) in CAMS.items():
    a, b = TL.S[n]; c = bpy.data.cameras.new(n); o = obj("CAM_" + n, c); c.clip_start = .01; c.dof.use_dof = True; c.dof.aperture_fstop = fs; st = []
    for f in range(a - 1, b + 1): k = e((f - a) / (b - a)); l = V(l0).lerp(V(l1), k); t = V(t0_).lerp(V(t1_), k); st.append((f, l, (t - l).to_track_quat("-Z", "Y").to_euler(), (t - l).length, lerp(z0, z1, k)))
    vec(o, "location", [(s[0], s[1]) for s in st]); vec(o, "rotation_euler", [(s[0], s[2]) for s in st]); key(c, "lens", 0, [(s[0], s[4]) for s in st]); key(c, "dof.focus_distance", 0, [(s[0], s[3]) for s in st])
r = sc.render; r.engine = "CYCLES"; c = sc.cycles; c.device = "CPU"; c.use_adaptive_sampling = False; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.use_light_tree = False; c.use_animated_seed = False
c.max_bounces = 4; c.diffuse_bounces = 1; c.glossy_bounces = 3; c.transparent_max_bounces = 10; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 12; c.caustics_reflective = c.caustics_refractive = False; r.use_persistent_data = True; c.use_fast_gi = True; c.ao_bounces_render = 2
r.resolution_x, r.resolution_y = 720, 1280; r.fps = TL.FPS; sc.frame_start, sc.frame_end = 0, END - 1; r.use_motion_blur = True; r.motion_blur_shutter = .45; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = .45; r.image_settings.file_format = "PNG"; r.image_settings.compression = 20
for n, a, b in TL.SHOTS: m = sc.timeline_markers.new(n, frame=a); m.camera = bpy.data.objects["CAM_" + n]
if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("out"); p.add_argument("--pct", type=int, default=100); p.add_argument("--spp", type=int, default=12); p.add_argument("--every", type=int, default=1); p.add_argument("--frames", default=""); p.add_argument("--range", default=""); p.add_argument("--blend", default=""); a = p.parse_args()
    od = pathlib.Path(a.out).resolve(); od.mkdir(parents=True, exist_ok=True); r.resolution_percentage = a.pct; c.samples = a.spp
    if a.blend: bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=str(pathlib.Path(a.blend).resolve()), compress=True); print("SAVED", a.blend); sys.exit()
    lo, hi = map(int, a.range.split(",")) if a.range else (0, END); todo = [int(x) for x in a.frames.split(",")] if a.frames else range(lo, hi, a.every); t0 = time.time(); n = 0
    for f in todo:
        fp = od / f"{f:05d}.png"
        if fp.exists(): continue
        sc.camera = next(bpy.data.objects["CAM_" + q] for q, x, y in TL.SHOTS if x <= f < y); sc.frame_set(f); tmp = od / f".tmp_{f:05d}.png"; r.filepath = str(tmp); bpy.ops.render.render(write_still=True); os.replace(tmp, fp); n += 1
        if n % 10 == 0 or a.frames or a.every > 1: print(f"KHUNG {f} ({n}/{len(todo)}) tb {(time.time() - t0) / n:.2f}s", flush=True)
    print("XONG", n, round(time.time() - t0), "s", flush=True)
