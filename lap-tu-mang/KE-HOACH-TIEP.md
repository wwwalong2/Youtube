# Việc làm tiếp: tủ tích hợp Điện, Network, Wi‑Fi, CCTV, Access Control

Trạng thái: **tạm dừng**, chờ chủ kênh báo làm tiếp. Mới nhận phần chữ dưới đây, chưa nhận hình sơ đồ.

Chi tiết đấu nối từng tủ (Access Control, rack nhánh, tủ điện ELV) nằm ở [DAU-NOI-3-TU.md](DAU-NOI-3-TU.md).

## Yêu cầu (nguyên văn)

Sơ đồ nguyên lý mô phỏng kiến trúc chuẩn của một tủ tích hợp Điện, Network, Wi-Fi, CCTV và Access Control theo đúng thứ tự bố trí từ trên xuống dưới (đỉnh tủ là khối WAN/Core, đáy tủ là khối nguồn và ắc quy UPS). Có thể lọc từng hệ thống bằng các nút phía trên hoặc chạm vào từng khối thiết bị để xem chi tiết cáp, chuẩn nguồn và lưu ý thi công.

Nguyên tắc thiết kế & đấu nối cốt lõi:

* **Phân tầng nguồn điện (Đáy tủ → Thanh PDU):** Nguồn lưới 220V AC đi qua MCB + chống sét lan truyền (SPD) vào UPS Online, sau đó phân phối lên thanh nguồn PDU cấp cho Router, Switch, NVR và bộ nguồn Access Control. Dây tiếp địa PE nối chung vào thanh đồng tiếp địa của tủ để chống nhiễu và rò điện.
* **Cô lập bằng VLAN trên Core Switch:** Tách biệt 4 dải mạng riêng (Data/LAN nội bộ, Wi-Fi Khách, CCTV, Access Control) ngay trên Core Switch để ngăn chặn phát tán quảng bá (broadcast), bảo mật luồng camera và đảm bảo đầu đọc kiểm soát cửa luôn phản hồi tức thời.
* **Phân biệt cấp nguồn PoE & nguồn độc lập 12V:** Các Access Point Wi-Fi 6/7 và Camera IP nhận đồng thời nguồn 48V và dữ liệu từ PoE Switch (nên dư tối thiểu 20–30% tổng công suất PoE để chạy ổn định khi hồng ngoại camera bật về đêm). Riêng Access Control luôn dùng bộ nguồn 12V DC kèm ắc quy 7Ah riêng để duy trì hoạt động kể cả khi tủ mạng gặp sự cố.
* **Liên động an toàn báo cháy (Fire Alarm):** Tiếp điểm khô (Dry Contact NO/NC) từ tủ trung tâm báo cháy đấu trực tiếp vào rơ-le cắt nguồn của khóa từ (chọn loại Fail-Safe) để cửa tự động nhả ngay khi xảy ra sự cố cháy hoặc mất điện hoàn toàn.
* **Đi dây & đánh nhãn:** Toàn bộ cáp mạng âm tường đấu vào Patch Panel trước khi nhảy dây ngắn vào Switch; cáp tín hiệu (Cat6, RS-485) đi máng tách biệt với dây điện lực tối thiểu 10 cm (hoặc có vách ngăn kim loại) để tránh suy hao và nhiễu điện từ.

## Đối chiếu với video hiện có

| Đã có | Còn thiếu |
|---|---|
| Firewall trên đỉnh, UPS dưới đáy | MCB, chống sét SPD, thanh PDU, thanh đồng tiếp địa |
| Patch panel → dây nhảy ngắn → switch | Core Switch và PoE Switch tách riêng, màu dây theo 4 VLAN |
| Access Point, camera, máy tính, điện thoại | Đầu ghi NVR, Wi‑Fi khách |
| | Bộ điều khiển cửa, nguồn 12V + ắc quy 7Ah, đầu đọc thẻ, khóa từ Fail‑Safe |
| | Tiếp điểm báo cháy làm cửa tự nhả |
| | Máng cáp tín hiệu tách dây điện lực từ 10 cm |

## Cần chốt khi làm tiếp

1. Làm thành video mới, sửa video 20 giây hiện có, hay làm sơ đồ tương tác bấm được?
2. Gửi thêm hình sơ đồ gốc để bố trí đúng thứ tự từng khối.
