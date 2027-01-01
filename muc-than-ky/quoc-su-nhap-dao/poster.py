"""Ảnh thiết kế trưởng thôn (gốc): cắt phần pháp tướng vàng kim 16:9, nâng nét -> build/img/poster.png.   POSTER=ảnh SR=model.onnx"""
import os, pathlib, cv2, numpy as np, onnxruntime as ort
p = cv2.imread(os.environ["POSTER"])[4:237, :414]; o = ort.SessionOptions(); o.intra_op_num_threads = 2; s = ort.InferenceSession(os.environ["SR"], o); n = s.get_inputs()[0].name
x = p[..., ::-1].astype(np.float32)/255; h, w = x.shape[:2]; out = np.zeros((h*4, w*4, 3), np.float32); wt = np.zeros((h*4, w*4, 1), np.float32); r = np.minimum(np.arange(1, 513), np.arange(512, 0, -1)).clip(0, 64)/64; k = (np.outer(r, r)+1e-3)[..., None].astype(np.float32)
for y in np.linspace(0, h-128, 3).astype(int):
    for a in np.linspace(0, w-128, 5).astype(int): out[y*4:y*4+512, a*4:a*4+512] += s.run(None, {n: x[y:y+128, a:a+128].transpose(2, 0, 1)[None].copy()})[0][0].transpose(1, 2, 0)*k; wt[y*4:y*4+512, a*4:a*4+512] += k
cv2.imwrite(str(pathlib.Path(__file__).parent/"build/img/poster.png"), np.clip(out/wt*255, 0, 255).astype(np.uint8)[..., ::-1])
