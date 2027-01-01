import { CFG, CIVS, UNITS, UNIT_KEYS, AGES, CITY, rankName } from './config.js';
import { CAPITALS } from './sim.js';
import { drawDrum } from './drumface.js';

const $ = id => document.getElementById(id);
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
const short = (s, n) => { const a = [...s]; return a.length > n ? a.slice(0, n - 1).join('').trim() + '…' : s; };
const fmt = n => n >= 10000 ? (n / 1000).toFixed(n >= 100000 ? 0 : 1).replace('.', ',') + 'k' : Math.round(n).toLocaleString('vi-VN');
const HUES = ['#b5483a', '#3c7a8c', '#7a5aa6', '#4c8a4a', '#a8732a', '#96476e'];

export function avatar(l, w) {
  const s = el('span', 'av'); let h = 0; for (const c of l.id) h = (h * 31 + c.charCodeAt(0)) >>> 0;
  s.style.setProperty('--w', w + 'px'); s.style.setProperty('--h', HUES[h % HUES.length]);
  const ini = [...(l.name.trim().split(/\s+/).pop() || '?')][0].toUpperCase();
  if (l.avatar) { const i = new Image(); i.referrerPolicy = 'no-referrer'; i.onerror = () => { s.textContent = ini; }; i.src = l.avatar; s.append(i); } else s.textContent = ini;
  return s;
}

export class UI {
  constructor(sim, world, icons) {
    this.sim = sim; this.world = world; this.icons = icons; this.t = 0; this.lb = new Map(); this.queue = []; this.cur = null; this.tipI = 0; this.tipT = 0; this.slow = 0; this.flyT = 0; this.notices = [];
    this.stage = $('stage'); this.labels = $('labels'); this.tmp = {};
    CIVS.forEach((c, i) => {
      const d = el('div', 'civ'); d.style.setProperty('--c', c.color);
      d.innerHTML = '<span class="no"></span><span class="pc"></span><div class="nm"></div><div class="ag"></div>';
      d.querySelector('.no').textContent = i + 1; d.querySelector('.nm').textContent = c.name; $(i < 2 ? 'wingL' : 'wingR').append(d);
      const s = el('i'); s.style.setProperty('--c', c.color); $('land').append(s);
    });
    this.cards = [...document.querySelectorAll('.civ')]; this.segs = [...$('land').children];
    this.face = document.createElement('canvas'); this.face.width = this.face.height = 420; drawDrum(this.face.getContext('2d'), 420);
    const G = $('gifts');
    for (const k of UNIT_KEYS) {
      if (k === 'meteor') continue;
      const d = el('div'), im = new Image(); im.src = icons[k][UNIT_KEYS.indexOf(k) % 4]; im.alt = '';
      d.append(im, el('b', '', UNITS[k].coins + ' xu'), el('span', '', UNITS[k].name)); G.append(d);
    }
    const nums = CIVS.map((c, i) => `<kbd style="--c:${c.color};--k:#fff">${i + 1}</kbd>`).join('');
    this.tips = [`Gõ ${nums} để chọn nước`, 'Thả tim để nhận vàng nuôi thành', 'Gõ <kbd>xây</kbd> nâng cấp thành của bạn', 'Gõ <kbd>lính</kbd> đổi vàng lấy quân', `Gõ ${nums} nước địch để đánh`, 'Gõ <kbd>đền</kbd> chiếm Trống Đồng để quân mạnh hơn', 'Follow được tặng đội kỵ binh', 'Gõ <kbd>thủ</kbd> gọi quân về giữ nước'];
    this.phase();
  }

