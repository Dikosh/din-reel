// Рилс №26 «Час простоя сеялки» v6: стиль datarocks, компоненты tools/style4/components.js. Кадр = функция времени t (hf-seek).
const T = /*T*/
const L = T.L, DUR = T.DUR, WORDS = T.words
const clamp = (x) => Math.min(1, Math.max(0, x))
const outC = (x) => 1 - Math.pow(1 - x, 3)
const inC = (x) => x * x * x
const backOut = (x) => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2) }
const P = (t, a, d) => clamp((t - a) / d)
const lerp = (a, b, p) => a + (b - a) * p
const clean = (s) => s.replace(/[.,:;«»!?—]/g, '').toLowerCase()
const w = (text, after = 0) => { for (const x of WORDS) if (clean(x.text) === text.toLowerCase() && x.start >= after - 1e-6) return x.start; throw new Error('нет слова ' + text) }
const $ = (id) => document.getElementById(id)
const NB = ' '
const fmt = (n) => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, NB)
function rng(s) { return () => { s |= 0; s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296 } }
const R = rng(20261127)

// ---- якоря по словам ----
const A = {
  kazhd: w('каждая'), des: w('десяти'), seyalok: w('сеялок'), stoit: w('простаивает'), chas: w('час'), den1: w('день'), konc: w('концу'), pochti1: w('почти'), celyj: w('целый'), parka: w('парка'),
  chas2: w('час', L[1][0] - 0.1), odnoj: w('одной'), vos: w('восьми'), gekt2: w('гектаров', L[1][0]), pochti2: w('почти', L[1][0]), dvenadc: w('двенадцать'), futb: w('футбольных'), polej: w('полей'),
  mae: w('мае'), des3: w('десяти', L[2][0]), dnej: w('дней'), prog: w('прогнозу'), kazg: w('казгидромета'),
  vozm: w('возьмём'), park: w('парк'), vprit: w('впритык'), tys: w('тысяч'), gekt4: w('гектаров', L[3][0]), sey4: w('сеялок', L[3][0]),
  vosem: w('восемьсот'), sorok: w('сорок'), pochti5: w('почти', L[4][0]),
  den6: w('день', L[5][0]), vlez: w('влезет'), graf: w('график'), sutki: w('сутки'), remonta: w('ремонта'), sotni: w('сотни'),
  stoyat: w('простой', L[6][0] - 0.05), delu: w('делу'), semya: w('семяовоз'), zapr: w('заправщика'), rem7: w('ремонт', L[6][0]), vech: w('вечерней'), svodke: w('сводке'), gekt7: w('гектары', L[6][0]), chasy: w('часы'), prostoya: w('простоя'),
  pokaz: w('показываем'), skolko: w('сколько'), stoyala: w('стояла'), den8: w('день', L[7][0]),
  otpr: w('отправь'), inzh: w('инженеру'), gotov: w('готовит'), razb: w('разберём'), prosh: w('прошлый'), pishi: w('пиши'),
}
A.prost = w('простой', A.pishi)

// ---- мир ----
const TW = 700, TD = 640, GAP = 80, NSD = 10, SC = 1.19
const svgW = DR.el('svg', { class: 'world', width: 1080, height: 1920, id: 'wsvg' })
$('stage').prepend(svgW)
const camG = DR.el('g', {}, svgW)
const mo = DR.mosaic(camG, { u: 0, v: 0, cols: 7, rows: 5, w: TW, d: TD, gap: GAP, hero: [3, 2], n: NSD })
const hero = mo.tiles.find((x) => x.hero), HU = hero.u, HV = hero.v
const tractorG = DR.el('g', {}, camG)
mo.tiles.forEach((tl) => { tl.dist = Math.max(Math.abs(tl.c - 3), Math.abs(tl.r - 2)) + 0.4 * R(); tl.key = ''; tl.cx2 = DR.iso(tl.cx, tl.cy) })
const HC = DR.iso(HU + TW / 2, HV + TD / 2), FARM = HC

// ---- сеялки на поле героя: два ряда по 5 (чётные полосы — ряд A, нечётные — ряд B) ----
const STRIPE = (k) => 2 * (k >> 1) + (k % 2)
const QF = [0.30, 0.74, 0.28, 0.72, 0.31, 0.75, 0.27, 0.71, 0.30, 0.73] // положение при остановке
const STOP = [1.0, 1.15, 1.3, 2.0, 2.4, 2.9, 3.4, 3.9, 4.4, 4.9], SP1 = 0.07
const B0 = L[1][0] + 0.1, B1 = L[1][1] - 0.05, BSP = 0.055 // фраза 2: сеялка №5 снова едет
const H0 = L[7][0] + 0.1, H1 = H0 + 3.2 // фраза 8: все едут, таймеры гаснут
const IB = 4
const qBefore = (k) => QF[k] + (k === IB ? BSP * (B1 - B0) : 0)
const ease = (x) => 0.5 - 0.5 * Math.cos(Math.PI * clamp(x))
function qAt(k, t) {
  if (t > H0) { const q0 = qBefore(k), e = ease((t - H0) / (H1 - H0)); return { q: q0 + 0.22 * e, sown: q0 + (1 - q0) * e, going: t < H1 } }
  let q = QF[k] - SP1 * (STOP[k] - Math.min(t, STOP[k])), going = t < STOP[k]
  if (k === IB && t > B0) { q += BSP * (Math.min(t, B1) - B0); going = t < B1 }
  return { q, sown: q, going }
}
const vOf = (k) => HV + (STRIPE(k) + 0.5) * TD / NSD
const uOf = (q) => HU + q * TW + 88 * SC
const resumeOf = (k) => (k === IB ? B0 : H0)

