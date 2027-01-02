# Chi tiết đấu nối 3 tủ: Access Control, rack nhánh, tủ điện ELV

Trạng thái: **để dành**, chờ chủ kênh báo làm tiếp. Phần A là nội dung được gửi, giữ nguyên câu chữ, chỉ kẻ lại bảng và đề mục. Phần B là các điểm cần rà lại trước khi dựng hình hoặc đưa thợ thi công.

# Phần A. Nội dung được gửi

Tổng hợp chi tiết đấu nối cho hệ thống tủ điện. Dưới đây là chi tiết đấu nối từng cầu đấu, cực nguồn và dây tín hiệu bên trong 3 tủ thành phần để thợ điện/ELV có thể thi công trực tiếp mà không bị đấu nhầm.

## 1. Đấu nối trong Tủ Access Control (Panel 1–4 cửa)

Tủ này thường đặt trong tủ sắt khóa cơ riêng (treo tường cạnh cửa hoặc bắt trên khay fixed tray trong tủ rack) và dùng nguồn 12V DC độc lập kèm ắc quy 7Ah.

| Khối / Thiết bị | Chân đấu tại tủ Access Control | Quy cách dây & ghi chú đấu nối |
|---|---|---|
| Nguồn vào AC | L, N, PE của bộ nguồn 12V-5A | Dây 2 × 1.5 mm² + PE từ MCB riêng của tủ điện (sau UPS) |
| Ắc quy dự phòng | Cực BAT+ (đỏ), BAT- (đen) | Ắc quy khô 12V–7Ah; kiểm tra đúng cực trước khi đóng điện |
| Cấp nguồn Bo mạch | +12V, GND → chân PWR Controller | Nên đi qua cầu chì ống 2A–3A hoặc terminal cầu chì riêng |
| Đầu đọc thẻ/vân tay | +12V, GND, D0/D1 (Wiegand) hoặc A/B (RS-485) | Cáp chống nhiễu 4–6 lõi 0.5 mm²; nối đất lớp giáp chống nhiễu (Shield) chỉ ở 1 đầu tại tủ |
| Nút nhấn Exit (REX) | REX/BTN và GND | Dây 2 × 0.5 mm², tiếp điểm NO (thường mở) |
| Cảm biến cửa (Sensor) | SEN/DOOR và GND | Dây 2 × 0.5 mm², nối tiếp hoặc song song tùy loại NO/NC |
| Khóa từ (Maglock/Dropbolt) | +12V → Relay FA (NC) → Controller COM → Controller NC → +12V Khóa; GND Khóa → GND Nguồn | Dây đôi 2 × 1.0–1.5 mm² (hạn chế sụt áp khi khóa đặt xa > 15 m). Bắt buộc mắc thêm diode chống dòng ngược (1N4007) song song tại 2 cực khóa nếu bộ nguồn chưa tích hợp |
| Liên động báo cháy (FACP) | Cáp từ tủ trung tâm báo cháy vào cuộn/chân kích của rơ-le báo cháy | Cáp chống cháy 2 × 1.0–1.5 mm²; cắt cơ học đường +12V cấp khóa từ để đảm bảo nhả cửa cả khi bo mạch treo |
| Đường mạng quản trị | Cổng RJ45 Controller → Patch Panel / Switch (VLAN 50) | Cáp Cat6 bấm chuẩn T568B |

## 2. Đấu nối trong Tủ Rack nhánh (IDF / Tầng)

Tủ nhánh (thường 9U – 15U treo tường tại mỗi tầng/khu vực) dùng để gom cáp tầng đó rồi kéo 1–2 đường quang Uplink về tủ trung tâm (MDF).

**Đấu nối luồng quang Uplink (đỉnh tủ):**

- Cáp quang trục 4FO / 8FO Single-mode từ tủ MDF đi vào Hộp phối quang ODF (1U) tại đỉnh tủ nhánh.
- Dùng 2 sợi quang (hoặc 1 sợi BiDi) qua dây nhảy quang LC-LC Duplex cắm vào module SFP/SFP+ 1G hoặc 10G trên PoE+ Switch Access.

**Đấu nối luồng cáp đồng (giữa tủ):**

- Toàn bộ cáp Cat6 từ ổ cắm LAN bàn làm việc, Access Point Wi-Fi và Camera IP của tầng đó bấm cố định vào mặt sau Patch Panel 24P/48P (theo chuẩn T568B).
- Mặt trước Patch Panel dùng dây nhảy ngắn (Patch Cord 0.3 m – 0.5 m) cắm thẳng vào cổng Switch PoE+.
- Đánh nhãn quy ước 2 đầu rõ ràng (ví dụ: F2-LAN-01, F2-AP-01, F2-CAM-04) và phân biệt màu dây nhảy: xanh dương cho LAN, xanh ngọc/vàng cho Wi-Fi AP, tím/xám cho CCTV.

**Đấu nối nguồn & tiếp địa trong tủ nhánh (đáy tủ):**

- Nguồn 220V AC cấp từ tủ điện tầng (ưu tiên nhánh có UPS) → PDU 6–8 cổng có MCB bảo vệ → cấp nguồn cho Switch PoE+ và quạt tản nhiệt tủ.
- Nếu tủ nhánh không có UPS trung tâm, lắp thêm UPS 1kVA–1.5kVA ở đáy tủ để giữ camera và Wi-Fi tầng không mất kết nối khi cúp điện ngắn.
- Bắt dây tiếp địa PE từ vỏ tủ nhánh nối về thanh PE của tủ điện tầng; tuyệt đối không đi dây điện lực bó chung với cáp Cat6 bên trong tủ (tách nguồn bên trái, dữ liệu bên phải).

