"""render.py <thư mục> [--pct 100] [--spp 8] [--shots 01,02] [--every N] [--frames 1,20] : render, tự bỏ qua khung đã có."""
import sys, time, pathlib, argparse, os; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent)); import bpy, animate
p=argparse.ArgumentParser(); p.add_argument("out"); p.add_argument("--pct",type=int,default=100); p.add_argument("--spp",type=int,default=8); p.add_argument("--shots",default=""); p.add_argument("--every",type=int,default=0); p.add_argument("--frames",default=""); p.add_argument("--blend",default=""); a=p.parse_args()
A,sc,shots,info=animate.setup(); out=pathlib.Path(a.out); out.mkdir(parents=True,exist_ok=True); sc.render.resolution_percentage=a.pct; sc.cycles.samples=a.spp
if a.blend: bpy.ops.wm.save_as_mainfile(filepath=a.blend,relative_remap=True,compress=True); print("SAVED",a.blend); sys.exit()
want={int(x) for x in a.frames.split(",") if x}; todo=[]
for s in info:
    if a.shots and s["name"][:2] not in a.shots.split(","): continue
    for k in range(0,s["n"],s["step"]):
        f=s["f0"]+k
        if (a.every and k%a.every) or (want and f not in want): continue
        todo.append((f,s))
t0=time.time(); n=0
for f,s in todo:
    fp=out/f"{f:05d}.png"
    if fp.exists(): continue
    sc.render.use_motion_blur=s["step"]==1; sc.camera=bpy.data.objects["CAM_"+s["name"]]; sc.frame_set(f); tmp=out/f".tmp_{f:05d}.png"; sc.render.filepath=str(tmp); bpy.ops.render.render(write_still=True); os.replace(tmp,fp); n+=1
    if n%10==0 or a.frames or a.every: print(f"FRAME {f} {s['name']} {n}/{len(todo)} avg {(time.time()-t0)/n:.2f}s",flush=True)
print("DONE",n,round(time.time()-t0),"s",flush=True)
