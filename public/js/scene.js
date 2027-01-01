import * as THREE from 'three';
import { CIVS, UNITS } from './config.js';
import { ROWS, COLS, HEX_W, CAPITALS, TEMPLE, FORTS } from './sim.js';
import * as MD from './models.js';
import { drawDrum } from './drumface.js';

const TAU = Math.PI * 2, W = 1080, H = 1920;
const lerp = (a, b, k) => a + (b - a) * k;
const ease = (k, dt) => 1 - Math.exp(-k * dt);
const GROUND = { grass: '#8ecb58', forest: '#6fb455', hill: '#a5cf66', mountain: '#a79f8c', lake: '#1f7f9c', gold: '#d9c071', fort: '#c9bd9a', temple: '#d3c9ae', capital: '#cdbb8d' };
const CAP = { infantry: 300, archer: 200, cavalry: 120, general: 20, catapult: 30, elephant: 24 };
const SPACING = { infantry: 0.36, archer: 0.38, cavalry: 0.52, general: 0.9, catapult: 0.95, elephant: 1.15 };
const headCount = (u, n) => u === 'infantry' || u === 'archer' ? Math.min(14, Math.max(2, Math.round(Math.sqrt(n) * 0.75)))
  : u === 'cavalry' ? Math.min(8, Math.max(2, Math.round(Math.sqrt(n) * 0.42))) : u === 'general' ? 1 : Math.min(4, 1 + Math.floor(n / (u === 'elephant' ? 1600 : 500)));

const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), s3 = new THREE.Vector3(), col = new THREE.Color();
const put = (mesh, i, x, y, z, ry = 0, s = 1, rx = 0, rz = 0) => { e.set(rx, ry, rz, 'YXZ'); q.setFromEuler(e); m4.compose(p.set(x, y, z), q, s3.set(s, s, s)); mesh.setMatrixAt(i, m4); };

export class World {
  constructor(canvas, sim, { quality = 'auto' } = {}) {
    this.sim = sim; this.canvas = canvas; this.quality = quality; this.t = 0;
    const r = this.r = new THREE.WebGLRenderer({ canvas, antialias: quality !== 'low', powerPreference: 'high-performance' });
    r.shadowMap.enabled = quality !== 'low'; r.shadowMap.type = THREE.PCFShadowMap;
    this.scene = new THREE.Scene(); this.scene.background = new THREE.Color('#1f9fb8');
    this.cam = new THREE.PerspectiveCamera(26, W / H, 10, 260);
    this.cam.setViewOffset(W, H, 0, 124, W, H);
    this.home = { x: 0, z: 0, d: 109 }; this.look = { ...this.home }; this.focusT = 0; this.shake = 0;
    this.mat = new THREE.MeshLambertMaterial({ vertexColors: true });
    this.views = new Map(); this.shots = []; this.rings = []; this.meteors = []; this.labels = [];
    this.lights(); this.sea(); this.board(); this.structures(); this.units(); this.particles(); this.clouds();
    this.rebuild();
  }

  lights() {
    this.scene.add(new THREE.HemisphereLight('#eaf7ff', '#b7965f', 1.75));
    const d = this.sun = new THREE.DirectionalLight('#ffedc9', 2.7);
    d.position.set(-17, 30, 9); d.castShadow = true; d.shadow.mapSize.set(2048, 2048); d.shadow.bias = -0.0006; d.shadow.normalBias = 0.03;
    Object.assign(d.shadow.camera, { left: -17, right: 17, top: 18, bottom: -18, near: 5, far: 70 });
    this.scene.add(d);
  }

  sea() {
    this.seaMat = new THREE.ShaderMaterial({
      uniforms: { t: { value: 0 } },
      vertexShader: 'varying vec2 v; void main(){ v=position.xy; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
      fragmentShader: `varying vec2 v; uniform float t;
        vec2 h2(vec2 p){ p=vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3))); return fract(sin(p)*43758.5453); }
        float cell(vec2 p){ vec2 i=floor(p),f=fract(p); float a=9.,b=9.; for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){ vec2 g=vec2(x,y),o=.5+.42*sin(t*.55+6.28*h2(i+g)); float d=length(g+o-f); if(d<a){b=a;a=d;}else if(d<b)b=d; } return b-a; }
        void main(){ vec2 q=abs(v)-vec2(10.4,11.9); float d=length(max(q,0.))+min(max(q.x,q.y),0.)-1.2;
          vec3 c=mix(vec3(.38,.86,.82),vec3(.11,.62,.72),smoothstep(0.,4.5,d)); c=mix(c,vec3(.045,.40,.55),smoothstep(4.,22.,d));
          float k=cell(v*.55+vec2(t*.05,0.)); c+=vec3(.16,.2,.18)*(1.-smoothstep(.0,.09,k))*(1.-smoothstep(3.,26.,d));
          float f=sin(d*3.2-t*1.3+sin(v.x*.9+v.y*.7)*.7); c=mix(c,vec3(.95,1.,.97),smoothstep(.86,.98,f)*(1.-smoothstep(.2,3.4,d))*.75);
          gl_FragColor=vec4(pow(c,vec3(2.2)),1.);
          #include <colorspace_fragment>
        }`,
    });
    const s = new THREE.Mesh(new THREE.PlaneGeometry(150, 190), this.seaMat); s.rotation.x = -Math.PI / 2; s.position.y = -0.78; this.scene.add(s);
  }

