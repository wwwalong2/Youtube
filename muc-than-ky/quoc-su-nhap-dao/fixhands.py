"""Trưởng thôn không có tay chân thật: đổi vùng da ở bàn tay thành nguyên khí xanh. hands.json: {ảnh: [đa giác [[x,y],...], ...]} (px trên ảnh gốc)"""
import json, pathlib, cv2, numpy as np
R = pathlib.Path(__file__).parent; B = R/"build"; (B/"orig").mkdir(exist_ok=True)
for k, boxes in json.loads((R/"hands.json").read_text()).items():
    o = B/"orig"/f"{k}.png"; src = B/"img"/f"{k}.png"
    if not src.exists(): continue
    if not o.exists(): o.write_bytes(src.read_bytes())
    f = cv2.imread(str(o)).astype(np.float32)/255; h, w = f.shape[:2]; m = np.zeros((h*4, w*4), np.uint8)
    for p in boxes: cv2.fillPoly(m, [(cv2.approxPolyDP(np.array(p, np.float32), 0, True)*4).astype(np.int32)], 255, cv2.LINE_AA)
    m = cv2.GaussianBlur(cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)/255, (0, 0), 1.1)[..., None]
    L = cv2.GaussianBlur(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (0, 0), .6); v = L[m[..., 0] > .6]; L = np.clip((L-np.percentile(v, 4))/(np.ptp(np.percentile(v, [4, 96]))+1e-4), 0, 1).astype(np.float32)
    rim = np.clip(1-np.abs(m[..., 0]-.5)*2.4, 0, 1); e = np.clip(-cv2.Laplacian(cv2.GaussianBlur(L, (0, 0), 1), cv2.CV_32F, ksize=3)*1.6, 0, 1)*m[..., 0]
    teal = np.array([.62, .66, .10], np.float32); cy = teal*(.55+.65*L[..., None])+f*.18+np.array([.95, 1, .62], np.float32)*(.55*e+.75*rim)[..., None]
    out = f*(1-m)+cy*m; out += cv2.GaussianBlur(m, (0, 0), 7)[..., None]*np.array([.42, .38, .05], np.float32)*.5
    cv2.imwrite(str(src), np.clip(out*255, 0, 255).astype(np.uint8)); print(k, "ok")
