// Bảng điều khiển dùng chung cho trang game và trang /control (điều khiển từ xa)
export function mountPanel(root, act, { remote = false, server = false, web = false } = {}) {
  const gifts = [[1, 'Hoa hồng', '1 xu'], [5, 'Bắn tim', '5 xu'], [20, 'Nước hoa', '20 xu'], [99, 'Mũ', '99 xu'], [199, 'Kính râm', '199 xu'], [500, 'Súng tiền', '500 xu'], [1000, 'Thiên hà', '1.000 xu'], [5000, 'Thiên thạch', '5.000 xu']];
  root.innerHTML = `
  <h2>Kết nối TikTok</h2>
  <div id="status" role="status">Chưa kết nối. Đang chạy thử.</div>
  ${server ? `<label for="uname">Tên TikTok của bạn (không cần @)</label><input id="uname" autocomplete="off" spellcheck="false" placeholder="vd: tenkenhcuaban">
  <div class="g2" style="margin-top:8px"><button class="go" data-do="connect">Kết nối</button><button data-do="disconnect">Ngắt kết nối</button></div>
  <details style="margin-top:10px"><summary>Bị báo quá giới hạn kết nối?</summary><p>Tạo khóa miễn phí tại eulerstream.com rồi dán vào đây. Khóa chỉ nằm trên máy bạn và mất khi tắt server.</p><label for="ekey">Khóa Euler Stream</label><input id="ekey" type="password" autocomplete="off"></details>` : web ? '<p>Đây là bản chơi thử trên web. Để nối với live thật, tải game về máy và làm theo file README.</p>' : '<p>Đang mở không qua server. Để nối với live thật, chạy file Chay-Game, hoặc mở ứng dụng TikFinity Desktop rồi bấm nút dưới.</p>'}
  ${web ? '' : '<button class="wide" data-do="tikfinity">Kết nối qua TikFinity Desktop</button>'}
  <h2>Trận đấu</h2>
  <div class="g2"><button data-a="pause" id="pause">Tạm dừng</button><button data-a="skip">Qua giai đoạn kế</button></div>
  <button class="wide" data-a="newSeason">Bắt đầu mùa mới</button>
  <label for="mins">Một mùa dài (phút, áp dụng từ mùa sau)</label><input id="mins" type="number" inputmode="numeric" min="2" max="60" value="8">
  <h2>Gọi sự kiện</h2>
  <div class="g2"><button data-a="goldRain">Mưa vàng</button><button data-a="boss">Chằn Tinh</button></div>
  <h2>Thử như người xem</h2>
  <label for="tname">Tên người xem</label><input id="tname" maxlength="30" value="Khách thử">
  <label for="tmsg">Bình luận</label><div style="display:flex;gap:8px"><input id="tmsg" maxlength="80" placeholder="1, xây, lính, đền, thủ"><button data-do="say">Gửi</button></div>
  <div class="g3" style="margin-top:8px"><button data-ev="like">50 tim</button><button data-ev="follow">Follow</button><button data-ev="share">Chia sẻ</button></div>
  <div class="g2" style="margin-top:8px">${gifts.map(g => `<button data-gift="${g[0]}" data-n="${g[1]}">${g[1]}, ${g[2]}</button>`).join('')}</div>
  <h2>Hiển thị và âm thanh</h2>
  <label class="chk"><input type="checkbox" id="demo">Người xem ảo (chạy thử)</label>
  <label class="chk"><input type="checkbox" id="safe">Xem vùng TikTok che mất</label>
  <label class="chk"><input type="checkbox" id="board_" checked>Hiện bảng xếp hạng</label>
  <label class="chk"><input type="checkbox" id="gifts_" checked>Hiện bảng quà</label>
  <label class="chk"><input type="checkbox" id="calm">Máy quay đứng yên</label>
  <label class="chk"><input type="checkbox" id="tts">Đọc tên người tặng quà</label>
  <label for="music">Nhạc nền</label><input type="range" id="music" min="0" max="1" step="0.05" value="0.5">
  <label for="sfx">Hiệu ứng</label><input type="range" id="sfx" min="0" max="1" step="0.05" value="0.7">
  ${remote ? '' : '<p>Phím tắt: H ẩn hiện bảng này, Cách để tạm dừng.</p>'}`;
  const $ = id => root.querySelector('#' + id);
  const who = () => { const name = $('tname').value.trim() || 'Khách thử'; return { id: 'test:' + name, name, avatar: '' }; };
  const say = () => { const text = $('tmsg').value.trim(); if (text) act({ a: 'ev', ev: { type: 'chat', user: who(), text } }); $('tmsg').select(); };
  const connect = () => { const u = $('uname').value.trim(); if (u) act({ a: 'connect', username: u, key: $('ekey').value.trim() }); else $('uname').focus(); };
  root.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return; const d = b.dataset;
    if (d.a) act({ a: d.a }); else if (d.do === 'say') say(); else if (d.do === 'connect') connect(); else if (d.do) act({ a: d.do });
    else if (d.ev) act({ a: 'ev', ev: { type: d.ev, user: who(), count: 50 } });
    else if (d.gift) act({ a: 'ev', ev: { type: 'gift', user: who(), coins: +d.gift, count: 1, name: d.n } });
  });
  root.addEventListener('keydown', e => { if (e.key !== 'Enter') return; if (e.target.id === 'tmsg') say(); if (e.target.id === 'uname') connect(); });
  root.addEventListener('input', e => { const t = e.target; if (['demo', 'safe', 'board_', 'gifts_', 'calm', 'tts'].includes(t.id)) act({ a: 'set', k: t.id, v: t.checked }); else if (['music', 'sfx'].includes(t.id)) act({ a: 'set', k: t.id, v: +t.value }); });
  root.addEventListener('change', e => { if (e.target.id === 'mins') { const v = Math.min(60, Math.max(2, +e.target.value || 8)); e.target.value = v; act({ a: 'set', k: 'mins', v }); } });
  return {
    status(s, text) { const e = $('status'); e.dataset.s = s; e.textContent = text; },
    sync(st) { for (const k of ['demo', 'safe', 'board_', 'gifts_', 'calm', 'tts']) if (k in st) $(k).checked = !!st[k]; for (const k of ['music', 'sfx', 'mins']) if (k in st && document.activeElement !== $(k)) $(k).value = st[k]; if (st.username && $('uname') && !$('uname').value) $('uname').value = st.username; if ('paused' in st) $('pause').textContent = st.paused ? 'Chạy tiếp' : 'Tạm dừng'; },
  };
}
