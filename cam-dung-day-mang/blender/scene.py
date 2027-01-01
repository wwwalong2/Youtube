"""Dựng toàn bộ bối cảnh + nhân vật bằng code (Blender bpy). 1 đơn vị = 10 cm."""
import bpy, bmesh, math, random, pathlib, os
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
ROOT = pathlib.Path(__file__).resolve().parent.parent
TEX, FONT = ROOT/"assets/tex", ROOT/"assets/fonts"
R = math.radians; NCAB = 26

# ---------- vật liệu ----------
def _nodes(name):
    m = bpy.data.materials.new(name)
    if m.node_tree is None: m.use_nodes = True
    nt = m.node_tree; return m, nt, nt.nodes["Principled BSDF"]
def mat(name, col, rough=.5, metal=0, coat=0, sss=0, sss_col=None, emit=None, es=0, spec=.5, trans=0, bump=0, bscale=60, rvar=0):
    m, nt, b = _nodes(name); I = b.inputs
    I["Base Color"].default_value = (*col, 1); I["Roughness"].default_value = rough; I["Metallic"].default_value = metal
    I["Coat Weight"].default_value = coat; I["Coat Roughness"].default_value = .08; I["Specular IOR Level"].default_value = spec
    I["Transmission Weight"].default_value = trans
    if sss: I["Subsurface Weight"].default_value = sss; I["Subsurface Radius"].default_value = sss_col or (1,.5,.1); I["Subsurface Scale"].default_value = .12
    if emit: I["Emission Color"].default_value = (*emit,1); I["Emission Strength"].default_value = es
    if bump or rvar:
        tc = nt.nodes.new("ShaderNodeTexCoord"); n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = bscale; n.inputs["Detail"].default_value = 4
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        if bump:
            bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .02
            nt.links.new(n.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], I["Normal"])
        if rvar:
            n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 3.5; n2.inputs["Detail"].default_value = 6
            nt.links.new(tc.outputs["Object"], n2.inputs["Vector"]); mr = nt.nodes.new("ShaderNodeMapRange")
            mr.inputs["From Min"].default_value=.3; mr.inputs["From Max"].default_value=.7
            mr.inputs["To Min"].default_value = rough-rvar; mr.inputs["To Max"].default_value = rough+rvar
            nt.links.new(n2.outputs[0], mr.inputs["Value"]); nt.links.new(mr.outputs[0], I["Roughness"])
    return m
def img_mat(name, path, rough=.6, emit=0, coat=0, movie=None, alpha=False):
    m, nt, b = _nodes(name); t = nt.nodes.new("ShaderNodeTexImage"); t.name = "IMG"
    img = bpy.data.images.load(str(path), check_existing=True); t.image = img; t.extension = "EXTEND"
    if movie:
        img.source = "MOVIE"; u = t.image_user; u.frame_duration = movie; u.frame_start = 1; u.use_auto_refresh = True
    b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Base Color"].default_value = (.01,.01,.012,1); nt.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
        m.cycles.emission_sampling = "NONE"
    else: nt.links.new(t.outputs[0], b.inputs["Base Color"])
    if alpha: nt.links.new(t.outputs[1], b.inputs["Alpha"])
    return m
def wood(name, c1, c2, rough=.38, scale=1.0):
    m, nt, b = _nodes(name); N = nt.nodes.new; L = nt.links.new
    tc = N("ShaderNodeTexCoord"); mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.16*scale, 1.5*scale, 1.5*scale); L(tc.outputs["Object"], mp.inputs[0])
    n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 2.2; n.inputs["Detail"].default_value = 9; n.inputs["Roughness"].default_value=.62; n.inputs["Distortion"].default_value = .9; L(mp.outputs[0], n.inputs["Vector"])
    mp2 = N("ShaderNodeMapping"); mp2.inputs["Scale"].default_value = (.5*scale, 26*scale, 26*scale); L(tc.outputs["Object"], mp2.inputs[0])
    g = N("ShaderNodeTexNoise"); g.inputs["Scale"].default_value = 2; g.inputs["Detail"].default_value = 5; L(mp2.outputs[0], g.inputs["Vector"])
    mx = N("ShaderNodeMath"); mx.operation="MULTIPLY_ADD"; L(g.outputs[0], mx.inputs[0]); mx.inputs[1].default_value=.35; L(n.outputs[0], mx.inputs[2])
    cr = N("ShaderNodeValToRGB"); e = cr.color_ramp.elements; e[0].position=.42; e[0].color=(*c1,1); e[1].position=.92; e[1].color=(*c2,1); L(mx.outputs[0], cr.inputs[0]); L(cr.outputs[0], b.inputs["Base Color"])
    mr = N("ShaderNodeMapRange"); mr.inputs["To Min"].default_value=rough-.1; mr.inputs["To Max"].default_value=rough+.18; L(n.outputs[0], mr.inputs["Value"]); L(mr.outputs[0], b.inputs["Roughness"])
    bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value=.18; bp.inputs["Distance"].default_value=.01; L(mx.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"])
    return m

# ---------- hình khối ----------
def obj(name, me, mats=(), parent=None, loc=(0,0,0), rot=(0,0,0), smooth=True, coll=None):
    o = bpy.data.objects.new(name, me); (coll or bpy.context.scene.collection).objects.link(o)
    for m in (mats if isinstance(mats,(list,tuple)) else [mats]):
        if m and m.name not in me.materials: me.materials.append(m)
    o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    if smooth and hasattr(me,"polygons"): me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
    return o
def empty(name, parent=None, loc=(0,0,0)):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); o.location = loc; o.parent = parent; o.empty_display_size=.2; return o
def bm_mesh(name, fn):
    bm = bmesh.new(); fn(bm); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return me
def ell(c, r, seg=48, rings=24, rot=(0,0,0)):
    M = Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*r,1))
    return lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1, matrix=M)
