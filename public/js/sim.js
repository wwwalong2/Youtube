// Lõi mô phỏng: thuần logic, không đụng tới DOM hay đồ họa, chạy được cả trong Node để test.
import { CFG, CIVS, UNITS, AGES, CITY, COMMANDS, unitForCoins } from './config.js';

export const ROWS = 17, COLS = 13, HEX_W = Math.sqrt(3);
const BLOCK = { mountain: 1, lake: 1 };
const VALUE = { gold: 3, fort: 6, temple: 15, capital: 5 };

export function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// ---------- Lưới lục giác: hàng chẵn 13 ô, hàng lẻ 12 ô => đối xứng cả hai trục, công bằng cho 4 nước ----------
const cols = r => (r & 1 ? COLS - 1 : COLS);
const START = [];
{ let n = 0; for (let r = 0; r < ROWS; r++) { START.push(n); n += cols(r); } }
export const at = (r, c) => (r < 0 || r >= ROWS || c < 0 || c >= cols(r) ? -1 : START[r] + c);

export function buildGrid() {
  const tiles = [];
  for (let r = 0; r < ROWS; r++) for (let c = 0; c < cols(r); c++) {
    tiles.push({
      i: tiles.length, r, c,
      x: (c + (r & 1 ? 0.5 : 0) - (COLS - 1) / 2) * HEX_W,
      z: (r - (ROWS - 1) / 2) * 1.5,
      type: 'grass', owner: -1, value: 1, guard: 0, guardMax: 0, city: null, n: null,
    });
  }
  for (const t of tiles) {
    const { r, c } = t, o = r & 1;
    t.n = [at(r, c + 1), at(r + 1, o ? c + 1 : c), at(r + 1, o ? c : c - 1), at(r, c - 1), at(r - 1, o ? c : c - 1), at(r - 1, o ? c + 1 : c)];
  }
  return tiles;
}
const mirrorC = i => t => at(t.r, cols(t.r) - 1 - t.c);
const mirC = mirrorC(0);
const mirR = t => at(ROWS - 1 - t.r, t.c);

export function bfs(tiles, from, pass) {
  const d = new Int16Array(tiles.length).fill(-1), q = [from];
  d[from] = 0;
  for (let h = 0; h < q.length; h++) for (const n of tiles[q[h]].n) {
    if (n < 0 || d[n] >= 0 || (pass && !pass(tiles[n]))) continue;
    d[n] = d[q[h]] + 1; q.push(n);
  }
  return d;
}

export const CAPITALS = [at(2, 2), at(2, 10), at(14, 2), at(14, 10)];
export const TEMPLE = at(8, 6);
export const FORTS = [at(2, 6), at(8, 1), at(8, 11), at(14, 6)];

function generate(tiles, rand) {
  const d0 = bfs(tiles, CAPITALS[0]), dT = bfs(tiles, TEMPLE);
  const nearFort = new Set();
  for (const f of FORTS) { nearFort.add(f); tiles[f].n.forEach(n => nearFort.add(n)); }
  for (let tries = 0; tries < 40; tries++) {
    for (const t of tiles) { t.type = 'grass'; t.owner = -1; t.value = 1; t.guard = t.guardMax = 0; t.city = null; }
    let gold = 0;
    for (const t of tiles) {
      if (t.r > 8 || t.c > (cols(t.r) - 1) / 2) continue;
      if (d0[t.i] <= 2 || dT[t.i] <= 1 || nearFort.has(t.i)) continue;
      const k = rand();
      let type = k < 0.13 ? 'mountain' : k < 0.2 ? 'lake' : k < 0.42 ? 'forest' : k < 0.52 ? 'hill' : 'grass';
      if (type === 'grass' && gold < 2 && d0[t.i] >= 3 && rand() < 0.25) { type = 'gold'; gold++; }
      const m = tiles[mirC(t)];
      for (const s of [t, m, tiles[mirR(t)], tiles[mirR(m)]]) s.type = type;
    }
    for (const i of CAPITALS) tiles[i].type = 'capital';
    for (const i of FORTS) { tiles[i].type = 'fort'; tiles[i].guard = tiles[i].guardMax = 70; }
    tiles[TEMPLE].type = 'temple'; tiles[TEMPLE].guard = tiles[TEMPLE].guardMax = 220;
    for (const t of tiles) t.value = BLOCK[t.type] ? 0 : VALUE[t.type] || 1;
    const reach = bfs(tiles, CAPITALS[0], t => !BLOCK[t.type]);
    if (tiles.every(t => BLOCK[t.type] || reach[t.i] >= 0)) return;
  }
  for (const t of tiles) if (BLOCK[t.type]) { t.type = 'grass'; t.value = 1; }
}

export const stripVN = s => String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd').replace(/Đ/g, 'D').toLowerCase().replace(/[^a-z0-9 ]+/g, ' ').replace(/\s+/g, ' ').trim();