// камера: [t, fx, fy, s, cy]
const f4 = (t) => DR.iso(uOf(qAt(IB, t).q) - 40, vOf(IB))
const CAM = [
  [0, HC[0], HC[1], 0.88, 1120], [L[1][0] - 1.4, HC[0], HC[1], 0.92, 1120],
  [B0, f4(B0)[0], f4(B0)[1], 1.0, 720], [B1, f4(B1)[0], f4(B1)[1], 1.0, 720],
  [L[3][0] - 0.5, FARM[0], FARM[1], 0.13, 1010], [L[3][1] + 0.1, FARM[0], FARM[1], 0.13, 1010],
  [L[3][1] + 1.5, HC[0], HC[1], 0.55, 1370], [H0 - 1.1, HC[0], HC[1], 0.58, 1370],
  [H0 + 0.7, HC[0], HC[1], 0.92, 1120], [DUR, HC[0], HC[1], 1.0, 1120],
]
function camAt(t) {
  const n = CAM.length; if (t <= CAM[0][0]) return CAM[0].slice(1)
  if (t >= CAM[n - 1][0]) return CAM[n - 1].slice(1)
  let i = 0; while (CAM[i + 1][0] < t) i++
  const k0 = CAM[i], k1 = CAM[i + 1], h = k1[0] - k0[0], u = (t - k0[0]) / h
  const out = []
  for (let c = 1; c <= 4; c++) {
    const g = (k) => (c === 3 ? Math.log(k[c]) : k[c])
    const p0 = g(k0), p1 = g(k1)
    const m0 = i > 0 ? (p1 - g(CAM[i - 1])) / (k1[0] - CAM[i - 1][0]) : 0
    const m1 = i + 2 < n ? (g(CAM[i + 2]) - p0) / (CAM[i + 2][0] - k0[0]) : 0
    const u2 = u * u, u3 = u2 * u
    let v = (2 * u3 - 3 * u2 + 1) * p0 + (u3 - 2 * u2 + u) * h * m0 + (-2 * u3 + 3 * u2) * p1 + (u3 - u2) * h * m1
    out.push(c === 3 ? Math.exp(v) : v)
  }
  return out
}


// ---- HTML-слои ----
const cardsEl = document.createElement('div'); cardsEl.id = 'cards'; cardsEl.className = 'abs'; cardsEl.style.cssText = 'left:0;top:0;width:1080px;height:1920px'
const ovSvg = DR.el('svg', { class: 'world', width: 1080, height: 1920, style: 'pointer-events:none' })
const ovG = DR.el('g', {}, ovSvg)
$('stage').append(cardsEl, ovSvg)
const items = []
function item(html, css, a, b, anim = 'pop', din = 0.4) {
  const e = document.createElement('div'); e.className = 'abs'; e.style.cssText = css + ';opacity:0;visibility:hidden'; e.innerHTML = html; cardsEl.appendChild(e)
  const o = { e, a, b, anim, din, dout: 0.3 }; items.push(o); return o
}
const card = (inner, css = '') => `<div class="card" style="${css}">${inner}</div>`
const eb = (t, sz = 34) => `<div class="eyebrow" style="font-size:${sz}px">${t}</div>`
const ic = (n, sz = 128) => `<div style="width:${sz}px;height:${sz}px;border-radius:28px;background:var(--grey);display:flex;align-items:center;justify-content:center;flex:none"><div style="width:${sz * 0.78}px;height:${sz * 0.78}px">${DR.icon(n)}</div></div>`
const chipH = (t, css = '', fs = 32) => `<div class="chip" style="font-size:${fs}px;font-weight:600;padding:14px 26px 16px;border-radius:18px;white-space:normal;line-height:1.28;${css}">${t}</div>`
const APPROX = `<svg viewBox="0 0 48 40" width="0.62em" height="0.52em" style="display:inline-block;vertical-align:baseline;margin:0 .04em"><path d="M4 14c6-8 12-8 20 0s14 8 20 0M4 30c6-8 12-8 20 0s14 8 20 0" fill="none" stroke="#FF4E45" stroke-width="7" stroke-linecap="round"/></svg>`
const stadium = (full) => `<svg viewBox="0 0 132 88" width="132" height="88"><defs><clipPath id="cp"><rect x="0" y="0" width="${132 * 0.3}" height="88"/></clipPath></defs>${full ? '' : `<rect x="2" y="2" width="128" height="84" rx="8" fill="#F0F0F4" stroke="#C7CCDA" stroke-width="3" stroke-dasharray="7 6"/>`}<g ${full ? '' : 'clip-path="url(#cp)"'}><rect x="2" y="2" width="128" height="84" rx="8" fill="#A8C944"/><g fill="none" stroke="#fff" stroke-width="3"><rect x="8" y="8" width="116" height="72" rx="3"/><path d="M66 8v72"/><circle cx="66" cy="44" r="11"/><rect x="8" y="26" width="18" height="36"/><rect x="106" y="26" width="18" height="36"/></g></g></svg>`