def cyl(r1, r2, h, c=(0,0,0), rot=(0,0,0), seg=48, caps=True):
    M = Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4()
    return lambda bm: bmesh.ops.create_cone(bm, cap_ends=caps, segments=seg, radius1=r1, radius2=r2, depth=h, matrix=M)
def multi(*fs):
    def f(bm):
        for g in fs: g(bm)
    return f
def box(name, size, mats, parent=None, loc=(0,0,0), rot=(0,0,0), bev=.03, seg=3, coll=None):
    def f(bm):
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((*size,1)))
        if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=seg, affect="EDGES", profile=.5)
    o = obj(name, bm_mesh(name, f), mats, parent, loc, rot, coll=coll)
    if bev: o.modifiers.new("wn","WEIGHTED_NORMAL").keep_sharp = False
    return o
def plane(name, w, h, m, parent=None, loc=(0,0,0), rot=(0,0,0), nx=1, ny=1, fn=None):
    """Mặt phẳng XZ quay về phía -Y, có UV."""
    vs, fs, uv = [], [], []
    for j in range(ny+1):
        for i in range(nx+1):
            u, v = i/nx, j/ny; p = [(u-.5)*w, 0, (v-.5)*h]; vs.append(fn(u,v,p) if fn else p); uv.append((u,v))
    for j in range(ny):
        for i in range(nx): a = j*(nx+1)+i; fs.append((a, a+1, a+nx+2, a+nx+1))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); l = me.uv_layers.new(name="uv")
    for p in me.polygons:
        for li, vi in zip(p.loop_indices, p.vertices): l.data[li].uv = uv[vi]
    return obj(name, me, m, parent, loc, rot)
def text(name, s, font, size, m, parent=None, loc=(0,0,0), rot=(0,0,0), ext=.004):
    c = bpy.data.curves.new(name, "FONT"); c.body = s; c.font = bpy.data.fonts.load(str(FONT/font), check_existing=True)
    c.size = size; c.align_x = "CENTER"; c.align_y = "CENTER"; c.extrude = ext; c.resolution_u = 4; return obj(name, c, m, parent, loc, rot, smooth=False)
def apply_mods(o):
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
    me.polygons.foreach_set("use_smooth",[True]*len(me.polygons)); return o
def curve(name, pts, r, m, parent=None):
    c = bpy.data.curves.new(name,"CURVE"); c.dimensions="3D"; c.bevel_depth=r; c.bevel_resolution=3; s=c.splines.new("BEZIER"); s.bezier_points.add(len(pts)-1)
    for bp,p in zip(s.bezier_points,pts): bp.co=p; bp.handle_left_type=bp.handle_right_type="AUTO"
    return obj(name,c,m,parent,smooth=False)
def capsule(r, l, axis="X"):
    rot = {"X":(0,R(90),0),"Y":(R(90),0,0),"Z":(0,0,0)}[axis]; d = {"X":(1,0,0),"Y":(0,1,0),"Z":(0,0,1)}[axis]; e=[Vector(d)*l/2*s for s in(1,-1)]
    return multi(cyl(r,r,l,rot=rot,seg=16,caps=False), ell(e[0],(r,)*3,16,10), ell(e[1],(r,)*3,16,10))