// Bình luận => lệnh. Chỉ nhận câu ngắn để không hiểu nhầm câu trò chuyện bình thường.
export function parseCommand(text) {
  const s = stripVN(text);
  if (!s) return null;
  const m = s.match(/^(?:(phe|nuoc|team|theo|vao|chon|ve|danh|tan cong|diet|attack) )?([1-4])(?: \2)*$/);
  if (m) return { cmd: 'civ', civ: +m[2] - 1, attack: /danh|tan cong|diet|attack/.test(m[1] || '') };
  const rep = s.match(/^([1-4])\1+$/);
  if (rep) return { cmd: 'civ', civ: +rep[1] - 1, attack: false };
  if (s.split(' ').length > 4) return null;
  for (let i = 0; i < CIVS.length; i++) for (const a of CIVS[i].alias) {
    if (s === a) return { cmd: 'civ', civ: i, attack: false };
    if (s === 'danh ' + a || s === 'diet ' + a) return { cmd: 'civ', civ: i, attack: true };
    if (s === 'theo ' + a || s === 'phe ' + a || s === 'nuoc ' + a || s === 'vao ' + a) return { cmd: 'civ', civ: i, attack: false };
  }
  for (const cmd of Object.keys(COMMANDS)) if (COMMANDS[cmd].includes(s)) return { cmd };
  return null;
}

const dist2 = (a, b) => (a.x - b.x) ** 2 + (a.z - b.z) ** 2;
const force = n => Math.pow(Math.max(n, 0), 0.8) * 0.22;

export class Sim {
  constructor({ seed = (Math.random() * 1e9) | 0, profiles = new Map(), crowns = [0, 0, 0, 0], season = 1, warMinutes } = {}) {
    this.handlers = [];
    this.profiles = profiles;
    this.crowns = crowns;
    this.season = season;
    this.seed = seed;
    this.warMinutes = warMinutes || CFG.warMinutes;
    this.tiles = buildGrid();
    this.totalLikes = 0;
    this.paused = false;
    this.startSeason();
  }
  on(fn) { this.handlers.push(fn); }
  emit(type, data = {}) { for (const h of this.handlers) h(type, data); }

  startSeason() {
    if (this.nextMinutes) { this.warMinutes = this.nextMinutes; this.nextMinutes = 0; }
    this.rand = rng(this.seed++);
    generate(this.tiles, this.rand);
    this.distCap = CAPITALS.map(c => bfs(this.tiles, c, t => !BLOCK[t.type] || t.i === c));
    this.totalValue = this.tiles.reduce((s, t) => s + t.value, 0);
    this.lords = new Map();
    this.armies = [];
    this.nextId = 1;
    this.boss = null;
    this.bossDone = 0;
    this.meteors = [];
    this.phase = 'recruit';
    this.time = CFG.recruitSeconds;
    this.golden = false;
    this.likePool = 0;
    this.likeGoal = CFG.likeGoalStart;
    this.slowT = 0;
    this.result = null;
    // 6 ô đặt thành của người xem quanh kinh đô (tính cho nước 1 rồi lấy đối xứng)
    const d = bfs(this.tiles, CAPITALS[0]);
    const ring = this.tiles.filter(t => d[t.i] === 2).sort((a, b) => {
      const A = this.tiles[CAPITALS[0]];
      return Math.atan2(a.z - A.z, a.x - A.x) - Math.atan2(b.z - A.z, b.x - A.x);
    });
    const s0 = ring.filter((_, i) => i % 2 === 0).slice(0, CFG.citySlots).map(t => t.i);
    const slots = [s0, s0.map(i => mirC(this.tiles[i])), s0.map(i => mirR(this.tiles[i])), s0.map(i => mirC(this.tiles[mirR(this.tiles[i])]))];
    this.civs = CIVS.map((_, i) => ({
      i, cap: CAPITALS[i], hp: 1500, hpMax: 1500, hitT: 99, shield: 0, age: 0, culture: 0,
      spawnT: 2 + i * 0.4, land: 0, share: 0, members: 0, slots: slots[i], falls: 0,
    }));
    for (const c of this.civs) {
      this.tiles[c.cap].owner = c.i;
      for (const n of this.tiles[c.cap].n) this.tiles[n].owner = c.i;
    }
    this.count();
    this.emit('season', { season: this.season });
  }

  count() {
    for (const c of this.civs) c.land = 0;
    for (const t of this.tiles) if (t.owner >= 0) this.civs[t.owner].land += t.value;
    for (const c of this.civs) c.share = c.land / this.totalValue;
  }
  get allied() { return this.phase === 'war' && this.leader.share > 0.42; }
  get leader() { return this.civs.reduce((a, b) => (b.land > a.land ? b : a)); }

  // ================= Người xem =================
  ensureLord(user, civ, chosen) {
    let l = this.lords.get(user.id);
    if (l) { if (user.avatar) l.avatar = user.avatar; if (user.name) l.name = user.name; return l; }
    if (civ == null) {
      const min = Math.min(...this.civs.map(c => c.members));
      const pool = this.civs.filter(c => c.members === min);
      civ = pool.reduce((a, b) => (b.land < a.land ? b : a)).i;
    }
    const p = this.profiles.get(user.id);
    l = {
      id: user.id, name: user.name || 'Ẩn danh', avatar: user.avatar || '', bot: !!user.bot, civ, chosen: !!chosen,
      level: 1, gold: CFG.startGold, merit: 0, tiles: 0, coins: 0, likes: 0, mode: null, target: -1, cityTile: -1,
      spawnT: 3 + this.rand() * 4, cool: 0, chatT: 0, shareT: 0, relocT: 0, followed: false, honor: p ? p.honor : 0,
    };
    if (p && p.honor >= 1200) { l.level = 2; }
    this.lords.set(user.id, l);
    this.civs[civ].members++;
    this.assignCities(civ);
    this.emit('join', { lord: l, returning: !!p });
    return l;
  }
  switchCiv(l, civ) {
    if (l.cityTile >= 0) { this.tiles[l.cityTile].city = null; l.cityTile = -1; }
    this.civs[l.civ].members--;
    l.civ = civ; l.chosen = true; l.mode = null; l.target = -1;
    this.civs[civ].members++;
    for (const a of this.armies) if (a.lord === l) a.lord = null;
    this.assignCities(civ);
    this.emit('join', { lord: l, returning: false });
  }

