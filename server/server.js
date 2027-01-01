// Server nhỏ chạy trên máy bạn: phát trang game và nối tới TikTok LIVE.
import http from 'node:http';
import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { WebSocketServer } from 'ws';
import { TikTokRoom } from './tiktok.js';

const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'public');
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.woff2': 'font/woff2', '.json': 'application/json', '.png': 'image/png', '.svg': 'image/svg+xml' };

export function startServer({ port = 3000, host = '127.0.0.1', room = new TikTokRoom() } = {}) {
  const server = http.createServer(async (req, res) => {
    try {
      let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
      if (p === '/') p = '/index.html'; if (p === '/control') p = '/control.html';
      const file = path.normalize(path.join(ROOT, p));
      if (!file.startsWith(ROOT + path.sep)) throw 0;
      const data = await readFile(file);
      res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream', 'Cache-Control': 'no-cache' }); res.end(data);
    } catch { res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' }); res.end('Không tìm thấy trang'); }
  });
  // Chỉ nhận kết nối từ chính trang game, để web lạ đang mở trên cùng máy không điều khiển được trận đấu
  const wss = new WebSocketServer({ server, path: '/ws', maxPayload: 64 * 1024, verifyClient: ({ origin, req }) => { try { return !origin || new URL(origin).host === req.headers.host; } catch { return false; } } });
  let lastStatus = { t: 'status', s: '', text: 'Chưa kết nối. Nhập tên TikTok rồi bấm Kết nối.' }, lastState = null;
  const send = (role, m) => { const s = JSON.stringify(m); for (const c of wss.clients) if (c.readyState === 1 && (!role || c.role === role)) c.send(s); };
  const status = (s, text) => { lastStatus = { t: 'status', s, text }; send(null, lastStatus); console.log('[TikTok]', text); };
  room.onEvent = ev => send('game', { t: 'ev', ev }); room.onStatus = status;
  wss.on('connection', (c, req) => {
    c.role = new URL(req.url, 'http://x').searchParams.get('role') === 'control' ? 'control' : 'game';
    c.send(JSON.stringify(lastStatus)); if (c.role === 'control' && lastState) c.send(JSON.stringify(lastState));
    c.on('error', () => {});
    c.on('message', raw => {
      let m; try { m = JSON.parse(raw); } catch { return; }
      if (m.t === 'connect' && typeof m.username === 'string') room.connect(m.username, typeof m.key === 'string' ? m.key : '');
      else if (m.t === 'disconnect') room.disconnect();
      else if (m.t === 'ctl' && m.act) {
        // kết nối/ngắt do server làm một lần, không nhờ trang game làm hộ (có thể đang mở nhiều trang)
        if (m.act.a === 'connect') room.connect(String(m.act.username || ''), String(m.act.key || '')); else if (m.act.a === 'disconnect') room.disconnect(); else send('game', { t: 'ctl', act: m.act });
      } else if (m.t === 'state') { lastState = { t: 'state', state: m.state }; send('control', lastState); } else if (m.t === 'status') send('control', { t: 'status', s: m.s, text: m.text });
    });
  });
  return new Promise((ok, no) => { server.once('error', no); server.listen(port, host, () => ok({ server, wss, port: server.address().port, close: () => { room.disconnect(); for (const c of wss.clients) c.terminate(); wss.close(); server.close(); } })); });
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const host = process.env.HOST || '127.0.0.1'; let port = +(process.env.PORT || 3000);
  for (let i = 0; ; i++) try {
    await startServer({ port, host }); const u = `http://localhost:${port}`;
    console.log(`\n  TỨ QUỐC TRANH HÙNG đang chạy\n\n  Mở game và bảng điều khiển : ${u}\n  Link cho OBS / LIVE Studio : ${u}/?live=1   (1080 x 1920)\n  Điều khiển riêng           : ${u}/control\n\n  Giữ cửa sổ này mở khi live. Nhấn Ctrl+C để tắt.\n`); break;
  } catch (e) { if (e.code === 'EADDRINUSE' && i < 10) { port++; continue; } console.error(e.message); process.exit(1); }
}