# ---------- vịt cao su ----------
class Duck: pass
def duck(name, yellow, senior):
    d = Duck(); d.name = name; d.root = empty(name); d.body = empty(name+"_squash", d.root)
    vinyl = mat(name+"_vinyl", yellow, .30, coat=.35, sss=.12, sss_col=(1,.55,.08), bump=.05, bscale=140, rvar=.07)
    orange = mat(name+"_bill", (1.0,.14,.004), .30, coat=.4, sss=.08, rvar=.05)
    white = mat(name+"_eye", (.93,.93,.90), .08, coat=1); black = mat(name+"_pupil", (.008,.007,.008), .06, coat=1)
    spark = mat(name+"_spark", (1,1,1), .3, emit=(1,1,1), es=2.2); brow = mat(name+"_brow", (.30,.30,.32) if senior else (.25,.09,.01), .7)
    # thân: gộp các khối rồi remesh cho liền mạch như đồ chơi đúc
    me = bm_mesh(name+"_body", multi(ell((0,.05,.5),(.68,.86,.50)), ell((0,-.32,.56),(.57,.56,.50)), ell((0,.86,.80),(.27,.40,.15),rot=(R(38),0,0)), ell((0,.55,.62),(.45,.5,.33),rot=(R(18),0,0)), cyl(.44,.33,.5,(0,-.28,.98))))
    b = obj(name+"_body", me, vinyl, d.body); md = b.modifiers.new("r","REMESH"); md.mode="VOXEL"; md.voxel_size=.035; sm=b.modifiers.new("s","SMOOTH"); sm.factor=.6; sm.iterations=14; apply_mods(b)
    for v in b.data.vertices: v.co.z = max(v.co.z, .045) - .045
    d.bodymesh = b
    # đầu
    H = d.head = empty(name+"_head", d.body, (0,-.28,1.02))
    hm = obj(name+"_headm", bm_mesh(name+"_headm", multi(ell((0,-.02,.36),(.475,.47,.46),64,40), ell((.2,-.18,.24),(.26,.26,.22)), ell((-.2,-.18,.24),(.26,.26,.22)))), vinyl, H)
    md = hm.modifiers.new("r","REMESH"); md.mode="VOXEL"; md.voxel_size=.03; sm=hm.modifiers.new("s","SMOOTH"); sm.factor=.6; sm.iterations=10; apply_mods(hm)
    # mỏ
    def bill(w,l,h,curl):
        def f(bm):
            ell((0,-l*.55,0),(w,l,h),40,20)(bm)
            for v in bm.verts:
                t = max(0,-v.co.y/(l*1.5)); v.co.z += curl*t*t - .25*abs(v.co.x)**1.5; v.co.x *= 1+.25*t
        return f
    obj(name+"_billU", bm_mesh("bu",bill(.235,.24,.075,.14)), orange, H, (0,-.40,.27))
    d.jaw = empty(name+"_jaw", H, (0,-.38,.235)); obj(name+"_billL", bm_mesh("bl",bill(.19,.20,.05,.07)), orange, d.jaw, (0,0,-.02))
    obj(name+"_mouth", bm_mesh("bm",ell((0,-.42,.245),(.15,.12,.045),24,12)), mat(name+"_mouth",(.25,.01,.015),.5), H)
    # mắt, mí, mày
    d.eyes, d.lids, d.brows = [], [], []
    for s in (-1,1):
        sock = empty(f"{name}_sock{s}", H, (s*.185,-.335,.475)); sock.rotation_euler = (0,0,R(s*10))
        obj(f"{name}_ball{s}", bm_mesh("eb",ell((0,0,0),(.15,.13,.165),40,24)), white, sock)
        # mắt làm việc trong không gian cầu đơn vị để đồng tử luôn trượt sát mặt tròng mắt
        es = empty(f"{name}_eyespace{s}", sock); es.scale = (.15,.13,.165); e = empty(f"{name}_gaze{s}", es)
        def pupf(bm):
            n, mr, th = 32, 8, math.radians(25.5); top = bm.verts.new((0,-1.012,0)); prev = None
            for r in range(1, mr+1):
                a = th*r/mr; ring = [bm.verts.new((1.012*math.sin(a)*math.cos(2*math.pi*k/n), -1.012*math.cos(a), 1.012*math.sin(a)*math.sin(2*math.pi*k/n))) for k in range(n)]
                for k in range(n): bm.faces.new((top,ring[k],ring[(k+1)%n]) if prev is None else (prev[k],ring[k],ring[(k+1)%n],prev[(k+1)%n]))
                prev = ring
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        obj(f"{name}_pup{s}", bm_mesh("pp",pupf), black, e)
        obj(f"{name}_spk{s}", bm_mesh("sp",multi(ell((.15,-1.0,.17),(.11,.045,.12),12,8), ell((-.17,-1.0,-.16),(.055,.035,.06),10,6))), spark, e); d.eyes.append(e)
        def lidf(bm):
            ell((0,0,0),(.172,.155,.185),40,24)(bm); bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0,0,0), plane_no=(0,0,-1), clear_outer=True)
        l = obj(f"{name}_lid{s}", bm_mesh("ld",lidf), vinyl, sock); l.modifiers.new("so","SOLIDIFY").thickness=.018; d.lids.append(l)
        bw = obj(f"{name}_brow{s}", bm_mesh("bw",capsule(.042 if senior else .026,.20 if senior else .15)), brow, H, (s*.185,-.335 if senior else -.385,.705 if senior else .672)); bw.rotation_euler=(0,0,R(s*22)); d.brows.append(bw)
    # cánh
    d.wings=[]
    for s in (-1,1):
        w = empty(f"{name}_wing{s}", d.body, (s*.56,-.16,.66))
        def wf(bm):
            ell((0,0,0),(.085,.40,.22),40,24)(bm)
            for v in bm.verts:
                t=(v.co.y+.4)/.8; v.co.z += .17*t*t-.05; v.co.z*= 1-.25*t; v.co.y+=.34; v.co.x += s*.05*math.sin(t*3.1)
        obj(f"{name}_wingm{s}", bm_mesh("wg",wf), vinyl, w); d.wings.append(w)
    d.extra = empty(name+"_extra", H)
    if senior:
        blk = mat("glasses",(.012,.012,.014),.18,coat=.8); G=d.glasses=empty("glasses",H,(0,-.50,.455))
        for s in (-1,1):
            def tor(bm,s=s):
                n,mn=48,10; V=[[bm.verts.new((s*.19+(.178+.022*math.cos(b))*math.cos(a), .022*math.sin(b)*1.2+abs(math.cos(a)*.0), (.178+.022*math.cos(b))*math.sin(a))) for b in [2*math.pi*j/mn for j in range(mn)]] for a in [2*math.pi*i/n for i in range(n)]]
                for i in range(n):
                    for j in range(mn): bm.faces.new((V[i][j],V[i][(j+1)%mn],V[(i+1)%n][(j+1)%mn],V[(i+1)%n][j]))
            obj("rim",bm_mesh("rim",tor),blk,G)
            curve("temple",[(s*.37,0,.03),(s*.47,.15,.04),(s*.475,.45,.02)],.018,blk,G)
        curve("bridge",[(-.03,0,.02),(0,-.01,.045),(.03,0,.02)],.018,blk,G)
        # cà vạt ép sát ngực
        dg=bpy.context.evaluated_depsgraph_get(); bvh=BVHTree.FromObject(b,dg); prof=[(0,.075),(.06,.095),(.11,.05),(.16,.06),(.45,.125),(.52,.0)]; vs=[];fs=[]; rows=40
        for i in range(rows+1):
            t=i/rows*.52; w=next(a[1]+(c[1]-a[1])*(t-a[0])/(c[0]-a[0]) for a,c in zip(prof,prof[1:]) if t<=c[0]+1e-6); z=.90-t
            for k in range(9):
                x=(k/4-1)*w; h=bvh.ray_cast(Vector((x,-3,z)),Vector((0,1,0))); vs.append((x,(h[0].y if h[0] else -.8)-.012-.012*(1-(k/4-1)**2),z))
        for i in range(rows):
            for k in range(8): a=i*9+k; fs.append((a,a+1,a+10,a+9))
        me=bpy.data.meshes.new("tie"); me.from_pydata(vs,[],fs); t=obj("tie",me,mat("tie",(.45,.02,.035),.55,bump=.3,bscale=220),d.body); so=t.modifiers.new("s","SOLIDIFY"); so.thickness=.02
        # kính râm pixel "deal with it"
        px=["111111111111111","011111101111110","011111100111110","001111000011100"]; c=.066; S=d.shades=empty("shades",H,(0,-.56,.46)); gl=mat("shades",(.006,.006,.008),.1,coat=1); wp=mat("shades_w",(.9,.9,.9),.2)
        def sh(bm,hl=False):
            for r,row in enumerate(px):
                for k,ch in enumerate(row):
                    hi = (r,k) in ((1,2),(2,3),(1,3),(1,9),(2,10),(1,10))
                    if ch=="1" and hi==hl: bmesh.ops.create_cube(bm,size=c,matrix=Matrix.Translation(((k-7)*c,0,(1.5-r)*c)))
        obj("shades_m",bm_mesh("sh",lambda bm:sh(bm)),gl,S,smooth=False); obj("shades_h",bm_mesh("shh",lambda bm:sh(bm,True)),wp,S,smooth=False)
        for s in(-1,1): box("sh_t",(.04,.55,.05),gl,S,(s*.49,.28,.09),bev=.005)
    else:
        cols=[mat("cap_r",(.75,.03,.03),.6,bump=.3,bscale=160),mat("cap_b",(.03,.16,.65),.6,bump=.3,bscale=160)]
        def cap(bm):
            ell((0,0,0),(.43,.43,.34),48,24)(bm); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,.02),plane_no=(0,0,-1),clear_outer=True)
            for f in bm.faces: c=f.calc_center_median(); f.material_index=int(((math.atan2(c.y,c.x)+math.pi)/(2*math.pi)*8))%2
        C=d.cap=empty("cap",H,(0,.05,.585)); C.rotation_euler=(R(-17),R(6),0); o=obj("cap_m",bm_mesh("cap",cap),cols,C); o.modifiers.new("so","SOLIDIFY").thickness=-.03
        yel=mat("cap_y",(.95,.62,.03),.35,coat=.5); obj("cap_st",bm_mesh("st",multi(cyl(.018,.018,.16,(0,0,.40)),ell((0,0,.34),(.05,.05,.03),16,8),ell((0,0,.485),(.032,)*3,16,8))),yel,C)
        d.prop=empty("prop",C,(0,0,.455))
        for s in (0,1): obj("blade",bm_mesh("bl",ell((.17,0,0),(.17,.055,.010),24,10)),yel,d.prop,rot=(R(18),0,R(180*s)))
    return d