  // Cửa vào duy nhất cho mọi sự kiện từ TikTok / TikFinity / bot
  handle(ev) {
    if (this.phase === 'victory' && ev.type !== 'like') return;
    const u = ev.user;
    if (ev.type !== 'viewers' && (!u || !u.id)) return;
    if (ev.type === 'chat') this.chat(u, ev.text);
    else if (ev.type === 'like') this.like(u, ev.count || 1);
    else if (ev.type === 'gift') this.gift(u, ev);
    else if (ev.type === 'follow') this.follow(u);
    else if (ev.type === 'share') this.share(u);
  }

  chat(u, text) {
    const k = parseCommand(text);
    let l = this.lords.get(u.id);
    if (!l) {
      if (k && k.cmd === 'civ') { this.ensureLord(u, k.civ, true); return; }
      if (!CFG.autoJoinOnComment && !k) return;
      l = this.ensureLord(u);
      if (!k) return;
    }
    if (u.avatar) l.avatar = u.avatar;
    if (l.chatT <= 0) { l.gold += CFG.goldPerComment; l.chatT = 3; }
    if (!k || l.cool > 0) return;
    l.cool = 1.2;
    if (k.cmd === 'civ') {
      if (!l.chosen && !k.attack && k.civ !== l.civ) return this.switchCiv(l, k.civ);
      l.chosen = true;
      if (k.civ === l.civ) this.order(l, 'defend'); else this.order(l, 'attack', k.civ);
    } else if (k.cmd === 'build') this.build(l, true);
    else if (k.cmd === 'troops') this.train(l, true);
    else if (k.cmd === 'temple') this.order(l, 'temple');
    else if (k.cmd === 'defend') this.order(l, 'defend');
  }

  order(l, mode, target = -1) {
    l.mode = mode; l.target = target;
    for (const a of this.armies) if (a.lord === l) { a.mode = mode; a.target = target; a.path = []; a.goal = -1; }
    this.train(l, false);
    this.emit('order', { lord: l, mode, target });
  }

  build(l, asked) {
    if (l.level >= CITY.length - 1) {
      if (asked && l.gold >= 100) { l.gold -= 100; l.merit += 50; this.culture(l.civ, 150); this.emit('wonder', { lord: l }); }
      return false;
    }
    const cost = CITY[l.level + 1].cost;
    if (l.gold < cost) { if (asked) this.emit('need', { lord: l, need: cost }); return false; }
    l.gold -= cost; l.level++; l.merit += cost * 0.5;
    this.culture(l.civ, cost);
    if (l.cityTile >= 0) this.claim(l.cityTile, l.civ);
    this.emit('cityUp', { lord: l });
    return true;
  }

  train(l, asked) {
    if (this.phase !== 'war') return;
    const g = Math.min(Math.floor(l.gold), 300);
    if (g < 20) { if (asked) this.emit('need', { lord: l, need: 20 }); return; }
    l.gold -= g;
    const n = Math.round(g * 0.5 * (1 + l.level * 0.12));
    l.merit += n * 0.5;
    this.raise(l.civ, l, l.level >= 4 ? 'cavalry' : l.level >= 3 ? 'archer' : 'infantry', n, false);
  }

  like(u, n) {
    n = Math.min(Math.max(n | 0, 0), 500);
    this.totalLikes += n;
    const l = this.lords.get(u.id);
    if (l) { l.likes += n; l.gold += n * CFG.goldPerLike; l.merit += n * 0.25; this.culture(l.civ, n * 0.5); }
    if (this.phase !== 'war') return;
    this.likePool += n;
    if (this.likePool >= this.likeGoal) {
      this.likePool -= this.likeGoal;
      this.likeGoal = Math.round(this.likeGoal * CFG.likeGoalGrow / 100) * 100;
      this.likePool = Math.min(this.likePool, this.likeGoal - 1);
      this.goldRain();
    }
  }
  goldRain() {
    for (const l of this.lords.values()) l.gold += CFG.goldRain;
    for (const c of this.civs) c.spawnT = 0.1;
    this.emit('goldRain', { amount: CFG.goldRain });
  }

  gift(u, { coins = 1, count = 1, name = '' }) {
    coins = Math.max(1, coins | 0); count = Math.max(1, count | 0);
    const l = this.ensureLord(u), total = coins * count, unit = unitForCoins(coins);
    l.coins += total; l.merit += total * 10; l.gold += total * 2;
    this.culture(l.civ, total * 2);
    const boost = this.phase === 'war' && this.golden ? 2 : 1;
    const troops = Math.round(CFG.giftBase * Math.pow(coins, CFG.giftPower) * count * boost);
    if (this.phase === 'recruit') { l.pending = l.pending || {}; l.pending[unit] = (l.pending[unit] || 0) + troops; }
    else if (this.phase === 'war') this.summon(l, unit, troops);
    this.emit('gift', { lord: l, unit, troops, coins, count, total, name });
  }
  summon(l, unit, troops) {
    if (unit === 'meteor') {
      this.meteorStrike(l);
      this.raise(l.civ, l, 'dragon', Math.round(troops * 0.4), true);
    } else this.raise(l.civ, l, unit, troops, true);
  }

