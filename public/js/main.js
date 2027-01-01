import { CFG, UNITS } from './config.js';
import { Sim } from './sim.js';
import { World, unitIcons } from './scene.js';
import { UI } from './ui.js';
import { Sound } from './audio.js';
import { Demo } from './demo.js';
import { Link, TikFinity } from './net.js';
import { mountPanel } from './panel.js';

const q = new URLSearchParams(location.search), $ = id => document.getElementById(id), body = document.body, stage = $('stage');
const live = q.has('live'), KEY = 'tqth.v1';
const store = (() => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; } })();
const set = { demo: true, safe: false, board_: true, gifts_: true, calm: matchMedia('(prefers-reduced-motion:reduce)').matches, tts: false, music: 0.5, sfx: 0.7, mins: CFG.warMinutes, username: '', ...store.set };
if (live && !store.set) set.demo = false;

const sim = new Sim({ profiles: new Map(store.profiles || []), crowns: store.crowns || [0, 0, 0, 0], season: store.season || 1, warMinutes: set.mins });
await Promise.all(['400 40px Dela', '600 20px Barlow', '800 20px Barlow'].map(f => document.fonts.load(f, 'Đại Việt thắng').catch(() => {})));
const icons = unitIcons(), world = new World($('gl'), sim, { quality: q.get('q') || 'auto' }), ui = new UI(sim, world, icons), snd = new Sound();
world.calm = set.calm;

const save = () => { try { const p = [...sim.profiles].sort((a, b) => b[1].seen - a[1].seen).slice(0, 3000); localStorage.setItem(KEY, JSON.stringify({ profiles: p, crowns: sim.crowns, season: sim.season, set })); } catch { /* trình duyệt chặn lưu: game vẫn chạy bình thường */ } };

// ---------- Sự kiện vào game ----------
const input = ev => { if (ev.type === 'viewers') return; sim.handle(ev); if (ev.type === 'like') ui.liked(ev.user, ev.count || 1); };
const demo = new Demo(input);
const setDemo = on => { demo.on = on; stage.classList.toggle('demo', on && !live); };
let connected = false;
const online = on => { // vào live thật: tắt người xem ảo và mở mùa mới sạch sẽ
  if (on && !connected) { connected = true; set.demo = false; setDemo(false); if ([...sim.lords.values()].some(l => l.bot)) { sim.startSeason(); } sync(); save(); }
  if (!on) connected = false;
};
const SFX = { capture: 'capture', join: 'join', cityUp: 'up', goldRain: 'coins', war: 'war', age: 'age', boss: 'roar', bossDead: 'bigGift', capitalFall: 'boom', meteorHit: 'boom', golden: 'war', victory: 'victory' };
const speak = (name, d) => { const S = window.speechSynthesis; if (!set.tts || !S || S.pending) return; const v = S.getVoices().find(v => /^vi/i.test(v.lang)); if (!v) return; const u = new SpeechSynthesisUtterance(`Cảm ơn ${name} đã gọi ${UNITS[d.unit].name}`); u.voice = v; u.lang = v.lang; u.rate = 1.1; S.speak(u); };
sim.on((type, d) => {
  world.event(type, d); ui.event(type, d);
  if (SFX[type]) snd.play(SFX[type]);
  if (type === 'gift') { snd.play(d.unit === 'dragon' ? 'dragon' : d.coins >= 99 ? 'bigGift' : 'gift', Math.min(5, d.count)); speak(d.lord.name, d); }
  if (type === 'season') { demo.season(); snd.mood = 0; }
  if (type === 'golden' || type === 'boss') snd.mood = 1; if (type === 'bossDead' || type === 'bossLeave' || type === 'victory') snd.mood = sim.golden ? 1 : 0;
  if (type === 'victory') { ui.victory(d); save(); }
});