# ---------- gói tin (hộp giấy có mắt và chân) ----------
def packet_mesh():
    bm=bmesh.new(); uvl=bm.loops.layers.uv.new("uv")
    def add(f,i):
        n=len(bm.faces); f(bm); bm.faces.ensure_lookup_table()
        for x in bm.faces[n:]: x.material_index=i; x.smooth=i!=0
    def bx(b):
        t=bmesh.new(); bmesh.ops.create_cube(t,size=1,matrix=Matrix.Translation((0,0,.285))@Matrix.Diagonal((.50,.46,.40,1))); bmesh.ops.bevel(t,geom=t.edges[:],offset=.022,segments=2,affect="EDGES"); me=bpy.data.meshes.new("t"); t.to_mesh(me); t.free(); b.from_mesh(me); bpy.data.meshes.remove(me)
    add(bx,0)
    for f in bm.faces:
        n=f.normal
        for l in f.loops:
            c=l.vert.co; u,v=(c.x/.5+.5,(c.z-.085)/.40) if abs(n.y)>.7 else ((c.y/.46+.5,(c.z-.085)/.40*.35+.6) if abs(n.x)>.7 else (c.x/.5+.5,(c.y/.46+.5)*.35+.62)); l[uvl].uv=(u,v)
    for s in(-1,1):
        add(ell((s*.105,-.235,.385),(.088,.055,.10),24,14),2); add(ell((s*.098,-.283,.385),(.042,.016,.050),16,10),1); add(multi(cyl(.024,.024,.10,(s*.13,-.05,.05),seg=10),ell((s*.13,-.085,.022),(.055,.085,.026),16,8)),1)
        add(multi(cyl(.018,.018,.20,(s*.33,-.03,.27),(0,R(s*60),0),seg=10),ell((s*.42,-.03,.22),(.035,)*3,12,8)),1)
    me=bpy.data.meshes.new("packet"); bm.to_mesh(me); bm.free()
    m=img_mat("packet",TEX/"packet.png",.8); nt=m.node_tree; b=nt.nodes["Principled BSDF"]; img=nt.nodes["IMG"]; oi=nt.nodes.new("ShaderNodeObjectInfo"); cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation="CONSTANT"; E=cr.color_ramp.elements; E[0].color=(1,1,1,1); E[1].position=.55; E[1].color=(.55,.95,1.9,1)
    for q,c in((.68,(1.5,.55,.45)),(.80,(1.6,1.5,.5)),(.90,(.6,1.5,.7))): e=E.new(q); e.color=(*c,1)
    mx=nt.nodes.new("ShaderNodeMix"); mx.data_type="RGBA"; mx.blend_type="MULTIPLY"; mx.inputs[0].default_value=1; nt.links.new(img.outputs[0],mx.inputs[6]); nt.links.new(oi.outputs["Random"],cr.inputs[0]); nt.links.new(cr.outputs[0],mx.inputs[7]); nt.links.new(mx.outputs[2],b.inputs["Base Color"])
    for x in (m,mat("pk_dark",(.02,.018,.02),.3,coat=.4),mat("pk_eye",(.93,.93,.9),.1,coat=.9)): me.materials.append(x)
    return me

