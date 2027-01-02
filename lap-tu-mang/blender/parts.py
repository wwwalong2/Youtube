"""Mô hình tủ rack 19 inch và thiết bị mạng, đúng kích thước thật (đơn vị mét, 1U = 44,45 mm)."""
import bpy, bmesh, math, random, pathlib
from mathutils import Vector, Matrix
ROOT = pathlib.Path(__file__).resolve().parent.parent; U = .04445; PI = math.pi
RW, RD, RH, N, Z0 = .60, .95, 2.0, 42, .095; FY = -RD / 2 + .078          # mặt trước thiết bị
X = {"A": 0.0, "B": .66}; uz = lambda u: Z0 + u * U
rng = random.Random(4); K = {}

# ---------------- vật liệu
def _bsdf(n): M = bpy.data.materials.new(n); M.use_nodes = True; return M, M.node_tree, M.node_tree.nodes["Principled BSDF"]
def mat(n, c, r=.5, m=0, em=0, coat=0, noise=0, img=None):
    M, nt, b = _bsdf(n); I = b.inputs
    I["Base Color"].default_value = (*c, 1); I["Roughness"].default_value = r; I["Metallic"].default_value = m; I["Coat Weight"].default_value = coat; I["Coat Roughness"].default_value = .12
    if em is not None and em > 0: I["Emission Color"].default_value = (*c, 1); I["Emission Strength"].default_value = em
    if img:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(ROOT / "assets/tex" / img), check_existing=True); nt.links.new(t.outputs[0], I["Emission Color"]); I["Base Color"].default_value = (.01, .012, .015, 1); I["Emission Strength"].default_value = em
    if noise:
        t, g, q = (nt.nodes.new("ShaderNode" + s) for s in ("TexNoise", "TexCoord", "MapRange")); t.inputs["Scale"].default_value = noise; t.inputs["Detail"].default_value = 4
        q.inputs["To Min"].default_value = r * .72; q.inputs["To Max"].default_value = min(1, r * 1.35)
        nt.links.new(g.outputs["Object"], t.inputs["Vector"]); nt.links.new(t.outputs["Fac"], q.inputs["Value"]); nt.links.new(q.outputs["Result"], I["Roughness"])
    K[n] = M; return M
