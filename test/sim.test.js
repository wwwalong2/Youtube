import test from 'node:test';
import assert from 'node:assert/strict';
import { Sim, parseCommand, rng, buildGrid, CAPITALS, bfs } from '../public/js/sim.js';
import { Demo } from '../public/js/demo.js';
import { CFG, unitForCoins } from '../public/js/config.js';

const U = (id, name = id) => ({ id, name, avatar: '' });
const run = (s, sec) => { for (let t = 0; t < sec; t += 1 / 30) s.step(1 / 30); };
const war = (o = {}) => { const s = new Sim({ seed: 42, ...o }); run(s, CFG.recruitSeconds + 0.1); assert.equal(s.phase, 'war'); return s; };
const chat = (s, id, text) => s.handle({ type: 'chat', user: U(id), text });

test('hiểu lệnh bình luận có dấu, không dấu, viết hoa', () => {
  assert.deepEqual(parseCommand('1'), { cmd: 'civ', civ: 0, attack: false });
  assert.deepEqual(parseCommand(' 4 '), { cmd: 'civ', civ: 3, attack: false });
  assert.deepEqual(parseCommand('3333'), { cmd: 'civ', civ: 2, attack: false });
  assert.deepEqual(parseCommand('ĐÁNH 2'), { cmd: 'civ', civ: 1, attack: true });
  assert.deepEqual(parseCommand('Đại Việt'), { cmd: 'civ', civ: 0, attack: false });
  assert.deepEqual(parseCommand('đánh ai cập'), { cmd: 'civ', civ: 2, attack: true });
  for (const [t, c] of [['Xây', 'build'], ['xay', 'build'], ['LÍNH', 'troops'], ['đền', 'temple'], ['thủ!', 'defend']]) assert.equal(parseCommand(t)?.cmd, c, t);
  for (const t of ['', '😀', 'em đến từ Cần Thơ nè', '5', '12', '100 điểm', 'chào anh 1 cái']) assert.equal(parseCommand(t), null, t);
});

test('bản đồ đối xứng nên bốn nước xuất phát ngang nhau', () => {
  const s = new Sim({ seed: 9 }); const g = buildGrid();
  for (const t of g) for (const n of t.n) if (n >= 0) assert.ok(g[n].n.includes(t.i), 'láng giềng phải hai chiều');
  const lands = s.civs.map(c => c.land); assert.equal(new Set(lands).size, 1);
  for (let seed = 1; seed < 40; seed++) {
    const m = new Sim({ seed }); const d = bfs(m.tiles, CAPITALS[0], t => t.type !== 'mountain' && t.type !== 'lake');
    for (const t of m.tiles) if (t.value > 0) assert.ok(d[t.i] >= 0, 'mọi ô đất phải đi tới được');
    for (const c of m.civs) { assert.equal(c.slots.length, CFG.citySlots); for (const i of c.slots) assert.ok(m.passable(m.tiles[i])); }
  }
});

test('gõ số để vào nước, lần sau gõ số nước khác là tấn công', () => {
  const s = war(); chat(s, 'a', '2'); const l = s.lords.get('a'); assert.equal(l.civ, 1); assert.ok(l.cityTile >= 0, 'có thành trên bản đồ');
  run(s, 2); chat(s, 'a', '3'); assert.equal(l.civ, 1); assert.equal(l.mode, 'attack'); assert.equal(l.target, 2);
  run(s, 2); chat(s, 'a', '2'); assert.equal(l.mode, 'defend');
});

test('người được tự xếp nước vẫn được tự chọn lại một lần', () => {
  const s = war(); chat(s, 'b', 'hello cả nhà'); const l = s.lords.get('b'); assert.ok(l); assert.equal(l.chosen, false);
  const want = (l.civ + 1) % 4; run(s, 2); chat(s, 'b', String(want + 1)); assert.equal(l.civ, want); assert.equal(l.chosen, true);
  assert.equal(s.civs.reduce((n, c) => n + c.members, 0), 1);
});

test('tim cho vàng, đủ vàng thì thành tự lên cấp dù không biết lệnh', () => {
  const s = war(); chat(s, 'c', '1'); const l = s.lords.get('c'); s.handle({ type: 'like', user: U('c'), count: 200 }); run(s, 1.5); assert.ok(l.level >= 2);
});

test('mốc tim chung tạo Mưa vàng đúng một lần mỗi mốc', () => {
  const s = war(); let n = 0; s.on(t => { if (t === 'goldRain') n++; }); chat(s, 'd', '1');
  for (let i = 0; i < CFG.likeGoalStart / 50; i++) s.handle({ type: 'like', user: U('d'), count: 50 });
  assert.equal(n, 1); assert.ok(s.likeGoal > CFG.likeGoalStart); assert.equal(s.likePool, 0);
});