// L0 обложка (с кадра 0)
item(`<div class="ttl" style="font-size:84px;line-height:1.07">ЧАС В ДЕНЬ<br>НА КАЖДОЙ ${APPROX}<br>ДЕНЬ СЕВА ПАРКА</div>`, 'left:70px;top:230px', -0.05, L[1][0] - 0.2, 'rise', 0.01).dout = 0.7
item(`<div class="chip" style="font-size:40px;padding:14px 32px 18px;border-radius:22px;white-space:nowrap">условный пример <b>·</b> 10${NB}000 га</div>`, 'left:70px;top:545px', -0.05, L[1][0] - 0.2, 'rise', 0.01).dout = 0.7

// L1 час одной сеялки
item(card(`${eb('одна сеялка', 30)}<div style="font-weight:800;font-size:96px;line-height:1.04;letter-spacing:-.02em;white-space:nowrap">1 час ${APPROX} <span style="color:var(--coral)">8 га</span></div>`, 'padding:16px 34px 22px'), 'left:70px;top:235px', A.chas2 - 0.15, L[1][1] + 0.1, 'pop')
item(card(`${eb('футбольные поля', 30)}<div style="display:grid;grid-template-columns:repeat(6,132px);gap:14px;margin-top:12px;justify-content:center">${Array.from({ length: 12 }, (_, i) => `<div class="stad" id="st${i}" style="opacity:0">${stadium(i < 11)}</div>`).join('')}</div>`, 'padding:22px 24px 26px;width:940px'), 'left:70px;top:890px', A.pochti2 - 0.1, L[1][1] + 0.1, 'rise')
item(chipH('посевной комплекс 12 м × 10 км/ч = 12 га/ч × 0,7 (развороты, загрузка) = 8,4 га/ч · допущения', 'width:940px'), 'left:70px;top:1215px', A.vos - 0.3, L[1][1] + 0.1, 'pop')
item(chipH('поле FIFA 105 × 68 м ≈ 0,71 га', ''), 'left:70px;top:1355px', A.futb - 0.2, L[1][1] + 0.1, 'pop')

// L2 календарь мая
const WD = ['пн', 'вт', 'ср', 'чт', 'пт', 'сб', 'вс']
item(card(`${eb('май', 34)}<div style="display:grid;grid-template-columns:repeat(7,1fr);gap:8px;margin-top:14px">${WD.map((d) => `<div style="text-align:center;font-weight:600;font-size:28px;color:var(--mute)">${d}</div>`).join('')}${Array.from({ length: 35 }, (_, i) => { const d = i - 3; return `<div ${d >= 1 && d <= 31 ? `id="cal${d}"` : ''} style="height:76px;border-radius:14px;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:36px;color:${d >= 1 && d <= 31 ? 'var(--navy)' : 'transparent'};background:${d >= 1 && d <= 31 ? '#F6F6F9' : 'transparent'}">${d >= 1 && d <= 31 ? d : ''}</div>` }).join('')}</div>`, 'padding:26px 28px 28px;width:940px'), 'left:70px;top:235px', L[2][0] - 0.05, L[2][1] + 0.1, 'rise')
item(`<div style="background:var(--grey);border-radius:24px;padding:24px 34px 28px;width:940px">${eb('окно сева', 34)}<div style="font-weight:600;font-size:40px;line-height:1.22;margin-top:10px">срок сева по прогнозу Казгидромета (по готовности почвы)</div></div>`, 'left:70px;top:860px', A.prog - 0.2, L[2][1] + 0.1, 'pop')
item(chipH('окончательный прогноз 2026: Костанайский р-н 13–23.05, Тайыншинский 13–23.05', 'width:940px'), 'left:70px;top:1115px', A.kazg - 0.4, L[2][1] + 0.1, 'pop')

// L3 парк впритык
item(card(`<div style="display:flex;align-items:center;gap:26px"><div style="flex:none">${eb('впритык', 30)}<div style="font-weight:800;font-size:74px;line-height:1.05;letter-spacing:-.02em;white-space:nowrap">10 сеялок</div></div><div style="display:grid;grid-template-columns:repeat(5,70px);gap:8px;margin-left:auto">${Array.from({ length: 10 }, (_, i) => `<div class="sy" id="sy${i}" style="width:70px;height:70px;opacity:0">${DR.icon('seeder')}</div>`).join('')}</div></div>`, 'padding:20px 30px 22px;width:940px'), 'left:70px;top:235px', A.vozm - 0.1, L[3][1] + 0.1, 'rise')
item(DR.plate('условный пример', `10${NB}000 га`, false), 'left:70px;top:520px', A.tys - 0.3, L[3][1] + 0.1, 'pop')
item(chipH('модель, не норма: 10 дней × 12 ч × 8,4 га ≈ 1 000 га на сеялку', 'width:940px'), 'left:70px;top:1330px', L[3][0] + 0.1, L[3][1] + 0.1, 'rise')

