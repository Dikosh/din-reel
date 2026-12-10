// ===== надписи (TL.on_screen), чипы (CHIPS) и финальный CTA: тексты и время только из TL / META =====
// on_screen[] в script.json: {"text","anchor_word","hold_min", необяз.: "style":"plate|coral|green|note", "size":84, "y":300}
"use strict";
const labelsRoot = document.getElementById('labels'), chipsRoot = document.getElementById('chips');
const isNumTxt = w => /[\d%×+−≈]/.test(w);
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
// размер по длине: короткое крупнее; кегль ≥ 56 px, ключевые числа ≥ 120 px
function autoSize(text) { const n = [...text].length; return n <= 8 ? 150 : n <= 14 ? 112 : n <= 24 ? 84 : n <= 36 ? 66 : 56; }
const BASE_Y = 280;       // выше — зона интерфейса Reels (верхние 220 px)
const LAB = [];

TL.scenes.forEach((s, si) => {
  const items = s.on_screen || [], last = si === TL.scenes.length - 1;
  let stackY = BASE_Y, prevOut = -1;
  items.forEach((o, k) => {
    const text = o.text;
    if (last && k === 0 && META.brand && META.brand.cta_word) return; // CTA рисуется ниже
    const el = document.createElement('div');
    const style = (o.style || (isNumTxt(text) && [...text].length <= 8 ? 'plate coral' : 'plate'));
    const fs = o.size || autoSize(text);
    el.className = 'lab ' + style; el.id = 'lab-' + s.id + '-' + k;
    el.style.fontSize = fs + 'px';
    el.innerHTML = esc(text).split(' ').map(w => '<span class="w">' + w + '</span>').join(' ');
    const tin = Math.max(0, o.t_in - 0.03);
    // второй ярлык сцены ставим ниже первого, если первый ещё на экране
    const est = Math.ceil([...text].length * fs * 0.62 / 700) * fs * 1.08 + 44;
    let y = o.y != null ? o.y : (prevOut > tin ? stackY : BASE_Y);
    el.style.top = y + 'px';
    stackY = y + est + 24; prevOut = o.t_out;
    labelsRoot.appendChild(el);
    tl.fromTo(el.querySelectorAll('.w'), { y: 34, filter: 'blur(10px)' }, { y: 0, filter: 'blur(0px)', duration: 0.42, ease: 'expo.out', stagger: 0.07, immediateRender: true }, tin);
    tl.fromTo(el, { autoAlpha: 0, scale: 0.94 }, { autoAlpha: 1, scale: 1, duration: 0.16, ease: 'power2.out', immediateRender: true }, tin);
    LAB.push({ el, tin, y, est, hold: 0.5 + 0.3 * text.split(' ').length, tout: Math.min(DUR - 0.2, o.t_out) - 0.22 });
  });
});
// выход ярлыка: до 0,5 с + 0,3 с на слово держим, затем до конца сцены; но не пересекаемся с ярлыком, который входит в той же зоне
LAB.forEach(a => {
  let te = Math.max(a.tin + a.hold, a.tout);
  LAB.forEach(b => { if (b !== a && b.tin > a.tin && b.tin < te && a.y < b.y + b.est && b.y < a.y + a.est) te = Math.max(a.tin + 0.4, b.tin - 0.04); });
  tl.to(a.el, { autoAlpha: 0, y: '-=16', duration: 0.22, ease: 'power2.in' }, te);
});

// чипы (для профи): нижняя зона над интерфейсом Reels; появляются по очереди, уходят вместе со сценой
TL.scenes.forEach(s => {
  const list = CHIPS[s.id] || []; if (!list.length) return;
  const box = document.createElement('div'); box.className = 'chipbox'; chipsRoot.appendChild(box);
  list.forEach((txt_, k) => {
    const el = document.createElement('div'); el.className = 'chip'; el.innerHTML = esc(txt_); box.appendChild(el);
    const t = s.start + 0.5 + 0.4 * k;
    tl.fromTo(el, { autoAlpha: 0, y: 24 }, { autoAlpha: 1, y: 0, duration: 0.35, ease: 'power3.out', immediateRender: true }, t);
    tl.to(el, { autoAlpha: 0, duration: 0.2, ease: 'power2.in' }, Math.max(t + 0.8, s.end - 0.25));
  });
});

// финал: кодовое слово + бренд + контакт; без пульсации, один выезд
(function () {
  const sl = TL.scenes[TL.scenes.length - 1], o = (sl.on_screen || [])[0], b = META.brand || {};
  if (!o || !b.cta_word) return;
  const wrap = document.createElement('div'); wrap.className = 'cta'; wrap.id = 'cta';
  wrap.innerHTML = (b.cta_line ? '<div class="cta-line">' + esc(b.cta_line) + '</div>' : '') +
    '<div class="cta-word">' + esc(o.text) + '</div>' +
    (b.name ? '<div class="cta-name">' + esc(b.name) + '</div>' : '') + (b.contact ? '<div class="cta-contact">' + esc(b.contact) + '</div>' : '');
  labelsRoot.appendChild(wrap);
  const t = Math.max(0, o.t_in - 0.03);
  tl.fromTo(wrap.querySelector('.cta-word'), { autoAlpha: 0, scaleX: 0.15, scaleY: 0.5 }, { autoAlpha: 1, scaleX: 1, scaleY: 1, duration: 0.5, ease: 'back.out(1.4)', immediateRender: true }, t);
  const line = wrap.querySelector('.cta-line');
  if (line) tl.fromTo(line, { autoAlpha: 0, y: 30 }, { autoAlpha: 1, y: 0, duration: 0.4, ease: 'power3.out', immediateRender: true }, Math.max(0, t - 0.2));
  wrap.querySelectorAll('.cta-name,.cta-contact').forEach((el, k) => tl.fromTo(el, { autoAlpha: 0, y: 36 }, { autoAlpha: 1, y: 0, duration: 0.55, ease: 'power3.out', immediateRender: true }, t + 0.5 + k * 0.2));
})();