  follow(u) {
    const l = this.ensureLord(u);
    if (l.followed) return;
    l.followed = true; l.gold += 40;
    if (this.phase === 'war') this.raise(l.civ, l, 'cavalry', CFG.followTroops, true);
    else { l.pending = l.pending || {}; l.pending.cavalry = (l.pending.cavalry || 0) + CFG.followTroops; }
    this.emit('follow', { lord: l });
  }
  share(u) {
    const l = this.ensureLord(u);
    if (l.shareT > 0) return;
    l.shareT = 30; l.gold += CFG.shareGold;
    const c = this.civs[l.civ];
    c.hp = Math.min(c.hpMax, c.hp + 150);
    this.emit('share', { lord: l });
  }

  culture(civ, n) {
    const c = this.civs[civ];
    c.culture += n / Math.max(1, this.lords.size / 40);
    while (c.age < AGES.length - 1 && c.culture >= AGES[c.age + 1].need) {
      c.age++;
      const add = 500; c.hpMax += add; c.hp = Math.min(c.hpMax, c.hp + add);
      this.emit('age', { civ: c.i, age: c.age });
    }
  }

  // Thành của người xem: 6 lãnh chúa mạnh nhất mỗi nước được đứng trên bản đồ
  assignCities(civ) {
    const c = this.civs[civ];
    const list = [...this.lords.values()].filter(l => l.civ === civ && l.relocT <= 0).sort((a, b) => b.level * 400 + b.merit - a.level * 400 - a.merit);
    const top = list.slice(0, c.slots.length);
    for (const l of top) {
      if (l.cityTile >= 0) continue;
      let s = c.slots.find(i => !this.tiles[i].city && (this.tiles[i].owner === civ || this.tiles[i].owner === -1));
      if (s == null) {
        const weak = list.filter(o => o.cityTile >= 0 && !top.includes(o)).pop();
        if (!weak || l.merit < weak.merit * 1.2 + 30) continue;
        s = weak.cityTile; weak.cityTile = -1; this.tiles[s].city = null;
      }
      l.cityTile = s; this.tiles[s].city = l;
      if (this.tiles[s].owner !== civ) this.setOwner(this.tiles[s], civ);
      this.claim(s, civ);
      this.emit('city', { lord: l });
    }
  }
  claim(i, civ) {
    for (const n of this.tiles[i].n) {
      const t = this.tiles[n];
      if (t && t.owner === -1 && !BLOCK[t.type] && !t.guard) this.setOwner(t, civ);
    }
    this.count();
  }

  setOwner(t, civ, army) {
    const prev = t.owner;
    if (prev === civ) return;
    t.owner = civ;
    if (prev >= 0) this.civs[prev].land -= t.value;
    if (civ >= 0) this.civs[civ].land += t.value;
    if (prev >= 0) this.civs[prev].share = this.civs[prev].land / this.totalValue;
    if (civ >= 0) this.civs[civ].share = this.civs[civ].land / this.totalValue;
    if (t.city && t.city.civ !== civ) {
      const l = t.city;
      t.city = null; l.cityTile = -1; l.relocT = 12; l.level = Math.max(1, l.level - 1);
      this.emit('raze', { lord: l, tile: t, by: army && army.lord, civ });
    }
    if (army && army.lord) { army.lord.tiles++; army.lord.merit += t.value * 2; }
    this.emit('capture', { tile: t, prev, civ, army });
    if (t.type === 'temple' && civ >= 0) this.emit('temple', { civ, lord: army && army.lord });
    else if (t.type === 'fort' && civ >= 0) this.emit('fort', { civ, tile: t });
  }

  // ================= Quân đội =================
  raise(civ, lord, unit, troops, gift, mode) {
    troops = Math.max(1, Math.round(troops));
    if (lord) {
      const same = this.armies.find(a => a.lord === lord && a.unit === unit && a.troops > 0);
      if (same) {
        same.troops += troops; same.peak = Math.max(same.peak, same.troops); same.gift = same.gift || gift;
        this.emit('reinforce', { army: same, troops });
        return same;
      }
    }
    const mine = this.armies.filter(a => a.civ === civ);
    if ((!gift && mine.length >= CFG.maxArmiesPerCiv) || mine.length >= CFG.maxArmiesPerCiv + 14) {
      const host = mine.filter(a => !UNITS[a.unit].fly).sort((a, b) => a.troops - b.troops)[0];
      if (host) { host.troops += troops; host.peak = Math.max(host.peak, host.troops); this.emit('reinforce', { army: host, troops, lord }); return host; }
    }
    const from = lord && lord.cityTile >= 0 ? lord.cityTile : this.civs[civ].cap;
    const T = this.tiles[from], ang = this.rand() * Math.PI * 2;
    const a = {
      id: this.nextId++, civ, lord, unit, troops, peak: troops, gift: !!gift, tile: from, x: T.x + Math.cos(ang) * 0.7, z: T.z + Math.sin(ang) * 0.7,
      ox: Math.cos(ang) * 0.34, oz: Math.sin(ang) * 0.34, dx: 0, dz: civ < 2 ? 1 : -1,
      mode: mode || (lord && lord.mode) || 'expand', target: lord ? lord.target : -1,
      goal: -1, path: [], cap: 0, state: 'march', foe: null, age: 0, burnT: 0,
    };
    this.armies.push(a);
    this.emit('spawn', { army: a });
    return a;
  }

