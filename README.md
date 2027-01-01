# Tứ Quốc Tranh Hùng

Game xây dựng đế chế cho TikTok LIVE, màn hình dọc 1080×1920. Bốn nước Đại Việt, La Mã, Ai Cập, Viking tranh đất trên bản đồ 3D. Người xem điều khiển bằng bình luận, tim và quà. Mỗi mùa 8 phút, nước giữ nhiều đất nhất khi hết giờ sẽ thắng, rồi tự sang mùa mới.

## Chạy thử ngay

Mở file `Tu-Quoc-Tranh-Hung.html` bằng Chrome hoặc Edge. Game chạy với người xem ảo, không cần cài gì.

## Nối với phiên live thật

Chọn một trong hai cách.

### Cách 1: Chay-Game (không cần ứng dụng khác)

1. Cài [Node.js bản LTS](https://nodejs.org) (chỉ làm một lần).
2. Windows: bấm đúp `Chay-Game.bat`. Mac: mở Terminal, gõ `sh chay-game.sh`. Lần đầu sẽ mất khoảng một phút để cài.
3. Bật live trên TikTok trước.
4. Ở trang http://localhost:3000, nhập tên TikTok của bạn rồi bấm **Kết nối**. Người xem ảo tự tắt khi nối thành công.

### Cách 2: TikFinity Desktop

1. Mở TikFinity Desktop, đăng nhập và nối với phiên live của bạn.
2. Mở `Tu-Quoc-Tranh-Hung.html`, bấm **Kết nối qua TikFinity Desktop**.

## Đưa lên TikTok LIVE Studio hoặc OBS

- **Nguồn trình duyệt (Browser source)**: dán link `http://localhost:3000/?live=1`, rộng 1080, cao 1920. Link này chỉ có game, không có bảng điều khiển. Điều khiển ở `http://localhost:3000/control`.
- **Quay cửa sổ**: mở game bằng Chrome, nhấn **H** để ẩn bảng điều khiển rồi quay cửa sổ đó.
- Chỉ mở **một** trang game khi live. Mỗi trang là một trận riêng, mở hai trang sẽ thấy hai kết quả khác nhau.
- Bật **Xem vùng TikTok che mất** để biết phần nào bị tên kênh và bình luận đè lên.

## Người xem chơi thế nào

| Người xem làm | Trong game |
|---|---|
| Gõ `1` `2` `3` `4` | Vào Đại Việt, La Mã, Ai Cập, Viking |
| Đã có nước, gõ số nước địch | Dẫn quân đánh nước đó |
| Gõ số nước mình hoặc `thủ` | Gọi quân về giữ nhà |
| Gõ `xây` | Dùng vàng nâng cấp thành (5 cấp) |
| Gõ `lính` | Đổi vàng lấy quân |
| Gõ `đền` | Chiếm đền Trống Đồng, cả nước đánh mạnh thêm 20% |
| Thả tim | 1 tim được 1 vàng. Dư vàng thì thành tự lên cấp |
| Cả phòng đủ mốc tim | Mưa vàng cho mọi người |
| Follow | Được tặng đội kỵ binh (1 lần mỗi mùa) |
| Chia sẻ live | Nhận vàng, hồi máu kinh đô |

Gõ có dấu hay không dấu đều được.

| Giá 1 món quà | Gọi ra |
|---|---|
| Từ 1 xu | Bộ binh |
| Từ 5 xu | Cung thủ |
| Từ 20 xu | Kỵ binh |
| Từ 99 xu | Máy bắn đá, phá thành mạnh |
| Từ 199 xu | Đại tướng, quân xung quanh đánh mạnh hơn |
| Từ 500 xu | Voi chiến, chiếm luôn các ô bên cạnh |
| Từ 1.000 xu | Rồng thần, bay qua núi và đốt đất địch |
| Từ 5.000 xu | Mưa thiên thạch và rồng |

Trong trận còn có **Chằn Tinh** xuất hiện hai lần mỗi mùa, và **Giờ vàng** ở phút cuối khi quà gọi quân gấp đôi. Nước quá mạnh sẽ bị ba nước còn lại liên minh đánh. Công trạng của người xem được lưu qua các buổi live để lên danh hiệu, từ Dân thường tới Hoàng đế.

## Chỉnh game

Mở `public/js/config.js` bằng Notepad. Thời gian, giá quà, số quân, tên nước, từ khóa lệnh đều nằm ở đó và có ghi chú tiếng Việt. Lưu lại rồi tải lại trang. Nếu dùng file HTML đơn lẻ thì chạy thêm `npm install` và `npm run build` để tạo lại file.

## Gặp trục trặc

- **"Bị giới hạn số lần kết nối"**: thư viện kết nối dùng dịch vụ ký miễn phí của Euler Stream, có giới hạn lượt. Chờ vài phút, hoặc tạo khóa miễn phí tại [eulerstream.com](https://www.eulerstream.com) và dán vào bảng điều khiển.
- **Giật hình**: game tự tắt bóng đổ rồi giảm độ nét khi máy chậm. Có thể ép chế độ nhẹ bằng `http://localhost:3000/?live=1&q=low`.
- **Không có tiếng trong Chrome**: bấm một cái vào trang, trình duyệt chặn âm thanh cho tới khi có thao tác.
- **Nối được rồi bỗng mất**: game tự nối lại. TikTok không có API chính thức cho sự kiện live, nên khi TikTok thay đổi có thể phải cập nhật thư viện: `npm install tiktok-live-connector@latest`.

## Dành cho người viết code

```
public/js/sim.js        luật chơi, không phụ thuộc đồ họa
public/js/scene.js      cảnh 3D (three.js), models.js là mô hình dựng bằng code
public/js/ui.js         bảng điểm, nhãn, thông báo
public/js/normalize.js  đổi sự kiện TikTok / TikFinity về một dạng chung
server/                 server và kết nối TikTok
npm test                kiểm thử        npm run balance   đo cân bằng bốn nước
```

Hình ảnh và âm thanh đều do code tạo ra. Thư viện đi kèm: three.js (MIT), phông Dela Gothic One và Barlow (SIL OFL). `tiktok-live-connector` dùng giấy phép AGPL-3.0 có thêm điều khoản riêng (mục 18 đến 21 trong file LICENSE của nó). Nếu bạn định bán game hoặc cho thuê thành dịch vụ thì đọc kỹ phần đó trước.