test('quà gọi đúng binh chủng, bấm liên tục thì dồn quân', () => {
  assert.deepEqual([1, 4, 5, 20, 99, 199, 500, 1000, 5000, 44999].map(unitForCoins), ['infantry', 'infantry', 'archer', 'cavalry', 'catapult', 'general', 'elephant', 'dragon', 'meteor', 'meteor']);
  const s = war(); for (let i = 0; i < 5; i++) s.handle({ type: 'gift', user: U('e'), coins: 1, count: 1 });
  const mine = s.armies.filter(a => a.lord?.id === 'e'); assert.equal(mine.length, 1); assert.equal(mine[0].troops, CFG.giftBase * 5);
});

test('quà tặng lúc chọn nước không bị mất, ra quân khi khai chiến', () => {
  const s = new Sim({ seed: 3 }); s.handle({ type: 'gift', user: U('f'), coins: 500, count: 1 }); assert.equal(s.armies.length, 0);
  run(s, CFG.recruitSeconds + 0.1); assert.ok(s.armies.some(a => a.lord?.id === 'f' && a.unit === 'elephant'));
});

test('thiên thạch 5.000 xu chiếm đất cho người tặng', () => {
  const s = war(); run(s, 30); chat(s, 'm', '1'); const before = s.civs[0].land; s.handle({ type: 'gift', user: U('m'), coins: 5000, count: 1 }); run(s, 5); assert.ok(s.civs[0].land > before + 5); assert.equal(s.meteors.length, 0);
});

test('follow chỉ thưởng một lần mỗi mùa, chia sẻ có giãn cách', () => {
  const s = war(); let n = 0, k = 0; s.on(t => { if (t === 'follow') n++; if (t === 'share') k++; });
  for (let i = 0; i < 4; i++) { s.handle({ type: 'follow', user: U('g') }); s.handle({ type: 'share', user: U('g') }); } assert.equal(n, 1); assert.equal(k, 1);
});

test('Chằn Tinh phá thành người xem: thành mất, người chơi được dựng lại sau', () => {
  const s = war(), razed = []; for (let k = 0; k < 6; k++) chat(s, 'z' + k, '1'); s.on((t, d) => { if (t === 'raze') razed.push(d); });
  s.civs.forEach(c => { c.spawnT = 1e9; }); s.spawnBoss(); s.armies = []; s.boss.hp = s.boss.life = 1e9; s.boss.goal = 0;
  for (let t = 0; t < 60 && !razed.length; t += 1 / 30) { s.armies = []; s.step(1 / 30); }
  const r = razed[0]; assert.equal(r?.civ, -1); assert.equal(r.tile.city, null); assert.equal(r.lord.cityTile, -1);
  s.boss.life = 0; for (let t = 0; t < 20; t += 1 / 30) { s.armies = []; s.step(1 / 30); } assert.ok(r.lord.cityTile >= 0, 'được dựng thành lại');
});

test('sự kiện hỏng không làm sập game', () => {
  const s = war(); for (const e of [{ type: 'chat' }, { type: 'gift', user: {} }, { type: 'like', user: U('h'), count: NaN }, { type: 'gift', user: U('h'), coins: NaN, count: -3 }, { type: 'la', user: U('h') }, { type: 'chat', user: U('h'), text: null }]) s.handle(e);
  run(s, 3); assert.ok(s.armies.every(a => Number.isFinite(a.x + a.z + a.troops)));
});

test('chạy trọn mùa: có người thắng, lưu công trạng người thật, sang mùa mới', () => {
  const profiles = new Map(), s = new Sim({ seed: 5, profiles, warMinutes: 2 }), d = new Demo(e => s.handle(e), rng(8)); d.on = true; let res = null, seasons = 0; s.on((t, x) => { if (t === 'victory') res = x; if (t === 'season') seasons++; });
  chat(s, 'that', '1');
  for (let t = 0; t < 20 + 120 + 1; t += 1 / 30) { d.step(1 / 30); s.step(1 / 30); assert.ok(s.armies.length < 120); }
  assert.ok(res); assert.equal(s.crowns.reduce((a, b) => a + b), 1); assert.ok(profiles.has('that')); assert.equal(profiles.size, 1, 'không lưu người xem ảo');
  const share = s.civs.reduce((n, c) => n + c.share, 0); assert.ok(share > 0.5 && share <= 1.0001);
  run(s, CFG.victorySeconds + 0.5); assert.equal(seasons, 1); assert.equal(s.season, 2); assert.equal(s.phase, 'recruit'); assert.equal(s.lords.size, 0);
});

test('phòng rất đông (2.000 người) vẫn nhẹ', () => {
  const s = war(); for (let i = 0; i < 2000; i++) chat(s, 'p' + i, String(1 + (i % 4))); const t0 = performance.now(); const r = rng(1);
  for (let k = 0; k < 30 * 20; k++) { for (let j = 0; j < 4; j++) { const id = 'p' + ((r() * 2000) | 0); s.handle(r() < 0.5 ? { type: 'like', user: U(id), count: 10 } : { type: 'chat', user: U(id), text: ['lính', 'xây', '1', 'đền'][(r() * 4) | 0] }); } s.step(1 / 30); }
  const ms = (performance.now() - t0) / 600; assert.ok(ms < 8, `mỗi bước ${ms.toFixed(2)}ms`); assert.ok(s.armies.length <= 4 * (CFG.maxArmiesPerCiv + 14));
});
