import { Normalizer } from './normalize.js';

// Nối tới server đi kèm game (server/server.js)
export class Link {
  constructor(role, on) { this.role = role; this.on = on; this.wait = 1000; this.open(); }
  open() {
    const w = this.ws = new WebSocket(`${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/ws?role=${this.role}`);
    w.onopen = () => { this.wait = 1000; this.on({ t: 'link', up: true }); };
    w.onmessage = e => { let m; try { m = JSON.parse(e.data); } catch { return; } this.on(m); };
    w.onclose = () => { this.on({ t: 'link', up: false }); setTimeout(() => this.open(), this.wait); this.wait = Math.min(this.wait * 2, 15000); };
  }
  send(m) { if (this.ws.readyState === 1) this.ws.send(JSON.stringify(m)); }
}

// Nối thẳng tới ứng dụng TikFinity Desktop đang mở trên cùng máy
export class TikFinity {
  constructor(onEvent, onStatus) { this.onEvent = onEvent; this.onStatus = onStatus; this.norm = new Normalizer(); this.want = false; }
  start() { if (this.want) return; this.want = true; this.open(); }
  stop() { this.want = false; clearTimeout(this.tm); if (this.ws) this.ws.close(); }
  open() {
    this.onStatus('wait', 'Đang tìm TikFinity Desktop trên máy này…');
    let w; try { w = this.ws = new WebSocket('ws://localhost:21213/'); } catch { this.want = false; return this.onStatus('err', 'Trang này không được phép nối tới TikFinity. Hãy tải game về máy rồi mở lại.'); }
    w.onopen = () => this.onStatus('ok', 'Đã nối TikFinity. Hãy chắc chắn TikFinity đang kết nối với phiên live của bạn.');
    w.onmessage = e => { let m; try { m = JSON.parse(e.data); } catch { return; } const ev = this.norm.convert(m.event, m.data); if (ev) this.onEvent(ev); };
    w.onclose = () => { if (!this.want) return; this.onStatus('err', 'Chưa thấy TikFinity Desktop. Hãy mở ứng dụng, đăng nhập và bật live. Game sẽ tự thử lại sau 5 giây.'); this.tm = setTimeout(() => this.open(), 5000); };
  }
}
