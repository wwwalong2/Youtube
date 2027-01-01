// Mô hình 3D dựng bằng code: không dùng hình ảnh bên ngoài nên không dính bản quyền.
import * as THREE from 'three';
import { CIVS } from './config.js';

const C = new THREE.Color();
const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), P = new THREE.Vector3(), S = new THREE.Vector3();

// Gom nhiều khối nhỏ thành một lưới duy nhất, màu nằm trong từng đỉnh => mỗi mô hình chỉ tốn 1 lần vẽ
export class Kit {
  constructor() { this.pos = []; this.col = []; this.stack = [new THREE.Matrix4()]; }
  push(x = 0, y = 0, z = 0, ry = 0, s = 1) {
    const m = new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, ry, 0)), new THREE.Vector3(s, s, s));
    this.stack.push(this.stack[this.stack.length - 1].clone().multiply(m)); return this;
  }
  pop() { this.stack.pop(); return this; }
  add(geo, color, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, sx = 1, sy = sx, sz = sx) {
    const g = geo.index ? geo.toNonIndexed() : geo, p = g.attributes.position;
    M.compose(P.set(x, y, z), Q.setFromEuler(E.set(rx, ry, rz)), S.set(sx, sy, sz)).premultiply(this.stack[this.stack.length - 1]);
    C.set(color);
    const v = new THREE.Vector3();
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(M); this.pos.push(v.x, v.y, v.z); this.col.push(C.r, C.g, C.b); }
    return this;
  }
  box(c, w, h, d, x, y, z, rx = 0, ry = 0, rz = 0) { return this.add(new THREE.BoxGeometry(w, h, d), c, x, y + h / 2, z, rx, ry, rz); }
  cyl(c, r1, r2, h, x, y, z, n = 8, rx = 0, ry = 0, rz = 0) { return this.add(new THREE.CylinderGeometry(r1, r2, h, n), c, x, y + h / 2, z, rx, ry, rz); }
  cone(c, r, h, x, y, z, n = 8, rx = 0, ry = 0, rz = 0) { return this.add(new THREE.ConeGeometry(r, h, n), c, x, y + h / 2, z, rx, ry, rz); }
  ball(c, r, x, y, z, sx = 1, sy = sx, sz = sx, n = 8) { return this.add(new THREE.SphereGeometry(r, n, Math.max(4, n - 2)), c, x, y, z, 0, 0, 0, sx, sy, sz); }
  dome(c, r, x, y, z, sy = 1, n = 12) { return this.add(new THREE.SphereGeometry(r, n, 5, 0, Math.PI * 2, 0, Math.PI / 2), c, x, y, z, 0, 0, 0, 1, sy, 1); }
  prism(c, w, h, d, x, y, z, ry = 0) { // mái chữ A
    const a = w / 2, b = d / 2, v = [[-a, 0, -b], [a, 0, -b], [0, h, -b], [-a, 0, b], [a, 0, b], [0, h, b]];
    const f = [[0, 2, 1], [3, 4, 5], [0, 3, 5], [0, 5, 2], [1, 2, 5], [1, 5, 4], [0, 1, 4], [0, 4, 3]];
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(f.flat().flatMap(i => v[i]), 3));
    return this.add(g, c, x, y, z, 0, ry, 0);
  }
  // Mái đao cong Việt Nam: dốc lõm, bốn góc hất lên
  roof(c, w, h, d, x, y, z, ridge = 0.35, lift = 0.28, c2 = null) {
    const N = 8, pts = [], g = new THREE.BufferGeometry(), a = [];
    for (let j = 0; j <= N; j++) for (let i = 0; i <= N; i++) {
      const u = (i / N) * 2 - 1, v = (j / N) * 2 - 1;
      const m = Math.max(Math.abs(v), Math.max(0, Math.abs(u) - ridge) / (1 - ridge));
      const y = h * Math.pow(1 - m, 1.5) + lift * h * Math.pow(Math.abs(u) * Math.abs(v), 5);
      pts.push([u * w / 2, y, v * d / 2]);
    }
    const q = (i, j) => pts[j * (N + 1) + i];
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
      const A = q(i, j), B = q(i + 1, j), D = q(i, j + 1), F = q(i + 1, j + 1);
      if ((i < N / 2) === (j < N / 2)) a.push(...A, ...D, ...F, ...A, ...F, ...B); else a.push(...A, ...D, ...B, ...B, ...D, ...F);
    }
    g.setAttribute('position', new THREE.Float32BufferAttribute(a, 3));
    this.add(g, c, x, y, z);
    this.box('#3a1a12', w * 0.86, h * 0.1, d * 0.86, x, y - h * 0.08, z);
    if (c2) { this.box(c2, w * ridge * 1.05, h * 0.16, d * 0.06, x, y + h * 0.95, z); for (const s of [-1, 1]) this.cone(c2, h * 0.09, h * 0.35, x + s * w * ridge * 0.52, y + h * 0.98, z, 4, 0, 0, -s * 0.5); }
    return this;
  }
  build() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.col, 3));
    g.computeVertexNormals();
    return g;
  }
}

