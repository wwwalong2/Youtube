// ============================================================
//  CẤU HÌNH GAME: muốn chỉnh gì thì chỉnh ở file này.
//  Sửa xong lưu lại rồi tải lại trang (F5) là có hiệu lực.
// ============================================================

export const CFG = {
  title: 'Tứ Quốc Tranh Hùng',

  // --- Thời gian (giây) ---
  recruitSeconds: 20,      // thời gian chọn nước trước mỗi mùa
  warMinutes: 8,           // một mùa kéo dài bao nhiêu phút
  goldenSeconds: 60,       // "Giờ vàng" cuối mùa: quân nhận được nhân đôi
  victorySeconds: 20,      // màn hình vinh danh
  bossAt: [0.3, 0.66],     // Chằn Tinh xuất hiện ở 30% và 66% thời gian của mùa

  // --- Người xem ---
  autoJoinOnComment: true, // bình luận bất kỳ cũng được vào nước ít người nhất
  startGold: 60,           // vàng ban đầu
  goldPerLike: 1,          // 1 tim = bao nhiêu vàng
  goldPerComment: 3,       // mỗi bình luận (có giãn cách) được bao nhiêu vàng
  followTroops: 60,        // quân tặng khi follow (1 lần mỗi mùa)
  shareGold: 60,           // vàng tặng khi chia sẻ (30 giây một lần)

  // --- Quà tặng: số quân = giftBase * (tổng xu ^ giftPower) ---
  giftBase: 20,
  giftPower: 0.75,

  // --- Mốc tim chung của cả phòng => Mưa vàng ---
  likeGoalStart: 500,
  likeGoalGrow: 1.5,
  goldRain: 50,            // mỗi lãnh chúa nhận bao nhiêu vàng khi có Mưa vàng

  maxArmiesPerCiv: 13,     // số đạo quân thường tối đa mỗi nước (chống rối hình và lag)
  citySlots: 6,            // số thành của người xem hiện trên bản đồ, mỗi nước
};

// Bốn nước. Số thứ tự 1-4 chính là số người xem gõ vào ô bình luận.
export const CIVS = [
  { name: 'Đại Việt', color: '#e0352b', dark: '#7d140f', light: '#ff8d7d', alias: ['viet', 'dai viet', 'vn', 'viet nam', 'vietnam'] },
  { name: 'La Mã',    color: '#9a48e6', dark: '#4c1a80', light: '#d3a5ff', alias: ['la ma', 'lama', 'roma', 'rome'] },
  { name: 'Ai Cập',   color: '#f4b01a', dark: '#855800', light: '#ffdc85', alias: ['ai cap', 'aicap', 'egypt'] },
  { name: 'Viking',   color: '#2a86f2', dark: '#0e3f80', light: '#93c5ff', alias: ['viking', 'vikinh'] },
];

// Các thời đại của mỗi nước (điểm văn minh cần đạt)
export const AGES = [
  { name: 'Đồ Đá', need: 0 },
  { name: 'Đồ Đồng', need: 350 },
  { name: 'Đồ Sắt', need: 1100 },
  { name: 'Phong Kiến', need: 2600 },
  { name: 'Hoàng Kim', need: 5200 },
];

// Cấp thành của người xem; cost = vàng để LÊN cấp đó
export const CITY = [
  null,
  { name: 'Lều trại', cost: 0 },
  { name: 'Làng', cost: 80 },
  { name: 'Thị trấn', cost: 200 },
  { name: 'Thành lũy', cost: 420 },
  { name: 'Hoàng thành', cost: 800 },
];

// Binh chủng. coins = giá 1 món quà (xu) tối thiểu để gọi binh chủng này.
//  speed: ô/giây, range: tầm đánh, atk: sức đánh, siege: sức phá thành, cap: giây để chiếm 1 ô
export const UNITS = {
  infantry: { name: 'Bộ binh',      coins: 1,    speed: 1.0,  range: 1.5, atk: 1.0,  siege: 0.8, cap: 0.55 },
  archer:   { name: 'Cung thủ',     coins: 5,    speed: 1.0,  range: 3.4, atk: 1.15, siege: 0.8, cap: 0.55 },
  cavalry:  { name: 'Kỵ binh',      coins: 20,   speed: 1.9,  range: 1.6, atk: 1.25, siege: 0.8, cap: 0.25 },
  catapult: { name: 'Máy bắn đá',   coins: 99,   speed: 0.75, range: 5.0, atk: 1.3,  siege: 3.5, cap: 0.6 },
  general:  { name: 'Đại tướng',    coins: 199,  speed: 1.5,  range: 1.8, atk: 1.6,  siege: 1.6, cap: 0.3, aura: true },
  elephant: { name: 'Voi chiến',    coins: 500,  speed: 0.95, range: 1.9, atk: 1.9,  siege: 2.6, cap: 0.35, trample: true },
  dragon:   { name: 'Rồng thần',    coins: 1000, speed: 2.1,  range: 2.6, atk: 1.7,  siege: 2.4, cap: 0, fly: true },
  meteor:   { name: 'Thiên thạch',  coins: 5000, instant: true },
};
export const UNIT_KEYS = Object.keys(UNITS);

// Lệnh bình luận (đã bỏ dấu, viết thường). Thêm từ khác vào đây nếu muốn.
export const COMMANDS = {
  build:  ['xay', 'xay thanh', 'nang', 'nang cap', 'build', 'up', 'xd'],
  troops: ['linh', 'quan', 'chieu binh', 'ra quan', 'train', 'danh', 'tan cong', 'attack'],
  temple: ['den', 'len den', 'chiem den', 'trong dong', 'temple'],
  defend: ['thu', 'phong thu', 'giu', 've thu', 'def', 'defend'],
};

export function unitForCoins(coins) {
  let best = 'infantry';
  for (const k of UNIT_KEYS) if (coins >= UNITS[k].coins) best = k;
  return best;
}

// Danh hiệu theo tổng công trạng tích lũy qua các buổi live
export const RANKS = [
  [0, 'Dân thường'], [300, 'Binh trưởng'], [1200, 'Hiệu úy'], [4000, 'Tướng quân'],
  [12000, 'Quận công'], [35000, 'Vương gia'], [100000, 'Hoàng đế'],
];
export function rankName(honor) {
  let r = RANKS[0][1];
  for (const [n, name] of RANKS) if (honor >= n) r = name;
  return r;
}
