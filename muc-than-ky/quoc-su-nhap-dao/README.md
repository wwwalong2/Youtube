# Quốc Sư Nhập Đạo – Mục Thần Ký (phim ngắn người hâm mộ)

Bản phim hoàn chỉnh `quoc-su-nhap-dao.mp4` (1080p, 3 phút 22 giây) không đưa lên repo vì có trích hình gốc và repo đang công khai; `thumbnail.jpg` là ảnh bìa, `youtube.md` là tiêu đề, mô tả và thẻ.

## Sửa và dựng lại

| Muốn đổi | Sửa file | Chạy lại |
|---|---|---|
| Lời thoại, khoảng nghỉ | `script.json` | `tts.py` → `music.py` → `render.py` |
| Giọng đọc | `VOICES` trong `tts.py` | `tts.py` → `music.py` → `render.py` |
| Nhạc, tiếng động | `music.py` | `music.py` → `render.py --mux 12` |
| Cảnh gốc | bảng `C` trong `clips.py` (giây bắt đầu, kết thúc) | `clips.py <tên>` → `render.py` |
| Một cảnh vẽ bổ sung | `mkprompts.py` | `mkprompts.py` → `imggen.py enc <tên>` → `imggen.py gen <tên>` → `depth.py` → `render.py` |
| Máy quay, hiệu ứng, chữ | `render.py` | `render.py` (xem thử: `render.py --still 78`) |

Cần: `pip install edge-tts openvino tokenizers==0.22.1 onnxruntime opencv-python-headless scipy soundfile pillow` và `ffmpeg`.
Model: `OpenVINO/FLUX.2-klein-4B-int8-ov` (Apache 2.0, biến `KLEIN`) và `onnx-community/depth-anything-v2-small` (biến `DEPTH` trỏ tới `model.onnx`).
Cảnh gốc: `clips.py` cần các biến `SRC_T` (trailer), `SRC_A` (clip trưởng thôn), `SRC_B` (clip thời trẻ) và `SR` (`TheGuy444/Real-ESRGAN-ONNX`, file `onnx/model.onnx`); `poster.py` cần `POSTER` (ảnh thiết kế trưởng thôn). Video và ảnh gốc không nằm trong repo. `fixhands.py` xóa đôi giày trong ảnh `chief_float` (bản vẽ để ở `build/orig`).
Vẽ ảnh bằng CPU 4 nhân mất khoảng 2,5 phút mỗi ảnh. `music.py` đọc `build/timeline.json` nên phải chạy sau `tts.py`.