  inst(geo, n, { cast = true, receive = false, mat = this.mat } = {}) {
    const m = new THREE.InstancedMesh(geo, mat, n); m.count = 0; m.frustumCulled = false; m.castShadow = cast; m.receiveShadow = receive; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); this.scene.add(m); return m;
  }

  board() {
    const T = this.sim.tiles, N = T.length;
    const plain = new THREE.MeshLambertMaterial();
    this.top = this.inst(new THREE.CylinderGeometry(0.968, 0.985, 0.2, 6), N, { cast: false, receive: true, mat: plain });
    this.soil = this.inst(new THREE.CylinderGeometry(1, 0.94, 0.9, 6), N, { cast: false, receive: true, mat: new THREE.MeshLambertMaterial({ color: '#8f6d44' }) });
    this.sand = this.inst(new THREE.CylinderGeometry(1.52, 1.95, 0.36, 9), N, { cast: false, receive: true, mat: new THREE.MeshLambertMaterial({ color: '#f5dfa6' }) });
    let k = 0;
    T.forEach((t, i) => { put(this.soil, i, t.x, -0.64, t.z); if (t.n.some(n => n < 0)) put(this.sand, k++, t.x, -0.68, t.z, i); });
    this.top.count = this.soil.count = N; this.sand.count = k;
    this.tv = T.map(() => ({ c: new THREE.Color(), pop: 0, live: true }));
    this.edge = this.inst(new THREE.BoxGeometry(0.93, 0.13, 0.13), 900, { cast: false, mat: new THREE.MeshBasicMaterial() });
    this.edge.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(900 * 3), 3);
    this.civCol = CIVS.map(c => new THREE.Color(c.color)); this.civLight = CIVS.map(c => new THREE.Color(c.light));
    this.trees = [this.inst(MD.treeGeo(0), 420), this.inst(MD.treeGeo(1), 420)];
    this.mounts = this.inst(MD.mountainGeo(), 60); this.hills = this.inst(MD.hillGeo(), 60, { receive: true }); this.mines = this.inst(MD.goldGeo(), 20);
  }

  structures() {
    const T = this.sim.tiles, mk = geo => { const m = new THREE.Mesh(geo, this.mat); m.castShadow = true; m.receiveShadow = true; this.scene.add(m); return m; };
    this.geo = {};
    this.caps = CAPITALS.map((i, c) => { const m = mk(this.g('cap', c, 0)); m.position.set(T[i].x, 0.1, T[i].z); m.userData = { age: 0, pop: 0 }; return m; });
    this.shields = CAPITALS.map((i, c) => { const m = new THREE.Mesh(new THREE.SphereGeometry(2.05, 24, 12, 0, TAU, 0, Math.PI / 2), new THREE.MeshBasicMaterial({ color: CIVS[c].light, transparent: true, opacity: 0.28, depthWrite: false })); m.position.set(T[i].x, 0.1, T[i].z); m.visible = false; this.scene.add(m); return m; });
    this.cities = new Map();
    this.temple = mk(MD.templeGeo()); this.temple.position.set(T[TEMPLE].x, 0.08, T[TEMPLE].z);
    this.drum = new THREE.Group(); this.drum.position.set(T[TEMPLE].x, 0.56, T[TEMPLE].z); this.scene.add(this.drum);
    const body = new THREE.Mesh(MD.drumGeo(), this.mat); body.castShadow = true; this.drum.add(body);
    const cv = document.createElement('canvas'); cv.width = cv.height = 256; drawDrum(cv.getContext('2d'), 256);
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace;
    const face = new THREE.Mesh(new THREE.CircleGeometry(0.8, 28), new THREE.MeshLambertMaterial({ map: tx })); face.rotation.x = -Math.PI / 2; face.position.y = 0.79; this.drum.add(face);
    this.drum.scale.setScalar(1.25);
    this.beam = new THREE.Mesh(new THREE.CylinderGeometry(0.75, 1.0, 9, 20, 1, true), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { c: { value: new THREE.Color('#ffd873') }, a: { value: 0.3 } }, vertexShader: 'varying float y; void main(){ y=uv.y; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying float y; uniform vec3 c; uniform float a; void main(){ gl_FragColor=vec4(c*a*pow(1.-y,1.6),1.); }' }));
    this.beam.position.set(T[TEMPLE].x, 5.8, T[TEMPLE].z); this.scene.add(this.beam);
    this.forts = FORTS.map(i => {
      const g = new THREE.Group(), m = new THREE.Mesh(MD.fortGeo(), this.mat); m.castShadow = true; g.add(m);
      const f = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.4, 0.04), new THREE.MeshLambertMaterial({ color: '#d8d2c4' })); f.position.set(0.33, 1.84, 0); f.castShadow = true; g.add(f);
      g.position.set(T[i].x, 0.08, T[i].z); g.scale.setScalar(1.12); this.scene.add(g); return { i, g, f };
    });
    this.ships = CIVS.map((_, c) => { const m = mk(MD.shipGeo(c)); m.scale.setScalar(1.35); m.receiveShadow = false; return m; });
    this.boss = mk(MD.bossGeo()); this.boss.visible = false; this.bossV = { x: 0, z: 0, h: 0, s: 0 };
  }
  g(kind, a, b) { const k = kind + a + b; return this.geo[k] || (this.geo[k] = kind === 'cap' ? MD.capitalGeo(a, b) : MD.cityGeo(a, b)); }

  units() {
    this.um = {};
    for (const u of Object.keys(CAP)) for (let c = 0; c < 4; c++) this.um[u + c] = this.inst(MD.unitGeo(u, c), CAP[u]);
    this.dr = CIVS.map((_, c) => { const d = MD.dragonParts(c); return { head: this.inst(d.head, 4), seg: this.inst(d.seg, 64), tail: this.inst(d.tail, 4) }; });
    this.arrows = this.inst(new THREE.BoxGeometry(0.045, 0.045, 0.5), 160, { cast: false, mat: new THREE.MeshBasicMaterial({ color: '#fff3c9' }) });
    this.stones = this.inst(new THREE.IcosahedronGeometry(0.17, 0), 40, { mat: new THREE.MeshLambertMaterial({ color: '#5d5750' }) });
    this.rocks = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map(() => { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(0.62, 0), new THREE.MeshBasicMaterial({ color: '#ff8a2a' })); m.visible = false; this.scene.add(m); return m; });
    const rg = new THREE.RingGeometry(0.86, 1, 40); rg.rotateX(-Math.PI / 2);
    this.ringPool = Array.from({ length: 14 }, () => { const m = new THREE.Mesh(rg, new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false })); m.visible = false; this.scene.add(m); return m; });
  }

  particles() {
    const N = this.PN = this.quality === 'low' ? 600 : 1500, g = this.pg = new THREE.BufferGeometry();
    this.P = Array.from({ length: N }, () => ({ life: 0 })); this.pi = 0;
    for (const [n, k] of [['position', 3], ['pc', 4], ['ps', 2]]) g.setAttribute(n, new THREE.BufferAttribute(new Float32Array(N * k), k).setUsage(THREE.DynamicDrawUsage));
    this.pm = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { k: { value: 1 } },
      vertexShader: 'attribute vec4 pc; attribute vec2 ps; uniform float k; varying vec4 c; varying float g; void main(){ c=pc; g=ps.y; vec4 m=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*m; gl_PointSize=ps.x*k/-m.z; }',
      fragmentShader: 'varying vec4 c; varying float g; void main(){ vec2 u=gl_PointCoord*2.-1.; float r=dot(u,u); if(r>1.) discard; float a=c.a*(g>1.5?step(r,.8):smoothstep(1.,.15,r)); vec3 k=c.rgb; if(g>1.5) k*=.75+.5*step(u.y,u.x); gl_FragColor=vec4(k*a, g>.5&&g<1.5?0.:a); }',
    });
    const pts = new THREE.Points(g, this.pm); pts.frustumCulled = false; pts.renderOrder = 5; this.scene.add(pts);
  }
  // kind: 0 khói mềm, 1 phát sáng, 2 đồng xu
  puff(x, y, z, n, { c = '#ffffff', c2 = null, v = 1, up = 1, g = 0, life = 0.8, s = 0.5, grow = 0, kind = 0, a = 0.9, spread = 0.2 } = {}) {
    for (let i = 0; i < n; i++) {
      const o = this.P[this.pi = (this.pi + 1) % this.PN], an = Math.random() * TAU, r = Math.random();
      col.set(c2 && Math.random() < 0.5 ? c2 : c);
      Object.assign(o, { x: x + Math.cos(an) * spread * r, y: y + Math.random() * spread, z: z + Math.sin(an) * spread * r, vx: Math.cos(an) * v * (0.3 + r), vy: up * (0.5 + Math.random()), vz: Math.sin(an) * v * (0.3 + r), g, life: life * (0.7 + Math.random() * 0.6), s, grow, kind, a, r: col.r, gg: col.g, b: col.b });
      o.max = o.life;
    }
  }
  ring(x, z, color, size = 2, dur = 0.6) {
    const m = this.ringPool.find(r => !r.visible); if (!m) return;
    m.visible = true; m.material.color.set(color); m.position.set(x, 0.3, z); this.rings.push({ m, t: 0, size, dur });
  }

  clouds() {
    const k = new MD.Kit();
    for (const [x, y, z, r] of [[0, 0, 0, 1.3], [1.3, -0.15, 0.2, 1], [-1.35, -0.2, 0.1, 0.95], [0.6, 0.5, -0.3, 0.95], [-0.6, 0.4, 0.2, 0.9], [2.2, -0.35, 0, 0.6], [-2.2, -0.35, 0.1, 0.55]]) k.ball('#ffffff', r, x, y, z, 1, 0.72, 1, 12);
    this.cl = this.inst(k.build(), 40, { cast: false, mat: new THREE.MeshLambertMaterial({ vertexColors: true, emissive: '#9cc4da', emissiveIntensity: 0.2 }) });
    this.cv = [];
    for (let i = 0; i < 24; i++) {
      const top = i % 2; // mây viền phía trên và phía dưới bản đồ
      this.cv.push({ x: (Math.random() - 0.5) * 44, z: top ? -27 - Math.random() * 30 : 30 + Math.random() * 16, y: 1 + Math.random() * 3, s: 0.9 + Math.random() * 1.2, v: 0.2 + Math.random() * 0.35, r: Math.random() * 0.6 - 0.3 });
    }
  }

  // ---------- Dựng lại cảnh vật mỗi mùa ----------
  rebuild() {
    const T = this.sim.tiles; let a = [0, 0], mo = 0, hi = 0, mi = 0, seed = 7;
    const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    for (const t of T) {
      const n = t.type === 'forest' ? 5 : t.type === 'hill' ? 1 : t.type === 'grass' && rnd() < 0.16 ? 1 : 0;
      for (let i = 0; i < n; i++) {
        const an = (i / Math.max(1, n)) * TAU + rnd(), r = n > 1 ? 0.35 + rnd() * 0.34 : 0.66, k = rnd() < 0.6 ? 0 : 1;
        if (a[k] < 420) put(this.trees[k], a[k]++, t.x + Math.cos(an) * r, 0.08, t.z + Math.sin(an) * r * 0.9, rnd() * 6, 0.72 + rnd() * 0.45);
      }
      if (t.type === 'mountain') put(this.mounts, mo++, t.x, 0.02, t.z, rnd() * 6, 0.95 + rnd() * 0.25);
      if (t.type === 'hill') put(this.hills, hi++, t.x, 0.06, t.z, rnd() * 6, 1);
      if (t.type === 'gold') put(this.mines, mi++, t.x, 0.08, t.z, 0, 1.05);
    }
    this.trees[0].count = a[0]; this.trees[1].count = a[1]; this.mounts.count = mo; this.hills.count = hi; this.mines.count = mi;
    for (const m of [...this.trees, this.mounts, this.hills, this.mines]) m.instanceMatrix.needsUpdate = true;
    for (const v of this.tv) v.live = true;
    T.forEach((t, i) => this.tint(t, this.tv[i].c));
    this.views.clear(); this.edgesDirty = true;
    for (const [, c] of this.cities) this.scene.remove(c.m); this.cities.clear();
  }
  tint(t, out) {
    out.set(GROUND[t.type]);
    if (t.type !== 'mountain' && t.type !== 'lake') { const k = ((t.r * 7 + t.c * 13) % 5) * 0.012; out.offsetHSL(0, 0, k - 0.024); if (t.owner >= 0) out.lerp(this.civCol[t.owner], 0.64); }
    return out;
  }
  edges() {
    let k = 0; const T = this.sim.tiles;
    for (const t of T) {
      if (t.owner < 0) continue;
      for (let j = 0; j < 6; j++) {
        const n = t.n[j]; if (n >= 0 && T[n].owner === t.owner) continue;
        const a = j * Math.PI / 3; if (k >= 900) break;
        put(this.edge, k, t.x + Math.cos(a) * 0.8, 0.13, t.z + Math.sin(a) * 0.8, Math.PI / 2 - a);
        this.edge.setColorAt(k++, this.civLight[t.owner]);
      }
    }
    this.edge.count = k; this.edge.instanceMatrix.needsUpdate = true; this.edge.instanceColor.needsUpdate = true;
  }

  focus(x, z, d = 52, time = 2.4) { if (this.calm) return; this.focusTo = { x: x * 0.75, z: z * 0.8, d }; this.focusT = time; }

  // ---------- Phản ứng với sự kiện trong trận ----------
  event(type, d) {
    const T = this.sim.tiles;
    if (type === 'season') this.rebuild();
    else if (type === 'capture') {
      const v = this.tv[d.tile.i]; v.pop = 1; v.live = true; this.edgesDirty = true;
      if (d.civ >= 0) this.puff(d.tile.x, 0.3, d.tile.z, 4, { c: CIVS[d.civ].light, v: 0.9, up: 0.9, g: -2, life: 0.5, s: 0.3 });
      else this.puff(d.tile.x, 0.3, d.tile.z, 4, { c: '#6b5a44', v: 0.7, up: 0.8, life: 0.8, s: 0.6, a: 0.6 });
    } else if (type === 'raze') { this.puff(d.tile.x, 0.5, d.tile.z, 22, { c: '#ff9a3c', c2: '#ffd36a', v: 1.6, up: 2, g: -3, kind: 1, s: 0.6 }); this.puff(d.tile.x, 0.5, d.tile.z, 12, { c: '#4b4038', v: 0.6, up: 1.4, life: 1.6, s: 0.9, grow: 1, a: 0.6 }); }
    else if (type === 'cityUp' || type === 'wonder') { const l = d.lord; if (l.cityTile >= 0) { const t = T[l.cityTile]; this.puff(t.x, 0.4, t.z, 20, { c: '#ffd75e', c2: '#fff6cf', v: 1, up: 2.3, g: -2.4, kind: 1, s: 0.42, life: 1 }); this.ring(t.x, t.z, '#ffe08a', 1.7); } }
    else if (type === 'age') { const t = T[CAPITALS[d.civ]]; this.caps[d.civ].userData.pop = 1; this.puff(t.x, 0.8, t.z, 50, { c: '#ffd75e', c2: CIVS[d.civ].light, v: 2.4, up: 4, g: -4, kind: 1, s: 0.6, life: 1.4, spread: 1.2 }); this.ring(t.x, t.z, '#ffe08a', 4.5, 1); }
    else if (type === 'share') { const t = T[CAPITALS[d.lord.civ]]; this.puff(t.x, 0.6, t.z, 20, { c: '#9dffb0', v: 1.2, up: 2, kind: 1, s: 0.5, spread: 1.2 }); }
    else if (type === 'gift') {
      const t = T[d.lord.cityTile >= 0 ? d.lord.cityTile : CAPITALS[d.lord.civ]], big = d.coins >= 199;
      this.puff(t.x, 0.5, t.z, big ? 46 : 12, { c: '#ffd75e', c2: CIVS[d.lord.civ].light, v: big ? 2.2 : 1, up: big ? 4 : 2.2, g: -3.4, kind: 1, s: big ? 0.6 : 0.4, life: 1.1 }); this.ring(t.x, t.z, CIVS[d.lord.civ].light, big ? 4 : 1.8, 0.8);
      if (big) this.focus(t.x, t.z, 54, 2.6);
    } else if (type === 'goldRain') for (let i = 0; i < 260; i++) this.puff((Math.random() - 0.5) * 24, 9 + Math.random() * 12, (Math.random() - 0.5) * 26, 1, { c: '#ffce3a', c2: '#ffe487', v: 0.2, up: -1, g: -7, life: 2.3, s: 0.5, kind: 2, a: 1 });
    else if (type === 'capitalFall') { const t = T[CAPITALS[d.civ]]; this.shake = 1; this.focus(t.x, t.z, 48, 3); for (let i = 0; i < 5; i++) this.puff(t.x + (Math.random() - 0.5) * 2, 0.6, t.z + (Math.random() - 0.5) * 2, 16, { c: '#ff8a2a', c2: '#ffe27a', v: 2.6, up: 4, g: -4, kind: 1, s: 0.9, life: 1.2 }); this.puff(t.x, 0.8, t.z, 26, { c: '#3d342e', v: 1.4, up: 2, life: 2.4, s: 1.5, grow: 1.4, a: 0.7, spread: 1.3 }); this.ring(t.x, t.z, CIVS[d.by].light, 6, 1); }
    else if (type === 'meteorFall') { const m = this.rocks.find(r => !r.visible); if (m) { m.visible = true; this.meteors.push({ m, x: d.tile.x, z: d.tile.z, t: 0, dur: d.time }); } }
    else if (type === 'meteorHit') { const t = d.tile; this.shake = 0.9; this.ring(t.x, t.z, '#ffd08a', 4, 0.6); this.puff(t.x, 0.4, t.z, 40, { c: '#ff8a2a', c2: '#fff0a8', v: 3.4, up: 4.6, g: -6, kind: 1, s: 0.9, life: 1 }); this.puff(t.x, 0.4, t.z, 16, { c: '#3d342e', v: 1.5, up: 1.8, life: 2, s: 1.4, grow: 1.4, a: 0.65 }); }
    else if (type === 'burn') this.puff(d.tile.x, 0.3, d.tile.z, 8, { c: '#ff7a1f', c2: '#ffd25a', v: 0.6, up: 1.8, kind: 1, s: 0.7, life: 0.9, spread: 0.6 });
    else if (type === 'boss') { this.shake = 0.8; this.focus(d.boss.x, d.boss.z, 50, 3.2); this.puff(d.boss.x, 0.4, d.boss.z, 50, { c: '#4d6b35', c2: '#2a3a20', v: 3, up: 2, life: 2, s: 1.3, grow: 1, a: 0.7 }); this.bossV.s = 0; }
    else if (type === 'bossDead') { this.shake = 0.7; this.puff(d.x, 1.2, d.z, 80, { c: '#ffe27a', c2: CIVS[d.civ].light, v: 3.6, up: 5, g: -5, kind: 1, s: 0.8, life: 1.6 }); for (let i = 0; i < 40; i++) this.puff(d.x, 1.5, d.z, 1, { c: '#ffce3a', v: 3, up: 6, g: -9, life: 1.5, s: 0.5, kind: 2, a: 1 }); }
    else if (type === 'bossLeave') this.puff(d.x, 0.6, d.z, 30, { c: '#4d6b35', v: 2, up: 1.5, life: 1.6, s: 1.2, a: 0.7 });
    else if (type === 'victory') { const t = T[CAPITALS[d.win]]; this.focus(t.x, t.z, 50, 16); this.party = { t: 16, x: t.x, z: t.z, c: d.win }; }
  }

  resize(w, h, dpr) { this.size = [w, h, dpr]; this.r.setPixelRatio(1); const k = Math.min(dpr * (this.lowRes ? 0.66 : 1), 1920 / h); this.r.setSize(Math.round(w * k), Math.round(h * k), false); this.pm.uniforms.k.value = Math.round(h * k) / (2 * Math.tan(this.cam.fov * Math.PI / 360)); }
  degrade() { // máy yếu: tắt bóng đổ trước, sau đó giảm độ phân giải
    if (this.r.shadowMap.enabled) { this.r.shadowMap.enabled = false; this.sun.castShadow = false; this.scene.traverse(o => o.material && (o.material.needsUpdate = true)); return 'Đã tắt bóng đổ cho nhẹ máy'; }
    if (!this.lowRes) { this.lowRes = true; this.resize(...this.size); return 'Đã giảm độ nét cho nhẹ máy'; }
    return null;
  }

  project(x, y, z, out) { p.set(x, y, z).project(this.cam); out.x = (p.x + 1) * W / 2; out.y = (1 - p.y) * H / 2; return out; }

  update(dt) {
    const S = this.sim, T = S.tiles; this.t += dt; const t = this.t;
    this.seaMat.uniforms.t.value = t;
    // máy quay
    this.focusT -= dt;
    const to = this.focusT > 0 && this.focusTo ? this.focusTo : this.home, k = ease(this.focusT > 0 ? 2.6 : 1.7, dt), L = this.look;
    L.x = lerp(L.x, to.x + Math.sin(t * 0.13) * 0.25, k); L.z = lerp(L.z, to.z, k); L.d = lerp(L.d, to.d, k);
    this.shake = Math.max(0, this.shake - dt * 1.6);
    const sh = this.calm ? 0 : this.shake * this.shake * 0.5, sx = Math.sin(t * 61) * sh, sz = Math.cos(t * 53) * sh, pitch = 0.8;
    this.cam.position.set(L.x + sx + Math.sin(t * 0.13) * 0.9, Math.sin(pitch) * L.d, L.z + sz + Math.cos(pitch) * L.d); this.cam.lookAt(L.x + sx, 0, L.z + sz);
    // ô đất
    let dirty = false;
    for (let i = 0; i < T.length; i++) {
      const v = this.tv[i]; if (!v.live) continue;
      const tl = T[i]; this.tint(tl, col); v.c.lerp(col, ease(9, dt)); v.pop = Math.max(0, v.pop - dt * 2.8);
      const y = tl.type === 'lake' ? -0.28 : Math.sin(v.pop * Math.PI) * 0.3; put(this.top, i, tl.x, y, tl.z);
      this.top.setColorAt(i, col.copy(v.c).lerp(WHITE, v.pop * 0.35)); dirty = true;
      if (v.pop <= 0 && Math.abs(v.c.r - this.tint(tl, col).r) + Math.abs(v.c.g - col.g) + Math.abs(v.c.b - col.b) < 0.004) v.live = false;
    }
    if (dirty) { this.top.instanceMatrix.needsUpdate = true; this.top.instanceColor.needsUpdate = true; }
    if (this.edgesDirty) { this.edgesDirty = false; this.edges(); }
    // kinh đô, thành
    S.civs.forEach((c, i) => {
      const m = this.caps[i], u = m.userData;
      if (u.age !== c.age) { u.age = c.age; m.geometry = this.g('cap', i, c.age); u.pop = 1; }
      u.pop = Math.max(0, u.pop - dt * 1.4); m.scale.setScalar(1 + Math.sin(u.pop * Math.PI) * 0.18);
      this.shields[i].visible = c.shield > 0; if (c.shield > 0) this.shields[i].material.opacity = 0.2 + Math.sin(t * 5) * 0.06;
      if (c.hp < c.hpMax * 0.6 && Math.random() < dt * 9) this.puff(m.position.x + (Math.random() - 0.5) * 1.6, 1, m.position.z + (Math.random() - 0.5) * 1.4, 1, { c: '#3b332d', up: 1.5, v: 0.2, life: 1.8, s: 0.8, grow: 0.9, a: 0.55 });
      if (c.hitT < 0.3 && Math.random() < dt * 14) this.puff(m.position.x + (Math.random() - 0.5) * 2, 0.6, m.position.z + (Math.random() - 0.5) * 2, 3, { c: '#ff8a2a', c2: '#ffe27a', up: 1.6, v: 0.6, kind: 1, s: 0.55, life: 0.5 });
      if (c.shoot && Math.random() < dt * 5) this.shoot(m.position.x, 1.5, m.position.z, c.shoot, 0);
    });
    for (const [l, c] of this.cities) if (l.cityTile !== c.i || S.lords.get(l.id) !== l) { this.scene.remove(c.m); this.cities.delete(l); }
    for (const c of S.civs) for (const i of c.slots) {
      const l = T[i].city; if (!l) continue;
      let v = this.cities.get(l);
      if (!v) { const m = new THREE.Mesh(this.g('city', l.civ, l.level), this.mat); m.castShadow = m.receiveShadow = true; m.position.set(T[i].x, 0.1, T[i].z); this.scene.add(m); this.cities.set(l, v = { m, lv: l.level, i, pop: 1, born: 0 }); }
      if (v.lv !== l.level) { v.lv = l.level; v.m.geometry = this.g('city', l.civ, l.level); v.pop = 1; }
      v.born = Math.min(1, v.born + dt * 2.5); v.pop = Math.max(0, v.pop - dt * 2); v.m.scale.setScalar((1 + Math.sin(v.pop * Math.PI) * 0.3) * v.born * 1.08);
    }
    // đền, đồn
    const own = T[TEMPLE].owner; this.beam.material.uniforms.c.value.lerp(own < 0 ? col.set('#ffd873') : this.civCol[own], ease(3, dt)); this.beam.material.uniforms.a.value = (own < 0 ? 0.28 : 0.75) + Math.sin(t * 2.2) * 0.07;
    this.drum.rotation.y = t * 0.25; this.drum.position.y = 0.56 + Math.sin(t * 1.4) * 0.05;
    for (const f of this.forts) { const o = T[f.i].owner; f.f.material.color.lerp(o < 0 ? col.set('#d8d2c4') : this.civCol[o], ease(5, dt)); f.f.rotation.y = Math.sin(t * 2 + f.i) * 0.18; }
    // tàu, mây
    this.ships.forEach((m, i) => { const a = t * 0.035 + i * TAU / 4, X = 15.5, Z = 18.5; m.position.set(Math.cos(a) * X, -0.72 + Math.sin(t * 1.5 + i) * 0.06, Math.sin(a) * Z); m.rotation.set(0, Math.atan2(-Math.sin(a) * X, Math.cos(a) * Z), Math.sin(t * 1.2 + i) * 0.05); });
    this.cv.forEach((c, i) => { c.x += c.v * dt; if (c.x > 24) c.x = -24; put(this.cl, i, c.x, c.y, c.z, c.r, c.s); }); this.cl.count = this.cv.length; this.cl.instanceMatrix.needsUpdate = true;
    this.armies(dt); this.ogre(dt); this.fx(dt);
    this.r.render(this.scene, this.cam);
  }

  shoot(x, y, z, foe, kind) { if (this.shots.length < 150) this.shots.push({ x, y, z, tx: foe.x + (Math.random() - 0.5) * 0.5, tz: foe.z + (Math.random() - 0.5) * 0.5, t: 0, d: kind ? 0.85 : 0.42, kind }); }

  armies(dt) {
    const S = this.sim, t = this.t, n = {}; for (const k in this.um) n[k] = 0;
    const dc = [0, 0, 0, 0], ds = [0, 0, 0, 0], seen = new Set();
    for (const a of S.armies) {
      seen.add(a.id); let v = this.views.get(a.id);
      if (!v) this.views.set(a.id, v = { x: a.x, z: a.z, h: Math.atan2(a.dx, a.dz), s: 0, ph: a.id * 1.7, trail: [], c: a.civ });
      v.x = lerp(v.x, a.x, ease(14, dt)); v.z = lerp(v.z, a.z, ease(14, dt)); v.s = Math.min(1, v.s + dt * 3); v.c = a.civ; v.boss = false;
      const want = Math.atan2(a.dx, a.dz); let dh = ((want - v.h + Math.PI) % TAU + TAU) % TAU - Math.PI; v.h += dh * ease(7, dt);
      if (a.unit === 'dragon') { this.dragon(a, v, dt, dc, ds); continue; }
      const key = a.unit + a.civ, mesh = this.um[key], cnt = headCount(a.unit, a.troops), sp = SPACING[a.unit], colsN = Math.ceil(Math.sqrt(cnt)), rowsN = Math.ceil(cnt / colsN), ch = Math.cos(v.h), shh = Math.sin(v.h);
      const big = (a.unit === 'general' ? 1.05 : 0.92) + Math.min(0.35, Math.log10(a.troops + 1) * 0.07), fight = a.state === 'fight' || a.state === 'siege', walk = a.state === 'march';
      for (let i = 0; i < cnt && n[key] < CAP[a.unit]; i++) {
        const r = (i / colsN) | 0, inRow = Math.min(colsN, cnt - r * colsN), lx = ((i % colsN) - (inRow - 1) / 2) * sp, lz = ((rowsN - 1) / 2 - r) * sp, ph = v.ph + i * 2.1;
        const hop = walk ? Math.abs(Math.sin(t * 9 + ph)) * 0.09 : fight ? Math.abs(Math.sin(t * 7 + ph)) * 0.05 : Math.sin(t * 2 + ph) * 0.012, lunge = fight && a.unit !== 'catapult' ? Math.max(0, Math.sin(t * 7 + ph)) * 0.16 : 0;
        put(mesh, n[key]++, v.x + lx * ch + (lz + lunge) * shh, 0.1 + hop, v.z - lx * shh + (lz + lunge) * ch, v.h + (walk ? Math.sin(t * 9 + ph) * 0.07 : 0), big * v.s, fight ? 0.16 * Math.max(0, Math.sin(t * 7 + ph)) : 0);
      }
      if (fight) {
        const foe = a.foe || (a.siege >= 0 ? S.tiles[S.civs[a.siege].cap] : S.tiles[a.tile]);
        if (a.unit === 'archer' && Math.random() < dt * 6) this.shoot(v.x, 0.5, v.z, foe, 0);
        else if (a.unit === 'catapult' && Math.random() < dt * 1.3) this.shoot(v.x, 1.3, v.z, foe, 1);
        else if (Math.random() < dt * 7) this.puff(v.x + a.dx * 0.5, 0.4, v.z + a.dz * 0.5, 2, { c: '#fff2b0', c2: '#ffb84a', v: 1.3, up: 1.1, g: -3, kind: 1, s: 0.26, life: 0.3 });
      } else if (walk && a.troops > 80 && Math.random() < dt * 8) this.puff(v.x, 0.12, v.z, 1, { c: '#d8c69a', v: 0.3, up: 0.4, life: 0.7, s: 0.5, grow: 0.5, a: 0.45 });
    }
    for (const [id, v] of this.views) if (!seen.has(id)) { this.puff(v.x, 0.35, v.z, 7, { c: '#efe6d2', c2: CIVS[v.c].light, v: 0.7, up: 0.9, life: 0.6, s: 0.42, a: 0.7 }); this.views.delete(id); }
    for (const k in this.um) { this.um[k].count = n[k]; if (n[k]) this.um[k].instanceMatrix.needsUpdate = true; }
    this.dr.forEach((d, c) => { d.head.count = d.tail.count = dc[c]; d.seg.count = ds[c]; d.head.instanceMatrix.needsUpdate = d.seg.instanceMatrix.needsUpdate = d.tail.instanceMatrix.needsUpdate = true; });
  }

  dragon(a, v, dt, dc, ds) {
    const c = a.civ, t = this.t; if (dc[c] >= 4) return;
    const wob = Math.sin(t * 3.4 + v.ph) * 0.75, hx = v.x + a.dz * wob, hz = v.z - a.dx * wob, hy = 2.5 + Math.sin(t * 2.1) * 0.35, tr = v.trail;
    if (!tr.length) tr.push({ x: hx, y: hy, z: hz });
    const o0 = tr[0], gap = Math.hypot(o0.x - hx, o0.z - hz), st = Math.min(60, Math.floor(gap / 0.07)); // máy chậm thì nội suy để thân rồng không bị đứt đốt
    for (let i = 1; i <= st; i++) tr.unshift({ x: lerp(o0.x, hx, i / st), y: lerp(o0.y, hy, i / st), z: lerp(o0.z, hz, i / st) });
    while (tr.length > 130) tr.pop();
    const D = this.dr[c], ahead = tr[Math.min(4, tr.length - 1)], h0 = Math.atan2(hx - ahead.x, hz - ahead.z), sc = 1.15 * v.s;
    put(D.head, dc[c], hx, hy, hz, h0, sc * 1.15);
    let acc = 0, need = 0.42, k = 0, last = { x: hx, y: hy, z: hz }, tail = last, th = h0;
    for (const o of tr) {
      acc += Math.hypot(o.x - last.x, o.z - last.z); const h = Math.atan2(last.x - o.x, last.z - o.z);
      if (acc >= need && k < 15 && ds[c] < 64) { need += 0.36; put(D.seg, ds[c]++, o.x, o.y + Math.sin(t * 4 - k * 0.55) * 0.13, o.z, h, sc * (1 - k * 0.045)); k++; tail = o; th = h; }
      last = o; if (k >= 15) break;
    }
    put(D.tail, dc[c]++, tail.x, tail.y, tail.z, th, sc * 0.8);
    for (let i = 0; i < 2; i++) { const o = this.P[this.pi = (this.pi + 1) % this.PN]; col.set(Math.random() < 0.5 ? '#ff7a1f' : '#ffd25a'); const j = () => (Math.random() - 0.5) * 1.4; Object.assign(o, { x: hx + Math.sin(h0) * 0.7, y: hy - 0.15, z: hz + Math.cos(h0) * 0.7, vx: Math.sin(h0) * 4 + j(), vy: -4.2 + j() * 0.5, vz: Math.cos(h0) * 4 + j(), g: 0, life: 0.55, max: 0.55, s: 0.5, grow: 1.6, kind: 1, a: 0.85, r: col.r, gg: col.g, b: col.b }); }
  }

  ogre(dt) {
    const B = this.sim.boss, m = this.boss, v = this.bossV; m.visible = !!B; if (!B) return;
    v.x = lerp(v.x, B.x, v.s ? ease(8, dt) : 1); v.z = lerp(v.z, B.z, v.s ? ease(8, dt) : 1); v.s = Math.min(1, v.s + dt * 1.5);
    const h = Math.atan2(B.dx, B.dz); v.h += (((h - v.h + Math.PI) % TAU + TAU) % TAU - Math.PI) * ease(4, dt);
    const f = B.state === 'fight', w = Math.sin(this.t * (f ? 6 : 4.4));
    m.position.set(v.x, 0.1 + Math.abs(w) * 0.1, v.z); m.rotation.set(f ? Math.max(0, w) * 0.34 : 0, v.h, w * 0.07); m.scale.setScalar(1.25 * v.s);
    if (f && w > 0.96 && Math.random() < 0.4) { this.ring(v.x + Math.sin(v.h), v.z + Math.cos(v.h), '#e6ffb0', 2.3, 0.4); this.shake = Math.max(this.shake, 0.3); }
  }

  fx(dt) {
    let na = 0, ns = 0;
    this.shots = this.shots.filter(s => {
      s.t += dt / s.d; if (s.t >= 1) { if (s.kind) this.puff(s.tx, 0.3, s.tz, 10, { c: '#ffb45a', c2: '#8a7a68', v: 1.5, up: 1.6, g: -4, s: 0.4, life: 0.5 }); return false; }
      const x = lerp(s.x, s.tx, s.t), z = lerp(s.z, s.tz, s.t), h = s.kind ? 2.6 : 0.9, y = lerp(s.y, 0.35, s.t) + Math.sin(s.t * Math.PI) * h;
      if (s.kind) { if (ns < 40) put(this.stones, ns++, x, y, z, s.t * 9, 1, s.t * 7); } else if (na < 160) put(this.arrows, na++, x, y, z, Math.atan2(s.tx - s.x, s.tz - s.z), 1, -Math.cos(s.t * Math.PI) * 0.8);
      return true;
    });
    this.arrows.count = na; this.stones.count = ns; this.arrows.instanceMatrix.needsUpdate = this.stones.instanceMatrix.needsUpdate = true;
    this.rings = this.rings.filter(r => { r.t += dt / r.dur; if (r.t >= 1) { r.m.visible = false; return false; } const o = 1 - (1 - r.t) ** 3; r.m.scale.setScalar(0.2 + o * r.size); r.m.material.opacity = (1 - r.t) * 0.9; return true; });
    this.meteors = this.meteors.filter(o => { o.t += dt / o.dur; if (o.t >= 1) { o.m.visible = false; return false; } const i = 1 - o.t; o.m.position.set(o.x + 7 * i, 0.3 + 19 * i, o.z - 5 * i); o.m.rotation.set(o.t * 8, o.t * 6, 0); this.puff(o.m.position.x, o.m.position.y, o.m.position.z, 3, { c: '#ff7a1f', c2: '#ffe27a', v: 0.5, up: 1, kind: 1, s: 1.2, life: 0.55, spread: 0.4 }); return true; });
    if (this.party) { const q2 = this.party; q2.t -= dt; if (q2.t <= 0) this.party = null; else if (Math.random() < dt * 4.5) { const x = q2.x + (Math.random() - 0.5) * 9, z = q2.z + (Math.random() - 0.5) * 7, y = 3 + Math.random() * 3, c = [CIVS[q2.c].light, '#ffe27a', '#ffffff'][(Math.random() * 3) | 0]; for (let i = 0; i < 34; i++) { const a = Math.random() * TAU, b = Math.acos(2 * Math.random() - 1), v = 3.4; const o = this.P[this.pi = (this.pi + 1) % this.PN]; col.set(c); Object.assign(o, { x, y, z, vx: Math.cos(a) * Math.sin(b) * v, vy: Math.cos(b) * v, vz: Math.sin(a) * Math.sin(b) * v, g: -2.2, life: 1, max: 1, s: 0.4, grow: 0, kind: 1, a: 1, r: col.r, gg: col.g, b: col.b }); } } }
    const A = this.pg.attributes, P = A.position.array, K = A.pc.array, Z = A.ps.array;
    for (let i = 0; i < this.PN; i++) {
      const o = this.P[i]; if (o.life <= 0) { Z[i * 2] = 0; continue; }
      o.life -= dt; const f = Math.max(0, o.life / o.max); o.vy += o.g * dt; o.x += o.vx * dt; o.y += o.vy * dt; o.z += o.vz * dt; const dr = Math.exp(-dt * 1.4); o.vx *= dr; o.vz *= dr;
      if (o.y < 0.1 && o.g < 0) { o.y = 0.1; o.vy *= -0.3; }
      P[i * 3] = o.x; P[i * 3 + 1] = o.y; P[i * 3 + 2] = o.z; K[i * 4] = o.r ** 0.4545; K[i * 4 + 1] = o.gg ** 0.4545; K[i * 4 + 2] = o.b ** 0.4545; K[i * 4 + 3] = o.a * Math.min(1, f * 1.8); Z[i * 2] = o.s + o.grow * (1 - f); Z[i * 2 + 1] = o.kind;
    }
    A.position.needsUpdate = A.pc.needsUpdate = A.ps.needsUpdate = true;
  }
}
const WHITE = new THREE.Color('#ffffff');

