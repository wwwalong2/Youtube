"""Nối story.py vào cảnh Blender: bake mọi kênh thành keyframe, 1 camera + marker cho từng cảnh."""
import bpy, math, random, sys, pathlib, numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent)); import scene as SC, story
from mathutils import Vector
R=math.radians; ROOT=SC.ROOT
def bake(ob,path,idx,vals,act={}):
    """vals: {frame: (giá trị, 'LINEAR'|'CONSTANT')}"""
    if ob.animation_data is None: ob.animation_data_create()
    if ob.animation_data.action is None: ob.animation_data.action=bpy.data.actions.new(ob.name+"_act")
    a=ob.animation_data.action; fc=a.fcurve_ensure_for_datablock(ob,path,index=idx)
    fr=sorted(vals); V=[vals[f][0] for f in fr]; keep=[i for i in range(len(fr)) if i==0 or i==len(fr)-1 or not(abs(V[i]-V[i-1])<1e-6 and abs(V[i]-V[i+1])<1e-6)]
    fc.keyframe_points.add(len(keep)); co=[]; 
    for i in keep: co+= [fr[i],V[i]]
    fc.keyframe_points.foreach_set("co",co)
    for p,i in zip(fc.keyframe_points,keep): p.interpolation=vals[fr[i]][1]
    fc.update()