# ---------- bối cảnh ----------
def build(screen_movie=None, screen_frames=1, n_bugs=127):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; random.seed(7); A=Duck()
    desk=box("desk",(20,9.5,.4),wood("walnut",(.075,.032,.014),(.30,.15,.07),.40),loc=(0,.4,-.2),bev=.06)
    box("mat",(8.6,4.6,.035),mat("felt",(.035,.038,.045),.95,bump=.9,bscale=170,spec=.2),loc=(0,-1.3,.0175),bev=.015)
    # tường + kệ
    box("wall",(40,.2,18),mat("wall",(.10,.21,.24),.85,bump=.25,bscale=14),loc=(0,6.2,5),bev=0)
    shelf=wood("oak",(.20,.10,.045),(.48,.29,.15),.5); box("shelf",(11,1.7,.18),shelf,loc=(3.0,5.3,5.3),bev=.03)
    x=-2.0; rb=random.Random(3); pal=[(.55,.07,.05),(.06,.18,.38),(.72,.50,.12),(.08,.30,.20),(.65,.62,.55),(.30,.08,.25),(.05,.05,.06)]
    for i in range(13):
        w=rb.uniform(.16,.34); h=rb.uniform(1.25,1.85); box("book",(w*.94,1.1,h),mat(f"bk{i}",rb.choice(pal),.6),loc=(x+w/2,5.2,5.39+h/2),bev=.015); x+=w
    # cây cảnh
    pot=obj("pot",bm_mesh("pot",multi(cyl(.42,.55,.8,(0,0,.4)))),mat("terracotta",(.55,.20,.10),.8,bump=.3),loc=(5.9,2.6,0)); leafm=mat("leaf",(.05,.22,.045),.42,coat=.2,sss=.05,sss_col=(.3,.8,.1))
    def leaf(bm):
        n=10
        for i in range(34):
            a=rb.uniform(0,6.28); L=rb.uniform(1.1,2.1); tilt=rb.uniform(.25,1.0); wd=rb.uniform(.10,.17); prev=None
            for k in range(n+1):
                t=k/n; r=L*t*math.sin(tilt)*(1+.3*t); z=.75+L*t*math.cos(tilt)-.9*t*t*math.sin(tilt); w=wd*math.sin(math.pi*min(1,t*.93+.05)); c=Vector((r*math.cos(a),r*math.sin(a),z)); s=Vector((-math.sin(a),math.cos(a),0))*w
                cur=(bm.verts.new(c-s+Vector((0,0,w*.4))),bm.verts.new(c),bm.verts.new(c+s+Vector((0,0,w*.4))))
                if prev: bm.faces.new((prev[0],prev[1],cur[1],cur[0])); bm.faces.new((prev[1],prev[2],cur[2],cur[1]))
                prev=cur
    obj("leaves",bm_mesh("leaves",leaf),leafm,loc=(5.9,2.6,0))
    # tủ server mini nhấp nháy
    srv=box("server",(2.3,2.0,3.2),mat("srv",(.03,.032,.036),.4,metal=.6),loc=(-5.9,3.1,1.6),bev=.05); A.leds=[]
    for r in range(6):
        box("blade",(2.05,.06,.40),mat(f"srvb{r}",(.055,.058,.065),.35,metal=.8),loc=(-5.9,2.08,.42+r*.47),bev=.015)
        for k in range(6):
            c=[(.05,1,.25),(.1,.5,1),(1,.55,.08)][rb.choice([0,0,0,1,2])]; m=mat(f"led{r}{k}",(0,0,0),.4,emit=c,es=14); m.cycles.emission_sampling="NONE"
            obj("led",bm_mesh("led",ell((0,0,0),(.045,.03,.045),10,6)),m,loc=(-6.75+k*.17,2.03,.42+r*.47)); A.leds.append(m)
    # dây đèn bokeh
    fm=mat("fairy",(0,0,0),.4,emit=(1,.60,.22),es=26); fm.cycles.emission_sampling="NONE"
    for i in range(30):
        u=i/29; obj("bulb",bm_mesh("bulb",ell((0,0,0),(.05,.05,.07),10,8)),fm,loc=(-10+20*u,6.0,8.0+.9*math.cos(u*math.pi*6)-.5))
    # màn hình
    M=A.monitor=empty("monitor",loc=(0,2.5,0)); dark=mat("bezel",(.018,.019,.021),.35,rvar=.06); alu=mat("alu",(.55,.56,.58),.28,metal=1)
    box("panel",(6.3,.22,3.68),dark,M,(0,0,2.72),bev=.05); box("neck",(.55,.16,1.7),alu,M,(0,.22,1.3),bev=.04); box("foot",(2.3,1.35,.08),alu,M,(0,.15,.04),bev=.035)
    sm = img_mat("screen",screen_movie or TEX/"note.png",.35,emit=1.75,movie=screen_frames if screen_movie else None); A.screenmat=sm
    A.screen=plane("screen",6.06,3.41,sm,M,(0,-.116,2.75))
    nt=img_mat("note",TEX/"note.png",.9); curl=lambda u,v,p:[p[0],p[1]-.22*(1-v)**2.2-.03*math.sin(u*3),p[2]]
    A.note=plane("note",1.05,1.05,nt,M,(3.32,-.13,3.98),(0,R(5),0),12,12,curl); plane("note2",.72,.72,img_mat("note2",TEX/"note2.png",.9),M,(-3.28,-.13,1.35),(0,R(-7),0),12,12,curl)
    # bàn phím
    K=A.kb=empty("keyboard",loc=(0,-2.45,.035)); K.rotation_euler=(R(3),0,0); box("case",(4.6,1.72,.22),mat("case",(.07,.075,.085),.32,metal=.9,rvar=.05),K,(0,0,.13),bev=.06)
    glow=mat("glow",(0,0,0),.5,emit=(.15,.55,1),es=2.2); glow.cycles.emission_sampling="NONE"; plane("rgb",4.3,1.42,glow,K,(0,0,.243),(R(-90),0,0))
    def caps(sel):
        def f(bm):
            rows=[(13,0),(13,.16),(12,.24),(11,.38)]; u=.305
            def cap(x,y,w):
                bb=bmesh.new(); bmesh.ops.create_cube(bb,size=1)
                for v in bb.verts: k=.80 if v.co.z>0 else 1; v.co=Vector((x+v.co.x*(w-.035) * (1-(1-k)*.27/max(w,.27)), y+v.co.y*.27*k+(.012 if v.co.z>0 else 0), .36+v.co.z*.19))
                bmesh.ops.bevel(bb,geom=bb.edges[:],offset=.022,segments=2,affect="EDGES"); me=bpy.data.meshes.new("k"); bb.to_mesh(me); bb.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
            for r,(n,off) in enumerate(rows):
                y=.56-r*.285; x=-2.1
                if off: w=off+u; (cap(x+w/2,y,w) if sel==1 else None); x+=w
                for i in range(n):
                    if x+u>2.12: break
                    if sel==(0 if not(r==0 and i==0) else 2): cap(x+u/2,y,u)
                    x+=u
                w=2.12-x
                if w>.12 and sel==(1 if r!=2 else 2): cap(x+w/2,y,w)
            y=.56-4*.285; x=-2.1
            for w in(.38,.38,.38,1.75,.38,.38,.38):
                if sel==1: cap(x+w/2,y,w)
                x+=w+.003
        return f
    for i,(nme,col) in enumerate((("capL",(.72,.71,.68)),("capD",(.10,.115,.14)),("capR",(.80,.13,.04)))): obj(nme,bm_mesh(nme,caps(i)),mat(nme,col,.5,bump=.15,bscale=300),K).modifiers.new("wn","WEIGHTED_NORMAL")
    lg=mat("legend",(.07,.07,.08),.6)
    for r,(s,off) in enumerate((("~1234567890-=",0),("QWERTYUIOP[]",.465),("ASDFGHJKL;'",.545),("ZXCVBNM,./",.685))):
        for i,ch in enumerate(s):
            if r==0 and i==0: continue
            text("lg",ch,"BeVietnamPro-Medium.ttf",.11,lg,K,(-2.1+off+.305*(i+.5)-.035,.56-r*.285+.045,.457),ext=.0008)
    # switch 16 cổng + router wifi 4 râu
    B=A.switch=empty("switch",loc=(0,-.15,.035)); metal=mat("sw_body",(.035,.075,.17),.33,metal=.55,rvar=.06); drk=mat("sw_dark",(.008,.008,.01),.5); frame=mat("sw_frame",(.55,.56,.60),.3,metal=.9)
    for sx in(-1,1): box("stand",(.16,1.0,.34),drk,B,(sx*.78,0,.17),bev=.03)
    box("sw",(2.1,1.25,.84),metal,B,(0,0,.76),bev=.055); plane("sw_lbl",1.92,.235,img_mat("switch",TEX/"switch.png",.35,coat=.4),B,(0,-.632,1.03)); A.ledm=[]
    for g in range(4): m=mat(f"swled{g}",(0,0,0),.4,emit=(.05,1,.2),es=8); m.cycles.emission_sampling="NONE"; A.ledm.append(m)
    ports=[(-.84+i*.24,z) for z in(.505,.785) for i in range(8)]
    for k,(x,z) in enumerate(ports):
        box("port_f",(.215,.03,.20),frame,B,(x,-.628,z),bev=.012); box("port",(.165,.03,.14),drk,B,(x,-.638,z-.006),bev=.01)
        for q in(-1,1): obj("pled",bm_mesh("pled",ell((0,0,0),(.022,.014,.018),10,6)),A.ledm[(k*3+(q>0)*2+k//5)%4],B,(x+q*.072,-.648,z+.122))
    # 2 ổ cắm bên hông: trái = cổng mạng trống (cám dỗ), phải = nguồn
    A.ringm=mat("sock_ring",(0,0,0),.4,emit=(1,.55,.05),es=6); A.ringm.cycles.emission_sampling="NONE"
    for sx,z,m in((-1,.845,A.ringm),(1,.965,frame)): box("sock_r",(.05,.44,.40),m,B,(sx*1.045,0,z),bev=.02); box("sock",(.06,.34,.30),drk,B,(sx*1.052,0,z),bev=.02)
    cabs=[((.06,.33,.95),1),((.95,.55,.03),2),((.80,.05,.04),4),((.08,.55,.18),5),((.55,.56,.60),6),((.45,.10,.65),7)]; A.cabm=[]
    clear=mat("rj45",(.80,.86,.90),.12,coat=.6,trans=.35); gold=mat("gold",(.95,.62,.18),.22,metal=1)
    def rj(par,cm,loc=(0,0,0),rot=(0,0,0),k=1.0):
        e=empty("rj",par,loc); e.rotation_euler=rot; e.scale=(k,)*3; box("rj_b",(.19,.24,.15),clear,e,(0,-.09,0),bev=.018); box("rj_boot",(.17,.20,.145),cm,e,(0,.11,0),bev=.04); box("rj_clip",(.09,.17,.025),clear,e,(0,-.06,.098),(R(-9),0,0),bev=.008)
        for q in range(6): box("pin",(.014,.10,.012),gold,e,(-.062+q*.025,-.155,-.072),bev=0)
        return e
    for n,(c,pi) in enumerate(cabs):
        x,z=ports[pi]; cm=mat(f"cab{n}",c,.42,coat=.15); A.cabm.append(cm); rj(B,cm,(x,-.66,z),(0,0,R(180)),.82); sd=1 if n>=3 else -1; o=.09*n
        curve(f"cable{n}",[(x,-.80,z),(x+.03*sd,-1.02,z-.10),(x+.12*sd,-1.13,.10+.02*n),(sd*(1.15+o*.5),-.92,.05+.03*(n%2)),(sd*(1.32+o*.55),.2,.05),(sd*(1.55+o),1.5,.05),(sd*(2.6+o),2.9,.05)],.040,cm,B)
    # router
    Q=A.router=empty("router",B,(0,.05,1.18)); wht=mat("rt_body",(.80,.82,.86),.25,coat=.5,rvar=.05); box("rt",(1.5,.82,.24),wht,Q,(0,0,.14),bev=.07,seg=4); plane("rt_lbl",.84,.17,img_mat("router",TEX/"router.png",.3),Q,(-.24,-.415,.14))
    for q in range(4): obj("rled",bm_mesh("rled",ell((0,0,0),(.03,.016,.03),10,6)),A.ledm[q],Q,(.34+q*.10,-.415,.14))
    A.ants=[]; ab=mat("ant",(.05,.055,.07),.35,coat=.3)
    for q,x in enumerate((-.62,-.24,.24,.62)): e=empty(f"ant{q}",Q,(x,.30,.24)); obj("antm",bm_mesh("antm",multi(cyl(.055,.032,.92,(0,0,.48),seg=20),ell((0,0,.94),(.034,)*3,14,8),ell((0,0,.02),(.07,)*3,16,10))),ab,e); A.ants.append(e)
    # dây thừa (kẻ gây án) + dây nguồn: đường cong tính lại theo từng khung
    def live(name,cm,rad):
        c=bpy.data.curves.new(name,"CURVE"); c.dimensions="3D"; c.bevel_depth=rad; c.bevel_resolution=3; c.use_fill_caps=True; sp=c.splines.new("NURBS"); sp.points.add(NCAB-1); sp.use_endpoint_u=True; sp.order_u=4; c.resolution_u=4; o=obj(name,c,cm,smooth=False); return c
    om=mat("cab_hot",(1.0,.17,.01),.38,coat=.25); A.plug=rj(None,om,k=1.15); rj(B,om,(ports[8][0],-.66,ports[8][1]),(0,0,R(180)),.82); A.cable=live("cable_hot",om,.046); A.port0=(ports[8][0],-.80,ports[8][1])
    pm=mat("pw",(.02,.02,.024),.4,coat=.2); A.pow=empty("pow"); box("pw_b",(.24,.26,.20),pm,A.pow,(0,.05,0),bev=.05); box("pw_g",(.10,.14,.16),pm,A.pow,(0,.24,0),bev=.03)
    for q in(-1,1): obj("prong",bm_mesh("prong",cyl(.022,.022,.16,(q*.055,-.15,0),(R(90),0,0),seg=12)),frame,A.pow)
    A.pcable=live("cable_pow",pm,.045)
    # cốc cà phê
    C=A.mug=empty("mug",loc=(4.05,.55,0)); cer=mat("ceramic",(.87,.86,.83),.14,coat=.6)
    def mugb(bm):
        pr=[(.0,.03),(.40,.03),(.45,.08),(.47,.2),(.47,1.08),(.455,1.11),(.43,1.08),(.43,.15),(.0,.12)]; n=64
        V=[[bm.verts.new((r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z)) for i in range(n)] for r,z in pr if r>0]
        for a,b in zip(V,V[1:]):
            for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
        bm.faces.new(V[0][::-1]); bm.faces.new(V[-1])
    obj("mug_b",bm_mesh("mug_b",mugb),cer,C); curve("mug_h",[(.44,0,.88),(.72,0,.84),(.78,0,.55),(.66,0,.30),(.44,0,.27)],.062,cer,C)
    wrap=lambda u,v,p:[.4735*math.sin((u-.5)*math.pi*.86),-.4735*math.cos((u-.5)*math.pi*.86),p[2]]; plane("mug_l",1,.80,img_mat("mugl",TEX/"mug.png",.16,coat=.6),C,(0,0,.60),(0,0,R(-22)),48,1,wrap)
    obj("coffee",bm_mesh("cof",cyl(.43,.43,.01,(0,0,.98))),mat("coffee",(.045,.016,.006),.05,coat=1),C)
    # đồng hồ LED
    Q=A.clock=empty("clock",loc=(-4.05,1.35,0)); Q.rotation_euler=(0,0,R(16)); box("clk",(1.9,.6,.92),shelf,Q,(0,0,.46),bev=.07); A.clk=[]
    for i in(1,2): A.clk.append(plane(f"clk{i}",1.66,.68,img_mat(f"clock{i}",TEX/f"clock{i}.png",.25,emit=3.2),Q,(0,-.3035,.46)))
    # điện thoại
    P=A.phone=empty("phone",loc=(-3.3,-1.35,.0)); P.rotation_euler=(0,0,R(14)); box("ph",(.82,1.66,.085),mat("ph",(.02,.02,.024),.15,metal=.5,coat=1),P,(0,0,.043),bev=.04)
    A.phonem=img_mat("phone",TEX/"phone.png",.08,emit=2.2); A.phones=plane("ph_s",.76,1.58,A.phonem,P,(0,0,.0865),(R(-90),0,0))
    # linh kiện phần cứng: RAM, ổ cứng, tua vít, hạt mạng
    pcb=mat("pcb",(.01,.14,.07),.4,coat=.3); chip=mat("chip",(.012,.012,.014),.35); au=mat("au",(.95,.62,.18),.25,metal=1)
    for n,(x,y,a) in enumerate(((4.55,-1.15,18),(4.75,-1.60,26))):
        e=empty("ram",loc=(x,y,.05)); e.rotation_euler=(0,0,R(a)); box("ram_b",(1.55,.36,.035),pcb,e,bev=.008); [box("ram_c",(.14,.20,.04),chip,e,(-.63+q*.18,.03,.03),bev=.006) for q in range(8)]; [box("ram_p",(.028,.05,.038),au,e,(-.72+q*.048,-.155,0),bev=0) for q in range(31)]
    e=empty("hdd",loc=(5.15,-2.75,.0)); e.rotation_euler=(0,0,R(14)); box("hdd_b",(1.15,1.6,.28),mat("hddm",(.5,.51,.53),.3,metal=1),e,(0,0,.14),bev=.04); plane("hdd_l",.98,1.4,img_mat("hdd",TEX/"hdd.png",.5),e,(0,0,.283),(R(-90),0,0))
    e=empty("screwdriver",loc=(3.55,-2.95,.13)); e.rotation_euler=(0,0,R(38)); obj("sd_h",bm_mesh("sd",multi(cyl(.13,.11,.75,(0,0,0),(0,R(90),0),seg=8),ell((-.37,0,0),(.08,.13,.13),16,10))),mat("sd_red",(.80,.03,.02),.25,coat=.8),e); obj("sd_s",bm_mesh("sds",multi(cyl(.035,.035,1.0,(.85,0,0),(0,R(90),0),seg=12),cyl(.05,.012,.12,(1.38,0,0),(0,R(90),0),seg=8))),alu,e)
    for x,y,a in((3.6,-1.75,30),(3.85,-1.95,110),(3.45,-2.1,200)): rj(None,A.cabm[int(a)%6],(x,y,.1),(0,0,R(a)),.9)
    # nhân vật
    A.senior=duck("Senior",(1.0,.40,.0),True); A.junior=duck("Junior",(1.0,.56,.005),False)
    bme=packet_mesh(); A.hero=empty("HeroBug"); A.herom=obj("pk_hero",bme,(),A.hero,smooth=False); A.hero.scale=(1.25,)*3; A.bugs=[]
    for i in range(n_bugs): o=obj(f"pk{i:03d}",bme,(),smooth=False); o.rotation_mode="QUATERNION"; A.bugs.append(o)
    # cuộn dây quấn quanh Fresher + biển "quản lý dây cáp"
    bvh=BVHTree.FromObject(A.junior.bodymesh,bpy.context.evaluated_depsgraph_get()); A.coils=[]
    for n,(mt,z0,z1,tn) in enumerate(((om,.20,.60,3.5),(A.cabm[0],.52,.98,3.5))):
        pts=[]; N=int(tn*36)
        for k in range(N+1):
            a=2*math.pi*k/36+n*2; z=z0+(z1-z0)*k/N+.018*math.sin(a*2+n); cx=Vector((0,.05-.33*max(0,(z-.6)/.4),z)); dr=Vector((math.cos(a),math.sin(a),0)); h=bvh.ray_cast(cx+dr*3,-dr); q=(h[0] if h[0] else cx+dr*.5); pts.append(q+dr*(.045+.02*math.sin(a*1.3+n)))
        c=bpy.data.curves.new("coil","CURVE"); c.dimensions="3D"; c.bevel_depth=.058; c.bevel_resolution=3; sp=c.splines.new("NURBS"); sp.points.add(len(pts)-1); sp.use_endpoint_u=True; sp.order_u=4; c.resolution_u=3
        for pt,q in zip(sp.points,pts): pt.co=(*q,1)
        A.coils.append(obj("coil",c,mt,A.junior.body,smooth=False))
    T_=A.tag=empty("tag",loc=(0,-1.48,.04)); box("tag_b",(1.95,.05,1.25),mat("tag_w",(.85,.84,.80),.6),T_,(0,0,.62),(R(-9),0,0),bev=.02); plane("tag_p",1.86,1.16,img_mat("tag",TEX/"tag.png",.55),T_,(0,-.030,.62),(R(-9),0,0))
    lights(A); return A

def lights(A):
    sc=bpy.context.scene; w=bpy.data.worlds.new("w"); sc.world=w
    if w.node_tree is None: w.use_nodes=True
    nt=w.node_tree; bg=nt.nodes.get("Background") or nt.nodes.new("ShaderNodeBackground"); env=nt.nodes.new("ShaderNodeTexEnvironment")
    p=pathlib.Path(bpy.utils.resource_path("LOCAL"))/"datafiles/studiolights/world/interior.exr"; env.image=bpy.data.images.load(str(p)); env.image.pack(); nt.links.new(env.outputs[0],bg.inputs[0]); A.world=bg.inputs[1]; A.world.default_value=.35
    def light(n,t,e,col,loc,tgt=None,size=1,sy=None,angle=None):
        l=bpy.data.lights.new(n,t); l.energy=e; l.color=col; o=bpy.data.objects.new(n,l); sc.collection.objects.link(o); o.location=loc
        if t=="AREA": l.size=size; l.shape="RECTANGLE" if sy else "SQUARE"; l.size_y=sy or size
        if angle: l.angle=angle
        if tgt: o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
        return o
    A.sun=light("sun","SUN",5.0,(1,.66,.36),(-12,-7,8.5),(0,1,1.2),angle=R(1.2))
    A.key=light("key","AREA",300,(1,.86,.70),(-5.5,-6.5,6.5),(0,0,.8),3.2); A.rim=light("rim","AREA",260,(.55,.75,1),(6.5,3.6,5.6),(0,0,1),2.2); A.mon=light("mon","AREA",55,(.55,.75,1),(0,2.3,2.7),(0,-3,.6),5.6,3)
    A.alarm=light("alarm","AREA",0,(1,.03,.02),(2.5,-3.5,6.5),(0,0,.6),3)
    # rèm chớp: in bóng nắng lên bối cảnh
    sl=mat("slat",(.5,.5,.5),.8); G=empty("blinds",loc=(-8.6,-4.86,6.35)); G.rotation_euler=A.sun.rotation_euler
    for i in range(16): o=box("slat",(9,.30,.02),sl,G,(0,(i-8)*.62,0),bev=0); o.visible_camera=False; o.visible_glossy=False; o.visible_diffuse=False