// L4 столбики
item(`<div style="position:relative;width:940px;height:760px;background:var(--grey);border-radius:28px">
  <div style="position:absolute;left:70px;right:70px;bottom:120px;height:4px;background:var(--line2);border-radius:2px"></div>
  <div id="b1" style="position:absolute;left:140px;width:280px;bottom:124px;height:0;background:var(--coral);border-radius:18px 18px 0 0"></div>
  <div id="b2" style="position:absolute;left:520px;width:280px;bottom:124px;height:440px;background:var(--navy);border-radius:18px 18px 0 0"></div>
  <div id="v1" style="position:absolute;left:100px;width:360px;text-align:center;font-weight:800;font-size:76px;letter-spacing:-.02em;color:var(--coral);white-space:nowrap">0 га</div>
  <div id="v2" style="position:absolute;left:480px;width:360px;text-align:center;font-weight:800;font-size:76px;letter-spacing:-.02em;white-space:nowrap;bottom:576px">1${NB}008 га</div>
  <div style="position:absolute;left:100px;width:360px;bottom:44px;text-align:center;font-weight:700;font-size:42px;color:var(--txt2)">простой за сев</div>
  <div style="position:absolute;left:480px;width:360px;bottom:44px;text-align:center;font-weight:700;font-size:42px;color:var(--txt2)">1 день парка</div></div>`, 'left:70px;top:240px', L[4][0] - 0.05, L[4][1] + 0.1, 'rise')
item(chipH('10 × 1 ч × 10 дней × 8,4 = 840 га', ''), 'left:70px;top:1030px', A.vosem + 0.2, L[4][1] + 0.1, 'pop')
item(chipH('день парка 10 × 12 ч × 8,4 = 1 008 га', ''), 'left:70px;top:1125px', A.pochti5 + 0.2, L[4][1] + 0.1, 'pop')
item(chipH('12 ч сева в сутки — допущение', ''), 'left:70px;top:1220px', A.pochti5 + 0.8, L[4][1] + 0.1, 'pop')

// L5 график
item(card(`${eb('график сева', 30)}<div style="height:250px"></div>`, 'padding:20px 34px 0;width:940px'), 'left:70px;top:240px', L[5][0] - 0.05, L[5][1] + 0.1, 'rise')
item(card(`<div style="display:flex;align-items:center;gap:30px"><div style="position:relative">${ic('seeder', 150)}<div style="position:absolute;right:-14px;bottom:-14px;width:68px;height:68px;border-radius:34px;background:var(--coral);border:4px solid #fff;display:flex;align-items:center;justify-content:center"><div style="width:42px;height:42px;filter:brightness(0) invert(1)">${DR.icon('wrench')}</div></div></div><div>${eb('сутки ремонта', 30)}<div style="font-weight:800;font-size:64px;line-height:1.05;letter-spacing:-.02em;white-space:nowrap">одна сеялка</div></div></div>`, 'padding:24px 34px 28px;width:940px'), 'left:70px;top:790px', A.sutki - 0.1, L[5][1] + 0.1, 'pop')
item(chipH('сутки: 12 ч × 8,4 ≈ 100 га', ''), 'left:70px;top:1050px', A.remonta, L[5][1] + 0.1, 'pop')

// L6 причины + сводка
;[['seedtruck', 'семяовоз', A.semya, 70], ['fueltruck', 'заправщик', A.zapr, 395], ['wrench', 'ремонт', A.rem7, 720]].forEach(([i, n, a, x]) => item(card(`<div style="display:flex;justify-content:center">${ic(i, 150)}</div><div class="eyebrow" style="text-align:center;margin-top:14px;font-size:32px;letter-spacing:.1em">${n}</div>`, 'padding:26px 14px 24px;width:290px'), `left:${x}px;top:270px`, a - 0.35, L[6][1] + 0.1, 'pop'))
item(card(`${eb('вечерняя сводка', 34)}<div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:20px;font-weight:500;font-size:48px"><span>гектары</span><b style="font-size:96px;font-weight:800;letter-spacing:-.02em">640 га</b></div><div style="height:3px;background:var(--line);margin:14px 0 8px"></div><div style="display:flex;justify-content:space-between;align-items:center;font-weight:500;font-size:48px;height:140px"><span>часы простоя</span><span id="qm" style="font-weight:800;font-size:112px;color:var(--coral);width:170px;height:112px;border:4px dashed var(--coral);border-radius:20px;display:flex;align-items:center;justify-content:center;line-height:1">?</span></div>`, 'padding:30px 40px 30px;width:940px'), 'left:70px;top:790px', A.vech - 0.45, L[6][1] + 0.1, 'rise')

// L7 «по технике с трекером»
item(`<div class="chip" style="font-size:38px;padding:16px 32px 20px;white-space:nowrap;background:#F0F0F4;border:3px solid #1B2A4A;border-radius:22px;box-shadow:0 8px 24px rgba(27,42,74,.15)"><b>по технике с трекером</b></div>`, 'left:70px;top:260px', L[7][0] + 0.1, L[7][1] + 0.2, 'rise', 0.3)

