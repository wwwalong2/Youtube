// Đổi mọi kiểu dữ liệu sự kiện (TikFinity, tiktok-live-connector cũ và mới) về một dạng chung cho game.
const num = v => { const n = Number(v); return Number.isFinite(n) ? n : 0; };
const firstUrl = i => !i ? '' : typeof i === 'string' ? i : Array.isArray(i) ? i.find(u => typeof u === 'string') || '' : firstUrl(i.urlList || i.url || i.urls || i.mUrls || i.imageUrl);

export function normUser(d) {
  const u = d.user || d;
  const id = String(u.idStr || u.userId || (u.id && u.id !== '0' ? u.id : '') || u.uniqueId || u.displayId || '');
  if (!id || id === '0') return null;
  let avatar = firstUrl(u.profilePictureUrl) || firstUrl(u.avatarThumb) || firstUrl(u.avatarMedium) || firstUrl(u.avatarLarge) || firstUrl(u.profilePicture) || firstUrl(u.profilePictureMedium);
  if (!/^https:\/\//.test(avatar)) avatar = '';
  return { id, name: String(u.nickname || u.uniqueId || u.displayId || 'Ẩn danh').slice(0, 40), avatar };
}

// Quà bấm liên tục: TikTok gửi nhiều tin với repeatCount tăng dần. Chỉ tính phần mới tăng để quân ra ngay và không bị đếm trùng.
export class GiftStreak {
  constructor() { this.m = new Map(); }
  delta(key, count, { streakable, end, group }, now = Date.now()) {
    count = Math.max(1, num(count));
    if (!streakable) return count;
    if (this.m.size > 3000) for (const [k, v] of this.m) if (now - v.at > 600000) this.m.delete(k);
    const last = this.m.get(key), prev = last && now - last.at < (group ? 600000 : 30000) ? last.count : 0;
    if (group) { this.m.set(key, { count: Math.max(prev, count), at: now }); return Math.max(0, count - prev); }
    if (end) { this.m.delete(key); return Math.max(0, count - prev); }
    this.m.set(key, { count, at: now });
    return count > prev ? count - prev : count; // số đếm tụt lại nghĩa là một chuỗi bấm mới
  }
}

export class Normalizer {
  constructor() { this.streak = new GiftStreak(); }
  convert(type, d) {
    if (!d) return null;
    if (type === 'roomUser') return { type: 'viewers', count: num(d.viewerCount ?? d.total) };
    const user = normUser(d);
    if (!user) return null;
    if (type === 'chat') { const text = String(d.comment ?? d.content ?? d.text ?? ''); return text ? { type: 'chat', user, text: text.slice(0, 200) } : null; }
    if (type === 'like') return { type: 'like', user, count: Math.max(1, num(d.likeCount ?? d.count)) };
    if (type === 'follow' || type === 'share') return { type, user };
    if (type === 'social') { const k = String(d.displayType || d.common?.displayText?.key || d.label || ''); return /follow/.test(k) ? { type: 'follow', user } : /share/.test(k) ? { type: 'share', user } : null; }
    if (type === 'gift') {
      const g = d.gift && typeof d.gift === 'object' ? d.gift : {}, x = d.giftDetails || d.extendedGiftInfo || {};
      const kind = d.giftType ?? g.type ?? g.gift_type ?? x.giftType ?? x.type, combo = g.combo ?? x.combo ?? d.combo;
      const coins = num(d.diamondCount) || num(g.diamondCount) || num(x.diamondCount) || num(x.diamond_count) || 1;
      const id = d.giftId ?? g.gift_id ?? g.id ?? x.id, group = d.groupId && String(d.groupId) !== '0' ? String(d.groupId) : '';
      const count = this.streak.delta([user.id, id, group].join('|'), d.repeatCount ?? g.repeat_count ?? d.comboCount ?? 1, { streakable: num(kind) === 1 || combo === true, end: !!num(d.repeatEnd ?? g.repeat_end), group });
      return count > 0 ? { type: 'gift', user, coins, count, name: String(d.giftName || g.name || x.giftName || x.name || 'Quà').slice(0, 30) } : null;
    }
    return null;
  }
}
