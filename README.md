# Tam Quốc Thủ Thành

Game thủ thành đề tài Tam Quốc, chạy thẳng trên trình duyệt. Mở `index.html` là chơi, không cần cài gì.

- Ải và cấp tướng không giới hạn, 5 bản đồ xoay vòng, 32 võ tướng, vũ khí và giáp 5 bậc ngoại hình, 12 kĩ năng liên hợp, 4 thánh thú, 7 thành để công
- Tiến trình lưu trong trình duyệt; mục **Bản lưu** cho mã để chuyển sang máy khác

| File | Nội dung |
|---|---|
| `js/data.js` | Tướng, lính, địch, bản đồ, trang bị |
| `js/art.js` | Hình vẽ nhân vật, thú, bản đồ |
| `js/engine.js` | Luật chiến đấu |
| `js/render.js` | Vẽ trận đấu |
| `js/ui.js` | Menu, thưởng, lưu game, âm thanh |

Kiểm tra độ khó sau khi chỉnh số liệu: `node tests/sim.js` (thêm `ai 0 10` để chỉ chạy ải 1 đến 10, `thu` để chỉ chạy thánh thú và công thành, `sau 300 303` để thử ải sâu).
