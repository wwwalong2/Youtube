// Người xem ảo: để chạy thử game khi chưa live, hoặc giữ phòng đỡ vắng.
const NAMES = ['Minh Anh', 'Bảo Ngọc', 'Tuấn Kiệt', 'Hà My', 'Quốc Bảo', 'Thảo Vy', 'Đức Huy', 'Gia Hân', 'Khánh Linh', 'Hoàng Long',
  'Phương Thảo', 'Trung Hiếu', 'Mai Chi', 'Nhật Nam', 'Yến Nhi', 'Thành Đạt', 'Ngọc Trinh', 'Việt Hùng', 'Bé Na', 'Anh Ba Sài Gòn',
  'Cô Út Miền Tây', 'Tèo Gaming', 'Lan Hương', 'Phúc Lộc', 'Diễm My', 'Sơn Tùng fan', 'Kim Ngân', 'Chú Tư', 'Huy Hoàng', 'Tiểu Long'];
const SMALL = ['1', '2', '3', '4', 'xây', 'lính', 'đền', 'thủ', 'hay quá', 'đánh 1', 'đánh 4', 'cố lên', 'đánh 3', 'đánh 2', 'xây'];
const GIFTS = [[1, 'Rose', 46], [1, 'TikTok', 16], [5, 'Finger Heart', 15], [20, 'Perfume', 9], [30, 'Doughnut', 5], [99, 'Cap', 4.5], [199, 'Sunglasses', 2.2], [500, 'Money Gun', 1.3], [1000, 'Galaxy', 0.9]];

export class Demo {
  constructor(send, rand = Math.random) { this.send = send; this.rand = rand; this.on = false; this.t = 0; this.n = 0; this.speed = 1; }
  user(i) { return { id: 'bot' + i, name: NAMES[i], avatar: '', bot: true }; }
  pick() { return this.user((this.rand() * Math.min(this.n, NAMES.length)) | 0); }
  season() { this.n = 0; }
  step(dt) {
    if (!this.on) return;
    this.t -= dt * this.speed;
    if (this.t > 0) return;
    this.t = 0.25 + this.rand() * 0.8;
    const r = this.rand();
    if (this.n < NAMES.length && (this.n < 14 || r < 0.06)) {
      const u = this.user(this.n++);
      return this.send({ type: 'chat', user: u, text: String(1 + ((this.rand() * 4) | 0)) });
    }
    if (r < 0.42) this.send({ type: 'like', user: this.pick(), count: 3 + ((this.rand() * 14) | 0) });
    else if (r < 0.84) this.send({ type: 'chat', user: this.pick(), text: SMALL[(this.rand() * SMALL.length) | 0] });
    else if (r < 0.95) {
      let k = this.rand() * 100, g = GIFTS[0];
      for (const x of GIFTS) { if (k < x[2]) { g = x; break; } k -= x[2]; }
      this.send({ type: 'gift', user: this.pick(), coins: g[0], count: g[0] < 5 && this.rand() < 0.3 ? 5 : 1, name: g[1] });
    } else if (r < 0.98) this.send({ type: 'follow', user: this.pick() });
    else this.send({ type: 'share', user: this.pick() });
  }
}