def glassy(n, tint, gloss=.12, body=0, r=.05):
    """Nhựa trong/kính: trong suốt + phản chiếu theo góc nhìn, rẻ hơn khúc xạ thật nhiều."""
    M = bpy.data.materials.new(n); M.use_nodes = True; nt = M.node_tree; nt.nodes.clear(); A = nt.nodes.new
    o, t, g, mx, fr = A("ShaderNodeOutputMaterial"), A("ShaderNodeBsdfTransparent"), A("ShaderNodeBsdfGlossy"), A("ShaderNodeMixShader"), A("ShaderNodeLayerWeight")
    t.inputs[0].default_value = (*tint, 1); g.inputs["Roughness"].default_value = r; fr.inputs["Blend"].default_value = gloss + .2; mr = A("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = gloss; mr.inputs["To Max"].default_value = .85
    nt.links.new(fr.outputs["Facing"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], mx.inputs[0]); nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(g.outputs[0], mx.inputs[2]); last = mx
    if body: d = A("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (.8, .85, .9, 1); m2 = A("ShaderNodeMixShader"); m2.inputs[0].default_value = body; nt.links.new(mx.outputs[0], m2.inputs[1]); nt.links.new(d.outputs[0], m2.inputs[2]); last = m2
    nt.links.new(last.outputs[0], o.inputs[0]); K[n] = M; return M
def led(n, c):
    M = mat(n, c, .35, em=.001); M.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*(.02 + .10 * q for q in c), 1); return M
def materials():
    for a in [("frame", (.012, .012, .014), .40, .3, 0, 0, 9), ("blk", (.016, .016, .018), .48, .2), ("zinc", (.62, .64, .66), .30, 1, 0, 0, 30), ("steel", (.76, .77, .79), .2, 1), ("lid", (.36, .37, .39), .36, 1, 0, 0, 14),
              ("hole", (.002, .002, .002), .9), ("gold", (.95, .62, .18), .22, 1), ("red", (.60, .02, .015), .38, 0, 0, .3), ("grey", (.16, .17, .18), .42, .5), ("white", (.80, .80, .78), .45), ("floor", (.013, .014, .016), .2, 0, 0, 0, 3),
              ("wall", (.009, .010, .013), .8), ("cb", (.008, .10, .60), .38, 0, 0, .25), ("cy", (.90, .50, .008), .38, 0, 0, .25), ("cr", (.66, .025, .015), .38, 0, 0, .25), ("pcb", (.008, .085, .045), .4, 0, 0, .4), ("copper", (.85, .38, .2), .25, 1),
              ("ram", (.01, .03, .09), .4, 0, 0, .3), ("fiber", (.95, .62, .02), .35, 0, 0, .3), ("brush", (.008, .008, .009), .95), ("alu", (.82, .83, .85), .28, 1), ("ink", (.72, .74, .76), .6), ("off", (.02, .024, .02), .3, 0, 0, .5)]: mat(*a[:2], *a[2:])
    for i, c in enumerate([(.9, .35, .05), (.85, .8, .75), (.08, .5, .12), (.05, .15, .7), (.45, .2, .08)]): mat(f"w{i}", c, .4)
    glassy("clear", (.93, .96, .98), .10, .10); glassy("glass", (.86, .90, .93), .035, 0, .03)
    mat("panel", (1, 1, 1), .5, em=3.0)

# ---------------- gom khối thành lưới
class MB:
    def __init__(s): s.v, s.f, s.m, s.ms, s.uv, s.big = [], [], [], [], {}, []      # big: (đỉnh đầu, số đỉnh, cạnh nhỏ nhất) để vát mép
    def mi(s, k):
        if k not in s.ms: s.ms.append(k)
        return s.ms.index(k)
    def quad(s, pts, k, uv=False):
        n = len(s.v); s.v += [tuple(p) for p in pts]; s.f.append(tuple(range(n, n + len(pts)))); s.m.append(s.mi(k))
        if uv: s.uv[len(s.f) - 1] = [(0, 0), (1, 0), (1, 1), (0, 1)]
    def box(s, c, d, k, M=None):
        n = len(s.v); a, b, e = (q / 2 for q in d); P = [Vector((i * a, j * b, l * e)) for i in (-1, 1) for j in (-1, 1) for l in (-1, 1)]
        if M is not None: P = [M @ p for p in P]
        s.big.append((n, 8, min(d))); s.v += [tuple(p + Vector(c)) for p in P]; s.f += [tuple(n + q for q in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]; s.m += [s.mi(k)] * 6
    def cyl(s, c, r, l, k, ax=1, n=18, r2=None):
        b = len(s.v); r2 = r if r2 is None else r2; s.big.append((b, 2 * n, min(l, r, r2)))
        for e, q in ((-l / 2, r), (l / 2, r2)):
            for i in range(n): a = 2 * PI * i / n; p = [0, 0, 0]; p[ax] = e; p[(ax + 1) % 3] = q * math.cos(a); p[(ax + 2) % 3] = q * math.sin(a); s.v.append(tuple(c[j] + p[j] for j in range(3)))
        s.f += [(b + i, b + (i + 1) % n, b + n + (i + 1) % n, b + n + i) for i in range(n)] + [tuple(b + i for i in reversed(range(n))), tuple(b + n + i for i in range(n))]; s.m += [s.mi(k)] * (n + 2)
    def ring(s, c, R, r, k, ax=1, n=28, m=8):
        b = len(s.v)
        for i in range(n):
            a = 2 * PI * i / n
            for j in range(m): h = 2 * PI * j / m; q = R + r * math.cos(h); p = [0, 0, 0]; p[ax] = r * math.sin(h); p[(ax + 1) % 3] = q * math.cos(a); p[(ax + 2) % 3] = q * math.sin(a); s.v.append(tuple(c[t] + p[t] for t in range(3)))
        s.f += [(b + i * m + j, b + ((i + 1) % n) * m + j, b + ((i + 1) % n) * m + (j + 1) % m, b + i * m + (j + 1) % m) for i in range(n) for j in range(m)]; s.m += [s.mi(k)] * (n * m)
    def mesh(s, name, bev=.0010, smooth=True):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); me.polygons.foreach_set("material_index", s.m)
        for k in s.ms: me.materials.append(K[k])
        if s.uv:
            L = me.uv_layers.new(name="uv")
            for fi, co in s.uv.items():
                for li, c in zip(me.polygons[fi].loop_indices, co): L.data[li].uv = c
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.verts.ensure_lookup_table()
        if bev:
            ok = {i for a, n, d in s.big if d > 2.6 * bev for i in range(a, a + n)}; ed = [e for e in bm.edges if len(e.link_faces) == 2 and e.verts[0].index in ok and e.calc_face_angle(0) > 1.0]; bmesh.ops.bevel(bm, geom=ed, offset=bev, segments=2, profile=.6, affect="EDGES", clamp_overlap=False, material=-1)
        bm.to_mesh(me); bm.free()
        if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(40))
        return me
