"""Sửa tay ảnh 'chief_float': xóa đôi giày lộ dưới gầm xe bằng nền bụi ngay giữa hai chiếc (nguồn: build/orig -> build/img)."""
import cv2, numpy as np, pathlib
B = pathlib.Path(__file__).parent/"build"; im = cv2.imread(str(B/"orig/chief_float.png")).astype(np.float32); src = im[431:480, 500:548].copy()
for x0, x1 in ((438, 500), (546, 608)):
    m = np.zeros(im.shape[:2], np.float32); m[431:478, x0+4:x1-4] = 1; m = cv2.GaussianBlur(m, (0, 0), 2.2); m[:431] = 0; m = m[431:480, x0:x1, None]
    p = cv2.resize(src[:, ::-1], (x1-x0, 49), interpolation=cv2.INTER_CUBIC); im[431:480, x0:x1] = im[431:480, x0:x1]*(1-m)+p*m
cv2.imwrite(str(B/"img/chief_float.png"), im.clip(0, 255).astype(np.uint8))