  phase() {
    const p = this.sim.phase; this.stage.classList.toggle('recruit', p === 'recruit'); this.stage.classList.toggle('victory', p === 'victory'); this.stage.classList.toggle('golden', this.sim.golden);
    this.tipT = 0; this.tipI = 0;
  }
  notice(big, small = '', color) { this.notices.push([big, small, color]); if (this.notices.length > 3) this.notices.shift(); if (!this.nT || this.nT <= 0) this.nextNotice(); }
  nextNotice() {
    const n = this.notices.shift(), N = $('notice'); N.replaceChildren(); if (!n) return; this.nT = this.notices.length ? 2 : 3.4;
    const d = el('div', '', n[0]); if (n[2]) d.style.color = n[2]; if (n[1]) d.append(el('small', '', n[1])); N.append(d);
  }
  feed(l, text, civ) {
    const F = $('feed'), d = el('div'); d.style.setProperty('--l', CIVS[civ].light);
    if (l) d.append(avatar(l, 34), el('b', '', short(l.name, 16))); d.append(el('span', '', text)); F.append(d); while (F.children.length > 1) F.firstChild.remove();
    this.feedT = 6;
  }
  fly(x, z, text, color = '#ffe27a', y = 1.6) {
    if (this.labels.querySelectorAll('.fly').length > 9) return;
    const d = el('div', 'fly', text), o = this.world.project(x, y, z, this.tmp); d.style.color = color; d.style.left = o.x + 'px'; d.style.top = o.y + 'px'; d.style.transform = 'translate(-50%,-50%)';
    d.onanimationend = () => d.remove(); this.labels.append(d);
  }
  spot(l) { return this.sim.tiles[l.cityTile >= 0 ? l.cityTile : CAPITALS[l.civ]]; }

  event(type, d) {
    const S = this.sim, L = d.lord, N = i => CIVS[i].name;
    if (['season', 'war', 'golden', 'victory'].includes(type)) this.phase();
    if (type === 'season') { this.queue = []; this.cur = null; $('banner').replaceChildren(); $('feed').replaceChildren(); this.notices = []; $('notice').replaceChildren(); }
    else if (type === 'join') this.feed(L, d.returning && L.honor >= 300 ? `${rankName(L.honor)} trở lại ${N(L.civ)}` : `vào ${N(L.civ)}`, L.civ);
    else if (type === 'war') this.notice('Khai chiến!', 'Nước nào giữ nhiều đất nhất khi hết giờ sẽ thắng');
    else if (type === 'golden') this.notice('Giờ vàng!', 'Quà tặng gọi quân gấp đôi, chiếm đất nhanh hơn', '#ffe27a');
    else if (type === 'age') this.notice(`${N(d.civ)} lên ${AGES[d.age].name}`, 'Kinh đô mở rộng, quân đánh mạnh hơn', CIVS[d.civ].light);
    else if (type === 'boss') this.notice('Chằn Tinh xuất hiện!', 'Nước gây sát thương nhiều nhất được thưởng vàng', '#d6ff9a');
    else if (type === 'bossDead') this.notice('Đã hạ Chằn Tinh!', `${N(d.civ)} nhận thưởng${d.hero ? `, công đầu ${short(d.hero.name, 18)}` : ''}`, CIVS[d.civ].light);
    else if (type === 'capitalFall') this.notice(`${N(d.civ)} thất thủ!`, `${d.lord ? short(d.lord.name, 18) + ' của ' : 'Quân '}${N(d.by)} đã phá kinh đô`, CIVS[d.by].light);
    else if (type === 'goldRain') this.notice('Mưa vàng!', `Mọi lãnh chúa nhận ${d.amount} vàng. Cảm ơn cả phòng đã thả tim`, '#ffd23f');
    else if (type === 'temple') { this.feed(d.lord, d.lord ? 'chiếm đền Trống Đồng' : `${N(d.civ)} chiếm đền Trống Đồng`, d.civ); }
    else if (type === 'fort' && d.lord) this.feed(d.lord, 'chiếm đồn', d.civ);
    else if (type === 'raze') this.feed(L, d.civ < 0 ? 'bị Chằn Tinh phá thành' : `bị ${N(d.civ)} đốt thành`, L.civ);
    else if (type === 'follow') this.push(L, 'cavalry', 1, CFG.followTroops, 'đã follow, được tặng kỵ binh', 1);
    else if (type === 'share') this.feed(L, `chia sẻ live, nhận ${CFG.shareGold} vàng`, L.civ);
    else if (type === 'wonder') this.feed(L, 'góp 100 vàng xây kỳ quan', L.civ);
    else if (type === 'cityUp') { const t = this.spot(L); if (L.cityTile >= 0) this.fly(t.x, t.z, CITY[L.level].name); }
    else if (type === 'need') { const t = this.spot(L); this.fly(t.x, t.z, `${short(L.name, 10)} cần ${d.need} vàng`, '#ffb9a8'); }
    else if (type === 'gift') this.push(L, d.unit, d.count, d.troops, `${UNITS[d.unit].name} ra trận`, d.coins);
  }
  liked(u, n) { const l = this.sim.lords.get(u.id); if (!l || this.flyT > 0 || this.sim.phase !== 'war') return; this.flyT = 0.35; const t = this.spot(l); this.fly(t.x, t.z, `+${n * CFG.goldPerLike} vàng`, '#ffb3c4', 1.2); }