const GOLD = '#ffc93c', WOOD = '#7a4a2a', WOOD2 = '#5a3520', STONE = '#b9b3a6', STONE2 = '#8f8a80';
const wood = { viet: '#9c5a2c' };

function flag(k, civ, x, y, z, s = 1) {
  const c = CIVS[civ];
  k.cyl(WOOD2, 0.025 * s, 0.03 * s, 1 * s, x, y, z, 5);
  k.box(c.color, 0.46 * s, 0.28 * s, 0.02 * s, x + 0.25 * s, y + 0.68 * s, z);
  k.box(c.light, 0.46 * s, 0.05 * s, 0.025 * s, x + 0.25 * s, y + 0.79 * s, z);
  k.ball(GOLD, 0.05 * s, x, y + 1.02 * s, z, 1, 1, 1, 6);
}

// ---------- Nhà dân theo kiến trúc từng nước ----------
function house(k, civ, x, z, ry, s = 1) {
  k.push(x, 0, z, ry, s);
  if (civ === 0) { k.box('#f0dfbd', 0.42, 0.24, 0.32, 0, 0, 0); k.box('#8a2c1c', 0.44, 0.05, 0.34, 0, 0, 0); k.roof('#c2512c', 0.66, 0.26, 0.54, 0, 0.24, 0, 0.4, 0.35); }
  else if (civ === 1) { k.box('#f3e9d6', 0.44, 0.3, 0.32, 0, 0, 0); k.prism('#cf6a3f', 0.42, 0.17, 0.52, 0, 0.3, 0, Math.PI / 2); k.box('#6b4a33', 0.1, 0.16, 0.02, 0, 0, 0.165); }
  else if (civ === 2) { k.box('#e9c887', 0.42, 0.3, 0.36, 0, 0, 0); k.box('#d9b16a', 0.46, 0.05, 0.4, 0, 0.28, 0); k.box('#f2d79d', 0.2, 0.14, 0.18, 0.08, 0.32, -0.04); k.box('#6b4a33', 0.1, 0.15, 0.02, -0.06, 0, 0.185); }
  else { k.box('#8a5a34', 0.36, 0.16, 0.5, 0, 0, 0); k.prism('#587a56', 0.56, 0.36, 0.6, 0, 0.12, 0); k.box(WOOD2, 0.1, 0.16, 0.02, 0, 0, 0.255); }
  k.pop();
}

function tower(k, civ, x, z, h = 0.8, s = 1) {
  k.push(x, 0, z, 0, s);
  const wall = ['#c9bfa9', '#efe6d4', '#e0b974', '#7c5433'][civ];
  k.cyl(wall, 0.17, 0.2, h, 0, 0, 0, civ === 2 ? 4 : 8);
  if (civ === 0) k.roof('#b8432a', 0.6, 0.28, 0.6, 0, h, 0, 0.05, 0.4, GOLD);
  else if (civ === 1) { k.cyl('#e5dac5', 0.23, 0.2, 0.1, 0, h, 0, 8); k.cone('#c8603a', 0.24, 0.24, 0, h + 0.1, 0, 8); }
  else if (civ === 2) { k.box('#d0a55c', 0.34, 0.09, 0.34, 0, h, 0); k.cone(GOLD, 0.14, 0.2, 0, h + 0.09, 0, 4, 0, Math.PI / 4); }
  else { k.cyl(WOOD, 0.24, 0.2, 0.12, 0, h, 0, 8); k.cone('#46688c', 0.27, 0.34, 0, h + 0.12, 0, 6); }
  k.pop();
}

function walls(k, civ, R, h) {
  const wall = ['#cbbfa4', '#efe4d0', '#e3bd79', '#86603c'][civ], top = ['#a33823', '#d8cbb3', '#cfa255', '#5f4127'][civ];
  for (let i = 0; i < 6; i++) {
    const a = (i + 0.5) * Math.PI / 3, x = Math.cos(a) * R * 0.87, z = Math.sin(a) * R * 0.87, gate = i === 1;
    if (gate) {
      for (const s of [-1, 1]) k.box(wall, R * 0.32, h, 0.14, x + s * R * 0.34, 0, z, 0, Math.PI / 2 - a, 0);
      k.box(top, R * 0.5, 0.12, 0.2, x, h * 1.05, z);
    } else {
      k.box(wall, R, h, 0.14, x, 0, z, 0, Math.PI / 2 - a, 0);
      for (let j = -2; j <= 2; j++) k.box(top, R * 0.1, 0.09, 0.17, x + Math.cos(Math.PI / 2 - a) * j * R * 0.2, h, z - Math.sin(Math.PI / 2 - a) * j * R * 0.2, 0, Math.PI / 2 - a, 0);
    }
  }
}