  meteorStrike(l) {
    const foes = this.civs.filter(c => c.i !== l.civ).sort((a, b) => b.land - a.land);
    const target = l.mode === 'attack' && l.target >= 0 && l.target !== l.civ ? l.target : foes[0].i;
    const pool = this.tiles.filter(t => t.owner === target && t.type !== 'capital');
    for (let k = 0; k < 5 && pool.length; k++) {
      const t = pool.splice((this.rand() * pool.length) | 0, 1)[0];
      this.meteors.push({ tile: t, t: 1.2 + k * 0.55, civ: l.civ, lord: l, fall: 1.1 });
    }
  }
  stepMeteors(dt) {
    for (const m of this.meteors) {
      const was = m.t; m.t -= dt;
      if (was > m.fall && m.t <= m.fall) this.emit('meteorFall', { tile: m.tile, time: m.fall });
      if (m.t <= 0) {
        for (const a of this.armies) if (a.civ !== m.civ && dist2(a, m.tile) < 6.5) a.troops *= 0.3;
        for (const t of [m.tile, ...m.tile.n.map(n => this.tiles[n]).filter(Boolean)]) {
          if (BLOCK[t.type] || t.type === 'capital') continue;
          t.guard = 0;
          this.setOwner(t, m.civ, { lord: m.lord, civ: m.civ });
        }
        this.emit('meteorHit', { tile: m.tile });
      }
    }
    this.meteors = this.meteors.filter(m => m.t > 0);
  }

  atkMul(civ) {
    const c = this.civs[civ];
    return (1 + c.age * 0.12) * (this.tiles[TEMPLE].owner === civ ? 1.2 : 1) * (c.share < 0.13 ? 1.4 : 1) * (this.allied && this.leader !== c ? 1.3 : 1);
  }

  passable = t => !BLOCK[t.type] && t.type !== 'capital';

  pickGoal(a) {
    const T = this.tiles, d = bfs(T, a.tile, this.passable), lead = this.leader.i;
    const home = this.distCap[a.civ];
    let best = -1, bs = 1e9;
    const capGoal = (civ, bonus) => { // tiến tới sát kinh đô địch để công thành
      const c = this.civs[civ];
      if (c.shield > 0 || a.troops < 45) return;
      for (const n of T[c.cap].n) if (d[n] >= 0) { const s = d[n] + bonus; if (s < bs) { bs = s; best = n; a.siege = civ; } }
    };
    a.siege = -1;
    if (a.mode === 'temple') {
      if (T[TEMPLE].owner !== a.civ) best = TEMPLE;
      else for (const n of T[TEMPLE].n) if (d[n] >= 0 && T[n].owner !== a.civ && d[n] < bs) { bs = d[n]; best = n; }
    } else if (a.mode === 'boss' && this.boss) {
      best = this.boss.tile;
      if (d[best] < 0) best = -1;
    } else if (a.mode === 'attack' && a.target >= 0) {
      const capD = this.distCap[a.target];
      for (const t of T) if (t.owner === a.target && d[t.i] > 0 && this.passable(t)) {
        const s = d[t.i] + capD[t.i] * 0.25 + this.rand() * 1.2;
        if (s < bs) { bs = s; best = t.i; }
      }
      capGoal(a.target, a.troops > 150 ? 0.5 : 3);
    } else if (a.mode === 'defend') {
      for (const t of T) if (t.owner !== a.civ && d[t.i] > 0 && home[t.i] <= 6 && this.passable(t) && t.guard < a.troops) {
        const s = d[t.i] + home[t.i] * 0.8 + this.rand();
        if (s < bs) { bs = s; best = t.i; }
      }
    }
    if (best < 0) {
      for (const t of T) {
        if (t.owner === a.civ || d[t.i] <= 0 || !this.passable(t)) continue;
        if (t.guard > a.troops * 0.9) continue;
        let s = d[t.i] - (t.value - 1) * 0.35 + this.rand() * 1.6;
        if (t.owner >= 0) s += t.owner === lead ? (this.allied ? -2.2 : -0.9) : this.allied ? 2.5 : 0.6;
        if (s < bs) { bs = s; best = t.i; }
      }
      if (UNITS[a.unit].siege >= 1.5) for (const c of this.civs) if (c.i !== a.civ) capGoal(c.i, c.i === lead ? 1 : 3);
    }
    if (best < 0) return false;
    a.goal = best;
    // lần ngược đường đi
    const path = [];
    for (let cur = best; cur !== a.tile && d[cur] > 0;) {
      path.push(cur);
      const opts = T[cur].n.filter(n => n >= 0 && d[n] === d[cur] - 1);
      cur = opts[(this.rand() * opts.length) | 0];
    }
    a.path = path.reverse();
    return true;
  }

