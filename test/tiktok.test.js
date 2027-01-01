import test from 'node:test';
import assert from 'node:assert/strict';
import { EventEmitter } from 'node:events';
import WebSocket from 'ws';
import * as proto from 'tiktok-live-proto/v3';
import { Normalizer } from '../public/js/normalize.js';
import { TikTokRoom, cleanName, explain } from '../server/tiktok.js';
import { startServer } from '../server/server.js';

// Mã hóa rồi giải mã bằng đúng thư viện của TikTok connector để chắc chắn tên trường khớp với dữ liệu thật
const empty = new Uint8Array(0), full = (name, obj) => ({ ...proto[name].decode(empty), ...obj });
const trip = (name, obj) => proto[name].decode(proto[name].encode(full(name, obj)).finish());
const user = full('User', { id: '7001', nickname: 'Bé Na', displayId: 'bena99', avatarThumb: full('ImageModel', { urlList: ['https://p16.tiktokcdn.com/a.webp'] }) });
const WANT = { id: '7001', name: 'Bé Na', avatar: 'https://p16.tiktokcdn.com/a.webp' };

test('đọc đúng dữ liệu schema v3 của tiktok-live-connector 2.7', () => {
  const n = new Normalizer();
  assert.deepEqual(n.convert('chat', trip('WebcastChatMessage', { user, content: 'xây' })), { type: 'chat', user: WANT, text: 'xây' });
  assert.deepEqual(n.convert('like', trip('WebcastLikeMessage', { user, count: 15, total: '900' })), { type: 'like', user: WANT, count: 15 });
  assert.deepEqual(n.convert('follow', trip('WebcastSocialMessage', { user })), { type: 'follow', user: WANT });
  assert.deepEqual(n.convert('roomUser', trip('WebcastRoomUserSeqMessage', { total: '321' })), { type: 'viewers', count: 321 });
  const gift = (repeatCount, repeatEnd) => n.convert('gift', trip('WebcastGiftMessage', { user, giftId: '5655', groupId: '88', repeatCount, repeatEnd, gift: full('Gift', { id: '5655', name: 'Rose', diamondCount: 1, type: 1, combo: true }) }));
  assert.deepEqual(gift(1, 0), { type: 'gift', user: WANT, coins: 1, count: 1, name: 'Rose' });
  assert.equal(gift(5, 0).count, 4); assert.equal(gift(5, 1), null); assert.equal(gift(5, 1), null, 'tin kết thúc gửi lại không bị tính trùng');
  const big = n.convert('gift', trip('WebcastGiftMessage', { user, giftId: '9', repeatCount: 1, repeatEnd: 1, gift: full('Gift', { id: '9', name: 'Galaxy', diamondCount: 1000, type: 2 }) }));
  assert.equal(big.coins, 1000); assert.equal(big.count, 1);
});

test('đọc đúng dữ liệu dạng phẳng của TikFinity', () => {
  const n = new Normalizer(), u = { userId: '42', uniqueId: 'teo', nickname: 'Tèo', profilePictureUrl: 'https://x.tiktokcdn.com/b.jpg' };
  assert.deepEqual(n.convert('chat', { ...u, comment: '2' }), { type: 'chat', user: { id: '42', name: 'Tèo', avatar: 'https://x.tiktokcdn.com/b.jpg' }, text: '2' });
  assert.equal(n.convert('like', { ...u, likeCount: 7 }).count, 7);
  const g = (repeatCount, repeatEnd, giftType = 1) => n.convert('gift', { ...u, giftId: 5655, giftName: 'Rose', diamondCount: 1, giftType, repeatCount, repeatEnd });
  assert.equal(g(1, false).count, 1); assert.equal(g(3, false).count, 2); assert.equal(g(3, true), null); assert.equal(g(1, false).count, 1, 'chuỗi mới tính lại từ đầu'); assert.equal(g(4, true).count, 3); assert.equal(g(2, true).count, 2, 'chỉ nhận được tin kết thúc');
  assert.equal(g(1, true, 2).count, 1);
  assert.equal(n.convert('config', { a: 1 }), null); assert.equal(n.convert('gift', null), null);
});

