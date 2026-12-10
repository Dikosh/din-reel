// ===== мотивы: готовые «герои» кадра, рисуются на canvas как функция времени =====
// script.json → scenes[].visual: {"motif":"number|bars|curve|compare|stamp|checklist|flow|icon|rings", "data":{…}}
// Каждый мотив получает o = {t0,t1 (границы сцены), steps[] (времена битов сцены), d (visual.data)} и время t.
// Мотив ничего не показывает раньше своего шага — шаг k наступает на k-м бите (beats в script.json).
"use strict";
const M = {};
const HERO = { x: 90, y: 600, w: 900, h: 820, cx: 540, cy: 1010 };
const stepT = (o, k) => o.steps[k] != null ? o.steps[k] : lerp(o.t0 + 0.4, o.t1 - 0.7, Math.min(1, k / Math.max(1, (o.n || 4) - 1)));
const col = (name, fb) => PAL[name] || name || fb;

function fmtNum(v, decimals, sep) { let s = Math.abs(v).toFixed(decimals); if (sep) s = s.replace('.', sep); return s; }
function parseNum(str) {
  const s = String(str); const m = s.match(/^([^\d\-−+]*)([−\-+]?)(\d[\d\s]*)([.,](\d+))?(.*)$/);
  if (!m) return { pre: '', sign: '', val: 0, dec: 0, suf: s, sep: ',' };
  const intp = m[3].replace(/\s/g, '');
  return { pre: m[1], sign: m[2], val: parseFloat(intp + (m[5] ? '.' + m[5] : '')), dec: m[5] ? m[5].length : 0, suf: m[6], sep: m[4] ? m[4][0] : ',' };
}

// ---- число: большое число с отсчётом и дугой ----
M.number = (c, t, o) => {
  const d = o.d, n = parseNum(d.value), t0 = stepT(o, 0), p = eo3(prog(t, t0, t0 + 1.0));
  const cx = HERO.cx, cy = HERO.cy - 90, R = 310;
  c.save(); c.lineCap = 'round';
  c.strokeStyle = rgba('#FFFFFF', 0.10); c.lineWidth = 34; c.beginPath(); c.arc(cx, cy, R, -Math.PI / 2, TAU * 0.75 - 0.001); c.stroke();
  const frac_ = d.fill != null ? d.fill : 0.78;
  c.strokeStyle = col(d.color || 'accent'); c.lineWidth = 34; c.beginPath(); c.arc(cx, cy, R, -Math.PI / 2, -Math.PI / 2 + TAU * frac_ * p); c.stroke();
  const v = n.val * p, s = n.pre + (n.sign || '') + fmtNum(v, n.dec, n.sep) + n.suf;
  c.globalAlpha = clamp(p * 3, 0, 1);
  txt(c, s, cx, cy - 30, s.length > 5 ? 190 : 250, PAL.light, 800, 'center', 560);
  if (d.unit) txt(c, d.unit, cx, cy + 140, 72, col(d.color || 'accent'), 700, 'center', 520);
  c.restore();
  if (d.sub) { const p2 = eo3(prog(t, stepT(o, 1), stepT(o, 1) + 0.5)); c.save(); c.globalAlpha = p2; txt(c, d.sub, cx, cy + R + 120 - 20 * (1 - p2), 46, PAL.mute, 600, 'center', 820); c.restore(); }
};

// ---- столбики: сравнение значений ----
M.bars = (c, t, o) => {
  const it = o.d.items || [], max = o.d.max || Math.max.apply(null, it.map(x => x.value)) * 1.08;
  const rowH = Math.min(190, 700 / Math.max(1, it.length)), x0 = 120, wMax = 840, yTop = HERO.y + (HERO.h - it.length * rowH) / 2;
  it.forEach((b, k) => {
    const t0 = stepT(o, k), p = eo3(prog(t, t0, t0 + 0.8)), y = yTop + 70 + k * rowH;
    const hi = o.d.highlight === k, cc = b.color ? col(b.color) : (hi ? PAL.accent : PAL.mute);
    c.save(); c.globalAlpha = clamp(p * 4, 0, 1);
    txt(c, b.label, x0, y - 44, 44, PAL.light, 700, 'left', 800);
    rr(c, x0, y - 12, wMax, 64, 32); c.fillStyle = rgba('#FFFFFF', 0.09); c.fill();
    if (p > 0.01) { rr(c, x0, y - 12, Math.max(64, wMax * (b.value / max) * p), 64, 32); c.fillStyle = cc; c.fill(); }
    const nm = parseNum(String(b.value)); const val = b.value * p;
    if (!o.d.hide_values) txt(c, (Number.isInteger(b.value) ? Math.round(val) : val.toFixed(1)) + (o.d.unit ? ' ' + o.d.unit : ''), x0 + Math.max(64, wMax * (b.value / max) * p) - 22, y + 20, 36, PAL.ink, 800, 'right');
    c.restore();
  });
};