  stepArmies(dt) {
    const A = this.armies, generals = A.filter(a => a.unit === 'general');
    for (const a of A) {
      const U = UNITS[a.unit];
      a.age += dt; a.foe = null;
      let bd = U.range * U.range * 1.0, foe = null;
      for (const b of A) {
        if (b.civ === a.civ || b.troops <= 0) continue;
        const d = dist2(a, b);
        if (d < bd) { bd = d; foe = b; }
      }
      const B = this.boss;
      if (B && B.hp > 0 && dist2(a, B) < (U.range + 0.9) ** 2 && (!foe || a.mode === 'boss')) foe = B;
      a.foe = foe;
    }
    const mul = this.civs.map(c => this.atkMul(c.i));
    for (const a of A) {
      if (a.troops <= 0) continue;
      const U = UNITS[a.unit], foe = a.foe;
      let atk = U.atk * mul[a.civ];
      if (!U.aura) for (const g of generals) if (g.civ === a.civ && dist2(g, a) < 12) { atk *= 1.35; break; }
      const dmg = force(a.troops) * atk * dt;
      if (a.troops > 60 && this.tiles[a.tile].owner !== a.civ) a.troops -= a.troops * 0.006 * dt;
      if (foe) {
        if (foe === this.boss) { foe.hp -= dmg; foe.by[a.civ] += dmg; if (a.lord) { foe.lords.set(a.lord, (foe.lords.get(a.lord) || 0) + dmg); } }
        else { foe.hurt = (foe.hurt || 0) + dmg; if (foe.hurt > 0) foe.hitBy = a; }
      }
      if (U.fly) { this.stepFly(a, U, dt, atk); continue; }
      if (foe) {
        a.state = 'fight';
        const d = Math.sqrt(dist2(a, foe)) || 1;
        a.dx = (foe.x - a.x) / d; a.dz = (foe.z - a.z) / d;
        const stop = foe === this.boss ? 1.5 : 0.95;
        if (U.range < 2 && d > stop) { a.x += a.dx * dt * 0.9; a.z += a.dz * dt * 0.9; }
        continue;
      }
      // công kinh đô
      if (a.siege >= 0 && a.tile === a.goal && !a.path.length) {
        const c = this.civs[a.siege];
        if (c.shield <= 0) {
          a.state = 'siege';
          const C = this.tiles[c.cap], d = Math.sqrt(dist2(a, C)) || 1;
          a.dx = (C.x - a.x) / d; a.dz = (C.z - a.z) / d;
          this.hitCapital(c, dmg * U.siege, a);
          if (this.tiles[a.tile].owner !== a.civ) this.capturing(a, this.tiles[a.tile], U, dt, dmg);
          continue;
        }
        a.siege = -1;
      }
      const here = this.tiles[a.tile];
      if (here.owner !== a.civ && this.passable(here)) { this.capturing(a, here, U, dt, dmg); continue; }
      if (!a.path.length) {
        a.wait = (a.wait || 0) - dt;
        if (a.wait > 0) { a.state = 'idle'; continue; }
        if (!this.pickGoal(a)) { a.wait = 1; continue; }
      }
      // di chuyển
      a.state = 'march';
      const n = this.tiles[a.path[0]];
      if (n == null) { a.path = []; continue; }
      const tx = n.x + a.ox, tz = n.z + a.oz, d = Math.hypot(tx - a.x, tz - a.z), step = U.speed * HEX_W * dt;
      if (d <= step + 0.04) { a.x = tx; a.z = tz; a.tile = n.i; a.path.shift(); a.cap = 0; }
      else { a.dx = (tx - a.x) / d; a.dz = (tz - a.z) / d; a.x += a.dx * step; a.z += a.dz * step; }
    }
    // kinh đô tự vệ
    for (const c of this.civs) {
      const C = this.tiles[c.cap]; let best = null, bd = 9.5;
      for (const a of A) if (a.civ !== c.i && a.troops > 0) { const d = dist2(a, C); if (d < bd) { bd = d; best = a; } }
      c.shoot = best;
      if (best) best.hurt = (best.hurt || 0) + (4 + c.age * 3) * dt;
    }
    for (const a of A) if (a.hurt) { a.troops -= a.hurt; a.hurt = 0; }
    for (const a of A) if (a.troops < 1) this.emit('armyDead', { army: a });
    this.armies = A.filter(a => a.troops >= 1);
  }

  capturing(a, t, U, dt, dmg) {
    a.state = 'capture';
    if (t.guard > 0) { // đồn, đền có lính gác
      a.state = 'siege'; a.dx *= 0.98;
      t.guard -= dmg * 1.3; a.troops -= force(t.guard + 10) * 0.45 * dt; t.hitT = 0;
      if (t.guard > 0) return;
      t.guard = 0;
    }
    a.cap += dt;
    const slow = this.golden ? 0.6 : 1;
    if (a.cap < U.cap * slow) return;
    a.cap = 0;
    a.troops -= this.captureCost(t, a.civ);
    this.setOwner(t, a.civ, a);
    if (t.guardMax) t.guard = 25;
    if (U.trample) for (const n of t.n) {
      const s = this.tiles[n];
      if (s && s.owner !== a.civ && this.passable(s) && !s.guard && this.rand() < 0.6) { a.troops -= this.captureCost(s, a.civ) * 0.5; this.setOwner(s, a.civ, a); }
    }
  }
  captureCost(t, civ) {
    let c = t.owner < 0 ? 1.5 : 3;
    if (t.city) c *= 1 + t.city.level;
    if (t.owner >= 0 && this.distCap[t.owner][t.i] === 1) c *= 2;
    if (this.allied && t.owner === this.leader.i) c *= 0.6; // các nước liên minh chống nước quá mạnh
    return this.golden ? c * 0.6 : c;
  }