// ---------- Công trình trung tâm kinh đô, đẹp dần theo thời đại ----------
function center(k, civ, age) {
  if (civ === 0) { // Đại Việt: điện mái đao nhiều tầng
    const tiers = [1, 1, 2, 3, 4][age], roofC = age >= 4 ? '#f0a823' : ['#c99a53', '#c2512c', '#c2512c', '#b8432a'][age];
    k.box(STONE, 1.5, 0.18, 1.2, 0, 0, 0); k.box('#d8d0c0', 1.3, 0.12, 1.02, 0, 0.18, 0);
    k.box(STONE, 0.4, 0.14, 0.3, 0, 0, 0.7);
    let y = 0.3, w = 1.1, d = 0.84;
    for (let i = 0; i < tiers; i++) {
      const h = i ? 0.24 : 0.4;
      k.box('#f2e2bf', w * 0.8, h, d * 0.78, 0, y, 0);
      for (const sx of [-1, -0.34, 0.34, 1]) k.cyl('#b3261e', 0.04, 0.04, h, sx * w * 0.4, y, d * 0.42, 6);
      for (const sx of [-1, 1]) k.cyl('#b3261e', 0.04, 0.04, h, sx * w * 0.4, y, -d * 0.42, 6);
      k.box('#5c1d12', w * 0.16, h * 0.75, 0.03, 0, y, d * 0.4);
      y += h; k.roof(roofC, w * 1.38, 0.4, d * 1.45, 0, y, 0, 0.42, 0.34, i === tiers - 1 && age ? GOLD : null);
      y += 0.25; w *= 0.72; d *= 0.72;
    }
    if (age >= 4) k.ball(GOLD, 0.1, 0, y + 0.3, 0);
  } else if (civ === 1) { // La Mã: đền cột, mái vòm, đấu trường
    const s = 0.8 + age * 0.08, mar = '#f6eee0';
    k.push(0, 0, 0, 0, s);
    k.box('#d9ccb5', 1.5, 0.14, 1.2, 0, 0, 0); k.box('#e8dcc7', 1.34, 0.12, 1.06, 0, 0.14, 0);
    if (age === 0) { k.box(mar, 0.9, 0.44, 0.7, 0, 0.26, 0); k.prism('#cf6a3f', 0.86, 0.28, 1.02, 0, 0.7, 0, Math.PI / 2); }
    else {
      k.box('#eadfcb', 0.84, 0.62, 0.62, 0, 0.26, 0);
      for (let i = 0; i < 6; i++) for (const z of [-0.44, 0.44]) { const x = -0.56 + i * 0.224; k.cyl(mar, 0.045, 0.055, 0.62, x, 0.26, z, 7); }
      for (const x of [-0.56, 0.56]) for (const z of [-0.15, 0.15]) k.cyl(mar, 0.045, 0.055, 0.62, x, 0.26, z, 7);
      k.box(mar, 1.3, 0.1, 1.04, 0, 0.88, 0); k.prism('#cf6a3f', 1.08, 0.26, 1.32, 0, 0.98, 0, Math.PI / 2);
      if (age >= 2) { k.cyl(mar, 0.36, 0.38, 0.3, 0, 1.08, 0, 12); k.dome(age >= 4 ? GOLD : '#d9a05a', 0.38, 0, 1.38, 0, 0.9); k.cyl(mar, 0.06, 0.08, 0.14, 0, 1.7, 0, 6); }
      if (age >= 3) for (const x of [-1.02, 1.02]) { k.cyl(mar, 0.1, 0.12, 1.3, x, 0, 0.5, 8); k.ball(GOLD, 0.12, x, 1.4, 0.5); }
    }
    k.pop();
  } else if (civ === 2) { // Ai Cập: kim tự tháp, cột đá
    const sand = '#ecc57c', s = 1.05 + age * 0.16;
    if (age < 2) { for (let i = 0; i < 3 + age; i++) k.box(i % 2 ? '#e0b566' : sand, 1.5 - i * 0.34, 0.24, 1.5 - i * 0.34, 0, i * 0.24, 0); }
    else {
      const N = 7; for (let i = 0; i < N; i++) { const w = s * 1.25 * (1 - i / (N + 0.6)); k.box(i % 2 ? '#e3b968' : sand, w, 0.17 * s, w, 0, i * 0.17 * s, 0); }
      k.cone(age >= 3 ? GOLD : '#f5dc9f', 0.2 * s, 0.26 * s, 0, 7 * 0.17 * s, 0, 4, 0, Math.PI / 4);
    }
    for (const x of [-1, 1]) if (age >= 1) { k.cyl('#d9ad5e', 0.05, 0.09, 0.9 + age * 0.12, x * 0.95, 0, 0.75, 4, 0, Math.PI / 4); k.cone(GOLD, 0.07, 0.14, x * 0.95, 0.9 + age * 0.12, 0.75, 4, 0, Math.PI / 4); }
    if (age >= 4) { k.box('#dfb261', 0.34, 0.2, 0.7, 0, 0, 1.05); k.box('#ecc57c', 0.26, 0.32, 0.22, 0, 0.18, 1.3); k.box('#2f6fb0', 0.34, 0.2, 0.16, 0, 0.26, 1.24); }
  } else { // Viking: nhà dài, nhà thờ gỗ nhiều tầng
    const s = 0.86 + age * 0.06; k.push(0, 0, 0, 0, s);
    k.box(STONE2, 1.15, 0.12, 1.5, 0, 0, 0); k.box('#8a5a34', 0.84, 0.3, 1.24, 0, 0.12, 0);
    for (const sx of [-1, 1]) for (let j = -1; j <= 1; j++) k.box(WOOD2, 0.06, 0.34, 0.06, sx * 0.44, 0.12, j * 0.5);
    k.prism(age >= 2 ? '#3f6288' : '#587a56', 1.3, 0.75, 1.42, 0, 0.38, 0);
    for (const z of [-0.72, 0.72]) for (const sx of [-1, 1]) k.box(age >= 3 ? GOLD : WOOD, 0.07, 1.05, 0.06, sx * 0.17, 0.5, z, 0, 0, sx * 0.72);
    if (age >= 1) { k.box('#9a683d', 0.5, 0.4, 0.5, 0, 0.82, 0); k.prism('#3f6288', 0.78, 0.46, 0.7, 0, 1.2, 0, Math.PI / 2); }
    if (age >= 2) { k.box('#9a683d', 0.3, 0.34, 0.3, 0, 1.5, 0); k.cone('#3f6288', 0.34, 0.7, 0, 1.82, 0, 4, 0, Math.PI / 4); }
    if (age >= 3) { k.cyl(GOLD, 0.02, 0.03, 0.3, 0, 2.48, 0, 5); for (const sx of [-1, 1]) k.cone(GOLD, 0.06, 0.34, sx * 0.3, 1.5, 0.36, 4, 0.5, 0, -sx * 0.5); }
    k.box(WOOD2, 0.24, 0.34, 0.04, 0, 0.12, 0.64); k.pop();
  }
}