// ---- кривая: график, который рисуется под голос ----
M.curve = (c, t, o) => {
  const d = o.d, pts = d.points || [[0, 1], [1, 0]], X0 = HERO.x + 70, X1 = HERO.x + HERO.w - 30, Y0 = HERO.y + HERO.h - 130, Y1 = HERO.y + 90;
  const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]), xmin = Math.min.apply(null, xs), xmax = Math.max.apply(null, xs);
  const ymin = d.ymin != null ? d.ymin : Math.min.apply(null, ys), ymax = d.ymax != null ? d.ymax : Math.max.apply(null, ys);
  const px = x => lerp(X0, X1, (x - xmin) / (xmax - xmin)), py = y => lerp(Y0, Y1, (y - ymin) / (ymax - ymin));
  const t0 = stepT(o, 0), dur = d.draw || 2.2, p = sm(prog(t, t0, t0 + dur));
  c.save(); c.strokeStyle = rgba('#FFFFFF', 0.18); c.lineWidth = 4; c.beginPath(); c.moveTo(X0, Y1 - 30); c.lineTo(X0, Y0); c.lineTo(X1 + 10, Y0); c.stroke();
  if (d.y_label) txt(c, d.y_label, X0 + 10, Y1 - 62, 34, PAL.mute, 600, 'left');
  if (d.x_label) txt(c, d.x_label, X1, Y0 + 56, 34, PAL.mute, 600, 'right');
  // кривая до точки p (линейная интерполяция по доле длины по x)
  const xc = lerp(xmin, xmax, p), path = [];
  for (let i = 0; i < pts.length; i++) {
    if (pts[i][0] <= xc) path.push([px(pts[i][0]), py(pts[i][1])]);
    else { if (i > 0) { const a = pts[i - 1], b = pts[i], q = (xc - a[0]) / (b[0] - a[0]); path.push([px(xc), py(lerp(a[1], b[1], q))]); } break; }
  }
  if (path.length > 1) {
    const g = c.createLinearGradient(0, Y1, 0, Y0); g.addColorStop(0, rgba(col(d.color || 'accent'), 0.35)); g.addColorStop(1, rgba(col(d.color || 'accent'), 0));
    c.beginPath(); c.moveTo(path[0][0], Y0); path.forEach(q => c.lineTo(q[0], q[1])); c.lineTo(path[path.length - 1][0], Y0); c.closePath(); c.fillStyle = g; c.fill();
    c.lineJoin = 'round'; c.lineCap = 'round'; c.strokeStyle = col(d.color || 'accent'); c.lineWidth = 14; c.beginPath(); path.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])); c.stroke();
    const e = path[path.length - 1]; glow(c, e[0], e[1], 90, col(d.color || 'accent'), 0.6); ell(c, e[0], e[1], 17, 17); c.fillStyle = PAL.light; c.fill();
  }
  (d.marks || []).forEach((m, k) => {
    const tm = stepT(o, k + 1), pm = eo3(prog(t, tm, tm + 0.45)); if (pm <= 0) return;
    // значение кривой в x метки
    let yv = pts[pts.length - 1][1]; for (let i = 1; i < pts.length; i++) if (m.x <= pts[i][0]) { const a = pts[i - 1], b = pts[i]; yv = lerp(a[1], b[1], (m.x - a[0]) / (b[0] - a[0])); break; }
    const mx = px(m.x), my = py(yv), up = k % 2 === 0;
    c.save(); c.globalAlpha = pm; c.strokeStyle = rgba('#FFFFFF', 0.5); c.lineWidth = 3; c.setLineDash([10, 10]); c.beginPath(); c.moveTo(mx, my); c.lineTo(mx, my + (up ? -120 : 120) * pm); c.stroke(); c.setLineDash([]);
    ell(c, mx, my, 14 * pm, 14 * pm); c.fillStyle = col(m.color || 'light'); c.fill();
    const w = Math.min(560, 60 + m.label.length * 25), bx = clamp(mx - w / 2, HERO.x, HERO.x + HERO.w - w), by = my + (up ? -120 : 120) * pm + (up ? -78 : 8);
    rr(c, bx, by, w, 70, 20); c.fillStyle = col(m.color || 'light'); c.fill();
    txt(c, m.label, bx + w / 2, by + 36, 36, PAL.ink, 800, 'center', w - 30); c.restore();
  });
  c.restore();
};

