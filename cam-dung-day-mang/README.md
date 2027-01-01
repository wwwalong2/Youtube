# Cấm đụng vào dây mạng! (hoạt hình câm 3D, khoảng 65 giây)

Hai chú vịt cao su trực mạng công ty. Fresher cắm một sợi dây thừa vào cùng một switch, tạo loop, và bão gói tin ập tới.
Không lời thoại: kể bằng diễn xuất, đồ vật trong cảnh, nhạc và hiệu ứng.

## Cấu trúc
| Đường dẫn | Nội dung |
|---|---|
| `blender/story.py` | Kịch bản: 19 cảnh, khoá chuyển động, góc máy, mốc hiệu ứng âm thanh |
| `blender/scene.py` | Mô hình, vật liệu, ánh sáng (dựng bằng code trong Blender) |
| `blender/animate.py` | Nối kịch bản vào cảnh, tạo keyframe và camera |
| `blender/sim.py` | Mô phỏng vật lý 127 gói tin rơi |
| `blender/screens.py` | Nội dung màn hình máy tính |
| `audio/make_audio.py` | Nhạc và hiệu ứng, tổng hợp hoàn toàn bằng code |
| `post/compose.py` | Chỉnh màu, tên phim, thẻ kết, ghép âm thanh |

## Dựng lại (Python 3.13)
```
pip install bpy==5.3.1 numpy scipy pillow soundfile
python assets/make_textures.py
python blender/sim.py
python blender/screens.py
python audio/make_audio.py
python blender/render.py frames            # dừng giữa chừng được, chạy lại sẽ làm tiếp
python post/compose.py frames output/phim.mp4
```
Render nháp nhanh: `python blender/render.py nhap --pct 40 --spp 4`.
Xuất file để mở bằng Blender 5.3: `python blender/render.py . --blend output/phim.blend`.

Font: Be Vietnam Pro, Bangers, Patrick Hand, JetBrains Mono (giấy phép SIL OFL 1.1, lấy từ Google Fonts).