def obj(name, data, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, data); o.location = loc; bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o
def label(txt, loc, size, k="ink", parent=None, align="LEFT", font="BeVietnamPro-Bold.ttf"):
    c = bpy.data.curves.new("t", "FONT"); c.body = txt; c.size = size; c.align_x = align; c.align_y = "CENTER"; c.font = bpy.data.fonts.load(str(ROOT / "assets/fonts" / font), check_existing=True); c.materials.append(K[k]); o = obj("txt", c, loc, parent); o.rotation_euler = (PI / 2, 0, 0); return o

# ---------------- tủ rack
def rack(x, side=True, name="rack"):
    m = MB(); e = .04
    for sx in (-1, 1):
        for y in (-RD / 2 + e / 2, RD / 2 - e / 2): m.box((sx * (RW / 2 - e / 2), y, RH / 2 + .05), (e, e, RH - .03), "frame")
        for z in (.06, RH + .04): m.box((sx * (RW / 2 - e / 2), 0, z), (e * .98, RD - 2 * e, .05), "frame")
        for y in (-RD / 2 + .07, RD / 2 - .07): m.cyl((sx * (RW / 2 - .05), y, .019), .019, .022, "blk", 0); m.cyl((sx * (RW / 2 - .09), y, .006), .022, .012, "zinc", 2); m.cyl((sx * (RW / 2 - .09), y, .024), .005, .03, "zinc", 2)
    for z in (.06, RH + .04):
        for y in (-RD / 2 + e / 2, RD / 2 - e / 2): m.box((0, y, z), (RW - 2 * e, e * .98, .05), "frame")
    m.box((0, 0, RH + .0685), (RW + .004, RD + .004, .007), "frame"); m.box((0, RD / 2 - .004, RH / 2 + .05), (RW - .07, .003, RH - .1), "blk")
    if side: m.box((-RW / 2 + .003, 0, RH / 2 + .05), (.003, RD - .07, RH - .1), "blk")
    obj(name, m.mesh(name, .0022), (x, 0, 0))
    r = MB(); h = .0095                                                    # thanh ray có lỗ vuông thật, 3 lỗ mỗi U
    for y, sg in ((FY + .003, 1), (RD / 2 - .12, -1)):
        for sx in (-1, 1):
            cx = sx * .2325; top = uz(N)
            for q in (-1, 1): r.box((cx + q * .0098, y, (Z0 + top) / 2), (.0101, .002, top - Z0), "frame")
            prev = Z0
            for z in [uz(u) + d for u in range(N) for d in (.00635, .022225, .0381)] + [top + h / 2]: r.box((cx, y, (prev + z - h / 2) / 2), (h + .0002, .002, max(.0004, z - h / 2 - prev)), "frame"); prev = z + h / 2
            r.box((sx * .2475, y + sg * .02, (Z0 + top) / 2), (.002, .04, top - Z0), "frame")
    obj(name + "_rails", r.mesh("rails", 0, False), (x, 0, 0))
def door(x, side):
    """Cửa kính khung thép; gốc toạ độ ở bản lề. side=-1: bản lề trái."""
    m = MB(); w, h, t = RW - .006, RH - .02, .022; c = -side * w / 2; z = RH / 2 + .052
    for s in (-1, 1): m.box((c + s * (w / 2 - .0225), 0, z), (.045, t, h), "frame"); m.box((c, 0, z + s * (h / 2 - .0225)), (w - .09, t, .045), "frame")
    m.box((c, .001, z), (w - .086, .004, h - .086), "glass")
    hx = -side * (w - .022); m.box((hx, -.016, 1.06), (.022, .012, .15), "steel"); m.cyl((hx, -.0225, 1.10), .006, .003, "hole"); m.box((hx, -.026, 1.045), (.012, .008, .095), "blk")
    for hz in (.22, 1.06, 1.88): m.cyl((0, .004, hz), .008, .06, "steel", 2)
    return obj("door", m.mesh("door", .0016), (x + side * w / 2, -RD / 2 - .013, 0))

