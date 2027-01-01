import sys, time, bpy; sys.path.insert(0,__file__.rsplit("/",1)[0]); import scene as S
from mathutils import Vector
A=S.build(); sc=bpy.context.scene
A.senior.root.location=(2.05,.35,.0); A.junior.root.location=(-2.0,.15,.03); A.junior.root.scale=(.74,)*3; A.senior.root.rotation_euler.z=S.R(-28); A.junior.root.rotation_euler.z=S.R(30)
A.senior.shades.scale=(0,0,0); A.clk[0].hide_render=True
for l in A.senior.lids: l.rotation_euler.x=S.R(-22)
for l in A.junior.lids: l.rotation_euler.x=S.R(-75)
A.junior.jaw.rotation_euler.x=S.R(22)
for i,b in enumerate(A.bugs): b.location=(-3.6+.55*(i%5),-3+.0*i,0) if i<5 else (0,0,-50)
A.hero.location=(.4,2.45,4.56)
for c in [A.box]: c.location.z=-20
c=bpy.data.cameras.new("c"); o=bpy.data.objects.new("c",c); sc.collection.objects.link(o); sc.camera=o
views={"wide":((.3,-10.5,3.3),(0,.6,1.75),38,9),"duo":((0,-6.6,1.9),(0,.3,1.15),46,7),"jr":((-2.7,-3.9,1.25),(-1.95,-.2,.95),60,5),"sr":((1.7,-4.2,1.6),(2.1,-.2,1.2),62,5)}
sc.render.engine="CYCLES"; cy=sc.cycles; cy.device="CPU"; cy.samples=int(sys.argv[3]) if len(sys.argv)>3 else 24; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.05; cy.use_denoising=True; cy.denoiser="OPENIMAGEDENOISE"; cy.denoising_quality="BALANCED"
cy.max_bounces=4; cy.diffuse_bounces=2; cy.glossy_bounces=2; cy.transmission_bounces=2; cy.sample_clamp_indirect=4; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.use_fast_gi=False
sc.render.use_persistent_data=True; sc.render.resolution_x,sc.render.resolution_y=1280,720; sc.render.resolution_percentage=int(sys.argv[4]) if len(sys.argv)>4 else 100
sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Punchy"; sc.view_settings.exposure=.2
for v in sys.argv[1].split(","):
    l,t,f,fs=views[v]; o.location=l; o.rotation_euler=(Vector(t)-Vector(l)).to_track_quat("-Z","Y").to_euler(); c.lens=f; c.dof.use_dof=True; c.dof.focus_distance=(Vector(t)-Vector(l)).length; c.dof.aperture_fstop=fs*.02*10/2.8*.35
    sc.render.filepath=f"{sys.argv[2]}/{v}.png"; t0=time.time(); bpy.ops.render.render(write_still=True); print("TIME",v,round(time.time()-t0,1))



if len(sys.argv)>5:
    import json; kw=json.loads(sys.argv[5])
    for a,v in kw.items(): setattr(sc.render if a=="use_motion_blur" else cy,a,v)
    for i in range(3):
        A.junior.head.rotation_euler.z=.1*i; A.junior.root.location.z=.05*i; sc.render.filepath=f"{sys.argv[2]}/b_{sys.argv[6]}.png"
        t0=time.time(); bpy.ops.render.render(write_still=True); print("BENCH",sys.argv[6],i,round(time.time()-t0,2))
