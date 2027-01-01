import { mountPanel } from './panel.js';
import { Link } from './net.js';
const panel = mountPanel(document.getElementById('panel'), a => link.send({ t: 'ctl', act: a }), { remote: true, server: true });
const link = new Link('control', m => {
  if (m.t === 'status') panel.status(m.s, m.text);
  else if (m.t === 'state') panel.sync(m.state);
  else if (m.t === 'link' && !m.up) panel.status('err', 'Mất kết nối với server. Kiểm tra cửa sổ Chay-Game còn mở không.');
});