export function capitalGeo(civ, age) {
  const k = new Kit(), R = 1.62, ground = ['#d6bf8c', '#dccdb0', '#edd398', '#a88a5c'][civ];
  k.cyl(ground, R * 0.98, R * 1.04, 0.07, 0, 0, 0, 6, 0, Math.PI / 6);
  k.push(0, 0.06, -0.12, 0, 0.98 + age * 0.07); center(k, civ, age); k.pop();
  const n = 3 + age;
  for (let i = 0; i < n; i++) { const a = -0.35 - (i / Math.max(1, n - 1)) * 2.44; house(k, civ, Math.cos(a) * 1.2, Math.sin(a) * 1.08 + 0.05, -a + Math.PI / 2, 0.72); }
  for (const s of [-1, 1]) house(k, civ, s * 1.12, 0.5, s * 0.5, 0.72);
  if (age === 0) for (let i = 0; i < 24; i++) { const a = (i / 24) * Math.PI * 2; if (Math.abs(a - Math.PI / 2) > 0.24) k.cone(WOOD, 0.06, 0.34, Math.cos(a) * R * 0.95, 0.03, Math.sin(a) * R * 0.95, 5); }
  else {
    walls(k, civ, R * 1.02, 0.2 + age * 0.06);
    for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; tower(k, civ, Math.cos(a) * R, Math.sin(a) * R, 0.42 + age * 0.08, 0.95); }
  }
  flag(k, civ, -1.28, 0.05, 1.05, 1.15); flag(k, civ, 1.02, 0.05, 1.05, 1.15);
  return k.build();
}

// Thành của người xem, cấp 1-5
export function cityGeo(civ, lv) {
  const k = new Kit(), g = ['#d9c390', '#dccdb0', '#edd398', '#a88a5c'][civ];
  k.cyl(g, 0.78, 0.82, 0.05, 0, 0, 0, 6, 0, Math.PI / 6);
  if (lv === 1) { k.cone(CIVS[civ].color, 0.34, 0.5, 0, 0.04, -0.05, 6); k.cone(CIVS[civ].light, 0.24, 0.34, 0.42, 0.04, 0.2, 6); k.cone('#e9d9b0', 0.22, 0.3, -0.4, 0.04, 0.22, 6); }
  else {
    k.push(0, 0.03, 0);
    if (lv >= 4) { k.push(0, 0, -0.06, 0, 0.44 + lv * 0.03); center(k, civ, lv - 2); k.pop(); }
    else house(k, civ, 0, -0.1, 0, lv === 3 ? 1.5 : 1.25);
    const n = [0, 0, 2, 4, 4, 5][lv];
    for (let i = 0; i < n; i++) { const a = 0.5 + (i / n) * Math.PI * 2; house(k, civ, Math.cos(a) * 0.5, Math.sin(a) * 0.46 + 0.04, a, 0.66); }
    if (lv >= 3) walls(k, civ, 0.78, 0.1 + lv * 0.03);
    if (lv >= 4) for (let i = 0; i < 6; i += lv === 4 ? 2 : 1) { const a = i * Math.PI / 3; tower(k, civ, Math.cos(a) * 0.78, Math.sin(a) * 0.78, 0.5, 0.66); }
    k.pop();
  }
  flag(k, civ, 0.44, 0.03, 0.42, 0.9);
  return k.build();
}