test('ảnh đại diện không phải https thì bỏ', () => { const n = new Normalizer(); assert.equal(n.convert('follow', { userId: '1', nickname: 'x', profilePictureUrl: 'javascript:alert(1)' }).user.avatar, ''); });

test('làm sạch tên và giải thích lỗi bằng tiếng Việt', () => {
  for (const s of ['@bena99', 'bena99', 'https://www.tiktok.com/@bena99/live', ' bena99 ', 'https://www.tiktok.com/@bena99?lang=vi']) assert.equal(cleanName(s), 'bena99', s);
  class UserOfflineError extends Error {} assert.match(explain(new UserOfflineError('x'), 'a')[0], /chưa bật live/); assert.match(explain(new Error('429 Too Many Requests'), 'a')[0], /giới hạn/); assert.match(explain(new Error('[fetchRoomIdRoute] Failed to retrieve Room ID from all sources.\n  1. Failed to extract Room ID from HTML.'), 'a')[0], /Không thấy phòng live của @a/); assert.match(explain(new Error('getaddrinfo ENOTFOUND www.tiktok.com'), 'a')[0], /Kiểm tra mạng/);
});

class FakeConn extends EventEmitter { constructor(name, opt) { super(); FakeConn.last = this; this.name = name; this.opt = opt; } async connect() { if (FakeConn.fail) throw FakeConn.fail; } async disconnect() { this.closed = true; } }
const open = (port, role, origin) => new Promise((ok, no) => { const w = new WebSocket(`ws://127.0.0.1:${port}/ws?role=${role}`, origin ? { origin } : {}); w.msgs = []; w.on('message', m => w.msgs.push(JSON.parse(m))); w.on('open', () => ok(w)); w.on('error', no); });
const until = async f => { for (let i = 0; i < 100; i++) { const v = f(); if (v) return v; await new Promise(r => setTimeout(r, 10)); } throw new Error('hết giờ chờ'); };

test('server: TikTok => game, điều khiển từ xa => game, chặn trang lạ', async () => {
  const s = await startServer({ port: 0, room: new TikTokRoom(async () => ({ TikTokLiveConnection: FakeConn })) });
  try {
    const game = await open(s.port, 'game'), ctl = await open(s.port, 'control');
    ctl.send(JSON.stringify({ t: 'ctl', act: { a: 'connect', username: '@bena99' } }));
    await until(() => game.msgs.find(m => m.t === 'status' && m.s === 'ok')); assert.equal(FakeConn.last.name, 'bena99'); assert.equal(FakeConn.last.opt.processInitialData, false);
    FakeConn.last.emit('chat', trip('WebcastChatMessage', { user, content: '1' })); FakeConn.last.emit('chat', { user: null });
    const ev = await until(() => game.msgs.find(m => m.t === 'ev')); assert.deepEqual(ev.ev, { type: 'chat', user: WANT, text: '1' }); assert.ok(!ctl.msgs.some(m => m.t === 'ev'));
    ctl.send(JSON.stringify({ t: 'ctl', act: { a: 'boss' } })); await until(() => game.msgs.find(m => m.t === 'ctl' && m.act.a === 'boss'));
    FakeConn.last.emit('disconnected'); await until(() => game.msgs.find(m => m.s === 'err' && /nối lại/.test(m.text)));
    await assert.rejects(open(s.port, 'game', 'https://trang-la.example')); (await open(s.port, 'game', `http://127.0.0.1:${s.port}`)).close();
    const get = p => fetch(`http://127.0.0.1:${s.port}${p}`).then(r => r.status);
    assert.deepEqual(await Promise.all([get('/'), get('/control'), get('/js/main.js'), get('/..%2fpackage.json'), get('/%2e%2e/server/server.js')]), [200, 200, 200, 404, 404]);
  } finally { s.close(); }
});
