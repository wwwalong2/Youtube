"""Dựng toàn bộ bối cảnh + nhân vật bằng code (Blender bpy). 1 đơn vị = 10 cm."""
import bpy, bmesh, math, random, pathlib, os
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
ROOT = pathlib.Path(__file__).resolve().parent.parent
TEX, FONT = ROOT/"assets/tex", ROOT/"assets/fonts"
R = math.radians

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

# ---------- bọ ----------
def bug_mesh():
    parts=[]
    shell=multi(ell((0,.06,.17),(.27,.32,.215),40,24)); head=ell((0,-.24,.155),(.15,.13,.13),28,16)
    def legs(bm):
        for s in(-1,1):
            for y in(-.10,.05,.20):
                a=Vector((s*.18,y,.12)); k=Vector((s*.36,y*1.35,.17)); f=Vector((s*.44,y*1.6,0))
                for p,q in((a,k),(k,f)):
                    v=q-p; M=Matrix.Translation((p+q)/2)@v.to_track_quat("Z","Y").to_matrix().to_4x4(); bmesh.ops.create_cone(bm,cap_ends=True,segments=8,radius1=.022,radius2=.016,depth=v.length,matrix=M)
            p=Vector((s*.05,-.28,.27))
            for q in (Vector((s*.09,-.36,.38)),Vector((s*.16,-.44,.41))):
                v=q-p; M=Matrix.Translation((p+q)/2)@v.to_track_quat("Z","Y").to_matrix().to_4x4(); bmesh.ops.create_cone(bm,cap_ends=True,segments=8,radius1=.012,radius2=.010,depth=v.length,matrix=M); p=q
            ell(p,(.026,)*3,10,8)(bm)
    bm=bmesh.new(); tag=0
    def add(f,i):
        n=len(bm.faces); f(bm); bm.faces.ensure_lookup_table()
        for x in bm.faces[n:]: x.material_index=i; x.smooth=True
    add(shell,0); add(multi(head,legs),1)
    for s in(-1,1): add(ell((s*.082,-.325,.215),(.078,.062,.088),24,14),2); add(ell((s*.075,-.378,.215),(.038,.02,.046),16,10),1)
    for f in bm.faces:  # đường chia cánh + đốm
        if f.material_index==0:
            c=f.calc_center_median()
            if abs(c.x)<.012 and c.z>.17: f.material_index=1
            for sx,sy,sr in((.13,-.02,.055),(.15,.17,.06),(.07,.27,.04)):
                if c.z>.17 and (abs(c.x)-sx)**2+(c.y-sy)**2<sr**2: f.material_index=1
    me=bpy.data.meshes.new("bug"); bm.to_mesh(me); bm.free()
    m,nt,b=_nodes("bug_shell"); oi=nt.nodes.new("ShaderNodeObjectInfo"); cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation="CONSTANT"; E=cr.color_ramp.elements
    cols=[(.70,.015,.015),(.85,.16,.01),(.05,.42,.05),(.42,.03,.48),(.02,.25,.60)]
    E[0].color=(*cols[0],1); E[1].position=.42; E[1].color=(*cols[1],1)
    for p,c in((.60,cols[2]),(.76,cols[3]),(.88,cols[4])): e=E.new(p); e.color=(*c,1)
    nt.links.new(oi.outputs["Random"],cr.inputs[0]); nt.links.new(cr.outputs[0],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=.16; b.inputs["Coat Weight"].default_value=.8
    for x in (m,mat("bug_dark",(.015,.012,.014),.28,coat=.4),mat("bug_eye",(.92,.92,.88),.12,coat=.8)): me.materials.append(x)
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
    # nút DEPLOY
    B=A.button=empty("button",loc=(0,-.15,.035)); box("btn_base",(1.7,1.35,.80),mat("btn_base",(.03,.03,.033),.4,rvar=.06),B,(0,0,.40),bev=.07)
    plane("btn_lbl",1.54,.46,img_mat("deploy",TEX/"deploy.png",.4,coat=.3),B,(0,-.678,.50)); A.ringm=mat("ring",(0,0,0),.4,emit=(1,.10,.04),es=5); obj("btn_ring",bm_mesh("ring",cyl(.58,.56,.06,(0,0,.82))),A.ringm,B)
    def dome(bm):
        cyl(.47,.47,.2,(0,0,-.1),seg=64)(bm); ell((0,0,0),(.47,.47,.13),64,24)(bm)
    A.cap=obj("btn_cap",bm_mesh("btn_cap",dome),mat("btn_red",(.78,.008,.008),.16,coat=1),B,(0,0,1.03))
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
    # bút + giấy
    for i,(c,a) in enumerate((((.85,.55,.05),25),((.05,.2,.55),40))): obj("pen",bm_mesh("pen",multi(cyl(.045,.045,1.3,rot=(0,R(90),0),seg=12),cyl(.045,.005,.14,(.72,0,0),(0,R(90),0),seg=12))),mat(f"pen{i}",c,.35),loc=(4.6+i*.1,-1.7-i*.25,.045),rot=(0,0,R(a)))
    box("notebook",(1.9,2.5,.16),mat("nb",(.10,.16,.26),.7,bump=.3),loc=(4.9,-1.7,.0),rot=(0,0,R(20)),bev=.03).location.z=-.03
    # nhân vật
    A.senior=duck("Senior",(1.0,.40,.0),True); A.junior=duck("Junior",(1.0,.56,.005),False)
    bme=bug_mesh(); A.hero=empty("HeroBug"); A.herom=obj("bug_hero",bme,(),A.hero,smooth=False); A.hero.scale=(1.25,)*3; A.bugs=[]
    for i in range(n_bugs): o=obj(f"bug{i:03d}",bme,(),smooth=False); o.rotation_mode="QUATERNION"; A.bugs.append(o)
    # thùng hàng
    X=A.box=empty("box",loc=(-1.55,-.7,0)); cm=mat("cardboard",(.43,.26,.13),.85,bump=.5,bscale=45,rvar=.05,spec=.2); w,dp,h,t=2.5,2.0,1.35,.06
    box("bf",(w,t,h),cm,X,(0,-dp/2,h/2),bev=.01); box("bb",(w,t,h),cm,X,(0,dp/2,h/2),bev=.01); box("bl",(t,dp,h),cm,X,(-w/2,0,h/2),bev=.01); box("br",(t,dp,h),cm,X,(w/2,0,h/2),bev=.01); box("bbt",(w,dp,t),cm,X,(0,0,t/2),bev=.01)
    for s in(-1,1):
        f=empty("flapx",X,(s*w/2,0,h)); f.rotation_euler=(0,R(s*38),0); box("fl",(.95,dp,.04),cm,f,(s*.475,0,0),bev=.01)
        if s>0: f=empty("flapy",X,(0,dp/2,h)); f.rotation_euler=(R(50),0,0); box("fl",(w,.9,.04),cm,f,(0,.45,0),bev=.01)
    plane("label",1.62,1.01,img_mat("label",TEX/"label.png",.6),X,(-.28,-dp/2-.036,.66),(0,R(-2.5),0)); plane("arrows",.55,.55,img_mat("arr",TEX/"arrows.png",.8,alpha=True),X,(.90,-dp/2-.036,.72))
    L=A.laptop=empty("laptop",X,(.62,.15,1.05)); L.rotation_euler=(R(-8),R(14),R(-6)); box("lap",(1.55,.07,1.05),mat("lapm",(.45,.46,.48),.3,metal=.9),L,(0,0,.1),bev=.035); plane("lapl",1.42,.88,img_mat("lapl",TEX/"laptop.png",.35),L,(0,-.037,.12))
    peanut=mat("foam",(.88,.86,.80),.8); pr=random.Random(5)
    for i in range(70): obj("foam",bpy.data.meshes.get("foam") or bm_mesh("foam",capsule(.07,.13)),peanut,X,(pr.uniform(-1.1,1.1),pr.uniform(-.85,.85),1.08+pr.uniform(-.06,.10)),(pr.uniform(0,6),pr.uniform(0,6),pr.uniform(0,6)))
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