// ---------- Binh lính (dáng chibi to đầu để nhìn rõ trên điện thoại) ----------
function soldier(k, civ, { weapon = 'spear', gold = false, y = 0, legs = true } = {}) {
  const c = CIVS[civ] || { color: '#5d6b3a', dark: '#39451f', light: '#a9b86d' }, skin = '#f0bd8c';
  if (legs) for (const s of [-1, 1]) k.box(c.dark, 0.1, 0.15, 0.12, s * 0.08, y, 0);
  k.cyl(c.color, 0.13, 0.19, 0.28, 0, y + 0.13, 0, 8);
  k.cyl(gold ? GOLD : c.light, 0.175, 0.185, 0.05, 0, y + 0.18, 0, 8);
  k.ball(skin, 0.16, 0, y + 0.53, 0, 1, 1, 1, 8);
  if (civ === 0) { k.cone(gold ? GOLD : '#ecd596', 0.27, 0.18, 0, y + 0.58, 0, 10); k.cone(c.color, 0.09, 0.07, 0, y + 0.7, 0, 8); } // nón lá
  else if (civ === 1) { k.dome(gold ? GOLD : '#c9ccd3', 0.18, 0, y + 0.54, 0); k.box(c.color, 0.05, 0.15, 0.3, 0, y + 0.66, -0.02); } // mũ mào
  else if (civ === 2) { k.dome(c.color, 0.185, 0, y + 0.53, 0); k.box(c.color, 0.34, 0.22, 0.09, 0, y + 0.36, -0.12); k.box('#2f6fb0', 0.35, 0.05, 0.1, 0, y + 0.42, -0.12); k.ball(GOLD, 0.045, 0, y + 0.66, 0.15, 1, 1, 1, 5); }
  else if (civ === 3) { k.dome(gold ? GOLD : '#a7adb8', 0.18, 0, y + 0.54, 0); for (const s of [-1, 1]) k.cone('#fff6df', 0.045, 0.2, s * 0.2, y + 0.58, 0, 5, 0, 0, -s * 0.5); k.cone('#d98a35', 0.1, 0.16, 0, y + 0.34, 0.1, 6, Math.PI); }
  const hand = y + 0.3;
  if (weapon === 'spear') { k.cyl(WOOD, 0.018, 0.018, 0.8, 0.22, y + 0.05, 0.06, 5); k.cone('#e9edf2', 0.045, 0.15, 0.22, y + 0.85, 0.06, 4); k.cyl(c.dark, 0.17, 0.17, 0.04, -0.16, hand - 0.02, 0.14, 10, Math.PI / 2 - 0.1); k.cyl(gold ? GOLD : c.light, 0.07, 0.07, 0.06, -0.16, hand - 0.03, 0.15, 8, Math.PI / 2 - 0.1); }
  else if (weapon === 'bow') { k.add(new THREE.TorusGeometry(0.24, 0.02, 4, 10, Math.PI), WOOD, 0.14, hand + 0.02, 0.16, 0, -Math.PI / 2, Math.PI / 2 - Math.PI / 2); k.cyl('#a8703d', 0.06, 0.06, 0.26, -0.05, y + 0.2, -0.17, 6, 0, 0, 0.3); }
  else if (weapon === 'sword') { k.box('#eef2f7', 0.05, 0.5, 0.02, 0.24, hand, 0.1, 0.35); k.box(GOLD, 0.16, 0.04, 0.05, 0.24, hand, 0.09); }
  return k;
}
function horse(k, body, trim) {
  k.box(body, 0.24, 0.24, 0.56, 0, 0.24, 0); for (const x of [-0.08, 0.08]) for (const z of [-0.2, 0.2]) k.box(body, 0.07, 0.26, 0.08, x, 0, z);
  k.box(body, 0.15, 0.34, 0.18, 0, 0.38, 0.28, 0.45); k.box(body, 0.14, 0.14, 0.28, 0, 0.64, 0.44, 0.3);
  k.box('#2b1a12', 0.05, 0.32, 0.1, 0, 0.46, 0.18, 0.45); k.box('#2b1a12', 0.07, 0.3, 0.07, 0, 0.18, -0.33, 0.3);
  k.box(trim, 0.27, 0.12, 0.3, 0, 0.38, -0.02);
}

