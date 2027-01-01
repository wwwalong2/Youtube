"""Trích cảnh gốc từ 3 video -> cắt khung, xóa phụ đề cũ -> nâng nét -> build/clip/<tên>/0000.jpg (1920x1080, 30 khung/giây)
  SRC_T=trailer.mp4 SRC_A=truong-thon.mp4 SRC_B=thoi-tre.mp4 SR=model.onnx python clips.py [tên...]"""
import os, pathlib, subprocess, sys, time, cv2, numpy as np
B = pathlib.Path(__file__).parent/"build"; FPS = 30; T, O, Y = (0, 350, 576, 324), (0, 0, 845, 475), (25, 364, 526, 296)     # khung cắt: trailer, trưởng thôn (né phụ đề + dấu mép phải), thời trẻ
up = lambda y: (0, y, 845, 475)
C = dict(                                                                          # tên = (nguồn, giây đầu, giây cuối, khung cắt)
    rain=("T", 47.6, 48.68, T), face=("T", 57.3, 58.1, T), chief=("T", 44.95, 46.42, T), fort=("T", 4.9, 6.95, T), army=("T", 11.1, 14.05, T), moon=("T", 40.45, 41.6, T),
    bridge=("T", 48.75, 50.22, T), ring=("T", 55.3, 56.25, T), ring2=("T", 56.3, 57.04, T), god=("T", 50.33, 51.9, T),
    look=("A", .1, 5.06, O), beam=("A", 5.14, 6.3, O), ink_a=("A", 6.8, 9.3, O), ink_b=("A", 9.9, 13.5, O), ink_c=("A", 13.7, 19.4, O), back=("A", 19.97, 20.6, O),
    arm=("A", 20.75, 23.66, up(40)), stand=("A", 24.3, 27.53, up(60)), float=("A", 27.67, 28.95, up(90)), blade=("A", 28.97, 31.16, up(30)), vortex=("A", 31.7, 32.55, up(50)), light=("A", 32.7, 33.93, up(30)), tip=("A", 34.05, 35.3, up(20)),
    worlds=("A", 35.62, 37.8, up(30)), giant=("A", 37.95, 41.7, up(60)),
    y_sea=("B", 33.95, 36.55, Y), y_face=("B", 38.72, 40.95, Y), y_walk=("B", 54.15, 56.72, Y), y_eyes=("B", 56.85, 57.82, Y))
def frames(src, a, b, box, k=1):
    x, y, w, h = box; raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-to", str(b), "-i", os.environ["SRC_"+src], "-vf", f"fps={FPS},crop={w}:{h}:{x}:{y}:exact=1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)[::k]
def clean(fr, src, a):
    if src == "T":                                                                 # phụ đề Trung: chữ trắng đứng yên qua nhiều khung
        m = cv2.dilate(((fr[:, 278:308, 130:446].min(-1) > 188).mean(0) > .55).astype(np.uint8), np.ones((5, 5)))
        for f in fr:
            f = f.copy(); mm = np.zeros(f.shape[:2], np.uint8); mm[278:308, 130:446] = cv2.dilate(((f[278:308, 130:446].min(-1) > 175) & (m > 0)).astype(np.uint8), np.ones((5, 5)))*255
            yield cv2.inpaint(f, mm, 4, cv2.INPAINT_TELEA) if mm.any() else f
    elif src == "A" and a < 5.1:                                                   # dấu góc trái trên nền trời
        mm = np.zeros(fr.shape[1:3], np.uint8); mm[4:102, 4:136] = 255
        for f in fr: g = cv2.inpaint(f, mm, 5, cv2.INPAINT_TELEA); z = cv2.GaussianBlur(mm.astype(np.float32)/255, (0, 0), 3)[..., None]; yield (f*(1-z)+cv2.GaussianBlur(g, (0, 0), 4)*z).astype(np.uint8)
    else: yield from fr
if __name__ == "__main__":
    import openvino as ov
    core = ov.Core(); nets = {}
    def sr(f):
        h, w = f.shape[:2]
        if w > 704: f = cv2.resize(f, (704, 396), interpolation=cv2.INTER_AREA); h, w = 396, 704
        if (h, w) not in nets: m = core.read_model(os.environ["SR"]); m.reshape([1, 3, h+16, w+16]); nets[h, w] = core.compile_model(m, "CPU", {"INFERENCE_NUM_THREADS": os.environ.get("THREADS", "4")}).create_infer_request()
        x = cv2.copyMakeBorder(f, 8, 8, 8, 8, cv2.BORDER_REFLECT_101)[..., ::-1].transpose(2, 0, 1)[None].astype(np.float32)/255; o = nets[h, w].infer([x])[0][0][:, 32:-32, 32:-32].transpose(1, 2, 0)[..., ::-1]
        return np.clip(cv2.resize(o, (1920, 1080), interpolation=cv2.INTER_AREA)*255, 0, 255).astype(np.uint8)
    for n in sys.argv[1:] or C:
        src, a, b, box = C[n]; d = B/"clip"/n; d.mkdir(parents=True, exist_ok=True); t0 = time.time(); fr = frames(src, a, b, box)
        for i, f in enumerate(clean(fr, src, a)):
            q = d/f"{i:04d}.jpg"
            if not q.exists(): cv2.imwrite(str(q), sr(f), [1, 93])
        print(n, len(fr), round(time.time()-t0, 1), flush=True)