// субтитры
const capsEl = document.createElement('div'); capsEl.id = 'capsh'
const gs = []; { const ws = WORDS.filter((x) => x.text !== '—'); let cur = []; const txt = (g) => g.map((y) => y.text).join(' ')
  const dur = (g) => g[g.length - 1].end + 0.3 - g[0].start, endS = (g) => /[.?!]$/.test(g[g.length - 1].text)
  ws.forEach((x, i) => { const nx = ws[i + 1]
    if (cur.length && (txt(cur) + ' ' + x.text).length > 28) { gs.push(cur); cur = [] }
    cur.push(x)
    if (!nx || /[.?!]$/.test(x.text) || ((/[,:;]$/.test(x.text) || nx.start - x.end > 0.3) && dur(cur) >= 1.1)) { gs.push(cur); cur = [] } })
  if (cur.length) gs.push(cur)
  for (let i = 0; i < gs.length;) { const a = gs[i]
    if (dur(a) < 1.15) { const b = gs[i + 1], pv = gs[i - 1]
      if (b && !endS(a) && (txt(a) + ' ' + txt(b)).length <= 34) { gs.splice(i, 2, a.concat(b)); continue }
      if (pv && !endS(pv) && (txt(pv) + ' ' + txt(a)).length <= 34) { gs.splice(i - 1, 2, pv.concat(a)); continue } }
    i++ } }