// Ảnh nhỏ của từng binh chủng, chụp từ chính mô hình 3D để dùng trong bảng quà và thông báo
export function unitIcons(size = 160) {
  const r = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true }); r.setSize(size, size, false);
  const mat = new THREE.MeshLambertMaterial({ vertexColors: true }), cam = new THREE.PerspectiveCamera(24, 1, 0.1, 50), out = {};
  for (const u of Object.keys(UNITS)) {
    out[u] = [];
    for (let c = 0; c < 4; c++) {
      const sc = new THREE.Scene(); sc.add(new THREE.HemisphereLight('#ffffff', '#b7965f', 2.4)); const d = new THREE.DirectionalLight('#fff0d0', 2.8); d.position.set(3, 5, 5); sc.add(d);
      const g = new THREE.Group(); sc.add(g);
      if (u === 'dragon') { const D = MD.dragonParts(c); for (let i = 9; i >= 0; i--) { const m = new THREE.Mesh(D.seg, mat); m.position.set(Math.sin(i * 0.75) * 0.5, -i * 0.16 + 0.35, -i * 0.3); m.scale.setScalar(1 - i * 0.06); g.add(m); } const h = new THREE.Mesh(D.head, mat); h.position.set(0, 0.55, 0.45); h.scale.setScalar(1.35); g.add(h); }
      else if (u === 'meteor') { if (c) { out[u].push(out[u][0]); continue; } const k = new MD.Kit(); k.add(new THREE.IcosahedronGeometry(0.6, 1), '#5a3a2c'); k.add(new THREE.IcosahedronGeometry(0.5, 0), '#ff7a1f', 0.1, 0.12, 0.2); for (let i = 0; i < 9; i++) k.cone(i % 2 ? '#ffce3a' : '#ff6a1a', 0.22, 1.1 + (i % 3) * 0.3, 0.35 + (i % 3 - 1) * 0.24, 0.2 + ((i / 3 | 0) - 1) * 0.1, -0.3, 5, -0.5, 0, -0.75 + (i % 3) * 0.12); g.add(new THREE.Mesh(k.build(), mat)); }
      else { const m = new THREE.Mesh(MD.unitGeo(u, c), mat); g.add(m); if (u === 'infantry' || u === 'archer') { for (const s of [-1, 1]) { const b = m.clone(); b.position.set(s * 0.36, 0, -0.34); g.add(b); } } }
      g.rotation.y = u === 'catapult' ? 0.95 : 0.55;
      const b = new THREE.Box3().setFromObject(g), ct = b.getCenter(new THREE.Vector3()), sz = b.getSize(new THREE.Vector3()), R = Math.max(sz.x, sz.y * 1.05, sz.z * 0.8) / 2;
      cam.position.set(ct.x, ct.y + R * 1.7, ct.z + R / Math.tan(0.21) * 0.98); cam.lookAt(ct); r.render(sc, cam); out[u].push(r.domElement.toDataURL('image/png'));
    }
  }
  r.dispose(); r.forceContextLoss(); return out;
}
