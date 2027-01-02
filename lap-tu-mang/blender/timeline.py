"""Dòng thời gian chung cho hình (Blender) và tiếng (numpy): mọi cú khớp, cú cắm đều lấy mốc từ đây.
Đơn vị khung hình, 24 khung/giây."""
FPS = 24
SHOTS = [("1_lap", 0, 120), ("2a_cam", 120, 166), ("2b_day", 166, 240), ("3a_ups", 240, 266), ("3b_den", 266, 312), ("4_data", 312, 408), ("5_dong", 408, 480)]
S = {n: (a, b) for n, a, b in SHOTS}; END = 480

# ---- cảnh 1: thiết bị bay vào tủ. (tên, tủ, U, kiểu, khung bắt đầu, khung khớp)
DEV = [
 ("railsA1", "A", 25, "rails", 2, 15), ("railsA2", "A", 22, "rails", 4, 18), ("railsA3", "A", 19, "rails", 6, 21), ("railsA4", "A", 3, "rails", 8, 24),
 ("railsA5", "A", 15, "rails", 7, 20), ("railsA6", "A", 9, "rails", 9, 23),
 ("railsB1", "B", 24, "rails", 5, 19), ("railsB2", "B", 20, "rails", 7, 22), ("railsB3", "B", 16, "rails", 9, 25), ("railsB4", "B", 6, "rails", 11, 28),
 ("patchA", "A", 37, "patch", 18, 36), ("brushA", "A", 36, "brush", 24, 41), ("switchA", "A", 35, "switch", 28, 47),
 ("patchB", "A", 33, "patch", 35, 53), ("brushB", "A", 32, "brush", 40, 57), ("switchB", "A", 31, "switch", 44, 63),
 ("fw", "A", 39, "firewall", 50, 69), ("srv1", "A", 25, "server", 42, 62), ("srv2", "A", 22, "server", 47, 68), ("ups", "A", 3, "ups", 70, 95),
 ("swB", "B", 38, "switch", 30, 50), ("fanB1", "B", 34, "fan", 40, 60), ("fanB2", "B", 31, "fan", 47, 67),
 ("sB1", "B", 24, "server", 54, 76), ("sB2", "B", 20, "server", 66, 91), ("sB3", "B", 16, "server", 74, 99), ("sB4", "B", 6, "storage", 60, 84),
 ("srv4", "A", 15, "server", 68, 93), ("stA", "A", 9, "storage", 72, 98),
 ("srv3", "A", 19, "hero", 50, 112),          # máy chủ mở nắp, nắp đóng lại rồi mới trượt vào
]
LID = (80, 94)                                # nắp máy chủ trượt vào khớp
SCREW = 7                                     # ốc bắt vào sau khi khớp bấy nhiêu khung

# ---- cảnh 2: dây nhảy. i = thứ tự cổng; (cổng patch, cổng switch, màu, khung khớp đầu trên, khung khớp đầu dưới)
HERO_PORT = 8; HERO_IN = 148
def _col(i): return "cb" if i < 12 else "cy" if i < 18 else "cr"
def cables():
    out = []
    for i in range(24):
        if i in (5, 17): continue
        t = HERO_IN if i == HERO_PORT else 170 + round(i * 1.75)
        out.append(("A", i, i * 2 + (i % 2), _col(i), t, max(t, 166) + 5 if i != HERO_PORT else 170))
    for i in range(24):
        if i in (3, 11, 12, 20, 23): continue
        t = 178 + round(i * 1.9); out.append(("B", i, i * 2 + ((i + 1) % 2), "cy" if i % 6 == 0 else "cb", t, t + 5))
    return out

# ---- cảnh 3: bật UPS rồi đèn sáng dần từ dưới lên
PRESS = 250; LCD_ON = 254
POWER = {"ups": 252, "sB4": 270, "stA": 271, "srv4": 274, "srv3": 276, "srv2": 280, "srv1": 284, "sB3": 274, "sB2": 278, "sB1": 282, "switchB": 288, "fanB2": 287, "fanB1": 290, "switchA": 293, "swB": 294, "fw": 299}
LINK = 7                                      # từ lúc có điện (đèn cam) tới lúc có link (đèn xanh)

# ---- cảnh 4: gói dữ liệu đi từ Internet tới từng thiết bị
FLOW = {"globe": (312, 326), "fw": (326, 334), "sw": (334, 344), "patch": (344, 352), "out": (352, 374)}
GEAR = [("ap", 366), ("cam", 370), ("pc", 374), ("phone", 378)]   # thiết bị sáng lên

# ---- cảnh 5: đóng cửa kính
DOOR = {"A": (412, 440), "B": (418, 447)}
