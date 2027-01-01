"""Mô phỏng vật lý 127 con gói tin rơi xuống bàn (Blender rigid body) -> assets/bugs.npz"""
import bpy, bmesh, math, random, pathlib, numpy as np
ROOT=pathlib.Path(__file__).resolve().parent.parent; N,FR=127,150
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=24; sc.frame_end=FR; sc.gravity=(0,0,-42)
bpy.ops.rigidbody.world_add(); rw=sc.rigidbody_world; rw.substeps_per_frame=14; rw.solver_iterations=20; rw.point_cache.frame_end=FR
def add(name,loc,r,kind,shape,rot=(0,0,0),ico=True,mass=1):
    bm=bmesh.new(); (bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1) if ico else bmesh.ops.create_cube(bm,size=2))
    for v in bm.verts: v.co=(v.co.x*r[0],v.co.y*r[1],v.co.z*r[2])
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=rot
    bpy.context.view_layer.objects.active=o; bpy.ops.rigidbody.object_add(type=kind); b=o.rigid_body; b.collision_shape=shape; b.friction=.75; b.restitution=.28; b.collision_margin=.01; b.use_margin=True; b.mass=mass; return o
P="PASSIVE"
add("desk",(0,.4,-1),(10,4.75,1),P,"BOX",ico=False); add("front",(0,-5.6,1),(10,.3,6),P,"BOX",ico=False); add("kb",(0,-2.45,.2),(2.3,.86,.25),P,"BOX",ico=False); add("sw",(0,-.15,.62),(1.08,.68,.62),P,"BOX",ico=False); add("rt",(0,-.10,1.36),(.76,.42,.14),P,"BOX",ico=False)
add("mon",(0,2.5,2.7),(3.15,.13,1.85),P,"BOX",ico=False); add("foot",(0,2.65,.04),(1.15,.7,.06),P,"BOX",ico=False); add("clock",(-4.05,1.35,.46),(.95,.3,.46),P,"BOX",(0,0,math.radians(16)),False); add("mug",(4.05,.55,.55),(.5,.5,.58),P,"BOX",ico=False)
for x,y,s in((2.3,.30,1),(-2.3,-.3,.74)):
    add("db",(x,y,.5*s),(.72*s,.88*s,.52*s),P,"CONVEX_HULL"); add("dn",(x,y-.25*s,1.35*s),(.52*s,.52*s,.56*s),P,"CONVEX_HULL")
rng=random.Random(11); CELL=[(-4.75+.68*a+rng.uniform(-.03,.03),-4.0+.69*b,7+1.05*((a+b)%2)) for a in range(15) for b in range(9)]; rng.shuffle(CELL); B=[]; T=[]
for i in range(N):
    u=i/(N-1); t=.10+3.75*u**.72; T.append(round(t*24)); o=add(f"b{i}",CELL[i],(.25,.23,.20),"ACTIVE","BOX",[rng.uniform(-3,3) for _ in range(3)],ico=False,mass=.4)
    b=o.rigid_body; b.angular_damping=.35; b.linear_damping=.05; b.use_deactivation=False; b.kinematic=True; b.keyframe_insert("kinematic",frame=1); b.keyframe_insert("kinematic",frame=max(2,T[-1]-1)); b.kinematic=False; b.keyframe_insert("kinematic",frame=max(3,T[-1])); B.append(o)
out=np.zeros((FR,N,7),"f4")
for f in range(1,FR+1):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
    for i,o in enumerate(B):
        m=o.evaluated_get(dg).matrix_world; q=m.to_quaternion(); l=m.to_translation()
        if f<T[i]: l.z=-40
        # tâm hình học của gói tin cao hơn gốc ~0.17
        off=q@__import__("mathutils").Vector((0,0,-.285)); out[f-1,i]=(*(l+off),*q)
np.savez_compressed(ROOT/"assets/bugs.npz",t=out); z=out[-1]; print("SIM settled on desk:",int(((z[:,2]>-.5)).sum()),"/",N,"z max",z[:,2].max().round(2),"xrange",z[:,0].min().round(1),z[:,0].max().round(1),"flung",int((abs(z[:,0])>10).sum()),"last move(on desk)",np.abs(out[-1]-out[-5])[z[:,2]>-.5][:,:3].max().round(3))
