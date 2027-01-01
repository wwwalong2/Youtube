"""Trích các đoạn trailer gốc -> xóa phụ đề tiếng Trung -> nâng nét 2x -> build/clip/<tên>/0000.jpg
  TRAILER=trailer.mp4 SR=model.onnx python clips.py [tên...]      (phụ đề Việt của phim sẽ nằm đúng chỗ đó)"""
import os, pathlib, subprocess, sys, time, cv2, numpy as np, onnxruntime as ort
B = pathlib.Path(__file__).parent/"build"; W, H = 576, 324
C = dict(fort=(4.9, 6.95), army=(11.1, 14.05), blade=(39.0, 39.72), charge=(39.8, 40.38), moon=(40.45, 41.6), archer=(41.65, 44.15), chief=(44.95, 46.42), ink=(46.55, 47.54), rain=(47.6, 48.68), bridge=(48.75, 50.22), god=(50.33, 51.9), ring=(55.3, 56.25), ring2=(56.3, 57.04), face=(57.3, 58.1))
SLOW = {"fort", "army", "chief", "god", "ring", "ring2", "face"}                       # cảnh động chậm: lấy 15 khung/giây, khi dựng nội suy bằng optical flow
fps = lambda n: 15 if n in SLOW else 30
if __name__ == "__main__":
    o = ort.SessionOptions(); o.intra_op_num_threads = int(os.environ.get("THREADS", 4)); s = ort.InferenceSession(os.environ["SR"], o); inp = s.get_inputs()[0].name
    def sr(f):                                                 # ô 128x128 chồng mép 16 px, ra 4x rồi thu về 1152x648
        x = cv2.copyMakeBorder(f, 8, 8, 8, 8, cv2.BORDER_REFLECT_101)[..., ::-1].astype(np.float32)/255; h, w = x.shape[:2]; out = np.zeros((h*4, w*4, 3), np.float32); wt = np.zeros((h*4, w*4, 1), np.float32)
        r = np.minimum(np.arange(1, 513), np.arange(512, 0, -1)).clip(0, 64)/64; k = np.outer(r, r)[..., None].astype(np.float32)
        ys = np.unique(np.linspace(0, h-128, 4).astype(int)); xs = np.unique(np.linspace(0, w-128, 6).astype(int))
        for y in ys:
            for a in xs: p = s.run(None, {inp: x[y:y+128, a:a+128].transpose(2, 0, 1)[None].copy()})[0][0].transpose(1, 2, 0); out[y*4:y*4+512, a*4:a*4+512] += p*k; wt[y*4:y*4+512, a*4:a*4+512] += k
        out = (out/np.maximum(wt, 1e-6))[32:-32, 32:-32]; return np.clip(cv2.resize(out, (1152, 648), interpolation=cv2.INTER_AREA)*255, 0, 255).astype(np.uint8)[..., ::-1]
    for n in sys.argv[1:] or C:
        d = B/"clip"/n; d.mkdir(parents=True, exist_ok=True); a, b = C[n]; t0 = time.time()
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-to", str(b), "-i", os.environ["TRAILER"], "-vf", f"crop={W}:{H}:0:350,fps={fps(n)}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
        fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
        band = fr[:, 278:308, 130:446].min(-1).astype(np.float32); m = ((band > 188).mean(0) > .55).astype(np.uint8)          # chữ đứng yên, trắng, qua nhiều khung
        for i, f in enumerate(fr):
            q = d/f"{i:04d}.jpg"
            if q.exists(): continue
            f = f.copy(); mm = np.zeros((H, W), np.uint8); mi = ((f[278:308, 130:446].min(-1) > 175) & (cv2.dilate(m, np.ones((5, 5))) > 0)).astype(np.uint8); mm[278:308, 130:446] = cv2.dilate(mi, np.ones((5, 5)))*255
            if mm.any(): f = cv2.inpaint(f, mm, 4, cv2.INPAINT_TELEA)
            cv2.imwrite(str(q), sr(f), [1, 95])
        print(n, len(fr), round(time.time()-t0, 1), flush=True)