export function unitGeo(unit, civ) {
  const k = new Kit(), c = CIVS[civ];
  if (unit === 'infantry') soldier(k, civ, { weapon: 'spear' });
  else if (unit === 'archer') soldier(k, civ, { weapon: 'bow' });
  else if (unit === 'cavalry') { horse(k, '#8b5a35', c.color); k.push(0, 0.38, -0.02); soldier(k, civ, { weapon: 'spear', legs: false }); k.pop(); }
  else if (unit === 'general') {
    k.push(0, 0, 0, 0, 1.45); horse(k, '#f4efe6', GOLD); k.push(0, 0.38, -0.02); soldier(k, civ, { weapon: 'sword', gold: true, legs: false });
    k.box(c.color, 0.34, 0.5, 0.04, 0, -0.05, -0.22, 0.35); k.pop();
    k.cyl(WOOD2, 0.02, 0.02, 1.5, -0.2, 0.3, -0.24, 5); k.box(c.color, 0.03, 0.5, 0.42, -0.2, 1.24, -0.47); k.box(GOLD, 0.04, 0.06, 0.44, -0.2, 1.7, -0.47); k.pop();
  } else if (unit === 'catapult') {
    for (const x of [-0.3, 0.3]) { k.box(WOOD, 0.1, 0.12, 1, x, 0.18, 0); for (const z of [-0.34, 0.34]) { k.cyl(WOOD2, 0.2, 0.2, 0.09, x * 1.28, 0.155, z, 10, 0, 0, Math.PI / 2); k.cyl(GOLD, 0.06, 0.06, 0.11, x * 1.28, 0.145, z, 6, 0, 0, Math.PI / 2); } k.box(WOOD2, 0.08, 0.62, 0.1, x * 0.86, 0.26, 0.1); }
    k.box(WOOD, 0.6, 0.1, 0.12, 0, 0.8, 0.1); k.box('#a8703d', 0.08, 1.15, 0.09, 0, 0.3, -0.18, -0.55); k.cyl(WOOD2, 0.16, 0.1, 0.12, 0, 1.18, -0.5, 8, -0.55); k.ball('#77736c', 0.13, 0, 1.33, -0.55, 1, 1, 1, 6);
    k.box(c.color, 0.5, 0.26, 0.03, 0, 0.2, 0.53); k.box(c.light, 0.5, 0.05, 0.04, 0, 0.42, 0.53);
  } else if (unit === 'elephant') {
    const g = '#8d93a3', gd = '#737a8b'; k.push(0, 0, 0, 0, 1.25);
    k.ball(g, 0.42, 0, 0.72, -0.06, 0.95, 0.92, 1.3, 10); for (const x of [-0.22, 0.22]) for (const z of [-0.34, 0.26]) { k.cyl(gd, 0.12, 0.14, 0.5, x, 0, z, 8); k.cyl('#e8e2d2', 0.145, 0.145, 0.05, x, 0, z, 8); }
    k.ball(g, 0.28, 0, 0.9, 0.58, 1, 1, 1, 9); for (const s of [-1, 1]) { k.cyl(gd, 0.24, 0.24, 0.05, s * 0.3, 0.86, 0.5, 9, Math.PI / 2, 0, s * 0.5); k.cone('#fff8e6', 0.055, 0.46, s * 0.14, 0.56, 0.86, 6, 1.15); k.ball('#1c1c22', 0.03, s * 0.2, 0.98, 0.78, 1, 1, 1, 5); }
    for (let i = 0; i < 5; i++) k.ball(i % 2 ? g : gd, 0.1 - i * 0.011, 0, 0.76 - i * 0.13, 0.84 + Math.sin(i * 0.7) * 0.06, 1, 1, 1, 7);
    k.box(c.color, 0.84, 0.08, 0.7, 0, 1.02, -0.1); for (const s of [-1, 1]) { k.box(c.color, 0.04, 0.42, 0.7, s * 0.42, 0.66, -0.1); k.box(GOLD, 0.05, 0.06, 0.72, s * 0.42, 0.64, -0.1); }
    k.box(GOLD, 0.24, 0.16, 0.05, 0, 1.0, 0.82, -0.3);
    k.box('#8a2c1c', 0.52, 0.2, 0.46, 0, 1.1, -0.1); k.push(0, 1.14, -0.1, 0, 0.9); soldier(k, civ, { weapon: 'spear', gold: true, legs: false }); k.pop(); k.pop();
  }
  return k.build();
}

