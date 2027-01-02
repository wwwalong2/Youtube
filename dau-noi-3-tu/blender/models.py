"""Mô hình 3 tủ treo tường, thiết bị ray DIN, tủ access control và cửa có khóa từ. Đơn vị mét."""
from kit import *
CX = {"db": -.27, "ac": .27}; BZ, BW, BH, BD = .42, .40, .50, .15          # hai tủ sắt dưới
RZ, RBW, RBH, RBD = 1.02, .60, 15 * U + .10, .42; UZ = lambda u: RZ + .05 + u * U; RFY = -.345   # tủ rack 15U phía trên
RAIL = .735                                                                # cao độ thanh ray DIN
def materials():
    P.materials(); dglass()
    for a in [("paint", (.50, .52, .52), .42, 0, 0, .15, 20), ("plate", (.60, .62, .62), .5), ("mcb", (.76, .76, .74), .42), ("duct", (.30, .31, .32), .55), ("lever", (.015, .016, .02), .35), ("levb", (.02, .12, .55), .35), ("levr", (.6, .03, .02), .35), ("wl", (.68, .018, .012), .36, 0, 0, .3), ("wn", (.05, .32, .80), .36, 0, 0, .3), ("wk", (.012, .012, .013), .4, 0, 0, .3),
              ("ww", (.75, .75, .72), .4), ("wg", (.03, .42, .08), .4), ("wy", (.85, .60, .02), .4), ("aq", (.005, .42, .40), .38, 0, 0, .25), ("pu", (.20, .03, .42), .38, 0, 0, .25), ("tgr", (.015, .30, .08), .4), ("bsock", (.03, .16, .45), .4), ("wallc", (.036, .039, .045), .8, 0, 0, 0, 5), ("doorl", (.16, .18, .21), .45, .2), ("green", (.01, .36, .12), .4, 0, 0, .3), ("gbody", (.10, .105, .11), .5), ("sign", (.92, .68, .01), .5), ("warm", (1, .80, .58), .5, 0, 5)]: mat(*a[:2], *a[2:])
    M = mat("pe", (.85, .68, .02), .38, coat=.3); nt = M.node_tree; t, w, r = (nt.nodes.new("ShaderNode" + s) for s in ("TexCoord", "TexWave", "ValToRGB")); w.inputs["Scale"].default_value = 26; w.bands_direction = "DIAGONAL"; r.color_ramp.interpolation = "CONSTANT"; r.color_ramp.elements[0].color = (.85, .66, .02, 1); r.color_ramp.elements[1].position = .62; r.color_ramp.elements[1].color = (.02, .32, .05, 1)
    nt.links.new(t.outputs["Object"], w.inputs["Vector"]); nt.links.new(w.outputs["Color"], r.inputs[0]); nt.links.new(r.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    for n, c in (("fo", (1, .30, .0)), ("da", (.0, .50, 1)), ("lk", (1, .28, .0))): mat("a_" + n, c, .4, em=1.7)
def dglass():
    """kính cửa: ít phản chiếu để không lóa đèn"""
    P.glassy("dglass", (.86, .90, .93), .004, 0, .03); nt = K["dglass"].node_tree
    for n in nt.nodes:
        if n.type == "MAP_RANGE": n.inputs["To Max"].default_value = .22
def plate(txt, loc, w, h, size, parent=None, bg="white", fg="hole", y=-.0006, sx=1):
    m = MB(); m.box((0, 0, 0), (w, .0010, h), bg); o = obj("plate", m.mesh("plate", 0), loc, parent); label(txt, (0, y, 0), size, fg, o, "CENTER").scale = (sx, 1, 1); return o
def shell(name, cx, z0, w, h, d, k="paint"):
    m = MB(); t = .0025
    m.box((0, -t / 2, h / 2), (w, t, h), k); [m.box((s * (w / 2 - t / 2), -d / 2, h / 2), (t, d, h), k) for s in (-1, 1)]; [m.box((0, -d / 2, z), (w, d, t), k) for z in (t / 2, h - t / 2)]
    for s in (-1, 1): m.box((s * (w / 2 - .009), -d + t / 2, h / 2), (.018, t, h), k); m.box((0, -d + t / 2, h / 2 + s * (h / 2 - .009)), (w, t, .018), k)
    return obj(name, m.mesh(name, .0008), (cx, 0, z0))
def sdoor(cx, z0, w, h, d, side, title, glass=False):
    """cánh cửa; gốc ở bản lề, side -1 bản lề trái"""
    m = MB(); c = -side * w / 2; t = .018; k = "frame" if glass else "paint"
    if glass: [m.box((c + s * (w / 2 - .02), 0, h / 2), (.04, t, h), k) for s in (-1, 1)]; [m.box((c, 0, h / 2 + s * (h / 2 - .02)), (w - .08, t, .04), k) for s in (-1, 1)]; m.box((c, 0, h / 2), (w - .076, .004, h - .076), "dglass")
    else: m.box((c, 0, h / 2), (w, t, h), k)
    hx = -side * (w - .022); m.cyl((hx, -.011, h * .5), .011, .006, "steel", 1, 28); m.box((hx, -.0145, h * .5), (.0025, .001, .010), "hole"); o = obj("door", m.mesh("sdoor", .0016), (cx + side * w / 2, -d - .0105, z0))
    if not glass:
        plate(title, (c, -.0096, h * .80), w * .74, .050, .0235, o, "hole", "white"); s = MB(); q = .05; s.quad([(-q, -.0005, -q * .8), (q, -.0005, -q * .8), (0, -.0005, q)], "sign"); s.quad([(.010, -.0012, .032), (-.016, -.0012, .002), (-.001, -.0012, .002), (-.010, -.0012, -.030), (.017, -.0012, .008), (.002, -.0012, .008)], "hole"); obj("warn", s.mesh("warn", 0, False), (c, -.0096, h * .42), o)
    else: plate(title, (c, -.0095, h - .020), .20, .018, .0125, o, "frame", "white")
    return o
# ---------------- tủ điện
def din(w): m = MB(); m.box((0, -.004, 0), (w, .0012, .035), "zinc"); [m.box((0, -.0075, s * .0165), (w, .0065, .0012), "zinc") for s in (-1, 1)]; [m.box((-w / 2 + .02 + i * .025, -.0048, 0), (.014, .0008, .005), "hole") for i in range(int(w / .025) - 1)]; return m.mesh("din", 0)
def duct(w, h=.040, d=.046):
    m = MB(); m.box((0, -d / 2, 0), (w, d, h * .72), "duct"); m.box((0, -d - .001, 0), (w, .003, h), "duct"); n = int(w / .008)
    for s in (-1, 1): [m.box((-w / 2 + .004 + i * .008, -d / 2, s * h * .42), (.0048, d, h * .14), "duct") for i in range(n)]
    return m.mesh("duct", .0006)
def module(poles, kind, rate):
    w = poles * .018; m = MB(); m.box((0, -.022, 0), (w - .0008, .044, .084), "mcb"); m.box((0, -.0545, 0), (w - .0008, .022, .046), "mcb")
    for i in range(poles):
        x = (i - (poles - 1) / 2) * .018
        if i: m.box((x - .009, -.0655, 0), (.0006, .0006, .046), "duct")
        for s in (-1, 1): m.cyl((x, -.0438, s * .0335), .0050, .0012, "hole", 1, 24); m.cyl((x, -.0442, s * .0335), .0038, .0014, "steel", 1, 20); m.box((x, -.0451, s * .0335), (.0060, .0006, .0011), "hole"); m.box((x, -.030, s * .0421), (.0085, .0100, .0006), "hole")
        if kind == "spd": m.box((x, -.0662, 0), (.0150, .0034, .034), "levr"); m.box((x, -.0682, .004), (.0060, .0008, .0050), "wg")
    o = obj("mod", m.mesh("mod", .0009))
    if rate and kind != "spd": label(rate, (0, -.0658, -.0165), .0078, "hole", o, "CENTER")
    if kind == "spd": label("SPD", (0, -.0684, -.009), .0070, "white", o, "CENTER")
    if kind == "byp": label("I   0   II", (0, -.0658, .0165), .0080, "hole", o, "CENTER"); q = MB(); q.cyl((0, -.0045, 0), .0125, .009, "levr", 1, 32); q.box((0, -.0120, 0), (.0060, .010, .030), "levr"); o["k"] = 1; kn = obj("knob", q.mesh("knob", .001), (0, -.0655, -.004), o); kn.rotation_euler = (0, -.75, 0)
    lv = None
    if kind in ("mcb", "main"): q = MB(); q.box((0, -.0050, 0), (w * .72, .0130, .0070), "levb" if kind == "main" else "lever"); lv = obj("lever", q.mesh("lever", .0009), (0, -.0655, .006), o)
    return o, lv
def bar(col): m = MB(); m.box((0, -.016, 0), (.140, .007, .013), "copper"); [m.box((s * .058, -.007, 0), (.014, .012, .016), col) for s in (-1, 1)]; [m.cyl((-.049 + i * .014, -.0202, 0), .0036, .003, "steel", 1, 16) for i in range(8)]; return m.mesh("bar", .0006)
def driver(): m = MB(); m.cyl((0, -.045, 0), .0021, .09, "steel", 1, 16); m.box((0, -.0015, 0), (.0052, .004, .0009), "steel"); m.cyl((0, -.128, 0), .0115, .078, "levr", 1, 8); m.cyl((0, -.093, 0), .0078, .010, "lever", 1, 20); m.cyl((0, -.168, 0), .0105, .006, "sign", 1, 24); return m.mesh("driver", .0008)
def ferr(k): m = MB(); m.cyl((0, 0, .0085), .0027, .0085, k, 2, 18, .0031); m.cyl((0, 0, .0), .0013, .009, "zinc", 2, 14); return m.mesh("fer", 0)
# ---------------- tủ rack
def rackbox():
    m = MB(); w, h, d = RBW, RBH, RBD; m.box((0, -.002, h / 2), (w, .004, h), "blk"); [m.box((s * (w / 2 - .002), -d / 2, h / 2), (.004, d, h), "frame") for s in (-1, 1)]; [m.box((0, -d / 2, z), (w, d, .012), "frame") for z in (.006, h - .006)]
    for s in (-1, 1): m.box((s * (w / 2 - .016), -d + .012, h / 2), (.032, .024, h), "frame")
    o = obj("rack", m.mesh("rackw", .0012), (0, 0, RZ)); r = MB(); hh = .0095; z0, top = .05, .05 + 15 * U
    for s in (-1, 1):
        cx = s * .2325; [r.box((cx + q * .0098, RFY + .003, (z0 + top) / 2), (.0101, .002, top - z0), "frame") for q in (-1, 1)]; pv = z0
        for z in [z0 + u * U + q for u in range(15) for q in (.00635, .022225, .0381)] + [top + hh / 2]: r.box((cx, RFY + .003, (pv + z - hh / 2) / 2), (hh + .0002, .002, max(.0004, z - hh / 2 - pv)), "frame"); pv = z + hh / 2
        r.box((s * .262, RFY + .012, (z0 + top) / 2), (.034, .002, top - z0), "frame")
    obj("rackr", r.mesh("rackr", 0, False), (0, 0, RZ)); return o
ODFX = [-.190 + i * .0345 for i in range(12)]
def odf():
    m = MB(); P.body(m, 1, .24, "blk", "blk")
    for x in ODFX:
        m.box((x, -.0030, .0215), (.0150, .0075, .0125), "levb")
        for s in (-1, 1): m.box((x + s * .0034, -.0069, .0215), (.0052, .0006, .0060), "hole")
    o = obj("odf", m.mesh("odf", .0005)); label("ODF 24FO", (-.228, -.0016, .0385), .0062, "ink", o); return o
PDUX = [-.062 + i * .0385 for i in range(7)]
def pdu():
    m = MB(); P.body(m, 1, .05, "alu", "alu")
    for x in PDUX: m.box((x, -.0020, .022), (.0330, .0035, .0330), "blk"); m.cyl((x, -.0039, .022), .0135, .0010, "hole", 1, 28); [m.box((x + a, -.0046, .022 + b), c, "hole") for a, b, c in ((0, .007, (.0024, .0006, .005)), (-.006, -.004, (.005, .0006, .0024)), (.006, -.004, (.005, .0006, .0024)))]
    m.box((-.150, -.004, .022), (.036, .008, .034), "mcb"); m.box((-.150, -.011, .026), (.024, .010, .006), "levb"); P.led("pdu_on", (1, .10, .03)); m.box((-.105, -.0032, .022), (.016, .005, .020), "pdu_on")
    o = obj("pdu", m.mesh("pdu", .0006)); label("PDU", (-.198, -.0016, .022), .0115, "hole", o); return o
def cplug(): m = MB(); m.cyl((0, -.014, 0), .0140, .028, "wk", 1, 28); m.cyl((0, -.034, 0), .0125, .014, "wk", 1, 28, .0060); m.cyl((0, -.046, 0), .0052, .014, "wk", 1, 18); return m.mesh("cplug", .001)
def lc(): m = MB(); [m.box((s * .0032, -.0060, 0), (.0046, .018, .0052), "levb") for s in (-1, 1)]; m.box((0, -.0105, -.0004), (.0130, .0060, .0066), "levb"); [m.cyl((s * .0032, -.0200, 0), .0016, .012, "white", 1, 14) for s in (-1, 1)]; return m.mesh("lc", .0004)
def blank(u): m = MB(); P.body(m, u, .012, "blk", "blk"); [m.box((-.17 + i * .0155, -.0014, u * U / 2), (.0100, .0006, u * U * .55), "hole") for i in range(23)]; return m.mesh("blank", .0005)
# ---------------- tủ access control
PSX = [-.058 + i * .0193 for i in range(7)]; CTX = [-.060 + i * .0133 for i in range(10)]
def psu():
    m = MB(); m.box((0, -.019, 0), (.165, .038, .108), "alu"); [m.box((-.066 + i * .012, -.0383, .034 - j * .011), (.0076, .0006, .0070), "hole") for i in range(12) for j in range(6)]
    m.box((0, -.030, -.0620), (.150, .030, .018), "lever")
    for x in PSX: m.cyl((x, -.0456, -.0620), .0046, .0012, "gold", 1, 18); m.box((x, -.0464, -.0620), (.0070, .0006, .0012), "hole")
    P.led("psu_on", (.08, 1, .16)); m.cyl((.068, -.0388, -.044), .0024, .0015, "psu_on", 1, 14); o = obj("psu", m.mesh("psu", .0008)); plate("NGUỒN 12V – 5A", (-.012, -.0392, -.0405), .112, .0135, .0098, o)
    for x, t in zip(PSX, ("L", "N", "PE", "+12V", "GND", "B+", "B−")): label(t, (x, -.0456, -.0530), .0052, "white", o, "CENTER")
    return o
def battery(): m = MB(); m.box((0, -.0325, .0), (.151, .065, .090), "gbody"); m.box((0, -.0325, .047), (.145, .059, .004), "lever"); m.box((-.058, -.050, .053), (.010, .007, .010), "levr"); m.box((.058, -.050, .053), (.010, .007, .010), "wk"); o = obj("bat", m.mesh("bat", .0018)); plate("12V – 7Ah", (0, -.0656, .010), .118, .030, .0190, o, "levb", "white"); plate("ẮC QUY KHÔ", (0, -.0656, -.018), .118, .0155, .0098, o); return o
def controller():
    m = MB(); m.box((0, -.0120, 0), (.158, .0018, .130), "pcb"); [m.cyl((a * .072, -.006, b * .058), .003, .012, "gold", 1, 14) for a in (-1, 1) for b in (-1, 1)]
    for x in CTX: m.box((x, -.0200, -.0560), (.0126, .0145, .0130), "tgr"); m.cyl((x, -.0276, -.0545), .0033, .0010, "steel", 1, 16); m.box((x, -.0200, -.0627), (.0072, .0070, .0006), "hole")
    [m.box((-.045 + i * .030, -.0200, -.022), (.020, .0155, .0150), "levb") for i in range(4)]; m.box((.012, -.0145, .018), (.026, .0030, .026), "hole"); m.box((-.032, -.0142, .024), (.015, .0026, .010), "hole"); m.box((.046, -.0142, .008), (.012, .0026, .018), "hole"); [m.cyl((-.060 + i * .012, -.0165, .004), .0036, .008, "zinc", 1, 18) for i in range(2)]
    m.box((.050, -.0200, .0560), (.0170, .0150, .0190), "zinc"); m.box((.050, -.0200, .0658), (.0120, .0105, .0006), "hole")
    for i in range(7): k = f"ct{i}"; P.led(k, (.08, 1, .16) if i else (1, .1, .05)); m.box((-.058 + i * .0085, -.0140, .050), (.0042, .0022, .0026), k)
    o = obj("ctl", m.mesh("ctl", .0005))
    for a, b, t in ((0, 1, "PWR"), (2, 3, "D0 D1"), (4, 5, "REX"), (6, 7, "SEN"), (8, 9, "COM NC")): plate(t, ((CTX[a] + CTX[b]) / 2, -.0140, -.0425), .0255, .0098, .0062, o)
    label("BO ĐIỀU KHIỂN CỬA", (-.072, -.0132, .0385), .0074, "white", o); return o
def relay():
    m = MB(); m.box((0, -.0150, 0), (.0300, .030, .078), "bsock"); m.box((0, -.0440, .0), (.0235, .030, .0300), "clear"); m.box((0, -.0420, -.004), (.0130, .018, .0170), "copper"); m.box((0, -.0420, .0085), (.0170, .016, .0020), "steel")
    for s in (-1, 1): [m.cyl((x, -.0304, s * .0315), .0034, .0012, "steel", 1, 16) for x in (-.0085, .0085)]
    P.led("rl_on", (.08, 1, .16)); m.cyl((.0075, -.0306, .0205), .0020, .0012, "rl_on", 1, 12); o = obj("relay", m.mesh("relay", .0008)); plate("RƠ-LE CHÁY", (0, -.0312, -.0222), .0290, .0068, .0043, o); return o
def fuse(): m = MB(); m.cyl((0, 0, 0), .0052, .034, "lever", 0, 20); m.cyl((0, 0, 0), .0058, .010, "sign", 0, 20); return m.mesh("fuse", .0004)
# ---------------- cửa có khóa từ
DX, DW, DH = 3.75, .90, 2.05
def doorset():
    m = MB(); t = .14; x0, x1 = DX - .05, DX + DW + .05; top = DH + .05
    m.box((x0 - 1, t / 2, 1.5), (2, t, 3), "wallc"); m.box((x1 + 1, t / 2, 1.5), (2, t, 3), "wallc"); m.box(((x0 + x1) / 2, t / 2, (top + 3) / 2), (x1 - x0, t, 3 - top), "wallc"); obj("dwall", m.mesh("dwall", 0))
    m = MB(); [m.box((x, .03, top / 2), (.05, .10, top), "gbody") for x in (x0 + .025, x1 - .025)]; m.box(((x0 + x1) / 2, .03, top - .025), (x1 - x0, .10, .05), "gbody"); obj("dframe", m.mesh("dframe", .002))
    m = MB(); e = .10; c = DW / 2
    [m.box((x, .0225, DH / 2), (e, .045, DH - .006), "doorl") for x in (e / 2 + .002, DW - e / 2 - .002)]; [m.box((c, .0225, z), (DW - 2 * e, .045, h), "doorl") for z, h in ((.11, .214), (DH - .08, .150))]; m.box((c, .0225, DH / 2 + .03), (DW - 2 * e + .004, .008, DH - .36), "dglass"); m.box((DW - .052, -.030, 1.05), (.018, .018, .34), "steel"); [m.box((DW - .052, -.012, 1.05 + s * .14), (.014, .030, .014), "steel") for s in (-1, 1)]; m.box((DW - .17, -.006, DH - .035), (.185, .012, .038), "zinc"); leaf = obj("leaf", m.mesh("leaf", .0015), (DX, 0, 0))
    m = MB(); m.box((0, -.020, 0), (.250, .028, .046), "alu"); mat("mag_r", (1, .05, .02), .4, em=.001); mat("mag_g", (.05, 1, .15), .4, em=.001); m.box((.100, -.0346, 0), (.010, .0012, .010), "mag_r"); m.box((.080, -.0346, 0), (.010, .0012, .010), "mag_g"); mag = obj("mag", m.mesh("mag", .0012), (DX + DW - .17, -.006, DH + .017)); label("KHÓA TỪ 12V", (-.108, -.0345, 0), .0165, "hole", mag)
    wx = x1 + .125
    m = MB(); m.box((0, -.011, 0), (.082, .022, .125), "lever"); mat("rd_r", (1, .05, .02), .4, em=.001); mat("rd_g", (.05, 1, .15), .4, em=.001); m.box((-.014, -.0226, .048), (.020, .0010, .0040), "rd_r"); m.box((.014, -.0226, .048), (.020, .0010, .0040), "rd_g"); [m.ring((0, -.0222, -.012), r, .0008, "ink", 1, 32, 6) for r in (.010, .018, .026)]; obj("reader", m.mesh("reader", .004), (wx, 0, 1.24))
    m = MB(); m.box((0, -.004, 0), (.075, .008, .115), "zinc"); m.cyl((0, -.0105, .012), .0165, .008, "green", 1, 32); ex = obj("exit", m.mesh("exit", .0015), (wx, 0, 1.02)); label("EXIT", (0, -.0084, -.034), .0185, "hole", ex, "CENTER")
    m = MB(); m.box((0, -.022, 0), (.092, .044, .092), "green"); m.box((0, -.0446, -.006), (.062, .0015, .044), "white"); bg = obj("bglass", m.mesh("bglass", .003), (wx, 0, 1.46)); label("KHẨN CẤP", (0, -.0446, .0305), .0122, "white", bg, "CENTER"); label("ẤN VỠ KÍNH", (0, -.0457, -.006), .0088, "hole", bg, "CENTER")
    m = MB(); m.cyl((0, -.030, 0), .070, .030, "levr", 1, 48, .060); m.cyl((0, -.0065, 0), .030, .013, "levr", 1, 28); m.cyl((0, -.0480, 0), .010, .006, "steel", 1, 20); be = obj("bell", m.mesh("bell", .003), (wx, 0, 1.86))
    m = MB(); mat("strobe", (1, .03, .01), .2, em=.02); m.box((0, -.010, 0), (.10, .020, .055), "white"); m.box((0, -.034, 0), (.080, .028, .038), "strobe"); obj("flash", m.mesh("flash", .004), (wx, 0, 2.02)); label("BÁO CHÁY", (wx, -.0011, 1.965), .0190, "white", None, "CENTER")
    m = MB(); m.box((0, 0, 0), (.0856, .0010, .0540), "white"); m.box((0, -.0006, .0185), (.0856, .0004, .0170), "levb"); m.box((-.026, -.0006, -.008), (.018, .0004, .022), "duct"); card = obj("card", m.mesh("card", .0003)); label("THẺ RA VÀO", (-.006, -.0009, .0185), .0092, "white", card, "CENTER"); label("NHÂN VIÊN", (-.010, -.0007, -.006), .0068, "hole", card)
    return leaf, mag, be, card, wx