// ---- сравнение: две карточки «A против B» ----
M.compare = (c, t, o) => {
  const d = o.d, side = (s, x, k, cc) => {
    const t0 = stepT(o, k), p = eo5(prog(t, t0, t0 + 0.7)), w = 420, h = 640, y = HERO.y + 80;
    c.save(); c.globalAlpha = clamp(p * 3, 0, 1); c.translate((k ? 1 : -1) * 260 * (1 - p), 0);
    rr(c, x, y, w, h, 36); c.fillStyle = rgba('#FFFFFF', 0.08); c.fill(); c.lineWidth = 6; c.strokeStyle = cc; c.stroke();
    rr(c, x, y, w, 120, 36); c.fillStyle = cc; c.fill(); c.fillRect(x, y + 70, w, 50);
    txt(c, s.title, x + w / 2, y + 62, 48, PAL.ink, 800, 'center', w - 40);
    (s.lines || []).forEach((l, i) => { const tl_ = t0 + 0.35 + i * 0.28, pl = eo3(prog(t, tl_, tl_ + 0.4)); c.globalAlpha = clamp(p * 3, 0, 1) * pl;
      txt(c, l, x + w / 2, y + 220 + i * 120 + 14 * (1 - pl), 40, PAL.light, 600, 'center', w - 50); });
    c.restore();
  };
  side(d.left || {}, 70, 0, col(d.left_color || 'mute')); side(d.right || {}, 590, 1, col(d.right_color || 'accent'));
  const pv = bko(prog(t, stepT(o, 1) + 0.1, stepT(o, 1) + 0.6)); if (pv > 0) { c.save(); c.translate(540, HERO.y + 400); c.scale(pv, pv); ell(c, 0, 0, 62, 62); c.fillStyle = PAL.light; c.fill(); txt(c, d.vs || 'VS', 0, 4, 44, PAL.ink, 800); c.restore(); }
};

// ---- штамп на бумажке: вердикт ----
M.stamp = (c, t, o) => {
  const d = o.d, t0 = stepT(o, 0), pc = eo5(prog(t, t0 - 0.5, t0)), cx = HERO.cx, cy = HERO.cy, w = 760, h = 640;
  c.save(); c.translate(cx, cy + 90 * (1 - pc)); c.rotate(-0.04 * (1 - pc)); c.globalAlpha = clamp(pc * 3, 0, 1);
  rr(c, -w / 2, -h / 2, w, h, 22); c.fillStyle = '#F7F3EA'; c.shadowColor = 'rgba(0,0,0,.35)'; c.shadowBlur = 40; c.shadowOffsetY = 18; c.fill(); c.shadowColor = 'transparent';
  (d.lines || ['', '', '']).forEach((l, i) => { const y = -h / 2 + 90 + i * 76; if (l) txt(c, l, -w / 2 + 50, y, 38, '#243049', 600, 'left', w - 100); else { c.fillStyle = 'rgba(36,48,73,.18)'; c.fillRect(-w / 2 + 50, y, w - 220, 12); } });
  c.restore();
  const ps = prog(t, stepT(o, 1) - 0.0, stepT(o, 1) + 0.5);
  if (ps > 0) {
    const k = 1 + 1.4 * Math.pow(1 - eo3(prog(ps, 0, 0.3)), 2), a = clamp(ps * 5, 0, 1), cc = col(d.color || 'bad');
    c.save(); c.translate(cx + 20, cy + 150); c.rotate(-0.16); c.scale(k, k); c.globalAlpha = a * 0.95;
    c.font = '800 96px Montserrat'; const lines = [].concat(d.text || ['ШТАМП']); let ww = 0; lines.forEach(l => ww = Math.max(ww, c.measureText(l).width)); ww += 70;
    const hh = lines.length * 104 + 40; c.strokeStyle = cc; c.lineWidth = 12; rr(c, -ww / 2, -hh / 2, ww, hh, 18); c.stroke();
    lines.forEach((l, i) => txt(c, l, 0, -hh / 2 + 20 + 52 + i * 104, 96, cc, 800)); c.restore();
  }
};