// ---------- Rồng thời Lý: thân dài uốn khúc, ghép nhiều đốt ----------
export function dragonParts(civ) {
  const c = CIVS[civ], head = new Kit(), seg = new Kit(), tail = new Kit();
  head.ball(c.color, 0.36, 0, 0, 0, 0.9, 0.85, 1.1, 10); head.box(c.color, 0.4, 0.2, 0.5, 0, -0.14, 0.42); head.box(c.dark, 0.34, 0.1, 0.44, 0, -0.27, 0.36, 0.25);
  head.ball(GOLD, 0.09, 0, 0.06, 0.66, 1.9, 0.8, 1, 6);
  for (const s of [-1, 1]) { head.ball('#fff', 0.1, s * 0.22, 0.14, 0.26, 1, 1, 1, 8); head.ball('#1a0a06', 0.055, s * 0.26, 0.15, 0.33, 1, 1, 1, 6); head.cone(GOLD, 0.07, 0.6, s * 0.2, 0.2, -0.16, 6, -0.9, 0, -s * 0.35); head.cone(GOLD, 0.05, 0.34, s * 0.3, 0.02, -0.28, 5, -1.3, 0, -s * 0.8); head.cyl(GOLD, 0.012, 0.03, 0.8, s * 0.28, -0.1, 0.5, 4, -0.5, 0, -s * 0.9); }
  for (let i = 0; i < 5; i++) head.cone('#ff9d2e', 0.1, 0.4, (i - 2) * 0.13, 0.12, -0.32, 4, -1.1, 0, -(i - 2) * 0.25);
  seg.ball(c.color, 0.33, 0, 0, 0, 1, 1, 1.2, 9); seg.ball('#ffe6a8', 0.27, 0, -0.1, 0, 0.9, 0.95, 1.18, 8); seg.cone('#ff9d2e', 0.1, 0.34, 0, 0.24, -0.06, 4, -0.5); seg.cyl(GOLD, 0.335, 0.335, 0.05, 0, -0.025, 0.02, 10, Math.PI / 2);
  for (let i = 0; i < 5; i++) tail.cone(i % 2 ? GOLD : '#ff9d2e', 0.1, 0.7, (i - 2) * 0.1, 0, -0.1, 4, -Math.PI / 2, 0, (i - 2) * 0.35);
  return { head: head.build(), seg: seg.build(), tail: tail.build() };
}

// ---------- Chằn Tinh ----------
export function bossGeo() {
  const k = new Kit(), g = '#4f9a4a', gd = '#35713a', b = '#b8d77a';
  for (const s of [-1, 1]) { k.cyl(gd, 0.2, 0.26, 0.6, s * 0.3, 0, 0, 8); k.box(gd, 0.34, 0.14, 0.5, s * 0.3, 0, 0.1); for (let i = -1; i <= 1; i++) k.cone('#fff3d0', 0.05, 0.14, s * 0.3 + i * 0.1, 0.03, 0.38, 4, Math.PI / 2); }
  k.ball(g, 0.66, 0, 1.15, 0, 1.05, 1, 0.9, 10); k.ball(b, 0.52, 0, 1.05, 0.22, 1, 1, 0.8, 9); k.cyl('#8c3a1c', 0.62, 0.55, 0.3, 0, 0.52, 0, 9); k.ball('#f5e9cf', 0.13, 0, 0.68, 0.6, 1, 1, 0.7, 7);
  k.ball(g, 0.42, 0, 2.0, 0.1, 1.1, 0.95, 1, 10); k.box(gd, 0.56, 0.16, 0.32, 0, 1.7, 0.32);
  for (const s of [-1, 1]) {
    k.ball('#ffe14d', 0.11, s * 0.18, 2.1, 0.45, 1, 1, 0.7, 7); k.ball('#a30f0f', 0.05, s * 0.17, 2.1, 0.54, 1, 1, 1, 5); k.box(gd, 0.24, 0.06, 0.12, s * 0.18, 2.2, 0.45, 0, 0, s * -0.4);
    k.cone('#fff3d0', 0.06, 0.26, s * 0.2, 1.82, 0.46, 5); k.cone('#f5e9cf', 0.12, 0.6, s * 0.36, 2.22, 0.02, 6, 0, 0, -s * 0.6);
    k.ball(g, 0.27, s * 0.76, 1.5, 0, 1, 1, 1, 8); k.cyl(gd, 0.17, 0.2, 0.62, s * 0.92, 0.86, 0.16, 8, -0.4); k.ball(g, 0.22, s * 0.94, 0.84, 0.32, 1, 1, 1, 7);
  }
  for (let i = 0; i < 5; i++) k.cone('#c94f2a', 0.1, 0.36, 0, 1.3 + i * 0.24, -0.5 + i * 0.1, 4, -0.9);
  k.cyl(WOOD, 0.24, 0.1, 1.5, 0.98, 0.7, 0.6, 8, 0.7); for (let i = 0; i < 6; i++) { const a = i * 1.05; k.cone('#d8d8de', 0.06, 0.2, 0.98 + Math.cos(a) * 0.22, 1.78, 1.0 + Math.sin(a) * 0.22, 4, Math.sin(a) * 1.2, 0, -Math.cos(a) * 1.2); }
  return k.build();
}

