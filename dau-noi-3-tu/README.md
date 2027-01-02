# Đấu nối 3 tủ: điện ELV, rack nhánh, Access Control

Video dọc 1080×1920, 24 khung/giây, 36,5 giây. Hoạt hình 3D không lời: chỉ có tiếng cơ khí và phụ đề ngắn.
Nội dung lấy từ [`../lap-tu-mang/DAU-NOI-3-TU.md`](../lap-tu-mang/DAU-NOI-3-TU.md); phong cách theo bản mẫu [`../lap-tu-mang`](../lap-tu-mang).

| Cảnh | Giây | Nội dung |
|---|---|---|
| a | 0–3,5 | Ba tủ bật cửa |
| b1–b3 | 3,5–11,5 | Tủ điện: gắn thiết bị lên ray DIN, đấu L/N/PE, siết cos, đóng điện |
| c1–c3 | 11,5–20 | Rack nhánh: quang ODF → SFP, dây nhảy theo màu có nhãn, nguồn trái / dữ liệu phải |
| d1–d4 | 20–32,3 | Access Control: nguồn 12V + ắc quy, mạch khóa từ, quẹt thẻ, báo cháy nhả cửa |
| e | 32,3–36,5 | Điện và dữ liệu chạy qua cả 3 tủ, đóng cửa |

## Dựng lại
```
pip install bpy numpy scipy pillow soundfile          # Python 3.13, cần thêm ffmpeg
python audio/make_audio.py --check                    # -> audio/mix.wav
python blender/film.py khung --pct 50 --spp 6         # nháp, khoảng 2,3 giây/khung trên 4 CPU
python blender/film.py khung --spp 12                 # bản nét
python post/compose.py khung output/video.mp4 17      # thêm --khong-chu để bỏ phụ đề
```
Render bị ngắt thì chạy lại đúng lệnh cũ, khung đã có được bỏ qua. Mọi mốc thời gian và phụ đề nằm trong `blender/tl.py`.

## Những chỗ vẽ theo hướng an toàn
- UPS có cầu dao đảo 1‑0‑2 (2 nguồn vào, 1 tải ra) thay cho một MCB bypass riêng.
- SPD có MCB riêng và dây PE đi ngắn nhất xuống thanh PE.
- Khóa từ được cấp điện qua rơ‑le báo cháy: có cháy là mất nguồn khóa, không phụ thuộc bo điều khiển.
- Mất điện lưới thì ắc quy vẫn giữ khóa, nên video **không** nói "mất điện là cửa nhả". Có thêm nút nhấn vỡ kính để cắt nguồn khóa bằng tay.
- Video chỉ minh họa nguyên lý, không thay cho bản vẽ thi công được duyệt.