# ---------------- cổng, thân máy
def port(m, x, z, flip=1, lk=None):
    """Cổng RJ45: hốc sâu thật, 8 chân vàng, khấc lẫy ở phía -flip."""
    w, h, d = .0118, .0084, .014; a, b = x - w / 2, x + w / 2; lo, hi = z - h / 2, z + h / 2; y0, y1 = -.0046, d; nw, nh = .0031, .0030; q = -flip
    edge = lo if q < 0 else hi; out = edge + q * nh
    L = [(a, lo), (b, lo), (b, hi), (a, hi)]
    for i in range(4):
        p, r = L[i], L[(i + 1) % 4]; m.quad([(p[0], y0, p[1]), (r[0], y0, r[1]), (r[0], y1, r[1]), (p[0], y1, p[1])], "hole")
    m.quad([(a, y1, lo), (b, y1, lo), (b, y1, hi), (a, y1, hi)], "hole"); m.box((x, y0 + .0045, edge + q * nh / 2), (2 * nw, .0002, nh), "hole"); t = .0013
    for c, e in (((a - t / 2, z), (t, h + 2 * t)), ((b + t / 2, z), (t, h + 2 * t))): m.box((c[0], -.0022, c[1]), (e[0], .0050, e[1]), "zinc")
    m.box((x, -.0022, (hi if q < 0 else lo) - q * t / 2), (w, .005, t), "zinc")
    for s in (-1, 1): m.box((x + s * (nw + w / 2) / 2, -.0022, edge + q * t / 2), (w / 2 - nw, .005, t), "zinc"); m.box((x + s * (nw + t / 2), -.0022, edge + q * nh / 2), (t, .005, nh), "zinc")
    m.box((x, -.0022, out + q * t / 2), (2 * nw + 2 * t, .005, t), "zinc")
    for i in range(8): m.quad([(x - .0042 + i * .0012 + e, yy, z + flip * zz) for e, yy, zz in ((-.0003, .0005, .0034), (.0003, .0005, .0034), (.0003, .0095, .0006), (-.0003, .0095, .0006))], "gold")
    if lk:
        for s, kk in zip((-1, 1), lk): m.box((x + s * .0044, -.0049, edge + q * (t + .0016)), (.0030, .0006, .0016), kk)
