# Bản quay app thật: giới thiệu app Quản Lý Dự Án

Video dọc 1080×1920, 24 hình/giây, khoảng 79 giây. Màn hình app thật được đặt trong cảnh 3D: đưa mặt bằng trống vô, app tự đặt camera và tủ rack, ra khối lượng, vẽ từng tủ, soạn biện pháp thi công, lập tiến độ, ráp hồ sơ theo mẫu chủ đầu tư.

- `noi-dung-dang.txt`: tiêu đề, mô tả, caption TikTok
- `dung/`: bộ dựng. `kb.txt` là kịch bản, `thu.py` thu giọng, `khung.py` cắt và che khung quay màn hình, `mohinh.js` và `tu6.js` là các mô hình 3D, `canh.js` là các cảnh, `am.py` làm nhạc và tiếng động, `xuat.sh` xuất video
- Cần cài trước: `npm i three @fontsource/anton @fontsource/be-vietnam-pro playwright`

Không để trong repo: bản quay màn hình gốc, các khung cắt ra (`m/`), vị trí thiết bị trên mặt bằng (`cam.json`), ảnh bìa và file video, vì có mặt bằng công trình của khách.
