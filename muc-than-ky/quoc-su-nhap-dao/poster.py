"""Ảnh thiết kế trưởng thôn (gốc): cắt 2 khung 16:9 rồi nâng nét -> build/img/poster.png (pháp tướng), poster_xe.png (ông ngồi xe gỗ).   POSTER=ảnh SR=model.onnx"""
import os, pathlib, cv2, numpy as np, openvino as ov
P = cv2.imread(os.environ["POSTER"]); core = ov.Core(); m = core.read_model(os.environ["SR"]); m.reshape([1, 3, 233+16, 414+16]); r = core.compile_model(m, "CPU").create_infer_request()
for n, y in dict(poster=4, poster_xe=322).items():
    x = cv2.copyMakeBorder(P[y:y+233, :414], 8, 8, 8, 8, cv2.BORDER_REFLECT_101)[..., ::-1].transpose(2, 0, 1)[None].astype(np.float32)/255
    o = r.infer([x])[0][0][:, 32:-32, 32:-32].transpose(1, 2, 0)[..., ::-1]; cv2.imwrite(str(pathlib.Path(__file__).parent/f"build/img/{n}.png"), np.clip(o*255, 0, 255).astype(np.uint8))
