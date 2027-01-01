// Nối tới phòng live bằng thư viện tiktok-live-connector, tự nối lại khi rớt mạng.
import { Normalizer } from '../public/js/normalize.js';

export const cleanName = s => String(s || '').trim().replace(/^https?:\/\/(www\.)?tiktok\.com\//i, '').replace(/^@/, '').replace(/[/?#].*$/, '').slice(0, 40);

export function explain(err, name) {
  const k = err?.constructor?.name || '', m = String(err?.message || err || '');
  if (k === 'UserOfflineError' || /offline|isn'?t online|not live/i.test(m)) return [`@${name} chưa bật live. Hãy bật live rồi game sẽ tự nối.`, 30];
  if (/RateLimit/.test(k) || /rate.?limit|too many|\b429\b/i.test(m)) return ['Bị giới hạn số lần kết nối miễn phí. Chờ vài phút, hoặc dán khóa Euler Stream miễn phí vào bảng điều khiển.', 120];
  if (/InvalidUniqueId/.test(k) || /user.?not.?found|\b404\b/i.test(m)) return [`Không tìm thấy tài khoản @${name}. Kiểm tra lại tên trong link trang cá nhân.`, 0];
  if (/ENOTFOUND|ECONN|ETIMEDOUT|EAI_AGAIN|network|timeout/i.test(m + k)) return ['Không vào được TikTok. Kiểm tra mạng của máy.', 15];
  if (/room ?id/i.test(m)) return [`Không thấy phòng live của @${name}. Kiểm tra lại tên và chắc chắn bạn đang bật live.`, 30];
  return [`Kết nối lỗi: ${m.slice(0, 160)}`, 20];
}

export class TikTokRoom {
  constructor(load = () => import('tiktok-live-connector')) { this.load = load; this.onEvent = () => {}; this.onStatus = () => {}; this.run = 0; }
  async connect(raw, key = '') {
    const name = cleanName(raw); this.drop(); const run = this.run;
    if (!/^[\w.]{2,}$/.test(name)) return this.onStatus('err', 'Tên TikTok không hợp lệ. Ví dụ đúng: tenkenhcuaban');
    this.name = name; this.key = key || process.env.EULER_API_KEY || ''; this.norm = new Normalizer(); this.fails = 0; await this.attempt(run);
  }
  async attempt(run) {
    if (run !== this.run) return;
    const name = this.name; this.onStatus('wait', `Đang kết nối tới @${name}…`);
    try {
      const { TikTokLiveConnection } = await this.load(); if (run !== this.run) return;
      const c = this.conn = new TikTokLiveConnection(name, { processInitialData: false, enableExtendedGiftInfo: true, ...(this.key ? { apiKey: this.key } : {}) });
      for (const t of ['chat', 'gift', 'like', 'follow', 'share', 'roomUser']) c.on(t, d => { if (run !== this.run) return; let ev = null; try { ev = this.norm.convert(t, d); } catch (e) { console.warn('Bỏ qua sự kiện lạ', t, e.message); } if (ev) this.onEvent(ev); });
      c.on('error', e => console.warn('[TikTok] lỗi:', e?.info || e?.message || e));
      let gone = false; const again = (text, s) => { if (gone || run !== this.run) return; gone = true; this.retry(run, text, s); };
      c.on('streamEnd', () => again('Phiên live đã kết thúc. Game sẽ tự nối lại khi bạn live tiếp.', 30));
      c.on('disconnected', () => again('Mất kết nối với TikTok, đang nối lại…', 5));
      await c.connect(); if (run !== this.run) { c.disconnect?.(); return; }
      this.fails = 0; this.onStatus('ok', `Đã kết nối với live của @${name}.`);
    } catch (e) { if (run !== this.run) return; const [text, s] = explain(e, name); if (s) this.retry(run, text, s); else this.onStatus('err', text); }
  }
  retry(run, text, s) {
    const wait = Math.min(300, s * 2 ** Math.min(this.fails++, 3)); this.onStatus('err', `${text} Tự thử lại sau ${wait} giây.`);
    const c = this.conn; this.conn = null; try { Promise.resolve(c?.disconnect?.()).catch(() => {}); } catch { /* đã đóng */ }
    clearTimeout(this.tm); this.tm = setTimeout(() => this.attempt(run), wait * 1000); this.tm.unref?.();
  }
  drop() { this.run++; clearTimeout(this.tm); const c = this.conn; this.conn = null; try { Promise.resolve(c?.disconnect?.()).catch(() => {}); } catch { /* đã đóng */ } }
  disconnect() { const had = this.conn || this.tm; this.drop(); this.tm = null; if (had) this.onStatus('', 'Đã ngắt kết nối.'); }
}
