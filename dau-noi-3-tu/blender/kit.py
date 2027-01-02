"""Hàm dùng chung: ghi khoá, ẩn hiện, dây mọc dần, mũi tên chạy. Mô hình gốc (cổng RJ45, switch, patch panel...) lấy từ ../lap-tu-mang."""
import sys, math, pathlib; HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent.parent / "lap-tu-mang/blender")]
import bpy; from mathutils import Vector, Matrix
import tl as TL, parts as P
from parts import PI, U, K, MB, obj, label, mat
V = Vector; R = math.radians; END = TL.END
cl = lambda x: max(0., min(1., x)); io = lambda x: (lambda q: q * q * (3 - 2 * q))(cl(x)); out = lambda x: 1 - (1 - cl(x)) ** 3; inn = lambda x: cl(x) ** 2; lerp = lambda a, b, t: a + (b - a) * t
def key(idb, path, idx, pts, ip="LINEAR"):
    if idb.animation_data is None: idb.animation_data_create()
    if idb.animation_data.action is None: idb.animation_data.action = bpy.data.actions.new(idb.name + "_a")
    fc = idb.animation_data.action.fcurve_ensure_for_datablock(idb, path, index=idx); n = len(pts)
    keep = [p for i, p in enumerate(pts) if i in (0, n - 1) or not (abs(p[1] - pts[i - 1][1]) < 1e-7 and abs(p[1] - pts[i + 1][1]) < 1e-7)]
    fc.keyframe_points.clear(); fc.keyframe_points.add(len(keep)); fc.keyframe_points.foreach_set("co", [float(q) for p in keep for q in p])
    for k in fc.keyframe_points: k.interpolation = ip
    fc.update()
def vec(o, path, pts): [key(o, path, i, [(f, v[i]) for f, v in pts]) for i in range(3)]
def vis(o, *iv, deep=True):
    pts = [(f, float(not any(a <= f < b for a, b in iv))) for f in range(-1, END + 1)]
    for q in ([o, *o.children_recursive] if deep else [o]): key(q, "hide_render", 0, pts, "CONSTANT")
def glow(name, pts): nt = K[name].node_tree; key(nt, nt.nodes["Principled BSDF"].inputs["Emission Strength"].path_from_id("default_value"), 0, pts, "CONSTANT")
def fly(o, rest, off, g, t0, t1):
    """Ở vị trí chuẩn tới trước khung g; từ g coi như chưa lắp, hiện lại ở t0 rồi bay về, khớp ở t1. off(q): độ lệch theo tiến độ 0..1"""
    rest = V(rest); n = max(1, t1 - t0); vec(o, "location", [(0, rest), (g - 1, rest), (g, rest + off(0))] + [(f, rest + off(cl((f - t0) / n))) for f in range(t0, t1 + 2)]); vis(o, (0, g), (t0, END + 1))
def push(d, gap): d, gap = V(d), V(gap); return lambda q: d * (1 - io(q / .74)) + gap * (1 - inn((q - .80) / .20))       # bay tới, khựng lại rồi đẩy khớp
def spline(pts, n=90):
    pts = [V(p) for p in pts]; q = [pts[0] * 2 - pts[1], *pts, pts[-1] * 2 - pts[-2]]; o = []
    for i in range(1, len(q) - 2):
        for s in range(20): t = s / 20; a, b, c, d = q[i - 1:i + 3]; o.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    o.append(pts[-1]); L = [0]
    for a, b in zip(o, o[1:]): L.append(L[-1] + (b - a).length)
    r = []; k = 0
    for i in range(n):
        d = L[-1] * i / (n - 1)
        while k < len(o) - 2 and L[k + 1] < d: k += 1
        r.append(o[k].lerp(o[k + 1], (d - L[k]) / max(1e-9, L[k + 1] - L[k])))
    return r, L[-1]
def wire(pts, k, r, g=None, t0=0, t1=0, iv=None, n=40):
    c = bpy.data.curves.new("wire", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 3; c.use_fill_caps = True; s = c.splines.new("POLY"); q, _ = spline(pts, n); s.points.add(n - 1); s.use_smooth = True
    for p, v in zip(s.points, q): p.co = (*v, 1)
    c.materials.append(K[k]); o = obj("wire", c)
    if g is not None: key(c, "bevel_factor_end", 0, [(0, 1), (g - 1, 1), (g, 0), (t0, .001)] + [(f, max(.001, io((f - t0) / (t1 - t0)))) for f in range(t0 + 1, t1 + 1)]); vis(o, (0, g), (t0, END + 1))
    if iv: vis(o, *iv)
    return o
def stream(mesh, pts, t0, t1, every=9, speed=.019, size=1.0, toward=(0, -.012, 0)):
    q, L = spline(pts, 140); n = L / speed; t = t0; toward = V(toward)
    while t < t1:
        o = obj("arw", mesh); t2 = min(t1, math.ceil(t + n)); F = []; pe = None
        for f in range(t, t2 + 1):
            u = cl((f - t) / n); x = u * 139; i = min(138, int(x)); p = q[i].lerp(q[i + 1], x - i); z = (q[min(139, i + 3)] - q[max(0, i - 3)]).normalized(); y = V((0, 1, 0)); y = y - z * y.dot(z); y = y.normalized() if y.length > .15 else V((0, 0, 1)); e = Matrix((y.cross(z).normalized(), y, z)).transposed().to_euler()
            if pe: e.make_compatible(pe)
            pe = e; s = size * min(1, 6 * u + .05, 6 * (1 - u) + .05); F.append((f, p + toward, e, s))
        vec(o, "location", [(f, p) for f, p, e, s in F]); vec(o, "rotation_euler", [(f, e) for f, p, e, s in F]); vec(o, "scale", [(f, (s,) * 3) for f, p, e, s in F]); vis(o, (t, t2)); t += every