// ---------- Lệnh từ bảng điều khiển ----------
function apply(k, v) {
  set[k] = v;
  if (k === 'demo') setDemo(v); else if (k === 'safe') stage.classList.toggle('safe', v); else if (k === 'board_') stage.classList.toggle('noboard', !v); else if (k === 'gifts_') stage.classList.toggle('nogifts', !v);
  else if (k === 'calm') world.calm = v; else if (k === 'music' || k === 'sfx') { snd[k] = v; snd.vol(); } else if (k === 'mins') sim.nextMinutes = v;
}
function act(a) {
  if (a.a === 'ev') input(a.ev);
  else if (a.a === 'set') { apply(a.k, a.v); save(); }
  else if (a.a === 'pause') sim.paused = !sim.paused;
  else if (a.a === 'skip') { if (sim.phase !== 'war') sim.time = 0.01; else sim.time = Math.min(sim.time, sim.golden ? 0.01 : CFG.goldenSeconds); }
  else if (a.a === 'newSeason') sim.startSeason();
  else if (a.a === 'goldRain') sim.goldRain();
  else if (a.a === 'boss') { if (sim.phase === 'war') sim.spawnBoss(); }
  else if (a.a === 'tikfinity') tik.start();
  else if (a.a === 'connect') { tik.stop(); set.username = a.username; save(); link?.send({ t: 'connect', username: a.username, key: a.key }); }
  else if (a.a === 'disconnect') { tik.stop(); link?.send({ t: 'disconnect' }); status('', 'Đã ngắt kết nối.'); online(false); }
  sync();
}
const status = (s, text) => { panel?.status(s, text); link?.send({ t: 'status', s, text }); };
const sync = () => { const st = { ...set, paused: sim.paused }; panel?.sync(st); link?.send({ t: 'state', state: st }); };
let panel = null, link = null;
const http = /^http/.test(location.protocol), local = http && (/^(localhost|127\.|192\.168\.|10\.|172\.(1[6-9]|2\d|3[01])\.)/.test(location.hostname));
if (!live) panel = mountPanel($('panel'), act, { server: local, web: !local && location.protocol !== 'file:' });
const tik = new TikFinity(input, (s, t) => { status(s, t); if (s === 'ok') online(true); });
if (local) link = new Link('game', m => {
  if (m.t === 'ev') input(m.ev); else if (m.t === 'ctl') act(m.act);
  else if (m.t === 'status') { panel?.status(m.s, m.text); if (m.s === 'ok') online(true); else if (m.s === 'err' || !m.s) online(false); }
  else if (m.t === 'link' && m.up) sync();
});
for (const k of Object.keys(set)) if (k !== 'username' && k !== 'mins') apply(k, set[k]);
if (q.has('tikfinity')) tik.start();
sync();

// ---------- Khung hình, phím tắt ----------
if (live) body.classList.add('live', 'hidep'); else if (innerWidth <= 820) body.classList.add('hidep');
const gear = $('gear'), toggle = () => { body.classList.toggle('hidep'); gear.textContent = body.classList.contains('hidep') ? 'Điều khiển' : 'Ẩn bảng'; fit(); };
gear.textContent = body.classList.contains('hidep') ? 'Điều khiển' : 'Ẩn bảng'; gear.onclick = toggle;
function fit() { const w = $('wrap').clientWidth, h = $('wrap').clientHeight, s = Math.min(w / 1080, h / 1920); stage.style.transform = `scale(${s}) translate(-50%,-50%)`; world.resize(1080 * s, 1920 * s, Math.min(devicePixelRatio || 1, 2)); }
addEventListener('resize', fit); fit();
for (const e of ['pointerdown', 'keydown']) addEventListener(e, () => snd.start());
snd.start();
addEventListener('keydown', e => { if (/INPUT|SELECT|TEXTAREA|BUTTON/.test(e.target.tagName)) return; if (e.key === 'h' || e.key === 'H') toggle(); if (e.code === 'Space') { e.preventDefault(); act({ a: 'pause' }); } });

// ---------- Vòng lặp: mô phỏng bước cố định 30 lần/giây, vẽ theo tốc độ màn hình ----------
const STEP = 1 / 30; let acc = 0, last = performance.now(), fps = 60, slowFor = 0, started = last;
function advance(dt) { acc += Math.min(dt, 1.2); while (acc >= STEP) { acc -= STEP; if (!sim.paused) demo.step(STEP); sim.step(STEP); } }
function frame(now) {
  requestAnimationFrame(frame); // đặt trước: lỡ có lỗi lạ thì khung sau vẫn chạy, live không bị đứng hình
  const dt = Math.min((now - last) / 1000, 1.2); last = now; advance(dt);
  const d = Math.min(dt, 0.1); world.update(sim.paused ? 0 : d); ui.update(d);
  fps += ((1 / Math.max(dt, 0.001)) - fps) * 0.05;
  if (now - started > 6000 && world.quality === 'auto' && !document.hidden) { slowFor = fps < 27 ? slowFor + dt : 0; if (slowFor > 4) { slowFor = 0; const m = world.degrade(); if (m) console.info(m); else world.quality = 'min'; } }
}
requestAnimationFrame(frame);
setInterval(() => { const now = performance.now(); if (document.hidden && now - last > 500) { const dt = (now - last) / 1000; last = now; advance(dt); } }, 500); // tab bị che: trận đấu vẫn chạy
setInterval(save, 30000);
window.game = { sim, world, ui, act, demo, get fps() { return fps; } };