gs.forEach((g, k) => { const e = document.createElement('div'); e.className = 'cap'; e.style.visibility = 'hidden'; e.innerHTML = '<span class="p">' + g.map((x) => `<span class="w">${x.text}</span>`).join(' ') + '</span>'; capsEl.appendChild(e); g.el = e; g.s = Math.max(0.02, g[0].start - 0.06); const nxs = gs[k + 1] ? gs[k + 1][0].start - 0.06 : DUR; g.e = Math.min(nxs, Math.max(g[g.length - 1].end + 0.45, g.s + 1.15)) })
function seg(poly, d) { // доля пути d (px) вдоль ломаной
  let acc = 0
  for (let i = 0; i < poly.length - 1; i++) { const a = poly[i], b = poly[i + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (acc + l >= d) { const k = (d - acc) / l; return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, i] } acc += l }
  const e = poly[poly.length - 1]; return [e[0], e[1], poly.length - 2]
}
const plen = (p) => p.reduce((s, a, i) => (i ? s + Math.hypot(a[0] - p[i - 1][0], a[1] - p[i - 1][1]) : 0), 0)
function drawPoly(g, poly, d, sw = 4, col = '#1B2A4A') {
  const e = seg(poly, d); const pts = poly.slice(0, e[2] + 1).concat([[e[0], e[1]]])
  DR.el('polyline', { points: pts.map((p) => p.join(',')).join(' '), fill: 'none', stroke: col, 'stroke-width': sw, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' }, g)
}
const dot = (g, x, y, r = 11) => { DR.el('circle', { cx: x, cy: y, r: r + 4, fill: '#fff' }, g); DR.el('circle', { cx: x, cy: y, r, fill: '#FF4E45' }, g) }

// финал (тёмный)
const darkEl = document.createElement('div'); darkEl.id = 'dark'; darkEl.className = 'abs cta'; darkEl.style.cssText = 'left:0;top:0;width:1080px;height:1920px;visibility:hidden;background:#1B2A4A'
const dsvg = DR.el('svg', { class: 'world', width: 1080, height: 1920 }); darkEl.appendChild(dsvg)
$('stage').appendChild(darkEl); $('stage').appendChild(capsEl)
const mtn = DR.mountains(dsvg, 1790, 0)
const rings = [0, 1].map(() => DR.el('rect', { fill: 'none', stroke: '#FF4E45', 'stroke-width': 4, opacity: 0 }, dsvg))
const edge = DR.el('svg', { width: 1080, height: 260, style: 'position:absolute;left:0;top:-259px' }, darkEl)
DR.el('polygon', { points: '0,260 0,150 130,60 260,140 400,20 560,130 720,40 880,150 1000,70 1080,130 1080,260', fill: '#1B2A4A' }, edge)
function dk(html, css, a, anim = 'pop') { const e = document.createElement('div'); e.className = 'abs'; e.style.cssText = css + ';opacity:0'; e.innerHTML = html; darkEl.appendChild(e); items.push({ e, a, b: 0, anim, din: 0.5, dout: 0.3, dark: true }); return e }
dk(`<div class="eyebrow">РАЗБОР ПРОСТОЯ</div>`, 'left:80px;top:250px', L[8][0] - 0.4, 'rise')
dk(`<div class="ttl" style="color:#fff;font-size:104px">Простой<br>твоих сеялок</div><div class="bar" style="margin-top:30px"></div>`, 'left:80px;top:320px', L[8][0] - 0.3, 'rise')
const btn = dk(`<div class="btn" style="display:inline-block">Пиши «ПРОСТОЙ»</div>`, 'left:80px;top:690px', L[8][0] - 0.2)
dk(`<div style="font-weight:700;font-size:54px;color:#fff">WhatsApp <span style="color:var(--coral2)">+0 000 000 00 00</span></div>`, 'left:80px;top:880px', L[8][0], 'rise')
;[['ваши сеялки', L[8][0] + 0.2], ['прошлый сезон', L[8][0] + 0.4], ['часы и гектары', L[8][0] + 0.6]].forEach(([t, a], k) => dk(`<div style="display:flex;gap:24px;align-items:center;font-weight:800;font-size:60px;color:#fff"><span style="color:var(--coral);font-size:76px;line-height:.8">+</span><span>${t}</span></div>`, `left:80px;top:${985 + k * 92}px`, a, 'rise'))
dk(`<div style="border:3px solid #fff;border-radius:22px;padding:14px 28px 18px;font-weight:700;font-size:38px;color:#fff;display:inline-block;line-height:1.2">отправь инженеру, который<br>готовит технику к посевной</div>`, 'left:80px;top:1290px', L[8][0] + 0.8, 'pop')
dk(`<div style="font-weight:800;font-size:64px;color:#fff">BRAND</div><div style="margin-top:12px;font-weight:700;font-size:28px;letter-spacing:.2em;color:#9AA5BD">BY YOUR COMPANY</div>`, 'left:80px;top:1440px', L[8][0] + 0.1, 'rise')
dk(`<div style="font-weight:500;font-size:34px;color:#9AA5BD">example.com</div>`, 'left:80px;top:1580px', L[8][0] + 0.4, 'rise')

// ---- сеялки ----
const ICONT = [[1, 0], [3, 0], [5, 0], [0, 1], [6, 1], [1, 2], [3, 2], [5, 2], [2, 4], [4, 4]].map(([c, r]) => mo.tiles.find((x) => x.c === c && x.r === r))
const ICT0 = A.vprit - 0.1, ICT1 = A.sey4 - 0.3
const ICONOUT = L[3][1] + 0.35
function drawSeeders(t) {
  tractorG.innerHTML = ''
  if (t < L[2][0] + 0.1 || t > L[3][1] + 1.3) {
    for (let k = 0; k < NSD; k++) { const st = qAt(k, t); const g = DR.el('g', {}, tractorG); DR.seeder(g, uOf(st.q), vOf(k), 1, SC) }
  }
  if (t > ICT0 - 0.1 && t < ICONOUT + 0.5) {
    ICONT.forEach((tl, k) => {
      const kk = backOut(P(t, lerp(ICT0, ICT1, k / 9), 0.35)) * (1 - P(t, ICONOUT, 0.4)); if (kk < 0.01) return
      const [cx, cy] = DR.iso(tl.cx, tl.cy), g = DR.el('g', { transform: `translate(${cx} ${cy}) scale(${kk}) translate(${-cx} ${-cy})` }, tractorG)
      DR.seeder(g, tl.u + TW * 0.62, tl.cy, 1, 3.0)
    })
  }
}
function drawTimers(t, sp, s) {
  const k = Math.min(1.5, Math.max(1, s * 1.1)), W = 84 * k, Hh = 52 * k, list = [], placed = []
  const gl = t > 30 ? P(t, H0 - 0.25, 0.25) : 1
  for (let i = 0; i < NSD; i++) {
    const rs = resumeOf(i), a0 = backOut(P(t, STOP[i], 0.3)) * (1 - P(t, rs, 0.5)) * (t > H0 ? 1 - P(t, H0 + 0.2, 0.7) : 1)
    const ok = i === IB ? 1 : (t < 15 ? 1 - P(t, L[1][0] - 0.1, 0.3) : gl)
    const a = a0 * ok; if (a < 0.02) continue
    const st = qAt(i, Math.min(t, rs)), p = sp(uOf(i === IB && t >= B0 ? qAt(i, t).q : st.q) - 20 * SC, vOf(i), 66 * SC); list.push({ x: p[0], y: p[1], a, i })
  }
  list.sort((a, b) => a.x - b.x)
  list.forEach((l) => {
    let r = 0
    for (; r < 5; r++) { const y = l.y - 10 * k - r * (Hh + 12), bx = { x0: l.x - W / 2 - 4, x1: l.x + W / 2 + 4, y0: y - Hh - 4, y1: y + 4 }; if (!placed.some((q) => q.x0 < bx.x1 && q.x1 > bx.x0 && q.y0 < bx.y1 && q.y1 > bx.y0)) { placed.push(bx); break } }
    l.r = Math.min(r, 4)
  })
  list.forEach((l) => {
    const y = l.y - 10 * k - l.r * (Hh + 12), g = DR.el('g', { opacity: l.a, transform: `translate(${l.x} ${y}) scale(${0.75 + 0.25 * l.a})` }, ovG)
    if (l.r > 0) DR.el('line', { x1: 0, y1: 0, x2: 0, y2: l.r * (Hh + 12) + 10 * k - 4, stroke: '#FF4E45', 'stroke-width': 3 }, g)
    DR.el('rect', { x: -W / 2, y: -Hh, width: W, height: Hh, rx: Hh / 2, fill: '#FF4E45' }, g)
    DR.el('polygon', { points: `-9,0 9,0 0,11`, fill: '#FF4E45' }, g)
    const tx = DR.el('text', { x: 0, y: -Hh * 0.27, 'text-anchor': 'middle', fill: '#fff', 'font-family': 'Inter', 'font-weight': 800, 'font-size': 32 * k }, g); tx.textContent = '1 ч'
  })
}

function renderAt(t) {
  const cam = camAt(t), F = [cam[0], cam[1]], s = cam[2], cy = cam[3]
  DR.camera(camG, F, s, cy)
  const sp = (u, v, h = 0) => DR.toScreen(DR.iso(u, v, h), F, s, cy)
  { const ps = Array(NSD).fill(0); for (let k = 0; k < NSD; k++) ps[STRIPE(k)] = clamp(qAt(k, t).sown); hero.f.setSown(ps) }
  const popT = L[3][0] - 0.2
  const nbOut = 1 - P(t, L[3][1] + 0.2, 0.8)
  mo.base.style.opacity = clamp((t - popT) / 0.9) * nbOut
  mo.tiles.forEach((tl) => {
    if (tl.hero) return
    const pin = backOut(P(t, popT + tl.dist * 0.12, 0.5)) * nbOut, k = Math.max(0.001, pin), key = k.toFixed(2)
    if (key !== tl.key) { tl.key = key; const [cx, cy2] = tl.cx2; tl.f.g.setAttribute('transform', k >= 0.999 ? '' : `translate(${cx} ${cy2}) scale(${k}) translate(${-cx} ${-cy2})`); tl.f.g.setAttribute('opacity', clamp(pin * 1.4)) }
  })
  drawSeeders(t)
  ovG.innerHTML = ''
  // таймеры «1 ч»
  if (t < L[2][0] + 0.1 || t > H0 - 0.3) drawTimers(t, sp, s)
  // L1: календарь — заливка 13–23
  for (let d = 13; d <= 23; d++) { const e = $('cal' + d); if (e) { const p = P(t, A.des3 - 0.1 + (d - 13) * 0.085, 0.25); e.style.background = DR.mix('#F6F6F9', '#FF4E45', p); e.style.color = p > 0.5 ? '#fff' : '#1B2A4A' } }
  // стадионы
  for (let i = 0; i < 12; i++) { const e = $('st' + i); if (e) { const p = backOut(P(t, A.dvenadc - 0.5 + i * 0.1, 0.3)); e.style.opacity = clamp(p * 1.4); e.style.transform = `scale(${0.7 + 0.3 * p})` } }
  // L3: иконки сеялок в карточке, провод к мозаике
  for (let i = 0; i < 10; i++) { const e = $('sy' + i); if (e) { const p = backOut(P(t, lerp(ICT0, ICT1, i / 9), 0.3)); e.style.opacity = clamp(p * 1.4); e.style.transform = `scale(${0.7 + 0.3 * p})` } }
  if (t > A.park - 0.1 && t < L[3][1] + 0.1) {
    const a = sp(HU + TW / 2, HV + TD / 2, 0), b = [a[0], 498], pp = [a, b], d = plen(pp) * outC(P(t, A.park - 0.1, 0.9))
    ovG.setAttribute('opacity', 1 - P(t, L[3][1] - 0.05, 0.15)); drawPoly(ovG, pp, Math.max(1, d)); dot(ovG, a[0], a[1], 10); if (d >= plen(pp) - 1) dot(ovG, b[0], b[1], 10)
  } else ovG.setAttribute('opacity', 1)
  // L4: столбики
  { const b1 = $('b1'), v1 = $('v1')
    if (b1) {
      const dd = w('день', A.pochti5), t0 = A.vosem - 0.2, p1 = ease((t - t0) / (dd + 0.15 - t0)), h1 = 440 * 840 / 1008 * p1
      b1.style.height = h1 + 'px'; v1.style.bottom = (124 + h1 + 12) + 'px'; v1.textContent = fmt(840 * p1) + ' га'
    } }
  // L5: график — полоса, клин, +100 га
  if (t > L[5][0] - 0.05 && t < L[5][1] + 0.2) {
    const fadeO = 1 - P(t, L[5][1] + 0.0, 0.2), X0 = 110, XE = 560, Y0 = 470, YH = 92
    const pb = outC(P(t, A.den6 - 0.1, 0.7)), ew = P(t, A.vlez - 0.1, 0.3), pw = outC(P(t, A.vlez + 0.1, 0.8)), pe = outC(P(t, A.sotni - 0.5, 0.7))
    const g = DR.el('g', { opacity: fadeO }, ovG)
    DR.el('rect', { x: X0, y: Y0, width: Math.max(1, (XE - X0) * pb), height: YH, rx: 16, fill: '#A8C944' }, g)
    if (pb > 0.5) { const tx = DR.el('text', { x: X0 + 28, y: Y0 + 62, fill: '#1B2A4A', 'font-family': 'Inter', 'font-weight': 800, 'font-size': 40 }, g); tx.textContent = 'график' }
    if (ew > 0) { DR.el('line', { x1: XE, y1: Y0 - 36, x2: XE, y2: Y0 + YH + 36, stroke: '#1B2A4A', 'stroke-width': 4, 'stroke-dasharray': '10 8', opacity: ew }, g) }
    const wl = 336 * pw
    if (pw > 0.01) {
      DR.el('polygon', { points: `${XE},${Y0} ${XE + wl - 36 * Math.min(1, pw * 2)},${Y0} ${XE + wl},${Y0 + YH / 2} ${XE + wl - 36 * Math.min(1, pw * 2)},${Y0 + YH} ${XE},${Y0 + YH}`, fill: '#FF4E45' }, g)
      if (pw > 0.6) { const tx = DR.el('text', { x: XE + 22, y: Y0 + 63, fill: '#fff', 'font-family': 'Inter', 'font-weight': 800, 'font-size': 52 }, g); tx.textContent = '840 га' }
    }
    if (pe > 0.01) {
      const x1 = XE + 336 - 18, xe = x1 + 58 * pe
      DR.el('polygon', { points: `${x1},${Y0} ${xe - 20},${Y0} ${xe + 18},${Y0 + YH / 2} ${xe - 20},${Y0 + YH} ${x1},${Y0 + YH}`, fill: '#FF6A62', stroke: '#fff', 'stroke-width': 4 }, g)
      const pg = DR.el('g', { transform: `translate(${xe - 52} ${Y0 - 64}) scale(${0.8 + 0.2 * pe})` }, g)
      DR.el('rect', { x: -86, y: -34, width: 172, height: 64, rx: 32, fill: '#1B2A4A' }, pg); const tx = DR.el('text', { x: 0, y: 14, 'text-anchor': 'middle', fill: '#fff', 'font-family': 'Inter', 'font-weight': 800, 'font-size': 38 }, pg); tx.textContent = '+100 га'
    }
  }
  // L6: провода от причин к сводке
  if (t > A.vech + 0.05 && t < L[6][1] + 0.1) {
    const p = outC(P(t, A.vech + 0.05, 0.9))
    ;[215, 540, 865].forEach((x) => { const pp = [[x, 700], [x, 745], [540, 745], [540, 780]]; drawPoly(ovG, pp, Math.max(1, plen(pp) * p)); dot(ovG, x, 700, 9) })
    if (p >= 1) dot(ovG, 540, 780, 9)
  }
  const qm = $('qm'); if (qm) qm.style.transform = `scale(${1 + 0.06 * Math.sin(t * 5)})`
  // предметы
  const dp0 = P(t, L[8][0] - 1.6, 1.9), darkO = 0.5 - 0.5 * Math.cos(Math.PI * dp0)
  for (const it of items) {
    if (it.dark && darkO < 0.5) { it.e.style.opacity = 0; it.e.style.visibility = 'hidden'; continue }
    const pin = P(t, it.a, it.din), pout = it.b ? P(t, it.b, it.dout) : 0
    const o = clamp(pin * 1.6) * (1 - pout)
    if (o < 0.01) { it.e.style.visibility = 'hidden'; it.e.style.opacity = 0; continue }
    it.e.style.visibility = 'visible'; it.e.style.opacity = o
    const e = it.anim === 'pop' ? 0.88 + 0.12 * backOut(pin) : 1, ty = it.anim === 'rise' ? 40 * (1 - outC(pin)) : 0
    it.e.style.transformOrigin = '0 0'; it.e.style.transform = `translateY(${ty + (it.dark ? 7 * Math.sin(t * 1.4 + it.a) : 0)}px) scale(${e})`
  }
  darkEl.style.visibility = darkO > 0.001 ? 'visible' : 'hidden'; darkEl.style.transform = `translateY(${(1 - darkO) * 2200}px)`
  rings.forEach((r, k) => { const p = (((t - (L[8][0] + 0.5)) / 1.8) + k * 0.5) % 1, e = 70 * (p < 0 ? p + 1 : p); r.setAttribute('x', 80 - e); r.setAttribute('y', 690 - e); r.setAttribute('width', 540 + 2 * e); r.setAttribute('height', 126 + 2 * e); r.setAttribute('rx', 22 + e); r.setAttribute('opacity', t > L[8][0] + 0.5 ? 0.55 * (1 - (p < 0 ? p + 1 : p)) : 0) })
  Array.from(mtn.children).forEach((p, i) => p.setAttribute('transform', `translate(${Math.sin(t * 0.8 + i * 1.7) * 55 * (i + 1)} 0)`))
  if (btn) btn.firstElementChild.style.transform = `scale(${1 + 0.05 * Math.sin(Math.max(0, t - (L[8][0] + 0.2)) * 5)})`, btn.firstElementChild.style.transformOrigin = '0 50%'
  gs.forEach((g) => { const on = t >= g.s && t < g.e; g.el.style.visibility = on ? 'visible' : 'hidden'
    if (on) { const k = clamp((t - g.s) / 0.14); g.el.style.opacity = Math.min(k, 1 - P(t, g.e - 0.2, 0.2)); g.el.style.transform = `scale(${0.9 + 0.1 * backOut(k)})`; g.el.classList.toggle('dk', darkO > 0.3); g.el.style.top = darkO > 0.3 ? '1690px' : '1500px'; Array.from(g.el.querySelectorAll('.w')).forEach((ws, i) => { ws.style.color = t >= g[i].start ? (darkO > 0.3 ? '#FF4E45' : '#FF6A62') : '' }) } })
}
document.fonts.load('800 100px Inter').then(() => document.fonts.load('500 40px Inter')).then(() => { const q = new URLSearchParams(location.search).get('t'); renderAt(q ? +q : window.__lastT ?? 0); window.__sceneReady() })
window.addEventListener('hf-seek', (e) => renderAt(e.detail.time))
