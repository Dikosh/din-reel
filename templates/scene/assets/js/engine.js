// ===== движок сцены din-reel: время ТОЛЬКО из window.TL (секунды руками не писать) =====
"use strict";
const TL = window.TL, CHIPS = window.CHIPS || {}, META = window.META || {};
const SC = {}; TL.scenes.forEach((s, i) => { SC[s.id] = s; s.i = i; });
const S = id => SC[id].start, E = id => SC[id].end, DUR = TL.duration;
const norm = w => String(w).normalize('NFD').replace(/́/g, '').normalize('NFC').toLowerCase().replace(/ё/g, 'е').replace(/[^\p{L}\p{N}-]/gu, '');
// время слова сцены id (k — номер вхождения); если слова нет — доля сцены
function W(id, w, frac, k) {
  const s = SC[id], n = norm(w);
  const hits = s.words.filter(x => norm(x.w) === n);
  const hit = hits[k || 0] || hits[0] || s.words.find(x => norm(x.w).startsWith(n.slice(0, 4)));
  return hit ? hit.start : s.start + (s.end - s.start) * (frac == null ? 0.5 : frac);
}
// время бита (TL уже даёт −0,05 с к слову)
function B(id, w, frac, k) {
  const s = SC[id], n = norm(w);
  const b = s.beats.find(x => norm(x.anchor_word) === n);
  if (b) return b.t;
  if (k != null && s.beats[k]) return s.beats[k].t;
  return Math.max(0, W(id, w, frac) - 0.05);
}
function OS(id, k) { const o = (SC[id].on_screen || [])[k || 0]; return o || null; }
function rng(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerp = (a, b, p) => a + (b - a) * p;
const sm = p => { p = clamp(p, 0, 1); return p * p * (3 - 2 * p); };
const eo3 = p => { p = clamp(p, 0, 1); return 1 - Math.pow(1 - p, 3); };
const eo5 = p => { p = clamp(p, 0, 1); return 1 - Math.pow(1 - p, 5); };
const ei2 = p => { p = clamp(p, 0, 1); return p * p; };
const bko = p => { p = clamp(p, 0, 1); const c1 = 1.7, c3 = c1 + 1; return Math.max(0, 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2)); };
const prog = (t, a, b) => clamp((t - a) / Math.max(1e-4, b - a), 0, 1);
const frac = x => x - Math.floor(x);

// ---------- палитра бренда: script.json → brand.palette; недостающее — нейтральные значения ----------
const PAL = Object.assign({ bg: '#14213D', bg2: '#1F3560', accent: '#FCA311', ink: '#0B1426', light: '#F4F1EA', good: '#2A9D8F', bad: '#E76F51', mute: '#8FA3C4' },
  (META.brand && META.brand.palette) || {});
document.documentElement.style.setProperty('--bg', PAL.bg);
document.documentElement.style.setProperty('--accent', PAL.accent);
document.documentElement.style.setProperty('--light', PAL.light);
document.documentElement.style.setProperty('--ink', PAL.ink);

gsap.config({ force3D: false });
const tl = gsap.timeline({ paused: true });
const world = document.getElementById('world');

// ---------- процедурные слои: canvas рисуется функцией от времени, поэтому любой seek даёт тот же кадр ----------
const PROCS = [];
function proc(t0, t1, fn) { PROCS.push({ t0, t1, fn, last: null }); }
function resetCtx() { document.querySelectorAll('canvas').forEach(cv => { const c = cv.getContext('2d'); c.globalAlpha = 1; c.setLineDash([]); c.globalCompositeOperation = 'source-over'; }); }
function runProcs(t) {
  resetCtx();
  for (const p of PROCS) { const c = clamp(t, p.t0, p.t1); if (c !== p.last) { p.last = c; p.fn(c); } }
}
gsap.registerPlugin({ name: 'hfproc', init(target, v) { this.v = v; return true; }, render(ratio) { runProcs(ratio * DUR); } });

