// Chạy nhanh nhiều mùa với người xem ảo để xem cân bằng: npm run balance
import { Sim, rng } from '../public/js/sim.js';
import { Demo } from '../public/js/demo.js';
const N = +(process.argv[2] || 12), bots = process.argv[3] !== 'empty';
const wins = [0, 0, 0, 0], ev = {};
for (let s = 0; s < N; s++) {
  const sim = new Sim({ seed: 100 + s * 7 }), demo = new Demo(e => sim.handle(e), rng(s + 5));
  demo.on = bots; sim.on(t => (ev[t] = (ev[t] || 0) + 1));
  let maxA = 0, t0 = performance.now(), log = [];
  const dt = 1 / 30;
  for (let t = 0; t < 20 + 480 + 1; t += dt) {
    demo.step(dt); sim.step(dt); maxA = Math.max(maxA, sim.armies.length);
    if (sim.phase === 'war' && Math.abs((sim.time % 80) - 0) < dt / 1.5) log.push(sim.civs.map(c => Math.round(c.share * 100)).join('/'));
    if (sim.phase === 'victory') break;
  }
  const bad = sim.armies.some(a => !isFinite(a.x + a.troops));
  wins[sim.result.win]++;
  console.log(`#${s} thắng=${sim.result.win + 1}`, sim.result.order.map(o => `${o.civ + 1}:${(o.share * 100).toFixed(0)}%`).join(' '), 'tuổi', sim.civs.map(c => c.age).join(''), 'thất thủ', sim.civs.map(c => c.falls).join(''), 'quân tối đa', maxA, bad ? 'NaN!' : '', `${(performance.now() - t0).toFixed(0)}ms`, log.join(' '));
}
console.log('Số trận thắng', wins, ev);
