// ===== сцены: каждая сцена script.json → слои параллакса + герой-мотив + камера =====
// Свою рисовку вместо мотива кладёшь в custom.js: window.CUSTOM['s03'] = ({sc, hero, bg, mid, fg, s, o}) => { ... }
"use strict";
const G = {};
window.CUSTOM = window.CUSTOM || {};
const hashSeed = s => { let h = 7; for (const ch of s) h = (h * 31 + ch.charCodeAt(0)) | 0; return Math.abs(h) + 1; };

// фон: градиент, размытые «пятна света», медленно плывущие линии; зависит только от t
function drawBackdrop(c, t, o) {
  const k = o.i % 3, a = mixc(PAL.bg, PAL.bg2, [0.0, 0.55, 0.9][k]), b = mixc(PAL.bg, PAL.bg2, [0.7, 0.2, 0.45][k]);
  const g = c.createLinearGradient(0, 0, 1080 * (k % 2 ? 0.4 : 0.9), 1920); g.addColorStop(0, a); g.addColorStop(1, b);
  c.fillStyle = g; c.fillRect(-100, -100, 1280, 2120);
  const r = rng(o.seed);
  for (let i = 0; i < 5; i++) {
    const x = r() * 1080 + Math.sin(t * 0.5 + i) * 140, y = r() * 1920 + Math.cos(t * 0.4 + i * 2) * 180, rad = 260 + r() * 340;
    glow(c, x, y, rad, i % 2 ? PAL.accent : PAL.mute, 0.10 + 0.05 * r());
  }
}
function drawMid(c, t, o) {
  const r = rng(o.seed + 17);
  c.save(); c.strokeStyle = rgba('#FFFFFF', 0.07); c.lineWidth = 5;
  for (let i = 0; i < 6; i++) {
    const x = r() * 1080 + ((t - o.t0) * (8 + 14 * r())) % 80, y = 160 + r() * 1600, s_ = 70 + r() * 150, kind = Math.floor(r() * 3);
    if (kind === 0) { ell(c, x, y, s_, s_); c.stroke(); }
    else if (kind === 1) { rr(c, x - s_, y - s_, s_ * 2, s_ * 2, 26); c.stroke(); }
    else { c.beginPath(); c.moveTo(x - s_, y); c.lineTo(x + s_, y); c.moveTo(x, y - s_); c.lineTo(x, y + s_); c.stroke(); }
  }
  c.restore();
}
function drawFg(c, t, o) {
  const r = rng(o.seed + 91);
  for (let i = 0; i < 16; i++) {
    const sp = 20 + r() * 40, x = r() * 1080 + Math.sin(t * 0.7 + i) * 20, y = 2100 - ((t - o.t0) * sp + r() * 2300) % 2300, rad = 6 + r() * 12;
    c.fillStyle = rgba('#FFFFFF', 0.12 + 0.18 * r()); ell(c, x, y, rad, rad); c.fill();
  }
}

TL.scenes.forEach((s, i) => {
  const key = s.id, sc = scene(key); G[key] = sc;
  if (i === 0) sc.el.classList.add('first');
  const bg = canvasLayer(sc, 0.25, 'cb-' + key, 'b2'), mid = canvasLayer(sc, 0.6, 'cm-' + key), hero = canvasLayer(sc, 1, 'ch-' + key), fg = canvasLayer(sc, 1.4, 'cf-' + key, 'b8');
  const vis = (META.visuals && META.visuals[key]) || {};
  const steps = s.beats.map(b => b.t);
  if (i === 0) steps[0] = Math.min(steps[0] == null ? 0.1 : steps[0], 0.12);   // кадр 0 уже в движении
  const o = { i, key, t0: s.start, t1: s.end, d: vis.data || {}, steps, n: Math.max(steps.length, 3), seed: hashSeed(key) };
  proc(s.start, s.end, t => { clr(bg.ctx); drawBackdrop(bg.ctx, t, o); });
  proc(s.start, s.end, t => { clr(mid.ctx); drawMid(mid.ctx, t, o); });
  proc(s.start, s.end, t => { clr(fg.ctx); drawFg(fg.ctx, t, o); });
  if (window.CUSTOM[key]) {
    window.CUSTOM[key]({ sc, hero, bg, mid, fg, s, o, vis });
  } else {
    const fn = M[vis.motif] || M.rings;
    proc(s.start, s.end, t => { clr(hero.ctx); fn(hero.ctx, t, o); });
  }
  // камера: дрейф всегда (статичный кадр дольше 1 с запрещён правилами движения)
  const cam = vis.camera || 'dolly_in', dur = s.end - s.start;
  const moves = { dolly_in: { s0: 1, s1: 1.15, x0: -14, x1: 14 }, dolly_out: { s0: 1.15, s1: 1, x0: 14, x1: -14 }, pan: { s0: 1.08, s1: 1.08, x0: -70, x1: 70 }, pan_left: { s0: 1.08, s1: 1.08, x0: 70, x1: -70 }, static: { s0: 1, s1: 1.06 } };
  camera(sc, s.start, s.end + 0.1, Object.assign({ ease: 'sine.inOut' }, moves[cam] || moves.dolly_in));
});