def setup(n_screen=None):
    shots,N=story.build(); A=SC.build(ROOT/"assets/screen.mp4",N); sc=bpy.context.scene; sc.render.fps=24; sc.frame_start=1; sc.frame_end=N
    # phụ kiện
    bang=SC.text("bang","!","Bangers-Regular.ttf",1.25,SC.mat("bang",(.95,.03,.02),.25,coat=1,emit=(1,.03,.01),es=.6),A.junior.root,(.1,-.1,2.95),(R(90),0,0),.09); bang.data.bevel_depth=.02
    b0=bpy.data.objects.new("bug_solo",A.herom.data); sc.collection.objects.link(b0)
    A.junior.root.scale=(.74,)*3; rn=random.Random(9); conf=[]; pal=[(.9,.05,.05),(.95,.55,.03),(.05,.35,.9),(.45,.08,.8),(.08,.6,.15)]; cm=[SC.mat(f"conf{i}",c,.4) for i,c in enumerate(pal)]
    for i in range(70):
        me=bpy.data.meshes.new("cf"); w,h=rn.uniform(.035,.06),rn.uniform(.06,.1); me.from_pydata([(-w,-h,0),(w,-h,.015),(w,h,0),(-w,h,.015)],[],[(0,1,2,3)]); o=SC.obj(f"conf{i:02d}",me,cm[i%5]); conf.append((o,rn.uniform(-3.2,3.2),rn.uniform(-2.2,1.6),rn.uniform(0,1.3),rn.uniform(1.5,2.3),rn.uniform(0,6),rn.uniform(-9,9)))
    bugs=np.load(ROOT/"assets/bugs.npz")["t"]; T={}
    def put(ob,path,idx,f,v,ip): T.setdefault((ob.name,path,idx),(ob,path,idx,{}))[3][f]=(float(v),ip)
    wtree=sc.world.node_tree; info=[]
    for si,s in enumerate(shots):
        cam=bpy.data.cameras.new(s.name); co=bpy.data.objects.new("CAM_"+s.name,cam); sc.collection.objects.link(co); cam.dof.use_dof=True; cam.sensor_width=36
        mk=sc.timeline_markers.new(s.name,frame=s.f0); mk.camera=co; cdat=[]
        br=random.Random(si*7+1); blink={}
        for d in("J","S"): blink[d]=[] if d in s.noblink else [q for q in [br.uniform(.5,1.6)+k*br.uniform(2.1,3.0) for k in range(3)] if q<s.dur-.25]
        prev_sim=None
        for k in range(s.n):
            if s.step==2 and k%2 and k!=s.n-1: continue
            f=s.f0+k; t=(k//s.step*s.step)/24; v=lambda w,c:s.val(w,c,t); ip="CONSTANT" if (s.step==2 or k==s.n-1) else "LINEAR"
            P=lambda o,p,i,val:put(o,p,i,f,val,ip)
            for key,d in(("J",A.junior),("S",A.senior)):
                g=lambda c:v(key,c)
                for i,c in enumerate("xyz"): P(d.root,"location",i,g(c))
                P(d.root,"rotation_euler",0,R(g("rx"))); P(d.root,"rotation_euler",2,R(g("rz"))); q=max(.3,g("sq"))
                for i in(0,1): P(d.body,"scale",i,q**-.5)
                P(d.body,"scale",2,q)
                for i,c in enumerate(("hx","hy","hz")): P(d.head,"rotation_euler",i,R(g(c)))
                P(d.jaw,"rotation_euler",0,R(max(0,g("jaw")))); lid=g("lid")
                for b in blink[key]:
                    if b<=t<b+.17: lid=55 if b+.03<=t<b+.13 else (lid+55)/2
                for j,sg in enumerate((-1,1)):
                    P(d.lids[j],"rotation_euler",0,R(lid)); P(d.eyes[j],"rotation_euler",0,R(g("gz"))); P(d.eyes[j],"rotation_euler",2,R(g("gx"))); P(d.eyes[j],"scale",1,max(1,math.sqrt(max(0,1-(g("pup")*.4305)**2))/.9026)); P(d.eyes[j],"scale",0,g("pup")); P(d.eyes[j],"scale",2,g("pup"))
                    P(d.brows[j],"location",2,d.brows[j]["z0"]+g("brow") if "z0" in d.brows[j] else d.brows[j].location.z+g("brow")); P(d.brows[j],"location",1,d.brows[j].location.y+1.5*max(0,g("brow"))*(key=="S")); P(d.brows[j],"rotation_euler",1,R(-sg*g("browr")))
                    w=g("wl" if sg<0 else "wr"); P(d.wings[j],"rotation_euler",0,R(g("wp")+.45*w)); P(d.wings[j],"rotation_euler",2,R(-sg*w))
            P(A.junior.prop,"rotation_euler",2,R(s.val("J","prop",t)))
            for i in(0,1): P(A.clk[i],"hide_render",-1,0 if (v("world","clk")>=.5)==(i==1) else 1)
            z=v("btn","show"); P(A.button,"location",2,.035 if z>.5 else -40); P(A.cap,"location",2,1.03+v("btn","z"))
            P(A.phone,"location",0,-3.3+v("phone","x")); P(A.phone,"rotation_euler",2,R(14+v("phone","rz"))); bx=v("box","show")>.5; P(A.box,"location",2,0 if bx else -40); P(A.kb,"location",2,.035 if not bx else -40)
            hs=v("hero","show")>.5
            for i,c in enumerate("xyz"): P(A.hero,"location",i,v("hero",c) if hs else -40)
            for i,c in enumerate(("rx","ry","rz")): P(A.hero,"rotation_euler",i,R(v("hero",c)))
            P(A.senior.shades,"location",2,.46+v("shade","z") if v("shade","show")>.5 else -40); P(A.senior.glasses,"scale",0,1)
            for i in range(3): P(bang,"scale",i,max(0,v("bang","sc")))
            on=v("b0","on")>.5; P(b0,"location",0,v("b0","x")); P(b0,"location",1,v("b0","y")); P(b0,"location",2,v("b0","z") if on else -40); P(b0,"rotation_euler",0,R(v("b0","rx"))); P(b0,"rotation_euler",2,R(v("b0","rz")))
            ct=v("conf","t")
            for o,cx,cy,dl,sp,a,w in conf:
                q=ct-dl if ct>=0 else -1; z=5.2-sp*q if q>=0 else -40; fl=z<.06 and q>=0
                if s.name[:2] not in("08",): z=-40; q=0
                P(o,"location",0,cx+.25*math.sin(a+q*3)); P(o,"location",1,cy); P(o,"location",2,max(.06,z) if z>-39 else -40); qq=min(q,(5.14)/sp)
                P(o,"rotation_euler",0,a+w*qq); P(o,"rotation_euler",1,a*2+w*.6*qq)
            st=v("sim","t"); idx=-1 if st<0 else min(len(bugs)-1,int(round(st*24)))
            for i,o in enumerate(A.bugs):
                if idx<0: P(o,"location",2,-40); continue
                b=bugs[idx,i]; lx,ly,lz=b[:3]
                if s.name[:2]=="14" and (lx+3.28)**2/1.0+(ly+1.3)**2/1.7<1: lz=-40
                P(o,"location",0,lx); P(o,"location",1,ly); P(o,"location",2,lz)
                for j in range(4): P(o,"rotation_quaternion",j,b[3+j])
            for n,l in(("key",A.key),("sun",A.sun),("alarm",A.alarm),("mon",A.mon)): P(l.data,"energy",-1,v("world",n))
            for i,c in enumerate(("monr","mong","monb")): P(A.mon.data,"color",i,v("world",c))
            put(wtree,'nodes["Background"].inputs[1].default_value',-1,f,v("world","amb"),ip)
            sh=v("cam","shake"); cr=random.Random(f); L=Vector([v("cam",c)+cr.uniform(-sh,sh) for c in "xyz"]); G=Vector([v("cam","t"+c) for c in "xyz"]); e=(G-L).to_track_quat("-Z","Y").to_euler()
            for i in range(3): P(co,"location",i,L[i]); P(co,"rotation_euler",i,e[i])
            P(cam,"lens",-1,v("cam","lens")); P(cam,"dof.focus_distance",-1,(G-L).length if s.name[:2] not in("08","11") else (Vector((0,-.6,1.3))-L).length); P(cam,"dof.aperture_fstop",-1,v("cam","f")*.025)
        info.append(dict(name=s.name,f0=s.f0,n=s.n,step=s.step))
    for ob,path,idx,vals in T.values(): bake(ob,path,idx,vals) if idx>=0 else bake(ob,path,0,vals)
    sc.render.engine="CYCLES"; cy=sc.cycles; cy.device="CPU"; cy.samples=8; cy.use_adaptive_sampling=False; cy.use_denoising=True; cy.denoiser="OPENIMAGEDENOISE"; cy.denoising_quality="BALANCED"; cy.denoising_prefilter="FAST"
    cy.max_bounces=3; cy.diffuse_bounces=1; cy.glossy_bounces=2; cy.transmission_bounces=1; cy.sample_clamp_indirect=3; cy.sample_clamp_direct=12; cy.caustics_reflective=cy.caustics_refractive=False; cy.use_fast_gi=True; cy.ao_bounces_render=1; cy.use_light_tree=False; cy.use_animated_seed=False; cy.seed=3
    sc.render.use_persistent_data=True; sc.render.resolution_x,sc.render.resolution_y=1280,720; sc.render.motion_blur_shutter=.45; sc.render.motion_blur_position="START"
    sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Punchy"; sc.view_settings.exposure=.55; sc.render.image_settings.file_format="PNG"; sc.render.image_settings.compression=30
    return A,sc,shots,info