// ---- чек-лист: пункты отмечаются на битах ----
M.checklist = (c, t, o) => {
  const it = o.d.items || [], rowH = Math.min(150, 700 / Math.max(1, it.length)), x0 = 130;
  it.forEach((s, k) => {
    const t0 = stepT(o, k), p = eo3(prog(t, t0 - 0.2, t0 + 0.4)), pk = prog(t, t0 + 0.1, t0 + 0.5), y = HERO.y + 90 + k * rowH;
    const bad = o.d.bad && o.d.bad.indexOf(k) >= 0;
    c.save(); c.globalAlpha = clamp(p * 3, 0, 1); c.translate(-60 * (1 - p), 0);
    rr(c, x0, y - 44, 88, 88, 22); c.fillStyle = rgba('#FFFFFF', 0.10); c.fill(); c.lineWidth = 5; c.strokeStyle = rgba('#FFFFFF', 0.4); c.stroke();
    if (pk > 0) { c.strokeStyle = bad ? PAL.bad : PAL.good; c.lineWidth = 15; c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath();
      if (bad) { const q = pk; c.moveTo(x0 + 24, y - 20); c.lineTo(x0 + 24 + 40 * q, y - 20 + 40 * q); if (q > 0.5) { const r = (q - 0.5) * 2; c.moveTo(x0 + 64, y - 20); c.lineTo(x0 + 64 - 40 * r, y - 20 + 40 * r); } }
      else { const a = clamp(pk / 0.4, 0, 1); c.moveTo(x0 + 20, y + 2); c.lineTo(x0 + 20 + 22 * a, y + 2 + 22 * a); if (pk > 0.4) { const b = (pk - 0.4) / 0.6; c.lineTo(x0 + 42 + 30 * b, y + 24 - 50 * b); } }
      c.stroke(); }
    txt(c, s, x0 + 130, y, 52, PAL.light, 700, 'left', 640); c.restore();
  });
};

// ---- цепочка: A → B → C, по ней идёт «шарик» ----
M.flow = (c, t, o) => {
  const nd = o.d.nodes || [], h = 150, gap = Math.min(190, (HERO.h - 120 - nd.length * h) / Math.max(1, nd.length - 1) + h);
  const y0 = HERO.y + 100, x = HERO.cx - 300, w = 600;
  nd.forEach((n, k) => {
    const t0 = stepT(o, k), p = eo5(prog(t, t0, t0 + 0.55)), y = y0 + k * gap;
    if (k) { const pa = prog(t, t0 - 0.4, t0); c.strokeStyle = rgba('#FFFFFF', 0.4); c.lineWidth = 8; c.beginPath(); c.moveTo(HERO.cx, y - gap + h); c.lineTo(HERO.cx, lerp(y - gap + h, y, pa)); c.stroke();
      if (pa > 0 && pa < 1) { glow(c, HERO.cx, lerp(y - gap + h, y, pa), 60, PAL.accent, 0.8); } }
    c.save(); c.globalAlpha = clamp(p * 3, 0, 1); c.translate(HERO.cx, y + h / 2); c.scale(0.8 + 0.2 * p, 0.8 + 0.2 * p);
    rr(c, -w / 2, -h / 2, w, h, 34); c.fillStyle = k === nd.length - 1 ? PAL.accent : rgba('#FFFFFF', 0.12); c.fill();
    txt(c, typeof n === 'string' ? n : n.label, 0, 4, 54, k === nd.length - 1 ? PAL.ink : PAL.light, 800, 'center', w - 60); c.restore();
  });
};

