// Âm thanh tổng hợp bằng WebAudio: trống trận, đàn tranh ngũ cung, tù và. Không dùng file nhạc nên không lo bản quyền.
export class Sound {
  constructor() { this.music = 0.5; this.sfx = 0.7; this.ok = false; this.last = {}; }
  start() {
    if (this.ctx) { if (this.ctx.state !== 'running') this.ctx.resume().catch(() => {}); return; }
    const A = window.AudioContext || window.webkitAudioContext; if (!A) return;
    const c = this.ctx = new A(); this.comp = c.createDynamicsCompressor(); this.comp.connect(c.destination);
    this.mg = c.createGain(); this.sg = c.createGain(); this.mg.connect(this.comp); this.sg.connect(this.comp); this.vol();
    const b = this.noise = c.createBuffer(1, c.sampleRate, c.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    this.next = c.currentTime + 0.1; this.beat = 0; this.mood = 0; setInterval(() => this.sched(), 60);
  }
  vol() { if (!this.ctx) return; this.mg.gain.value = this.music * 0.55; this.sg.gain.value = this.sfx * 0.8; }
  env(g, t, a, peak, dur) { g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(peak, t + a); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); }
  tone(f, t, dur, { type = 'sine', vol = 0.3, to = null, a = 0.005, out = this.sg, lp = 0 } = {}) {
    const c = this.ctx, o = c.createOscillator(), g = c.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); if (to) o.frequency.exponentialRampToValueAtTime(to, t + dur);
    this.env(g, t, a, vol, dur); if (lp) { const l = c.createBiquadFilter(); l.type = 'lowpass'; l.frequency.value = lp; o.connect(l); l.connect(g); } else o.connect(g); g.connect(out); o.start(t); o.stop(t + dur + 0.05);
  }
  hiss(t, dur, { f = 800, q = 1, vol = 0.3, to = null, type = 'bandpass', out = this.sg } = {}) {
    const c = this.ctx, s = c.createBufferSource(), b = c.createBiquadFilter(), g = c.createGain(); s.buffer = this.noise; s.loop = true; b.type = type; b.Q.value = q; b.frequency.setValueAtTime(f, t); if (to) b.frequency.exponentialRampToValueAtTime(to, t + dur);
    this.env(g, t, 0.006, vol, dur); s.connect(b); b.connect(g); g.connect(out); s.start(t, Math.random() * 0.5); s.stop(t + dur + 0.05);
  }
  drum(t, v = 0.8, f = 92, out = this.mg) { this.tone(f * 1.6, t, 0.42, { to: f * 0.55, vol: v, out }); this.hiss(t, 0.09, { f: 340, q: 0.7, vol: v * 0.35, out }); }
  rim(t, v = 0.2) { this.hiss(t, 0.05, { f: 1900, q: 3, vol: v, out: this.mg }); this.tone(520, t, 0.05, { type: 'triangle', vol: v * 0.7, out: this.mg }); }
  zither(f, t, v = 0.16, out = this.mg) { this.tone(f, t, 1.1, { type: 'triangle', vol: v, out }); this.tone(f * 2.003, t, 0.5, { type: 'sawtooth', vol: v * 0.22, lp: 3200, out }); this.tone(f * 3.01, t, 0.2, { vol: v * 0.2, out }); }
  horn(f, t, dur, v = 0.22) { for (const k of [1, 1.005, 0.5]) this.tone(f * k, t, dur, { type: 'sawtooth', vol: v, a: 0.09, lp: 900 }); }
  sched() { // nhịp trống trận + giai điệu ngẫu hứng trên thang ngũ cung
    if (this.ctx.state !== 'running' || this.music <= 0) { this.next = this.ctx.currentTime + 0.1; return; }
    const S = [220, 261.6, 293.7, 329.6, 392, 440, 523.3, 587.3, 659.3];
    if (this.next < this.ctx.currentTime - 0.5) this.next = this.ctx.currentTime + 0.05;
    while (this.next < this.ctx.currentTime + 0.2) {
      const b = this.beat++ % 16, t = this.next, hot = this.mood;
      if ([0, 6, 8].includes(b) || (hot && [3, 11, 14].includes(b))) this.drum(t, b ? 0.5 : 0.85);
      if (b % 4 === 2 || (hot && b % 2)) this.rim(t, 0.1);
      if (Math.random() < (b % 2 ? 0.18 : 0.42)) { this.pos = Math.max(0, Math.min(8, (this.pos ?? 4) + ((Math.random() * 5) | 0) - 2)); this.zither(S[this.pos], t, 0.11); }
      if (b === 0 && Math.random() < 0.5) this.tone(110, t, 2.6, { type: 'sawtooth', vol: 0.05, a: 0.5, lp: 420, out: this.mg });
      this.next += hot ? 0.145 : 0.185;
    }
  }
  play(name, d) {
    if (!this.ctx || this.ctx.state !== 'running' || this.sfx <= 0) return;
    const t = this.ctx.currentTime, gap = { capture: 0.07, hit: 0.15, join: 0.15, up: 0.2 }[name] ?? 0.05; if (t - (this.last[name] || -9) < gap) return; this.last[name] = t;
    const P = [523.3, 587.3, 659.3, 784, 880, 1046.5, 1174.7, 1318.5];
    if (name === 'capture') this.tone(300 + Math.random() * 90, t, 0.07, { type: 'triangle', vol: 0.045 });
    else if (name === 'join') { this.zither(P[0], t, 0.16, this.sg); this.zither(P[3], t + 0.08, 0.16, this.sg); }
    else if (name === 'up') [0, 2, 4, 5].forEach((i, k) => this.zither(P[i], t + k * 0.06, 0.15, this.sg));
    else if (name === 'gift') { const n = Math.min(8, 3 + (d || 0)); for (let i = 0; i < n; i++) this.zither(P[i % 8], t + i * 0.055, 0.2, this.sg); this.hiss(t, 0.3, { f: 6000, to: 9000, vol: 0.05, type: 'highpass' }); }
    else if (name === 'bigGift') { this.horn(220, t, 0.5); this.horn(330, t + 0.36, 1.1); for (let i = 0; i < 4; i++) this.drum(t + i * 0.16, 0.9, 80, this.sg); [0, 2, 3, 5, 7].forEach((i, k) => this.zither(P[i], t + 0.4 + k * 0.06, 0.18, this.sg)); }
    else if (name === 'dragon' || name === 'roar') { this.hiss(t, 1.5, { f: 240, to: 90, q: 1.4, vol: 0.85 }); this.tone(130, t, 1.4, { type: 'sawtooth', to: 46, vol: 0.34, a: 0.12, lp: 500 }); this.tone(97, t + 0.05, 1.3, { type: 'square', to: 40, vol: 0.16, a: 0.1, lp: 420 }); }
    else if (name === 'boom') { this.tone(120, t, 0.9, { to: 28, vol: 0.9 }); this.hiss(t, 0.8, { f: 700, to: 70, q: 0.5, vol: 0.7, type: 'lowpass' }); }
    else if (name === 'coins') for (let i = 0; i < 22; i++) this.tone(1500 + Math.random() * 1700, t + i * 0.055 + Math.random() * 0.03, 0.12, { type: 'triangle', vol: 0.07 });
    else if (name === 'war') { for (let i = 0; i < 7; i++) this.drum(t + [0, 0.3, 0.6, 0.75, 0.9, 1.05, 1.2][i], 1, 80, this.sg); this.horn(196, t + 0.2, 1.5, 0.26); }
    else if (name === 'age') { this.horn(262, t, 0.35); this.horn(330, t + 0.25, 0.35); this.horn(392, t + 0.5, 1); }
    else if (name === 'victory') [[262, 0, 0.3], [262, 0.3, 0.2], [392, 0.5, 0.6], [330, 1.1, 0.3], [392, 1.4, 0.3], [523, 1.7, 1.8]].forEach(([f, o, l]) => { this.horn(f, t + o, l, 0.24); this.drum(t + o, 0.9, 85, this.sg); });
  }
}
