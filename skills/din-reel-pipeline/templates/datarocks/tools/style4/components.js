// Стилевая система «datarocks» для коротких роликов. Плоская изометрия, navy #1B2A4A + coral #FF4E45, Inter.
// Всё — функции от параметров, без таймеров: кадр = f(t), годится для hf-seek. Использование: DR.xxx(...)
const DR = (() => {
  const NS = 'http://www.w3.org/2000/svg', C = { navy: '#1B2A4A', navy2: '#121C33', coral: '#FF4E45', coral2: '#FF6A62' }
  const K3 = 0.866
  const iso = (u, v, h = 0) => [(u - v) * K3, (u + v) * 0.5 - h]
  const el = (tag, at = {}, parent) => { const e = document.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); if (parent) parent.appendChild(e); return e }
  const pts = (a) => a.map((p) => p[0].toFixed(1) + ',' + p[1].toFixed(1)).join(' ')
  const poly = (parent, a, fill, extra = {}) => el('polygon', { points: pts(a), fill, ...extra }, parent)
  const mix = (a, b, k) => { const p = (x) => [1, 3, 5].map((i) => parseInt(x.slice(i, i + 2), 16)); const A = p(a), B = p(b); return '#' + A.map((x, i) => Math.round(x + (B[i] - x) * k).toString(16).padStart(2, '0')).join('') }
  const TONES = { lime: ['#B4D24C', '#86A83B'], olive: ['#A8C944', '#7C9B35'], sun: ['#CBD558', '#A3B544'], pale: ['#E6EBC8', '#D7DFB0'] }

  // камера: точка мира F ставится в (540,cy), масштаб s
  const camera = (g, F, s, cy = 1000) => g.setAttribute('transform', `translate(${540 - s * F[0]} ${cy - s * F[1]}) scale(${s})`)
  const toScreen = (P, F, s, cy = 1000) => [540 + s * (P[0] - F[0]), cy + s * (P[1] - F[1])]

  function box(g, u, v, h, du, dv, dh, top, left, right) {
    poly(g, [iso(u + du, v, h), iso(u + du, v + dv, h), iso(u + du, v + dv, h + dh), iso(u + du, v, h + dh)], right)
    poly(g, [iso(u, v + dv, h), iso(u + du, v + dv, h), iso(u + du, v + dv, h + dh), iso(u, v + dv, h + dh)], left)
    poly(g, [iso(u, v, h + dh), iso(u + du, v, h + dh), iso(u + du, v + dv, h + dh), iso(u, v + dv, h + dh)], top)
  }
  function wheel(g, u, v, h, r, fill) { // колесо в плоскости (u,h) на грани v
    const [x, y] = iso(u, v, h); el('circle', { r, fill, transform: `matrix(${K3} .5 0 -1 ${x} ${y})` }, g)
    el('circle', { r: r * 0.42, fill: '#C7CCDA', transform: `matrix(${K3} .5 0 -1 ${x} ${y})` }, g)
  }
  // трактор: движется по ±u (dir = 1 или -1). Задние колёса большие, кабина серо-голубая, капот коралловый
  function tractor(g, u, v, dir = 1, sc = 1) {
    const e = el('g', {}, g), f = (a) => u + dir * a * sc
    const parts = [
      [-52, 52, 12, 14, 34, 0, '#2B3F68', C.navy, C.navy2],
      [10, 52, 26, 22, 28, 0, C.coral2, C.coral, '#D93A33'],
      [-46, -4, 26, 36, 34, 0, '#E8E8ED', '#C7CCDA', '#9AA5BD'],
      [32, 38, 48, 14, 6, 0, C.navy, C.navy, C.navy2],
    ].sort((p, q) => (dir > 0 ? p[0] - q[0] : q[0] - p[0]))
    for (const [a0, a1, h, dh, vw, vo, t, l, r] of parts) { const x0 = f(a0), x1 = f(a1); box(e, Math.min(x0, x1), v - (vw / 2) * sc + vo, h * sc, Math.abs(x1 - x0), vw * sc, dh * sc, t, l, r) }
    wheel(e, f(-30), v + 17 * sc, 27 * sc, 27 * sc, C.navy)
    wheel(e, f(36), v + 17 * sc, 17 * sc, 17 * sc, C.navy)
    return e
  }


  // сеялка: трактор + прицепная сеялка с белым семенным бункером и коралловой крышкой; едет по ±u (dir)
  function seeder(g, u, v, dir = 1, sc = 1) {
    const e = el('g', {}, g), f = (a) => u + dir * a * sc
    const W = ['#FFFFFF', '#E8E8ED', '#C7CCDA']
    const parts = [
      [-52, 52, 12, 14, 34, 0, '#2B3F68', C.navy, C.navy2],
      [10, 52, 26, 22, 28, 0, C.coral2, C.coral, '#D93A33'],
      [-46, -4, 26, 36, 34, 0, '#E8E8ED', '#C7CCDA', '#9AA5BD'],
      [32, 38, 48, 14, 6, 0, C.navy, C.navy, C.navy2],
      [-66, -50, 10, 4, 6, 0, C.navy, C.navy, C.navy2],
      [-118, -64, 8, 8, 44, 0, '#C7CCDA', '#9AA5BD', '#5B6478'],
      [-110, -72, 16, 30, 34, 0, W[0], W[1], W[2]],
      [-112, -70, 46, 6, 38, 0, C.coral, '#E04038', '#C23029'],
    ].sort((p, q) => (dir > 0 ? p[0] - q[0] : q[0] - p[0]))
    for (const [a0, a1, h, dh, vw, vo, t, l, r] of parts) { const x0 = f(a0), x1 = f(a1); box(e, Math.min(x0, x1), v - (vw / 2) * sc + vo, h * sc, Math.abs(x1 - x0), vw * sc, dh * sc, t, l, r) }
    wheel(e, f(-30), v + 17 * sc, 27 * sc, 27 * sc, C.navy)
    wheel(e, f(36), v + 17 * sc, 17 * sc, 17 * sc, C.navy)
    wheel(e, f(-92), v + 22 * sc, 11 * sc, 11 * sc, C.navy)
    return e
  }

  // поле-плита с полосами. o: {u,v,w,d,n,thick,tones:[c1,c2],sown:[p0..pn-1] (0..1 доля полосы, вдоль u)}
  function field(g, o) {
    const e = el('g', {}, g), n = o.n || 8, th = o.thick ?? 36, T = o.tones || TONES.lime, bw = o.d / n
    poly(e, [iso(o.u, o.v + o.d, 0), iso(o.u + o.w, o.v + o.d, 0), iso(o.u + o.w, o.v + o.d, -th), iso(o.u, o.v + o.d, -th)], C.navy)
    poly(e, [iso(o.u + o.w, o.v, 0), iso(o.u + o.w, o.v + o.d, 0), iso(o.u + o.w, o.v + o.d, -th), iso(o.u + o.w, o.v, -th)], C.navy2)
    const base = [], sown = []
    for (let i = 0; i < n; i++) {
      const a = o.v + i * bw, b = a + bw
      base.push(poly(e, [iso(o.u, a), iso(o.u + o.w, a), iso(o.u + o.w, b), iso(o.u, b)], o.sown ? TONES.pale[i % 2] : T[i % 2], { 'shape-rendering': 'crispEdges' }))
      if (o.sown) sown.push(poly(e, [iso(o.u, a), iso(o.u, a), iso(o.u, b), iso(o.u, b)], T[i % 2]))
    }
    return { g: e, base, sown, setSown(ps) { sown.forEach((s, i) => { const p = Math.max(0, Math.min(1, ps[i] || 0)), a = o.v + i * bw, b = a + bw, x = o.u + o.w * p; s.setAttribute('points', pts([iso(o.u, a), iso(x, a), iso(x, b), iso(o.u, b)])) }) },
      setTones(t) { base.forEach((b, i) => b.setAttribute('fill', t[i % 2])) } }
  }

  // мозаика хозяйства: cols×rows плит, зазор gap. Возвращает список плит [{u,v,f}]
  function mosaic(g, o) {
    const out = [], base = el('g', {}, g), tg = el('g', {}, g)
    const U = o.cols * o.w + (o.cols - 1) * o.gap, V = o.rows * o.d + (o.rows - 1) * o.gap, pad = o.gap * 0.7
    poly(base, [iso(o.u - pad, o.v - pad), iso(o.u + U + pad, o.v - pad), iso(o.u + U + pad, o.v + V + pad), iso(o.u - pad, o.v + V + pad)], '#EEF0F5')
    poly(base, [iso(o.u - pad, o.v + V + pad), iso(o.u + U + pad, o.v + V + pad), iso(o.u + U + pad, o.v + V + pad, -24), iso(o.u - pad, o.v + V + pad, -24)], '#D3D8E4')
    const pal = ['lime', 'olive', 'sun', 'lime', 'olive']
    for (let r = 0; r < o.rows; r++) for (let c = 0; c < o.cols; c++) {
      const k = (c * 7 + r * 3 + (o.seed || 0)) % 5, u = o.u + c * (o.w + o.gap), v = o.v + r * (o.d + o.gap)
      const hero = o.hero && o.hero[0] === c && o.hero[1] === r, f = field(tg, { u, v, w: o.w, d: o.d, n: o.n || 8, thick: 36, tones: hero ? TONES.lime : TONES[pal[k]], sown: hero })
      out.push({ c, r, u, v, f, hero, cx: u + o.w / 2, cy: v + o.d / 2 })
    }
    return { tiles: out, U, V, base }
  }

  // тепловая подсветка плиты (NDVI): v 0..1 -> зелёный/жёлтый/коралл
  const heat = (v) => v > 0.5 ? mix('#E8C84A', '#86A83B', (v - 0.5) * 2) : mix('#FF6A62', '#E8C84A', v * 2)

  // провод: ломаная от точки a к b, navy-линия, коралловые точки на концах. p 0..1 — доля прорисовки
  function wire(svg, a, b, o = {}) {
    const mid = o.horizFirst ? [b[0], a[1]] : [a[0], b[1]], d = `M${a[0]} ${a[1]} L${mid[0]} ${mid[1]} L${b[0]} ${b[1]}`
    const g = el('g', {}, svg), p = el('path', { d, fill: 'none', stroke: C.navy, 'stroke-width': 4, 'stroke-linejoin': 'round', pathLength: 1 }, g)
    p.style.strokeDasharray = '1 1'; p.style.strokeDashoffset = 1 - (o.p ?? 1)
    el('circle', { cx: a[0], cy: a[1], r: 11, fill: C.coral, stroke: '#fff', 'stroke-width': 4 }, g)
    if ((o.p ?? 1) >= 1) el('circle', { cx: b[0], cy: b[1], r: 11, fill: C.coral, stroke: '#fff', 'stroke-width': 4 }, g)
    return g
  }

  const ICONS = { // линейные иконки 100×100: navy-штрих + коралловая деталь
    tractor: '<rect x="18" y="38" width="38" height="22" rx="4"/><path d="M26 38V22h18l6 16"/><circle cx="30" cy="68" r="14"/><circle cx="72" cy="72" r="10"/><circle cx="72" cy="72" r="3.5" fill="#FF4E45" stroke="none"/><path d="M56 56h16" stroke="#FF4E45"/>',
    radio: '<path d="M66 10v24"/><circle cx="66" cy="9" r="3.5" fill="#FF4E45" stroke="none"/><rect x="30" y="32" width="44" height="62" rx="8"/><path d="M40 46h24M40 55h24M40 64h24"/><circle cx="52" cy="80" r="6" fill="#FF4E45" stroke="none"/><path d="M24 50v22"/>',
    wheat: '<path d="M50 94V30"/><path d="M50 30c-14-6-14-20 0-26 14 6 14 20 0 26z"/><path d="M50 56C34 54 30 40 36 34c14 0 18 12 14 22z"/><path d="M50 56c16-2 20-16 14-22-14 0-18 12-14 22z" fill="#FF4E45"/>',
    wrench: '<path d="M64 18a18 18 0 0 0-18 24L16 72a8 8 0 0 0 12 12l30-30a18 18 0 0 0 24-18l-12 10-10-4-4-10z"/><circle cx="24" cy="78" r="3.5" fill="#FF4E45" stroke="none"/>',
    board: '<rect x="22" y="14" width="56" height="76" rx="8"/><path d="M36 38h28M36 54h28"/><path d="M36 70h16" stroke="#FF4E45"/>',
    map: '<path d="M8 24l28-12 28 12 28-12v64L64 88 36 76 8 88z"/><path d="M36 12v64M64 24v64"/><circle cx="50" cy="48" r="8" fill="#FF4E45" stroke="none"/>',
  }
  Object.assign(ICONS, {
    phone: '<path d="M24 16c-6 3-9 9-7 18 5 22 24 42 46 47 9 2 15-2 17-8l-2-11-13-4-6 7c-8-4-15-11-19-19l8-6-4-13-12-2z"/><path d="M60 22c9 2 15 9 17 18" stroke="#FF4E45"/><path d="M62 8c15 2 28 15 30 30" stroke="#FF4E45"/>',
    notebook: '<rect x="22" y="12" width="56" height="76" rx="6"/><path d="M34 12v76M44 34h24M44 50h24"/><path d="M44 66h14" stroke="#FF4E45"/>',
    table: '<rect x="12" y="20" width="76" height="60" rx="6"/><path d="M12 40h76M12 60h76M38 20v60M64 20v60"/><rect x="39" y="41" width="24" height="18" fill="#FF4E45" stroke="none"/>',
    canister: '<path d="M26 30h40l8 10v46H26z"/><path d="M34 30V18h16v12"/><path d="M38 62h24" stroke="#FF4E45"/><path d="M38 74h14"/>',
    sack: '<path d="M36 16h28l-4 12c14 8 22 24 22 40 0 14-10 22-32 22S18 82 18 68c0-16 8-32 22-40z"/><path d="M36 16l-6-6M64 16l6-6"/><path d="M38 60h24" stroke="#FF4E45"/><path d="M38 72h24"/>',
    field: '<path d="M8 50L50 26l42 24-42 24z"/><path d="M29 38l42 24M50 26l42 24M18 44l42 24"/><path d="M8 50v10l42 24 42-24V50" stroke="#FF4E45"/>',
    truck: '<rect x="6" y="30" width="52" height="34" rx="4"/><path d="M58 42h20l12 14v8H58z"/><circle cx="26" cy="70" r="9" fill="#fff"/><circle cx="76" cy="70" r="9" fill="#fff"/><path d="M14 44h34" stroke="#FF4E45"/>',
    scale: '<path d="M50 14v66M28 82h44M16 30h68"/><path d="M16 30L6 56h20zM84 30L74 56h20z"/><circle cx="50" cy="14" r="5" fill="#FF4E45" stroke="none"/>',
    sheet: '<rect x="20" y="10" width="60" height="80" rx="6"/><path d="M32 30h36M32 44h36"/><path d="M32 58h22" stroke="#FF4E45"/>',
  })
  Object.assign(ICONS, {
    seeder: '<path d="M6 32h30l-5 24H11z"/><path d="M4 32h34" stroke="#FF4E45"/><path d="M11 56h22M36 50h14"/><circle cx="22" cy="68" r="8"/><rect x="50" y="42" width="28" height="18" rx="4"/><path d="M55 42V28h14l5 14"/><circle cx="58" cy="70" r="11"/><circle cx="84" cy="72" r="8"/><circle cx="84" cy="72" r="3" fill="#FF4E45" stroke="none"/><path d="M14 70v10M22 76v10M30 70v10" stroke="#FF4E45"/>',
    seedtruck: '<path d="M6 34h46l-8 24H14z"/><path d="M52 44h18l14 14v10H52z"/><circle cx="26" cy="72" r="9" fill="#fff"/><circle cx="72" cy="72" r="9" fill="#fff"/><circle cx="22" cy="44" r="3" fill="#FF4E45" stroke="none"/><circle cx="32" cy="48" r="3" fill="#FF4E45" stroke="none"/><circle cx="40" cy="42" r="3" fill="#FF4E45" stroke="none"/><circle cx="28" cy="52" r="3" fill="#FF4E45" stroke="none"/><path d="M6 34h46" stroke="#FF4E45"/>',
    fueltruck: '<rect x="6" y="30" width="48" height="32" rx="16"/><path d="M54 44h16l14 14v8H54z"/><circle cx="26" cy="72" r="9" fill="#fff"/><circle cx="72" cy="72" r="9" fill="#fff"/><path d="M30 38c5 6 8 10 8 14a8 8 0 0 1-16 0c0-4 3-8 8-14z" fill="#FF4E45" stroke="none"/>',
    calendar: '<rect x="12" y="20" width="76" height="68" rx="8"/><path d="M12 38h76M32 10v18M68 10v18"/><path d="M26 52h10M45 52h10M64 52h10M26 68h10M45 68h10" /><rect x="62" y="64" width="14" height="12" fill="#FF4E45" stroke="none"/>',
  })
  const icon = (n) => `<svg viewBox="0 0 100 100" fill="none" stroke="#1B2A4A" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round">${ICONS[n]}</svg>`

  // карточка роли: {eyebrow, icon, big, items[]}
  const roleCard = (o) => `<div class="card role"><div class="hd"><div class="ic">${icon(o.icon)}</div><div><div class="eyebrow">${o.eyebrow}</div><div class="big">${o.big || '120 га'}</div></div></div><div class="bar"></div>${o.items.map((t) => `<div class="it"><i>+</i><span>${t}</span></div>`).join('')}</div>`
  // плашка-число: «120 га» → «150 га?»
  const plate = (eyebrow, num, bad) => `<div class="plate${bad ? ' bad' : ''}"><div class="eyebrow">${eyebrow}</div><div class="num">${num}</div></div>`
  const chip = (t) => `<div class="chip">${t}</div>`
  const cap = (words, hot) => `<div class="cap"><span class="p">${words.map((w, i) => (i === hot ? `<em>${w}</em>` : w)).join(' ')}</span></div>`

  // низкополигональные горы для тёмного экрана
  function mountains(svg, y0 = 1500, shift = 0) {
    const g = el('g', {}, svg)
    const L = [['#26375A', [[-100, 0], [160, -260], [380, -90], [620, -330], [860, -120], [1180, -300], [1180, 600], [-100, 600]]],
      ['#223254', [[-100, 80], [200, -150], [470, 40], [700, -170], [980, 20], [1180, -110], [1180, 600], [-100, 600]]],
      ['#1F2D4D', [[-100, 180], [120, 20], [420, 160], [760, -20], [1180, 140], [1180, 600], [-100, 600]]]]
    L.forEach(([c, p], i) => poly(g, p.map(([x, y]) => [x + shift * (i + 1) * 6, y0 + y]), c))
    return g
  }
  const cta = (o = {}) => `<div class="frame cta"><svg class="world" width="1080" height="1920" id="ctasvg"></svg>
    <div class="abs" style="left:90px;top:210px;width:900px"><div class="eyebrow">покажем ваш сезон</div><div class="ttl" style="color:#fff;margin-top:26px">на ваших<br>данных</div><div class="bar" style="margin-top:34px"></div></div>
    <div class="abs btn" style="left:90px;top:760px">Пиши «разбор»</div>
    <div class="abs" style="left:90px;top:960px;font-weight:700;font-size:46px;color:#fff">WhatsApp <span style="color:var(--coral2)">+0 000 000 00 00</span></div>
    <div class="abs" style="left:90px;top:1060px;font-weight:500;font-size:40px;color:#9AA5BD">example.com</div>
    <div class="abs" style="left:90px;top:1280px"><div style="font-weight:800;font-size:72px;color:#fff">BRAND</div><div style="margin-top:14px;font-weight:700;font-size:26px;letter-spacing:.2em;color:#9AA5BD">BY YOUR COMPANY</div></div></div>`
  return { ICONS, iso, el, poly, mix, TONES, camera, toScreen, box, tractor, seeder, field, mosaic, heat, wire, icon, roleCard, plate, chip, cap, mountains, cta, C }
})()
