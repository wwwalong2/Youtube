# Lắp tủ mạng từ con số 0

Video dọc 20 giây (1080×1920, 24 khung/giây), không lời: từ tủ rack rỗng tới lúc cả hệ thống lên mạng. Hình dựng và render bằng Blender (Cycles), tiếng tổng hợp bằng numpy.

| Cảnh | Giây | Nội dung |
|---|---|---|
| 1 | 0–5 | Ray, patch panel, switch, firewall, máy chủ, UPS bay vào khớp; ốc tự siết; một máy chủ mở nắp cho thấy bên trong |
| 2 | 5–10 | Cận cảnh một đầu RJ45 vào cổng số 09, rồi 41 sợi dây nhảy cắm hàng loạt |
| 3 | 10–13 | Nút nguồn UPS sáng, đèn lên dần từ dưới lên, quạt quay |
| 4 | 13–17 | Dữ liệu đi: Internet → firewall → switch → patch panel → Wi‑Fi, camera, máy tính, điện thoại |
| 5 | 17–20 | Đóng cửa kính, đèn phòng hạ xuống |

## Dựng lại
Cần Python 3.13 với `bpy` 5.x, `numpy`, `scipy`, `pillow`, `soundfile` và `ffmpeg`.

```bash
python assets/make_textures.py                       # màn hình UPS, firewall, máy tính, điện thoại
python blender/film.py khung/ --pct 100 --spp 12     # render 480 khung 720×1280, chạy lại thì bỏ qua khung đã có
python audio/make_audio.py                           # audio/mix.wav
python post/compose.py khung/ output/video.mp4       # chỉnh màu, phóng lên 1080×1920, ghép tiếng
python blender/film.py khung/ --blend tu-mang.blend  # xuất tệp mở được bằng Blender
```

Mọi mốc thời gian nằm trong `blender/timeline.py`, hình và tiếng dùng chung nên sửa một chỗ là cả hai cùng khớp.

Phông chữ: Be Vietnam Pro, JetBrains Mono (giấy phép SIL OFL).