// ---------- сцены и слои (параллакс: depth 0.25 фон … 1 герой … 1.4 передний план) ----------
function scene(key, origin) {
  const el = document.createElement('div'); el.className = 'scene'; el.id = 'g-' + key;
  const cam = document.createElement('div'); cam.className = 'cam'; el.appendChild(cam); world.appendChild(el);
  return { key, el, cam, L: [], origin: origin || '540px 960px', camN: 0 };
}
function htmlLayer(sc, depth, html, cls) {
  const d = document.createElement('div'); d.className = 'L' + (cls ? ' ' + cls : ''); d.dataset.depth = depth;
  d.style.transformOrigin = sc.origin; d.innerHTML = html; sc.cam.appendChild(d); sc.L.push(d); return d;
}
function canvasLayer(sc, depth, id, cls) {
  const d = htmlLayer(sc, depth, '<canvas id="' + id + '" width="1080" height="1920" style="position:absolute;left:0;top:0;width:1080px;height:1920px"></canvas>', cls);
  const cv = d.querySelector('canvas'); return { el: d, cv, ctx: cv.getContext('2d') };
}
// камера: параллакс по глубине слоя; o = {s0,s1 масштаб, x0,y0,x1,y1 сдвиг, ease}
function camera(sc, t0, t1, o) {
  const first = sc.camN === 0; sc.camN++;
  sc.L.forEach(L => {
    const d = +L.dataset.depth, k = o.k == null ? 1 : o.k;
    const from = { scale: 1 + ((o.s0 == null ? 1 : o.s0) - 1) * d * k, x: (o.x0 || 0) * d, y: (o.y0 || 0) * d };
    const to = { scale: 1 + ((o.s1 == null ? 1 : o.s1) - 1) * d * k, x: (o.x1 || 0) * d, y: (o.y1 || 0) * d, duration: Math.max(0.05, t1 - t0), ease: o.ease || 'sine.inOut' };
    if (first) tl.fromTo(L, from, Object.assign(to, { immediateRender: true }), t0);
    else tl.fromTo(L, from, Object.assign(to, { immediateRender: false }), t0);
  });
}
// ---------- переходы между сценами ----------
function show(sc, t) { tl.set(sc.el, { autoAlpha: 1 }, t); }
function hide(sc, t) { tl.set(sc.el, { autoAlpha: 0 }, t); }
function cut(A, B_, T) { hide(A, T); show(B_, T); }
function punch(A, B_, T, d) {
  d = d || 0.1;
  tl.to(A.el, { scale: 1.06, filter: 'blur(6px)', duration: d, ease: 'power2.in' }, T - d);
  hide(A, T);
  tl.fromTo(B_.el, { autoAlpha: 1, scale: 1.08, filter: 'blur(8px)' }, { scale: 1, filter: 'blur(0px)', duration: 0.34, ease: 'power3.out', immediateRender: false }, T);
}
function whip(A, B_, T, d, dir) {
  dir = dir || 1;
  tl.to(A.el, { x: dir * 820, filter: 'blur(20px)', duration: d * 0.5, ease: 'power2.in' }, T - d * 0.5);
  hide(A, T);
  tl.fromTo(B_.el, { autoAlpha: 1, x: -dir * 820, filter: 'blur(20px)' }, { x: 0, filter: 'blur(0px)', duration: d * 0.8, ease: 'power3.out', immediateRender: false }, T);
}
function dollyIn(A, B_, T, d) {
  tl.to(A.el, { scale: 1.7, filter: 'blur(10px)', transformOrigin: '50% 50%', duration: d + 0.12, ease: 'power2.in' }, T - 0.12);
  tl.to(A.el, { autoAlpha: 0, duration: 0.16, ease: 'power1.in' }, T + d - 0.12);
  tl.fromTo(B_.el, { autoAlpha: 0, scale: 1.22, filter: 'blur(8px)' }, { autoAlpha: 1, scale: 1, filter: 'blur(0px)', duration: d + 0.34, ease: 'power3.out', immediateRender: false }, T - 0.08);
}
function morph(A, B_, T, d) {
  tl.to(A.el, { scale: 1.18, filter: 'blur(8px)', transformOrigin: '50% 50%', duration: d, ease: 'power2.in' }, T - d * 0.6);
  tl.to(A.el, { autoAlpha: 0, duration: d * 0.6, ease: 'power1.in' }, T - d * 0.2);
  tl.fromTo(B_.el, { autoAlpha: 0, scale: 0.94, filter: 'blur(6px)' }, { autoAlpha: 1, scale: 1, filter: 'blur(0px)', duration: d + 0.25, ease: 'power3.out', immediateRender: false }, T - d * 0.2);
}
function flash(t, a) {
  tl.fromTo('#flash', { opacity: a || 0.5 }, { opacity: 0, duration: 0.35, ease: 'power2.out', immediateRender: false }, t);
}
// ---------- рисование ----------
const TAU = Math.PI * 2;
function rr(c, x, y, w, h, r) { r = Math.max(0, Math.min(r, Math.abs(w) / 2, Math.abs(h) / 2)); c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
function ell(c, x, y, rx, ry, rot) { c.beginPath(); c.ellipse(x, y, Math.max(0.1, rx), Math.max(0.1, ry), rot || 0, 0, TAU); }
function poly(c, pts) { c.beginPath(); pts.forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); c.closePath(); }
function txt(c, s, x, y, fs, col, wt, al, maxW) {
  c.textAlign = al || 'center'; c.textBaseline = 'middle'; c.fillStyle = col;
  let f = fs; c.font = (wt || 800) + ' ' + f + 'px Montserrat';
  if (maxW) { const m = c.measureText(s).width; if (m > maxW) { f = Math.floor(f * maxW / m); c.font = (wt || 800) + ' ' + f + 'px Montserrat'; } }
  c.fillText(s, x, y);
}
function hex2rgb(h) { const n = parseInt(h.replace('#', ''), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; }
function rgba(h, a) { const [r, g, b] = hex2rgb(h); return 'rgba(' + r + ',' + g + ',' + b + ',' + a + ')'; }
function mixc(a, b, p) { const A = hex2rgb(a), B_ = hex2rgb(b); p = clamp(p, 0, 1); return 'rgb(' + A.map((v, i) => Math.round(v + (B_[i] - v) * p)).join(',') + ')'; }
function glow(c, x, y, r, col, a) {
  if (!(r > 0.5) || !(a > 0)) return;
  const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, rgba(col, a)); g.addColorStop(1, rgba(col, 0));
  c.fillStyle = g; c.fillRect(x - r, y - r, r * 2, r * 2);
}
const clr = c => c.clearRect(-800, -800, 2680, 3520);