  stepFly(a, U, dt, atk) {
    a.state = 'march';
    a.retarget = (a.retarget || 0) - dt;
    let G = a.goal >= 0 ? this.tiles[a.goal] : null;
    if (!G || dist2(a, G) < 0.8 || a.retarget <= 0) {
      const foes = this.civs.filter(c => c.i !== a.civ).sort((x, y) => y.land - x.land);
      const tgt = a.mode === 'attack' && a.target >= 0 ? a.target : foes[0].i;
      let best = null, bs = 1e9;
      for (const t of this.tiles) {
        if (t.owner === a.civ || BLOCK[t.type]) continue;
        let s = Math.sqrt(dist2(a, t)) + this.rand() * 3 + (t.owner === tgt ? 0 : t.owner >= 0 ? 7 : 11) - t.value * 0.3;
        if (t.type === 'capital' && this.civs[t.owner].shield > 0) s += 20;
        if (dist2(a, t) < 3) s += 4;
        if (s < bs) { bs = s; best = t; }
      }
      if (!best) { a.troops -= a.troops * 0.1 * dt; return; }
      a.goal = best.i; a.retarget = 5; G = best;
    }
    const d = Math.hypot(G.x - a.x, G.z - a.z) || 1, tx = (G.x - a.x) / d, tz = (G.z - a.z) / d, k = Math.min(1, dt * 2.2);
    a.dx += (tx - a.dx) * k; a.dz += (tz - a.dz) * k;
    const m = Math.hypot(a.dx, a.dz) || 1; a.dx /= m; a.dz /= m;
    a.x += a.dx * U.speed * HEX_W * dt; a.z += a.dz * U.speed * HEX_W * dt;
    for (const b of this.armies) if (b.civ !== a.civ && b !== a.foe && dist2(a, b) < 5) b.hurt = (b.hurt || 0) + force(a.troops) * atk * 0.5 * dt;
    a.burnT -= dt; a.troops -= (4 + a.troops * 0.018) * dt;
    if (a.burnT <= 0) {
      a.burnT = 0.28;
      let near = a.tile, nd = 1e9;
      for (const t of this.tiles) {
        const q = dist2(a, t);
        if (q < nd) { nd = q; near = t.i; }
        if (q > 3.2 || t.owner === a.civ || BLOCK[t.type]) continue;
        if (t.type === 'capital') { const c = this.civs[t.owner]; if (c.shield <= 0) this.hitCapital(c, force(a.troops) * atk * U.siege * 0.6, a); continue; }
        if (t.guard > 0) { t.guard -= force(a.troops) * 1.5; continue; }
        a.troops -= this.captureCost(t, a.civ); this.setOwner(t, a.civ, a);
        this.emit('burn', { tile: t });
      }
      a.tile = near;
    }
  }

  hitCapital(c, dmg, a) {
    c.hp -= dmg; c.hitT = 0;
    if (a.lord) a.lord.merit += dmg * 0.05;
    if (c.hp > 0) return;
    c.falls++; c.hp = c.hpMax; c.shield = 30;
    for (const t of this.tiles) if (t.type !== 'capital' && !BLOCK[t.type] && this.distCap[c.i][t.i] <= 2 && t.owner === c.i) this.setOwner(t, a.civ, a);
    if (a.lord) a.lord.merit += 300;
    for (const b of this.armies) if (b.siege === c.i) { b.siege = -1; b.path = []; }
    this.emit('capitalFall', { civ: c.i, by: a.civ, lord: a.lord });
    this.raise(c.i, null, 'general', 160 + c.age * 50, true, 'defend'); // quân phục quốc
  }

  // ================= Chằn Tinh =================
  spawnBoss() {
    if (this.boss) return;
    const T = this.tiles[TEMPLE], hp = 900 + Math.min(this.lords.size, 60) * 25;
    this.boss = { x: T.x, z: T.z, tile: TEMPLE, hp, max: hp, by: [0, 0, 0, 0], lords: new Map(), life: 55, goal: this.leader.i, next: -1, dx: 0, dz: 1, state: 'march' };
    for (const c of this.civs) this.raise(c.i, null, 'archer', 45 + c.age * 15, true, 'boss');
    this.emit('boss', { boss: this.boss });
  }
  stepBoss(dt) {
    const B = this.boss;
    if (!B) return;
    B.life -= dt;
    if (B.hp <= 0 || B.life <= 0) {
      const killed = B.hp <= 0;
      this.boss = null;
      for (const a of this.armies) if (a.mode === 'boss') { a.mode = 'expand'; a.path = []; }
      if (killed) {
        const win = B.by.indexOf(Math.max(...B.by));
        for (const l of this.lords.values()) if (l.civ === win) l.gold += 80;
        this.culture(win, 250);
        let hero = null, top = 0;
        for (const [l, d] of B.lords) if (d > top) { top = d; hero = l; }
        if (hero) hero.merit += 200;
        this.emit('bossDead', { civ: win, hero, x: B.x, z: B.z });
      } else this.emit('bossLeave', { x: B.x, z: B.z });
      return;
    }
    let fighting = 0;
    for (const a of this.armies) if (dist2(a, B) < 5.3) { a.hurt = (a.hurt || 0) + (5 + a.troops * 0.035) * dt; fighting++; }
    B.state = fighting ? 'fight' : 'march';
    const C = this.tiles[this.civs[B.goal].cap];
    if (B.next < 0) {
      const d = this.distCap[B.goal];
      let best = -1, bs = d[B.tile] + 1;
      for (const n of this.tiles[B.tile].n) if (n >= 0 && this.passable(this.tiles[n]) && d[n] >= 0 && d[n] + this.rand() * 0.5 < bs) { bs = d[n]; best = n; }
      if (d[B.tile] <= 2 || best < 0) { B.goal = (B.goal + 1) % 4; } else B.next = best;
    }
    if (B.next >= 0) {
      const n = this.tiles[B.next], d = Math.hypot(n.x - B.x, n.z - B.z), step = (fighting ? 0.35 : 0.9) * dt;
      if (d < step + 0.03) {
        B.tile = B.next; B.next = -1;
        for (const t of [this.tiles[B.tile], ...this.tiles[B.tile].n.map(i => this.tiles[i]).filter(Boolean)])
          if (t.owner >= 0 && this.passable(t) && !t.guardMax) { this.setOwner(t, -1); }
      } else { B.dx = (n.x - B.x) / d; B.dz = (n.z - B.z) / d; B.x += B.dx * step; B.z += B.dz * step; }
    }
  }

