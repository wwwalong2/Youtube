// Mặt trống đồng Đông Sơn: dùng cho đồng hồ trên HUD và ngôi đền giữa bản đồ
export function drawDrum(ctx, size, { base = '#2c5b4c', line = '#e8b64c', star = '#ffd873' } = {}) {
  const R = size / 2;
  ctx.save(); ctx.translate(R, R);
  const ring = (r, w) => { ctx.lineWidth = w * R; ctx.beginPath(); ctx.arc(0, 0, r * R, 0, 7); ctx.stroke(); };
  const g = ctx.createRadialGradient(-R * 0.3, -R * 0.35, R * 0.1, 0, 0, R);
  g.addColorStop(0, base); g.addColorStop(1, '#14322a');
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, R * 0.985, 0, 7); ctx.fill();
  ctx.strokeStyle = ctx.fillStyle = line;
  ring(0.955, 0.035); ring(0.87, 0.014); ring(0.79, 0.014); ring(0.52, 0.014); ring(0.45, 0.014);
  for (let i = 0; i < 44; i++) { // vành răng cưa
    const a = (i / 44) * Math.PI * 2, b = ((i + 0.5) / 44) * Math.PI * 2, c = ((i + 1) / 44) * Math.PI * 2;
    ctx.beginPath(); ctx.moveTo(Math.cos(a) * R * 0.875, Math.sin(a) * R * 0.875); ctx.lineTo(Math.cos(b) * R * 0.935, Math.sin(b) * R * 0.935); ctx.lineTo(Math.cos(c) * R * 0.875, Math.sin(c) * R * 0.875); ctx.fill();
  }
  for (let i = 0; i < 30; i++) { const a = (i / 30) * Math.PI * 2; ctx.beginPath(); ctx.arc(Math.cos(a) * R * 0.83, Math.sin(a) * R * 0.83, R * 0.019, 0, 7); ctx.fill(); }
  for (let i = 0; i < 8; i++) { // chim Lạc bay ngược chiều kim đồng hồ
    ctx.save(); ctx.rotate((i / 8) * Math.PI * 2); ctx.translate(0, -R * 0.65); ctx.scale(R * 0.0042, R * 0.0042);
    ctx.beginPath();
    ctx.moveTo(-50, 4); ctx.lineTo(-24, -5); ctx.quadraticCurveTo(-18, -13, -8, -16); ctx.lineTo(-13, -5); ctx.lineTo(-2, -3); ctx.lineTo(14, -27); ctx.lineTo(18, -4); ctx.lineTo(46, -9); ctx.lineTo(40, 0); ctx.lineTo(48, 6); ctx.lineTo(18, 6); ctx.lineTo(12, 25); ctx.lineTo(-2, 7); ctx.lineTo(-22, 2); ctx.closePath(); ctx.fill();
    ctx.restore();
  }
  ctx.fillStyle = star; // mặt trời 14 tia
  ctx.beginPath();
  for (let i = 0; i < 28; i++) { const a = (i / 28) * Math.PI * 2 - Math.PI / 2, r = (i % 2 ? 0.13 : 0.42) * R; ctx[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); }
  ctx.closePath(); ctx.fill();
  ctx.beginPath(); ctx.arc(0, 0, R * 0.16, 0, 7); ctx.fill();
  ctx.restore();
}