  push(l, unit, count, troops, text, coins) {
    const key = l.id + unit, same = this.cur && this.cur.key === key ? this.cur : this.queue.find(q => q.key === key);
    if (same) { same.count += count; same.troops += troops; if (same === this.cur) { same.t = Math.max(same.t, 2); this.paint(same); } return; }
    if (this.queue.length > 7 && coins < 20) return;
    const it = { key, l, unit, count, troops, text, coins, t: coins >= 199 ? 4.5 : 2.8 };
    const i = this.queue.findIndex(q => q.coins < coins); i < 0 ? this.queue.push(it) : this.queue.splice(i, 0, it);
  }
  paint(q) {
    const B = $('banner'), d = el('div', 'bn'), c = CIVS[q.l.civ]; d.style.setProperty('--c', c.color); d.style.setProperty('--d', c.dark);
    const im = new Image(); im.src = this.icons[q.unit][q.l.civ]; im.alt = '';
    const w = el('div', 'who'); w.append(avatar(q.l, 46), el('span', '', short(q.l.name, 20))); const x = el('div', 'what', `${q.text}: ${fmt(q.troops)} quân`);
    d.append(im, w, x); if (q.count > 1) d.append(el('div', 'x', 'x' + q.count)); if (B.firstChild && this.shown === q) d.style.animation = 'none'; this.shown = q; B.replaceChildren(d);
  }

  label(key, cls, make) { let e = this.lb.get(key); if (!e) { e = el('div', 'lb ' + cls); make(e); this.labels.append(e); this.lb.set(key, e); } e.seen = this.frame; return e; }
  place(e, x, y, z, ay = -100) { const o = this.world.project(x, y, z, this.tmp); e.style.transform = `translate(${o.x.toFixed(1)}px,${o.y.toFixed(1)}px) translate(-50%,${ay}%)`; }

  update(dt) {
    const S = this.sim; this.frame = (this.frame || 0) + 1; this.t += dt; this.flyT -= dt;
    // đồng hồ trống đồng
    const s = Math.max(0, Math.ceil(S.time)), ck = `${(s / 60) | 0}:${String(s % 60).padStart(2, '0')}`; if ($('clock').textContent !== ck) { $('clock').textContent = ck; this.dial(); }
    if (this.nT > 0 && (this.nT -= dt) <= 0) this.nextNotice();
    if (this.feedT > 0 && (this.feedT -= dt) <= 0) $('feed').replaceChildren();
    // thông báo quà
    if (this.cur) { this.cur.t -= dt * (this.queue.length > 4 ? 2 : 1); if (this.cur.t <= 0) { this.cur = null; this.shown = null; $('banner').firstChild?.classList.add('out'); this.gap = 0.25; } }
    else if ((this.gap = (this.gap || 0) - dt) <= 0 && this.queue.length) { this.cur = this.queue.shift(); this.paint(this.cur); }
    this.tipT -= dt; if (this.tipT <= 0) { this.tipT = S.phase === 'war' ? 4.5 : 99; $('tip').innerHTML = S.phase === 'victory' ? 'Mùa mới sắp mở, chuẩn bị chọn nước' : S.phase === 'recruit' ? this.tips[0] : this.tipI % 4 === 3 ? (this.tipI++, `Còn ${fmt(S.likeGoal - S.likePool)} tim nữa là có Mưa vàng`) : this.tips[(this.tipI - ((this.tipI++ / 4) | 0)) % this.tips.length]; }
    this.slow -= dt; if (this.slow <= 0) { this.slow = 0.5; this.score(); }
    if (S.phase === 'victory') return;
    this.drawLabels();
  }

