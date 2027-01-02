"""Dòng thời gian chung cho hình và tiếng. Đơn vị: khung hình, 24 khung/giây."""
FPS = 24
SHOTS = [("a", 0, 84), ("b1", 84, 156), ("b2", 156, 222), ("b3", 222, 276), ("c1", 276, 342), ("c2", 342, 414), ("c3", 414, 480), ("d1", 480, 546), ("d2", 546, 630), ("d3", 630, 702), ("d4", 702, 774), ("e", 774, 876)]
S = {n: (a, b) for n, a, b in SHOTS}; END = 876
G = {"db": 84, "rk": 276, "ac": 480}                     # từ khung này mỗi tủ được "lắp lại từ đầu"
OPEN = {"db": (8, 40), "rk": (14, 50), "ac": (20, 56)}; CLOSE = {"db": (812, 840), "rk": (822, 850), "ac": (817, 845)}
# tủ điện: (tên, số cực, nhãn, chữ trên thân, khung khớp vào ray)
MODS = [("main", 2, "CB TỔNG", "32A", 102), ("cbspd", 2, "CB SPD", "C20", 109), ("spd", 2, "SPD", "T2", 116), ("ups", 2, "UPS", "C20", 123), ("byp", 4, "ĐẢO 1-0-2", "", 130), ("acc", 2, "ACCESS", "C10", 137), ("fan", 2, "QUẠT", "C6", 144)]
WIRE0, WIRE_STEP, WIRE_DUR = 159, 1.35, 8                # đấu dây lần lượt
HERO_IN, HERO_SCREW, HERO_ON = 238, (243, 258), 266      # cos vào cực, siết ốc, gạt ON
FIB = (296, 314); FIB_ON = 318                           # đầu quang vào ODF, vào SFP
def cords():                                             # (cổng, màu, khung khớp trên, dưới)
    return [(i, "cb" if i < 10 else "aq" if i < 16 else "pu", 350 + i * 2, 355 + i * 2) for i in range(24) if i not in (9, 15)]
PDU_IN = [422, 429, 436, 443]; PE_LUG = 433; UPS_ON = 454
AC = {"psu": 494, "bat": 502, "ctl": 510, "rly": 518, "fuse": 525}
DOT = (552, 612); LOCK_FLOW = 606; CTL_ON = 604
TAP = 656; REL1 = 661; SW1 = (663, 692)                  # quẹt thẻ -> nhả -> cửa mở
FIRE = 710; REL2 = 724; SW2 = (727, 760)
CAP = [("a", "BÊN TRONG 3 TỦ ĐIỆN NHẸ", "Điện · Mạng · Kiểm soát cửa"), ("b1", "1 · TỦ ĐIỆN ELV", "Gắn lần lượt lên thanh ray DIN"), ("b2", "1 · TỦ ĐIỆN ELV", "L đỏ · N xanh nhạt · PE vàng sọc xanh lá"), ("b3", "1 · TỦ ĐIỆN ELV", "Bấm cos, siết chặt rồi mới đóng điện"),
       ("c1", "2 · TỦ RACK NHÁNH", "Quang từ tủ trung tâm: ODF → SFP"), ("c2", "2 · TỦ RACK NHÁNH", "Xanh dương: LAN · Xanh ngọc: Wi-Fi · Tím: Camera"), ("c3", "2 · TỦ RACK NHÁNH", "Nguồn đi bên trái, dữ liệu đi bên phải"),
       ("d1", "3 · TỦ ACCESS CONTROL", "Nguồn 12V riêng + ắc quy 7Ah"), ("d2", "3 · TỦ ACCESS CONTROL", "+12V → rơ-le cháy → COM → NC → khóa từ"), ("d3", "3 · TỦ ACCESS CONTROL", "Quẹt thẻ: khóa từ nhả"), ("d4", "3 · TỦ ACCESS CONTROL", "Có báo cháy: cắt nguồn khóa, cửa tự nhả"), ("e", "3 TỦ, 1 HỆ THỐNG", "Minh họa nguyên lý. Thi công theo bản vẽ được duyệt.")]