// ---------- Đền Trống Đồng ở giữa bản đồ ----------
export function templeGeo() {
  const k = new Kit();
  k.cyl('#a9a294', 1.5, 1.62, 0.16, 0, 0, 0, 6, 0, Math.PI / 6); k.cyl('#c4bcab', 1.24, 1.34, 0.16, 0, 0.16, 0, 6, 0, Math.PI / 6); k.cyl('#ddd5c3', 0.96, 1.06, 0.16, 0, 0.32, 0, 12);
  for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; k.cyl('#8b5e34', 0.07, 0.09, 1.1, Math.cos(a) * 1.28, 0.14, Math.sin(a) * 1.28, 6); k.ball('#ffb43a', 0.13, Math.cos(a) * 1.28, 1.32, Math.sin(a) * 1.28, 1, 1, 1, 7); }
  return k.build();
}
export function drumGeo() { // thân trống
  const k = new Kit(), b = '#5d8f78', g = '#c58b35';
  k.cyl(b, 0.78, 0.72, 0.16, 0, 0.62, 0, 20); k.cyl(g, 0.72, 0.56, 0.16, 0, 0.46, 0, 20); k.cyl(b, 0.52, 0.56, 0.24, 0, 0.22, 0, 20); k.cyl(g, 0.56, 0.74, 0.22, 0, 0, 0, 20);
  for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + 0.78; k.add(new THREE.TorusGeometry(0.13, 0.035, 5, 8), g, Math.cos(a) * 0.68, 0.46, Math.sin(a) * 0.68, 0, -a, 0); }
  return k.build();
}
export function fortGeo() {
  const k = new Kit();
  k.cyl('#a9a294', 0.82, 0.9, 0.12, 0, 0, 0, 6, 0, Math.PI / 6); k.cyl('#cfc6b3', 0.4, 0.5, 0.95, 0, 0.1, 0, 8); k.cyl('#b0a78f', 0.52, 0.42, 0.16, 0, 1.02, 0, 8);
  for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI * 2; k.box('#cfc6b3', 0.14, 0.13, 0.1, Math.cos(a) * 0.45, 1.18, Math.sin(a) * 0.45, 0, -a + Math.PI / 2, 0); }
  for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3 + 0.5; k.box('#bdb39d', 0.5, 0.26, 0.12, Math.cos(a) * 0.72, 0.08, Math.sin(a) * 0.72, 0, -a + Math.PI / 2, 0); }
  k.box('#4a3324', 0.18, 0.3, 0.06, 0, 0.1, 0.47); k.cyl(WOOD2, 0.03, 0.03, 0.9, 0, 1.15, 0, 5);
  return k.build();
}

// ---------- Cảnh vật ----------
export function treeGeo(kind) {
  const k = new Kit();
  if (kind === 0) { k.cyl('#7a5233', 0.05, 0.07, 0.2, 0, 0, 0, 5); k.cone('#3f9a4c', 0.3, 0.42, 0, 0.16, 0, 7); k.cone('#55b459', 0.23, 0.36, 0, 0.4, 0, 7); k.cone('#74c96a', 0.15, 0.28, 0, 0.64, 0, 7); }
  else { k.cyl('#86593a', 0.05, 0.07, 0.26, 0, 0, 0, 5); k.ball('#4aa84e', 0.27, 0, 0.44, 0, 1, 0.9, 1, 7); k.ball('#6cc760', 0.18, 0.1, 0.6, 0.05, 1, 0.9, 1, 6); }
  return k.build();
}
export function mountainGeo() {
  const k = new Kit();
  k.cone('#8d8578', 0.85, 1.35, -0.05, 0, -0.1, 6, 0, 0.3); k.cone('#fbfdff', 0.335, 0.54, -0.05, 0.83, -0.1, 6, 0, 0.3);
  k.cone('#7b7468', 0.55, 0.8, 0.45, 0, 0.3, 5, 0, 0.9); k.cone('#99907f', 0.42, 0.55, -0.5, 0, 0.42, 5); k.cone('#fbfdff', 0.15, 0.22, 0.45, 0.59, 0.3, 5, 0, 0.9);
  return k.build();
}
export function hillGeo() { const k = new Kit(); k.ball('#9ecb62', 0.5, -0.15, 0, -0.1, 1, 0.5, 0.9, 8); k.ball('#b4d873', 0.34, 0.35, 0, 0.2, 1, 0.55, 1, 7); return k.build(); }
export function goldGeo() {
  const k = new Kit();
  k.cone('#8a7a62', 0.55, 0.62, -0.1, 0, -0.15, 6); k.box('#2a1c12', 0.24, 0.24, 0.1, -0.08, 0, 0.27); k.box(WOOD, 0.34, 0.06, 0.12, -0.08, 0.24, 0.27);
  for (const [x, z, s] of [[0.4, 0.3, 1], [0.58, 0.05, 0.8], [0.3, 0.52, 0.7], [-0.52, 0.34, 0.75]]) k.add(new THREE.OctahedronGeometry(0.17 * s), GOLD, x, 0.13 * s, z, 0.3, x * 4, 0.2);
  return k.build();
}
export function shipGeo(civ) {
  const k = new Kit(), c = CIVS[civ];
  k.ball('#7a4a2a', 0.4, 0, 0.12, 0, 0.62, 0.42, 1.7, 8); k.box('#a8703d', 0.34, 0.05, 0.95, 0, 0.2, 0); k.cyl(WOOD2, 0.03, 0.03, 1.15, 0, 0.2, 0, 5);
  k.box(c.color, 0.78, 0.62, 0.04, 0, 0.56, 0.04); k.box(c.light, 0.78, 0.1, 0.05, 0, 0.82, 0.04); k.cone(GOLD, 0.06, 0.4, 0, 0.22, 0.72, 5, 0.5);
  return k.build();
}