  drawLabels() {
    const S = this.sim, T = S.tiles;
    for (const c of S.civs) {
      const C = CIVS[c.i], e = this.label('k' + c.i, 'cap', e => { e.style.setProperty('--c', C.color); e.style.setProperty('--d', C.dark); e.innerHTML = '<b><i></i><span></span></b><u><s></s></u>'; e.querySelector('i').textContent = c.i + 1; e.querySelector('span').textContent = C.name; e.hp = e.querySelector('s'); e.u = e.querySelector('u'); });
      const h = c.hp / c.hpMax, show = h < 0.985; e.u.style.visibility = show ? 'visible' : 'hidden'; if (show) { e.hp.style.width = h * 100 + '%'; e.hp.style.background = h < 0.35 ? '#ff5a3c' : h < 0.65 ? '#ffc93c' : '#7ddb5a'; }
      this.place(e, T[c.cap].x, 2.5 + c.age * 0.22, T[c.cap].z);
      for (const i of c.slots) {
        const l = T[i].city; if (!l) continue;
        const e2 = this.label('c' + l.id, 'city', e => { e.append(avatar(l, 30), el('span', '', short(l.name, 9)), el('em')); e.em = e.lastChild; });
        if (e2.civ !== l.civ) { e2.civ = l.civ; e2.style.setProperty('--c', CIVS[l.civ].color); } if (e2.lv !== l.level) e2.em.textContent = e2.lv = l.level;
        this.place(e2, T[i].x, 0, T[i].z + 0.55, 0);
      }
    }
    const A = S.armies.filter(a => (a.lord && (a.gift || a.troops >= 30)) || a.troops >= 90).sort((a, b) => b.troops - a.troops).slice(0, 14);
    const named = new Set();
    for (const a of A) {
      const v = this.world.views.get(a.id); if (!v) continue;
      const first = a.lord && !named.has(a.lord); if (first) named.add(a.lord);
      const big = ['dragon', 'elephant', 'general', 'catapult'].includes(a.unit) || a.troops >= 400;
      const e = this.label('a' + a.id, 'army', e => { e.style.setProperty('--d', CIVS[a.civ].dark); if (a.lord) e.append(e.w = el('span', '', short(a.lord.name, 12))); e.n = el('div'); e.append(e.n); });
      if (e.w && e.first !== first) { e.first = first; e.w.style.display = first ? '' : 'none'; }
      if (e.big !== big) { e.big = big; e.classList.toggle('big', big); } const n = fmt(a.troops); if (e.v !== n) e.n.textContent = e.v = n;
      this.place(e, v.x, a.unit === 'dragon' ? 3.6 : a.unit === 'elephant' ? 2.3 : a.unit === 'general' ? 2.4 : a.unit === 'catapult' ? 1.9 : 1.2, v.z);
    }
    if (S.boss) { const e = this.label('b', 'boss', e => { e.append(el('div', '', 'Chằn Tinh')); e.insertAdjacentHTML('beforeend', '<u><s></s></u>'); e.hp = e.querySelector('s'); }); e.hp.style.width = Math.max(0, S.boss.hp / S.boss.max) * 100 + '%'; this.place(e, this.world.bossV.x, 3.9, this.world.bossV.z); }
    for (const [k, e] of this.lb) if (e.seen !== this.frame) { e.remove(); this.lb.delete(k); }
  }

