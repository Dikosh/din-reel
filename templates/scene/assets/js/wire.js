// ===== переходы между сценами по script.json → transition_out.move =====
// move: cut (удар-склейка) | whip (рывок) | morph (перетекание) | dolly (наезд). Три одинаковых подряд заменяются, чтобы не было шаблона.
"use strict";
(function () {
  const order = ['morph', 'whip', 'dolly', 'cut'];
  let prev = null, rep = 0, dir = 1;
  TL.scenes.forEach((s, i) => {
    const nx = TL.scenes[i + 1]; if (!nx) return;
    const A = G[s.id], B_ = G[nx.id], T = nx.start;
    let mv = (s.transition_out && s.transition_out.move) || 'morph';
    const d = Math.max(0.2, Math.min(0.5, (s.transition_out && s.transition_out.dur) || 0.3));
    rep = mv === prev ? rep + 1 : 0;
    if (rep >= 2) mv = order[(order.indexOf(mv) + 1) % order.length];   // третий одинаковый подряд — меняем
    prev = mv;
    if (mv === 'whip') { whip(A, B_, T, d, dir); dir = -dir; }
    else if (mv === 'dolly') dollyIn(A, B_, T, d);
    else if (mv === 'cut') punch(A, B_, T, 0.1);
    else morph(A, B_, T, d);
  });
  // процедурные слои обновляются из этого твина при любом seek
  tl.to({ v: 0 }, { hfproc: 1, duration: DUR, ease: 'none' }, 0);
})();