SWP = [(-.2015 + (i // 2) * .0150 + (i // 12) * .0042, .0308 if i % 2 == 0 else .0136, -1 if i % 2 == 0 else 1) for i in range(48)]
PP = [(-.2055 + i * .0168 + (i // 6) * .0068, .0195) for i in range(24)]
FWP = [-.052 + i * .0156 for i in range(8)]
def body(m, u, depth, front="blk", top="lid", lid=True):
    h = u * U - .0010; w = .438
    if lid: m.box((0, depth / 2 + .0025, h / 2), (w, depth, h), top)
    m.box((0, .0005, h / 2), (.4826, .003, h), front); return h
def handle(m, h):
    for sx in (-1, 1):
        m.box((sx * .2285, -.027, h / 2), (.009, .007, h * .80), "alu")
        for z in (.13, .87): m.box((sx * .2285, -.0135, h * z), (.009, .026, .008), "alu")
def holes(u): h = u * U; return [(s, z) for s in (-1, 1) for z in ((.00635, h - .00635) if u < 3 else (.00635, h / 2, h - .00635))]

class Dev:                                                                 # một thiết bị: vật thể gốc + vật liệu đèn
    def __init__(s, name, rk, u, kind): s.name, s.rk, s.u, s.kind = name, rk, u, kind; s.leds, s.extra, s.h = [], [], 1; s.pos = Vector((X[rk], FY, uz(u)))
    def L(s, tag, c, t, blink): k = f"{s.name}_{tag}"; led(k, c); s.leds.append((k, t, blink)); return k
G, AM, BL = (.08, 1, .16), (1, .40, .02), (.04, .42, 1)
def build(name, rk, u, kind):
    D = Dev(name, rk, u, kind); m = MB(); T = []
    if kind == "rails":
        for sx in (-1, 1):
            m.box((sx * .2235, .37, .022), (.003, .76, .036), "zinc"); m.box((sx * .2222, .37, .006), (.007, .76, .003), "zinc"); m.box((sx * .2222, .37, .038), (.007, .76, .003), "zinc"); m.box((sx * .232, .0068, .022), (.018, .002, .040), "zinc")
            for i in range(9): m.box((sx * .2252, .07 + i * .08, .022), (.0012, .032, .009), "hole")
        bev = .0006
    elif kind == "patch":
        body(m, 1, .03, top="blk"); bev = .0005
        for i, (x, z) in enumerate(PP): port(m, x, z); m.box((x, -.0016, .0355), (.0126, .0012, .0070), "white"); T.append((f"{i+1:02d}", (x, -.0024, .0353), .0056, "hole", "CENTER"))
    elif kind == "brush":
        m.box((0, .0005, .0045), (.4826, .003, .009), "blk"); m.box((0, .0005, .0395), (.4826, .003, .009), "blk"); bev = .0005
        for s in (-1, 1): m.box((s * .2285, .0005, .022), (.0256, .003, .027), "blk")
        for i in range(145): m.box((-.2145 + i * .00298, .001 + rng.uniform(-.0008, .0008), .022), (.0017, .0015, .027), "brush", Matrix.Rotation(rng.uniform(-.05, .05), 3, "Y"))
    elif kind == "switch":
        body(m, 1, .36); bev = .0005
        g = [D.L(f"g{k}", G, k, 1) for k in range(8)]; a = [D.L(f"a{k}", AM, k, 2) for k in range(4)]
        for i, (x, z, f) in enumerate(SWP): port(m, x, z, f, (g[(i // 2) // 3], a[(i * 5) % 4]))
        sf = D.L("sfp", BL, 9, 1)
        for i in range(4):
            x, z = .1885 + (i % 2) * .0165, .0308 - (i // 2) * .0172
            m.box((x, -.0015, z + .0055), (.0150, .005, .0012), "zinc"); m.box((x, -.0015, z - .0055), (.0150, .005, .0012), "zinc"); m.box((x - .007, -.0015, z), (.0012, .005, .0115), "zinc"); m.box((x + .007, -.0015, z), (.0012, .005, .0115), "zinc"); m.box((x, .0, z), (.0128, .0048, .0098), "hole"); m.box((x - .0045, -.0046, z + .0055), (.0026, .0008, .0012), sf)
        for i in range(8): m.box((-.02 + i * .006, .18, .0440), (.0025, .25, .0006), "hole")
    elif kind == "firewall":
        body(m, 1, .30, "white", "white"); bev = .0006; g = D.L("g", G, 2, 1); a = D.L("a", AM, 3, 2); s_ = D.L("s", G, 0, 0)
        for x in FWP: port(m, x, .0195, 1, (g, a))
        m.box((-.155, -.0014, .022), (.105, .0024, .030), "red"); m.box((.155, -.0012, .022), (.080, .003, .030), "hole"); k = D.L("lcd", (.1, .5, 1), 1, 0); K[k] = None; bpy.data.materials.remove(bpy.data.materials[k]); mat(k, (.1, .5, 1), .3, em=.001, img="fw.png"); m.quad([(.118, -.0029, .0095), (.192, -.0029, .0095), (.192, -.0029, .0345), (.118, -.0029, .0345)], k, True); m.box((-.09, -.003, .022), (.004, .001, .004), s_)
        T.append(("FIREWALL", (-.199, -.0029, .0217), .0135, "white", "LEFT"))
    elif kind in ("server", "hero"):
        op = kind == "hero"; h = body(m, 2, .68, lid=not op); handle(m, h); bev = .0007; g = D.L("g", G, 1, 1); b = D.L("b", BL, 2, 2)
        for c in range(4):
            for r in range(3):
                x, z = -.1555 + c * .1037, .0158 + r * .0284; m.box((x, -.0035, z), (.1010, .006, .0266), "grey")
                for q in range(8): m.box((x - .034 + q * .0088, -.0067, z), (.0060, .0008, .0180), "hole")
                m.box((x + .0425, -.0078, z), (.0095, .0040, .0200), "red"); m.box((x - .0462, -.0069, z + .006), (.0026, .0010, .0026), g); m.box((x - .0462, -.0069, z - .002), (.0026, .0010, .0026), b)
        if op:                                                             # bên trong: bo mạch, 2 CPU, RAM, dàn quạt, nguồn
            w, d = .438, .68
            for sx in (-1, 1): m.box((sx * (w / 2 - .001), d / 2 + .003, h / 2), (.002, d, h), "lid")
            m.box((0, d / 2 + .003, .001), (w, d, .002), "lid"); m.box((0, d + .002, h / 2), (w, .002, h), "lid"); m.box((.0, .42, .0055), (.40, .44, .002), "pcb"); m.box((0, .095, .038), (.425, .15, .070), "grey")
            for i in range(6): x = -.178 + i * .0712; m.box((x, .205, .040), (.066, .038, .074), "blk"); m.cyl((x, .205, .0775), .026, .002, "hole", 2, 20); m.cyl((x, .205, .0785), .010, .003, "red" if i % 2 else "grey", 2, 16)
            for sx in (-1, 1):
                cx = sx * .078; m.box((cx, .36, .012), (.082, .096, .010), "copper")
                for i in range(19): m.box((cx - .036 + i * .004, .36, .042), (.0013, .092, .052), "alu")
                for j in range(4): m.box((cx + .050 + j * .0078 - (.13 if sx < 0 and j < 2 else 0) * 0, .36, .024), (.0022, .130, .032), "ram"); m.box((cx - .050 - j * .0078, .36, .024), (.0022, .130, .032), "ram"); m.box((cx + .050 + j * .0078, .36, .0405), (.0026, .130, .002), "alu"); m.box((cx - .050 - j * .0078, .36, .0405), (.0026, .130, .002), "alu")
            for sx in (-1, 1): m.box((sx * .165, .585, .034), (.075, .17, .060), "zinc")
            for i in range(3): m.box((-.055 + i * .055, .56, .032), (.0025, .19, .052), "pcb"); m.box((-.055 + i * .055, .56, .059), (.006, .19, .003), "alu")
            for i in range(5): m.box((-.10 + i * .05, .475, .010), (.018, .014, .009), "blk")
    elif kind == "storage":
        h = body(m, 4, .70); handle(m, h); bev = .0007; g = D.L("g", G, 1, 1); b = D.L("b", BL, 2, 2)
        for c in range(4):
            for r in range(6):
                x, z = -.1555 + c * .1037, .0160 + r * .0290; m.box((x, -.0035, z), (.1010, .006, .0272), "grey"); m.box((x - .004, -.0068, z), (.072, .0008, .0190), "hole"); m.box((x + .0425, -.0078, z), (.0095, .0040, .0205), "alu"); m.box((x - .0462, -.0069, z), (.0026, .0010, .0060), g if (c + r) % 3 else b)
                for q in range(5): m.box((x - .004, -.0074, z - .0076 + q * .0038), (.070, .0008, .0010), "grey")
    elif kind == "fan":
        h = body(m, 3, .09); bev = .0006; D.h = 3
        for i in range(3):
            x = -.142 + i * .142; z = h / 2; m.cyl((x, -.0014, z), .0585, .002, "hole", 1, 36)
            for q in range(4): m.ring((x, -.0135, z), .014 + q * .0135, .0010, "steel", 1, 30, 6)
            for q in range(4): a = PI / 4 + q * PI / 2; m.box((x + .031 * math.cos(a), -.0120, z + .031 * math.sin(a)), (.062, .0018, .0018), "steel", Matrix.Rotation(-a, 3, "Y"))
            f = MB(); f.cyl((0, 0, 0), .017, .008, "blk", 1, 24); f.cyl((0, -.0045, 0), .0105, .001, "ink", 1, 20)
            for q in range(7): a = 2 * PI * q / 7; M = Matrix.Rotation(-a, 3, "Y") @ Matrix.Rotation(.55, 3, "X"); f.box(tuple(M @ Vector((.0345, 0, 0))), (.040, .0012, .023), "grey", M)
            me = bpy.data.meshes.get("fan") or f.mesh("fan", .0004); D.extra.append((me, (x, -.0078, z)))
        s_ = D.L("s", G, 0, 0); m.box((.222, -.0025, .012), (.004, .002, .004), s_)
    elif kind == "ups":
        h = body(m, 3, .60); handle(m, h); bev = .0007; D.L("btn", G, 0, 0)
        for i in range(30): m.box((-.196 + i * .0066, -.0012, h / 2), (.0038, .0012, h * .76), "hole")
        m.box((.068, -.0022, h * .5), (.116, .0036, h * .60), "hole"); mat("ups_lcd", (.1, .5, 1), .25, em=.001, img="ups.png"); a, b, c, e = .016, .120, h * .5 - .0300, h * .5 + .0300; m.quad([(a, -.0042, c), (b, -.0042, c), (b, -.0042, e), (a, -.0042, e)], "ups_lcd", True)
        T += [("UPS 3000", (.016, -.0012, h * .90), .0085, "ink", "LEFT")]; m.cyl((.172, -.0018, h * .5), .0165, .004, "steel", 1, 40); m.cyl((.172, -.0042, h * .5), .0140, .0010, "ups_btn", 1, 40)
    D.hu = {"server": 2, "hero": 2, "storage": 4, "fan": 3, "ups": 3}.get(kind, 1); D.ob = obj(name, m.mesh(name, bev), D.pos)
    for t, l, s, k, al in T: label(t, l, s, k, D.ob, al)
    D.fans = [obj("fan", me, l, D.ob) for me, l in D.extra]
    if kind == "switch": label("48 CỔNG PoE", (.1795, -.0013, .0068), .0062, "ink", D.ob)
    if kind == "ups":
        b = MB(); b.cyl((0, 0, 0), .0115, .006, "blk", 1, 40); b.ring((0, -.0031, .0), .0045, .0007, "ups_btn", 1, 24, 6); b.box((0, -.0032, .0045), (.0014, .0008, .0045), "ups_btn"); D.btn = obj("btn", b.mesh("btn", .0008), (.172, -.0068, (3 * U - .001) * .5), D.ob)
    if kind == "hero":
        l = MB(); l.box((0, .345, 0), (.438, .684, .0022), "lid"); l.box((0, .66, .0016), (.09, .022, .0014), "blk")
        for i in range(12): l.box((-.11 + i * .02, .12, .0014), (.012, .05, .0006), "hole")
        D.lid = obj("lid", l.mesh("lid", .0008), (0, 0, 2 * U + .0002), D.ob); label("BẢO TRÌ: NGẮT NGUỒN TRƯỚC KHI MỞ", (0, .30, .0014), .0125, "blk", D.lid, "CENTER").rotation_euler = (0, 0, 0)
    return D

# ---------------- ốc, đầu cáp, dây
def screw_mesh():
    m = MB(); m.cyl((0, -.0025, 0), .0062, .0045, "steel", 1, 20); m.cyl((0, .0085, 0), .0027, .018, "steel", 1, 12); m.box((0, -.0049, 0), (.0070, .0005, .0016), "hole"); m.box((0, -.0049, 0), (.0016, .0005, .0070), "hole"); return m.mesh("screw", .0005)
def plug_mesh(k, full=False):
    """Đầu RJ45 (mũi ở +Y, gốc toạ độ ở miệng cổng): vỏ trong, 8 lõi màu chuẩn T568B, 8 chân vàng, lẫy, chụp cao su."""
    m = MB(); m.box((0, .0010, 0), (.0112, .0215, .0078), "clear")
    for i in range(8):
        x = -.0036 + i * .00103; m.box((x, .0098, .0030), (.00055, .0042, .0022), "gold"); m.box((x, -.0005, .0006), (.00085, .0170, .0009), ["w1", "w0", "w1", "w3", "w1", "w2", "w1", "w4"][i])
    m.box((0, .0000, -.0056), (.0050, .0150, .0010), "clear", Matrix.Rotation(.14, 3, "X"))
    m.box((0, -.0165, 0), (.0126, .0150, .0094), k); m.cyl((0, -.0285, 0), .0046, .0100, k, 1, 18, .0036); m.cyl((0, -.0285, 0), .0036, .0104, k, 1, 18)
    for i in range(3): m.ring((0, -.0265 - i * .0030, 0), .0040 - i * .0002, .0006, k, 1, 18, 6)
    for s in (-1, 1): m.box((s * .0064, -.0165, 0), (.0006, .0090, .0050), k)
    return m.mesh("plug_" + k, .0007)
def cable(k, n=8, r=.0029, name="cable"):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 4; s = c.splines.new("NURBS"); s.points.add(n - 1); s.order_u = 4; s.use_endpoint_u = True; s.resolution_u = 6; c.materials.append(K[k]); s.use_smooth = True
    for p in s.points: p.co = (0, 0, 0, 1)
    return obj(name, c)

# ---------------- cảnh 4: thiết bị người dùng
def gear():
    """Trả về {tên: (gốc, vật liệu sáng, điểm cắm dây)}"""
    R = {}
    m = MB(); m.cyl((0, 0, 0), .105, .022, "white", 1, 56); m.cyl((0, .018, 0), .080, .016, "grey", 1, 48); mat("ap_on", BL, .4, em=.001); m.ring((0, -.0112, 0), .046, .0035, "ap_on", 1, 48, 8)
    R["ap"] = (m.mesh("ap", .004), ["ap_on"], (-.06, .03, 0))
    m = MB(); m.cyl((0, .055, .075), .032, .014, "white", 1, 32); m.box((0, .03, .060), (.014, .05, .014), "white"); m.cyl((0, -.01, 0), .036, .150, "white", 1, 40); m.cyl((0, -.088, 0), .0385, .016, "white", 1, 40); m.cyl((0, -.0935, 0), .031, .006, "hole", 1, 36); m.cyl((0, -.0955, 0), .0165, .006, "off", 1, 32); m.ring((0, -.0985, 0), .0165, .0018, "steel", 1, 32, 8); m.box((0, -.03, .039), (.080, .150, .004), "white"); mat("cam_on", (1, .03, .02), .4, em=.001)
    for i in range(8): a = 2 * PI * i / 8; m.cyl((.0242 * math.cos(a), -.0968, .0242 * math.sin(a)), .0030, .002, "cam_on", 1, 12)
    R["cam"] = (m.mesh("camx", .0015), ["cam_on"], (-.0, .07, .075))
    m = MB(); w, h = .44, .2525; m.box((0, 0, 0), (w + .016, .016, h + .018), "blk"); mat("pc_on", (.2, .6, 1), .2, em=.001, img="pc.png"); m.quad([(-w / 2, -.0083, -h / 2), (w / 2, -.0083, -h / 2), (w / 2, -.0083, h / 2), (-w / 2, -.0083, h / 2)], "pc_on", True)
    m.box((0, .030, -h / 2 - .030), (.040, .014, .120), "alu"); m.box((0, -.005, -h / 2 - .092), (.20, .15, .008), "alu"); m.box((-.03, -.135, -h / 2 - .090), (.30, .105, .010), "grey")
    for r in range(4):
        for c in range(13): m.box((-.03 - .132 + c * .022, -.102 - r * .0215, -h / 2 - .083), (.0185, .018, .006), "blk")
    m.box((.165, -.135, -h / 2 - .086), (.045, .075, .018), "grey")
    R["pc"] = (m.mesh("pc", .0016), ["pc_on"], (-.02, .05, -.02))
    m = MB(); Q = Matrix.Rotation(-.5, 3, "X"); m.box((0, 0, 0), (.175, .165, .022), "blk", Q); mat("ph_on", (.2, .6, 1), .2, em=.001, img="phone.png"); P = lambda x, y, z: tuple(Q @ Vector((x, y, z)))
    Q = Matrix.Rotation(.95, 3, "X"); m = MB(); m.box((0, 0, 0), (.18, .17, .022), "blk", Q); P = lambda x, y, z: tuple(Q @ Vector((x, y, z))); m.quad([P(-.028, .012, .0118), P(.080, .012, .0118), P(.080, .074, .0118), P(-.028, .074, .0118)], "ph_on", True)
    for r in range(4):
        for c in range(3): m.box(P(-.012 + c * .027, -.008 - r * .019, .013), (.021, .013, .004), "grey", Q)
    m.box(P(-.062, 0, .022), (.036, .165, .018), "grey", Q); m.box(P(-.062, .062, .020), (.044, .045, .028), "grey", Q); m.box(P(-.062, -.062, .020), (.044, .045, .028), "grey", Q)
    R["phone"] = (m.mesh("phone", .003), ["ph_on"], (-.05, .05, .03)); return R
def globe():
    mat("glb", (.01, .42, 1), .4, em=1.8); m = MB(); R = .115
    for lat in (-60, -30, 0, 30, 60): q = math.radians(lat); m.ring((0, 0, R * math.sin(q)), R * math.cos(q), .0014 if lat else .0022, "glb", 2, 48, 6)
    me = m.mesh("globe", 0); o = obj("globe", me)
    for i in range(6): r = MB(); r.ring((0, 0, 0), R, .0014, "glb", 1, 56, 6); q = obj("mer", r.mesh("mer", 0), parent=o); q.rotation_euler = (0, 0, i * PI / 6)
    return o
def arrow_mesh(k):
    m = MB(); t = .004; P = [(0, .020), (-.0125, .002), (-.0052, .002), (-.0052, -.018), (.0052, -.018), (.0052, .002), (.0125, .002)]
    n = len(P); F = [(x, -t / 2, z) for x, z in P]; B = [(x, t / 2, z) for x, z in P]; m.quad(F, k); m.quad(B[::-1], k)
    for i in range(n): m.quad([F[i], F[(i + 1) % n], B[(i + 1) % n], B[i]], k)
    return m.mesh("arrow_" + k, 0, False)