  dial() {
    const S = this.sim, c = $('drumc').getContext('2d'), total = S.phase === 'war' ? S.warMinutes * 60 : S.phase === 'recruit' ? CFG.recruitSeconds : CFG.victorySeconds, f = Math.max(0, Math.min(1, S.time / total));
    c.clearRect(0, 0, 420, 420); c.drawImage(this.face, 0, 0);
    c.beginPath(); c.arc(210, 210, 112, 0, 7); c.fillStyle = '#1b0a07'; c.fill(); c.lineWidth = 7; c.strokeStyle = '#e8b64c'; c.stroke();
    c.lineWidth = 17; c.strokeStyle = '#1b0a07'; c.beginPath(); c.arc(210, 210, 200, 0, 7); c.stroke();
    c.strokeStyle = S.golden ? '#ff6a3c' : '#ffd873'; c.beginPath(); c.arc(210, 210, 200, -Math.PI / 2 + (1 - f) * Math.PI * 2, Math.PI * 1.5); c.stroke();
  }

  score() {
    const S = this.sim, lead = S.leader.i, sum = S.civs.reduce((a, c) => a + c.share, 0) || 1;
    S.civs.forEach((c, i) => {
      const d = this.cards[i], pc = Math.round(c.share * 100);
      if (d.pc !== pc) { d.pc = pc; const e = d.querySelector('.pc'); e.textContent = pc; e.append(el('small', '', '%')); }
      const ag = S.phase === 'recruit' ? `${c.members} người` : AGES[c.age].name; if (d.ag !== ag) d.querySelector('.ag').textContent = d.ag = ag;
      d.classList.toggle('lead', S.phase === 'war' && i === lead); this.segs[i].style.width = (c.share / sum) * (S.phase === 'recruit' ? 100 : Math.min(100, sum * 100)) + '%';
    });
    const left = S.likeGoal - S.likePool; $('goal').firstElementChild.style.width = (S.likePool / S.likeGoal) * 100 + '%'; $('goal').lastElementChild.textContent = S.phase === 'war' ? `Còn ${fmt(left)} tim nữa là có Mưa vàng` : 'Thả tim để gọi Mưa vàng';
    const B = $('board'); B.replaceChildren(...S.top(6).map((l, i) => { const d = el('div'); d.style.setProperty('--l', CIVS[l.civ].light); const n = el('span', 'n', l.name); n.style.color = CIVS[l.civ].light; d.append(el('em', '', i + 1), avatar(l, 42), n, el('span', 'r', `${CITY[l.level].name}, ${rankName(l.honor + l.merit)}`), el('span', 'p', fmt(l.merit))); return d; }));
  }

  victory(r) {
    const S = this.sim, W = $('win'), c = CIVS[r.win]; W.style.setProperty('--d', c.dark); W.replaceChildren(el('h2', '', `${c.name} thắng mùa ${S.season}`), el('p', '', `Giữ ${Math.round(r.order[0].share * 100)}% đất đai thiên hạ`));
    if (r.mvp) { const m = el('div', 'mvp'), t = el('div', '', short(r.mvp.name, 18)); t.prepend(el('small', '', 'Công thần khai quốc')); t.append(el('small', '', `${fmt(r.mvp.merit)} công trạng, chiếm ${r.mvp.tiles} ô đất`)); m.append(avatar(r.mvp, 130), t); W.append(m); }
    r.top.forEach((l, i) => { const d = el('div', 'row'), n = el('span', '', short(l.name, 18)); n.style.color = CIVS[l.civ].light; d.append(el('em', '', i + 1), avatar(l, 44), n, el('b', '', fmt(l.merit))); W.append(d); });
    const cr = el('div', 'cr'); S.crowns.forEach((n, i) => { const d = el('span'), q = el('i'); q.style.setProperty('--c', CIVS[i].color); d.append(q, `${n} lần thắng`); cr.append(d); }); W.append(cr);
  }
}