  // ================= Vòng lặp =================
  step(dt) {
    if (this.paused) return;
    this.time -= dt;
    for (const l of this.lords.values()) { l.cool -= dt; l.chatT -= dt; l.shareT -= dt; if (l.relocT > 0) l.relocT -= dt; }
    if (this.phase === 'recruit') { if (this.time <= 0) this.beginWar(); return; }
    if (this.phase === 'victory') { if (this.time <= 0) { this.season++; this.startSeason(); } return; }

    const total = this.warMinutes * 60, done = 1 - this.time / total;
    if (!this.golden && this.time <= CFG.goldenSeconds) { this.golden = true; this.emit('golden'); }
    if (this.bossDone < CFG.bossAt.length && done >= CFG.bossAt[this.bossDone]) { this.bossDone++; this.spawnBoss(); }
    for (const c of this.civs) {
      c.shield -= dt; c.hitT += dt; c.spawnT -= dt;
      if (c.hitT > 5 && c.hp < c.hpMax) c.hp = Math.min(c.hpMax, c.hp + 12 * dt);
      if (c.spawnT <= 0) {
        c.spawnT = 8.5;
        this.raise(c.i, null, this.rand() < 0.2 + c.age * 0.1 ? 'archer' : 'infantry', 12 + c.age * 4 + Math.min(c.members, 20) * 0.5 + (c.share < 0.13 ? 12 : 0), false);
      }
    }
    for (const t of this.tiles) if (t.guardMax && (t.hitT = (t.hitT ?? 9) + dt) > 4 && t.guard > 0) t.guard = Math.min(t.owner < 0 ? t.guardMax : t.guardMax * 0.6, t.guard + 3 * dt);
    this.slowT -= dt;
    if (this.slowT <= 0) { this.slowT = 1; this.slowTick(); }
    this.stepMeteors(dt);
    this.stepArmies(dt);
    this.stepBoss(dt);
    if (this.time <= 0) this.finish();
  }

  slowTick() {
    const mines = [0, 0, 0, 0];
    for (const t of this.tiles) if (t.type === 'gold' && t.owner >= 0) mines[t.owner]++;
    for (const c of this.civs) this.culture(c.i, 1);
    for (const l of this.lords.values()) {
      if (l.cityTile < 0) { l.gold += 0.4; }
      else {
        l.gold += 0.8 + l.level * 0.3 + mines[l.civ] * 0.25;
        l.spawnT--;
        if (l.spawnT <= 0) { l.spawnT = 24 - l.level * 2; this.raise(l.civ, l, l.level >= 4 ? 'archer' : 'infantry', 7 + l.level * 5, false); }
      }
      // người chỉ thả tim, không biết lệnh: thành vẫn tự nâng khi dư vàng
      if (l.level < CITY.length - 1 && l.gold >= CITY[l.level + 1].cost * 1.4) this.build(l, false);
      else if (l.level === CITY.length - 1 && l.gold > 400) this.train(l, false);
    }
    for (const c of this.civs) this.assignCities(c.i);
  }

  beginWar() {
    this.phase = 'war'; this.time = this.warMinutes * 60;
    this.emit('war');
    for (const l of this.lords.values()) if (l.pending) {
      for (const k of Object.keys(l.pending)) this.summon(l, k, l.pending[k]);
      l.pending = null;
    }
  }

  finish() {
    this.count();
    const order = [...this.civs].sort((a, b) => b.land - a.land), win = order[0].i;
    this.crowns[win]++;
    const top = [...this.lords.values()].sort((a, b) => b.merit - a.merit);
    for (const l of top) {
      if (l.bot) continue;
      const p = this.profiles.get(l.id) || { honor: 0, wins: 0, name: l.name };
      p.honor += Math.round(l.merit); p.name = l.name; if (l.civ === win) p.wins++;
      p.seen = Date.now();
      this.profiles.set(l.id, p);
    }
    this.boss = null; this.meteors = [];
    this.phase = 'victory'; this.time = CFG.victorySeconds; this.golden = false;
    this.result = { win, order: order.map(c => ({ civ: c.i, share: c.share })), top: top.slice(0, 5), mvp: top.filter(l => l.civ === win)[0] || null };
    this.emit('victory', this.result);
    this.armies = [];
  }

  top(n = 5) { return [...this.lords.values()].sort((a, b) => b.merit - a.merit).slice(0, n); }
}