// ---- иконки (векторные, без картинок) ----
const ICONS = {
  cup: (c, s, t, k) => { // кружка + пар
    rr(c, -110 * s, -70 * s, 220 * s, 190 * s, 34 * s); c.fillStyle = PAL.light; c.fill();
    c.lineWidth = 26 * s; c.strokeStyle = PAL.light; c.beginPath(); c.arc(130 * s, 20 * s, 56 * s, -1.2, 1.2); c.stroke();
    rr(c, -90 * s, -52 * s, 180 * s, 36 * s, 14 * s); c.fillStyle = col('accent'); c.fill();
    for (let i = 0; i < 3; i++) { const ph = frac(t * 0.5 + i / 3); c.save(); c.globalAlpha = Math.sin(Math.PI * ph) * 0.7 * k; c.strokeStyle = PAL.light; c.lineWidth = 12 * s; c.lineCap = 'round';
      c.beginPath(); const bx = (-60 + i * 60) * s, by = -90 * s - ph * 130 * s; c.moveTo(bx, by); c.bezierCurveTo(bx + 30 * s, by - 30 * s, bx - 30 * s, by - 60 * s, bx, by - 90 * s); c.stroke(); c.restore(); }
  },
  clock: (c, s, t) => { ell(c, 0, 0, 150 * s, 150 * s); c.fillStyle = PAL.light; c.fill(); c.strokeStyle = PAL.ink; c.lineCap = 'round';
    for (let i = 0; i < 12; i++) { const a = i * TAU / 12; c.lineWidth = 8 * s; c.beginPath(); c.moveTo(Math.sin(a) * 120 * s, -Math.cos(a) * 120 * s); c.lineTo(Math.sin(a) * 136 * s, -Math.cos(a) * 136 * s); c.stroke(); }
    const m = t * 0.6; c.lineWidth = 14 * s; c.beginPath(); c.moveTo(0, 0); c.lineTo(Math.sin(m) * 105 * s, -Math.cos(m) * 105 * s); c.stroke();
    c.lineWidth = 18 * s; c.beginPath(); c.moveTo(0, 0); c.lineTo(Math.sin(m / 12) * 70 * s, -Math.cos(m / 12) * 70 * s); c.stroke(); ell(c, 0, 0, 14 * s, 14 * s); c.fillStyle = col('accent'); c.fill(); },
  coin: (c, s, t) => { const sx = Math.abs(Math.cos(t * 1.4)) * 0.85 + 0.15; ell(c, 0, 0, 140 * s * sx, 140 * s); c.fillStyle = col('accent'); c.fill(); ell(c, 0, 0, 110 * s * sx, 110 * s); c.lineWidth = 8 * s; c.strokeStyle = rgba(PAL.ink, 0.4); c.stroke();
    txt(c, '$', 0, 8 * s, 150 * s * sx, PAL.ink, 800); },
  phone: (c, s) => { rr(c, -90 * s, -170 * s, 180 * s, 340 * s, 30 * s); c.fillStyle = PAL.light; c.fill(); rr(c, -74 * s, -146 * s, 148 * s, 270 * s, 14 * s); c.fillStyle = PAL.ink; c.fill();
    ell(c, 0, 146 * s, 12 * s, 12 * s); c.fillStyle = PAL.mute; c.fill(); rr(c, -52 * s, -110 * s, 104 * s, 30 * s, 10 * s); c.fillStyle = col('accent'); c.fill(); rr(c, -52 * s, -60 * s, 80 * s, 22 * s, 10 * s); c.fillStyle = PAL.mute; c.fill(); },
  box: (c, s) => { poly(c, [[-130 * s, -40 * s], [0, -110 * s], [130 * s, -40 * s], [0, 30 * s]]); c.fillStyle = PAL.light; c.fill();
    poly(c, [[-130 * s, -40 * s], [0, 30 * s], [0, 150 * s], [-130 * s, 80 * s]]); c.fillStyle = mixc(PAL.light, PAL.mute, 0.5); c.fill();
    poly(c, [[130 * s, -40 * s], [0, 30 * s], [0, 150 * s], [130 * s, 80 * s]]); c.fillStyle = PAL.mute; c.fill(); },
  bolt: (c, s) => { poly(c, [[30 * s, -170 * s], [-90 * s, 20 * s], [-10 * s, 20 * s], [-40 * s, 170 * s], [100 * s, -40 * s], [10 * s, -40 * s]]); c.fillStyle = col('accent'); c.fill(); },
  drop: (c, s) => { c.beginPath(); c.moveTo(0, -150 * s); c.bezierCurveTo(100 * s, -30 * s, 120 * s, 40 * s, 0, 110 * s); c.bezierCurveTo(-120 * s, 40 * s, -100 * s, -30 * s, 0, -150 * s); c.fillStyle = '#6EC6FF'; c.fill(); },
  house: (c, s) => { poly(c, [[-150 * s, -10 * s], [0, -140 * s], [150 * s, -10 * s]]); c.fillStyle = col('accent'); c.fill(); rr(c, -110 * s, -10 * s, 220 * s, 150 * s, 10 * s); c.fillStyle = PAL.light; c.fill(); rr(c, -28 * s, 50 * s, 56 * s, 90 * s, 8 * s); c.fillStyle = PAL.ink; c.fill(); },
  person: (c, s) => { ell(c, 0, -90 * s, 52 * s, 52 * s); c.fillStyle = PAL.light; c.fill(); rr(c, -90 * s, -20 * s, 180 * s, 170 * s, 70 * s); c.fillStyle = PAL.light; c.fill(); },
  check: (c, s) => { ell(c, 0, 0, 140 * s, 140 * s); c.fillStyle = PAL.good; c.fill(); c.strokeStyle = '#fff'; c.lineWidth = 26 * s; c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath(); c.moveTo(-60 * s, 4 * s); c.lineTo(-18 * s, 48 * s); c.lineTo(66 * s, -44 * s); c.stroke(); },
  cross: (c, s) => { ell(c, 0, 0, 140 * s, 140 * s); c.fillStyle = PAL.bad; c.fill(); c.strokeStyle = '#fff'; c.lineWidth = 26 * s; c.lineCap = 'round'; c.beginPath(); c.moveTo(-55 * s, -55 * s); c.lineTo(55 * s, 55 * s); c.moveTo(55 * s, -55 * s); c.lineTo(-55 * s, 55 * s); c.stroke(); }
};
M.icon = (c, t, o) => {
  const d = o.d, t0 = stepT(o, 0), p = bko(prog(t, t0, t0 + 0.7)), fn = ICONS[d.name] || ICONS.box, cx = HERO.cx, cy = HERO.cy - 30 + Math.sin((t - t0) * 1.2) * 8 * clamp(p, 0, 1);
  c.save(); c.translate(cx, cy); glow(c, 0, 0, 420 * p, col(d.glow || 'accent'), 0.35); c.globalAlpha = clamp(p * 2, 0, 1); fn(c, 2.3 * p, t, clamp(p, 0, 1)); c.restore();
  if (d.caption) { const p2 = eo3(prog(t, stepT(o, 1), stepT(o, 1) + 0.5)); c.save(); c.globalAlpha = p2; txt(c, d.caption, cx, cy + 400 - 16 * (1 - p2), 54, PAL.light, 700, 'center', 820); c.restore(); }
  (d.pair || []).forEach((nm, i) => { const f2 = ICONS[nm]; if (!f2) return; const tp = stepT(o, 2 + i), pp = bko(prog(t, tp, tp + 0.6)); c.save(); c.translate(cx + (i ? 270 : -270), cy + 10); c.globalAlpha = clamp(pp * 2, 0, 1); f2(c, 1.1 * pp, t, pp); c.restore(); });
};

// ---- кольца: нейтральный «пульс смысла» для сцен без данных (только расширение, без дыхания) ----
M.rings = (c, t, o) => {
  const t0 = o.t0, cy = o.d.cy || 1300, cc = col(o.d.color || 'accent');
  for (let i = 0; i < 5; i++) { const p = frac((t - t0) / 1.8 + i / 5); c.save(); c.globalAlpha = (1 - p) * 0.55; c.strokeStyle = cc; c.lineWidth = 8; ell(c, HERO.cx, cy, 80 + 380 * eo3(p), 80 + 380 * eo3(p)); c.stroke(); c.restore(); }
  glow(c, HERO.cx, cy, 240, cc, 0.4);
};
