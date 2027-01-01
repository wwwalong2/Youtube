"""Bản đồ chiều sâu (Depth Anything V2 small, ONNX) cho từng ảnh -> build/depth. Biến môi trường DEPTH = model.onnx"""
import os, pathlib, sys, cv2, numpy as np, onnxruntime as ort
B = pathlib.Path(__file__).parent/"build"; (B/"depth").mkdir(exist_ok=True); o = ort.SessionOptions(); o.intra_op_num_threads = int(os.environ.get("THREADS", 2)); s = ort.InferenceSession(os.environ["DEPTH"], o)
for p in sorted((B/"img").glob("*.png")):
    q = B/"depth"/p.name
    if q.exists() and q.stat().st_mtime > p.stat().st_mtime and not sys.argv[1:]: continue
    im = cv2.cvtColor(cv2.resize(cv2.imread(str(p)), (686, 392), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB).astype(np.float32)/255; x = ((im-[.485, .456, .406])/[.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32)
    d = s.run(None, {s.get_inputs()[0].name: x})[0][0]; a, b = np.percentile(d, [1, 99]); cv2.imwrite(str(q), cv2.resize(np.clip((d-a)/(b-a+1e-6), 0, 1)*255, (1024, 576)).astype(np.uint8)); print(p.stem)