## 3. Đấu nối trong Tủ điện cấp nguồn (Sub-DB cho ELV)

Tủ điện phụ này đặt bên cạnh tủ rack (hoặc tích hợp trên thanh ray DIN U6–U7 trong tủ 27U) để cấp nguồn sạch, an toàn và tách nhánh bảo trì.

**Quy ước màu dây tại Việt Nam (TCVN / thực tế thi công):**

- Dây pha (L): Đỏ / Vàng / Xanh dương đậm (hệ 3 pha) hoặc Đỏ / Nâu (1 pha 220V).
- Dây trung tính (N): Xanh dương nhạt (đấu vào thanh đồng N cách điện với vỏ tủ).
- Dây tiếp địa (PE): Vàng – sọc xanh lá (đấu vào thanh đồng PE bắt trực tiếp xuống vỏ sắt tủ).

**Trình tự đấu nối thanh ray DIN (từ trái sang phải):**

1. **CB tổng — MCCB / MCB 2P (25A–32A) hoặc RCBO 2P (dòng rò 30mA):** Đấu đầu vào từ nguồn lưới chính cấp riêng cho phòng máy/ELV. (Lưu ý: nếu lắp RCBO cho tủ IT, chọn loại 30mA Type A/AC để hạn chế nhảy nhầm do nguồn xung.)
2. **Chống sét lan truyền — SPD Type 2 (1P+N hoặc 2P):** Đấu song song ngay sau CB tổng (L, N đi qua CB bảo vệ SPD chuyên dụng hoặc MCB 20A; chân tiếp địa PE của SPD đấu dây ngắn nhất có thể, tiết diện ≥ 4.0 mm² thẳng xuống thanh đồng PE).
3. **MCB nhánh 1 (C20A) — Nguồn vào UPS:** Cấp trực tiếp cho UPS Online (đường L và N riêng, kèm dây PE).
4. **Cầu dao đảo chiều / MCB Bypass (C20A, tùy chọn):** Cho phép cấp nguồn lưới thẳng vào thanh PDU trong lúc tháo bảo trì hoặc thay ắc quy UPS.
5. **MCB nhánh 2 (C10A–C16A) — Tủ Access Control:** Cấp riêng cho bộ nguồn 12V DC để khi thao tác sửa cửa/nguồn DC không ảnh hưởng hệ thống mạng và camera.
6. **MCB nhánh 3 (C6A–C10A) — Quạt tản nhiệt & đèn tủ:** Cấp trực tiếp cho cụm quạt nóc tủ và đèn LED kiểm tra (có thể đi qua bộ điều khiển nhiệt độ / Thermostat cài ngưỡng bật quạt ở 35°C).
7. **Thanh nguồn ra PDU:** Đầu vào lấy từ ngõ ra UPS (hoặc sau công tắc Bypass), dùng cáp đồng tiết diện 2.5 mm² – 4.0 mm². Chia tải cho từng tủ.

**An toàn trước khi đóng điện:**

- Dùng đầu cos pin/cos chĩa bấm chặt mọi đầu dây vào MCB, SPD và thanh N/PE; không tuốt dây đồng xoắn trần bắt trực tiếp dưới ốc vít.
- Đo kiểm thông mạch tiếp địa, điện trở cách điện và đo áp ngõ ra (220V ± 5% giữa L–N, < 2V giữa N–PE) trước khi cắm thiết bị mạng, NVR và Switch PoE.

# Phần B. Cần rà lại trước khi dùng

Ghi chú của Claude, chưa phải kết luận thiết kế. Cần kỹ sư điện và đơn vị PCCC phụ trách công trình xác nhận.

1. **Bypass UPS (mục 3.4).** Một MCB thường đóng điện lưới vào PDU khi ngõ ra UPS còn nối sẽ làm hai nguồn đấu chung: có thể hỏng UPS, và điện dội ngược về chỗ người đang bảo trì. Nên dùng cầu dao đảo 2 cực 1‑0‑2 có khóa liên động.
2. **Rơ-le báo cháy (mục 1).** Dùng tiếp điểm NC với cuộn chỉ hút khi có cháy thì đứt cáp báo cháy, cửa vẫn khóa. Nên cho rơ-le hút thường trực và lấy tiếp điểm NO: có cháy, mất nguồn hay đứt cáp thì cửa đều nhả.
3. **Thiếu nút thoát hiểm khẩn cấp.** Nút Exit đi qua bo mạch nên bo treo là mất tác dụng. Nên thêm nút kính vỡ cắt thẳng nguồn khóa từ.
4. **Chiều diode 1N4007.** Vạch trắng (cathode) về +12V của khóa. Đấu ngược là chập nguồn.
5. **Nguồn Access Control mâu thuẫn.** Mục 1 ghi lấy "sau UPS", còn mục 3.5 nằm trên thanh ray cấp điện lưới trước UPS. Cần chốt một phương án.
6. **RCBO 30mA làm CB tổng.** Dòng rò của nhiều nguồn xung cộng lại dễ làm nhảy cả hệ thống. Nên đặt chống rò ở từng nhánh, ưu tiên Type A (Type AC không hợp tải nguồn xung), và đặt SPD trước thiết bị chống rò.
7. **Màu dây.** Pha "xanh dương đậm" dễ nhầm với trung tính "xanh dương nhạt". Cần đánh nhãn L/N và đo lại trước khi đấu.
