// Готовые фигуры для роликов. Подключается ПЕРЕД stage.js: разворачивает короткие теги в SVG
// с метками data-at на частях, а дальше их анимирует stage.js как обычные элементы.
//
//   <div class="fig-pie" data-n="8" data-fill="3" data-fill-at="1:один" data-out="1" data-out-at="1:взяли"></div>
//       круг на n равных долей; первые fill долей закрашиваются по очереди с метки fill-at;
//       доля out (номер с 1) выезжает наружу в момент out-at. data-size — диаметр, px (по умолчанию 380).
//   <div class="fig-bar" data-n="4" data-fill="1" data-fill-at="2" data-w="640" data-h="96"></div>
//       полоска на n равных частей. data-color="green" — зелёная заливка.
//   <div class="fig-line" data-from="0" data-to="2" data-div="5" data-labels="0,1,2"
//        data-walk="3" data-walk-at="2:отсчитываем" data-point-label="3/5" data-unit-at="1:единицы"></div>
//       координатный луч: засечки через 1/div, подписи в целых; точка «шагает» по засечкам
//       до деления walk (номер засечки от from), подпись точки появляется в конце. unit-at — подсветить [0; 1].
//   <div class="fig-icons" data-n="3" data-icon="choco" data-at="1"></div>
//       ряд значков: choco | person | cube | coin | apple.
(() => {
  const NS = 'http://www.w3.org/2000/svg';
  const C = { primary: '#1219F3', soft: 'rgba(18,25,243,.12)', green: '#007c49', greenSoft: '#C8F8E4', ink: '#171819', muted: '#6c7077', line: '#d5d8de' };
  const svg = (w, h, inner) => `<svg xmlns="${NS}" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" style="overflow: visible">${inner}</svg>`;
  // к метке добавляется сдвиг: «2:слово» + 0.3 → «2:слово+0.3»
  const shift = (cue, dt) => {
    const m = cue.match(/^(.*?)([+-][\d.]+)?$/);
    const base = +(m[2] || 0) + dt;
    return `${m[1]}${base >= 0 ? '+' : ''}${base.toFixed(2)}`;
  };
  const pt = (cx, cy, r, a) => [cx + r * Math.cos(a), cy + r * Math.sin(a)];

  function pie(el) {
    const n = +el.dataset.n, fill = +(el.dataset.fill || 0), size = +(el.dataset.size || 380);
    const r = size / 2 - 8, cx = size / 2, cy = size / 2;
    const out = +(el.dataset.out || 0), green = el.dataset.color === 'green';
    let html = '';
    for (let i = 0; i < n; i++) {
      const a0 = -Math.PI / 2 + (2 * Math.PI * i) / n, a1 = a0 + (2 * Math.PI) / n;
      const [x0, y0] = pt(cx, cy, r, a0), [x1, y1] = pt(cx, cy, r, a1);
      const d = n === 1 ? `M ${cx - r} ${cy} A ${r} ${r} 0 1 1 ${cx + r} ${cy} A ${r} ${r} 0 1 1 ${cx - r} ${cy} Z`
        : `M ${cx} ${cy} L ${x0} ${y0} A ${r} ${r} 0 ${n === 1 ? 1 : 0} 1 ${x1} ${y1} Z`;
      const mid = (a0 + a1) / 2, dx = Math.cos(mid) * size * 0.09, dy = Math.sin(mid) * size * 0.09;
      const isOut = i + 1 === out;
      const nudge = isOut && el.dataset.outAt ? ` data-fx="nudge" data-at="${el.dataset.outAt}" data-dx="${dx}" data-dy="${dy}"` : '';
      html += `<g${nudge}><path d="${d}" fill="#fff" stroke="${C.ink}" stroke-width="3"/>`;
      if (i < fill) {
        const at = el.dataset.fillAt ? ` data-fx="fade" data-at="${shift(el.dataset.fillAt, i * 0.18)}"` : '';
        html += `<path d="${d}" fill="${green ? C.greenSoft : C.primary}" fill-opacity="${green ? 1 : .85}" stroke="${C.ink}" stroke-width="3"${at}/>`;
      } else if (i < fill + +(el.dataset.fill2 || 0)) {
        // вторая группа долей другим цветом: data-fill2="2" data-fill2-at="…"
        const at = el.dataset.fill2At ? ` data-fx="fade" data-at="${shift(el.dataset.fill2At, (i - fill) * 0.18)}"` : '';
        html += `<path d="${d}" fill="#7ad3ae" stroke="${C.ink}" stroke-width="3"${at}/>`;
      }
      html += '</g>';
    }
    el.innerHTML = svg(size, size, html);
  }

  function bar(el) {
    const n = +el.dataset.n, fill = +(el.dataset.fill || 0), w = +(el.dataset.w || 640), h = +(el.dataset.h || 96);
    const green = el.dataset.color === 'green', cw = w / n;
    let html = '';
    for (let i = 0; i < n; i++) {
      html += `<rect x="${i * cw}" y="0" width="${cw}" height="${h}" fill="#fff" stroke="${C.ink}" stroke-width="3"/>`;
      if (i < fill) {
        const at = el.dataset.fillAt ? ` data-fx="fade" data-at="${shift(el.dataset.fillAt, i * 0.18)}"` : '';
        html += `<rect x="${i * cw}" y="0" width="${cw}" height="${h}" fill="${green ? C.greenSoft : C.primary}" fill-opacity="${green ? 1 : .85}" stroke="${C.ink}" stroke-width="3"${at}/>`;
      }
    }
    el.innerHTML = svg(w, h, html);
  }

  function line(el) {
    const from = +(el.dataset.from || 0), to = +el.dataset.to, div = +(el.dataset.div || 1);
    const w = +(el.dataset.w || 1400), pad = 30, y = 70;
    const unit = (w - 2 * pad) / (to - from), X = (v) => pad + (v - from) * unit;
    let html = `<line x1="${pad - 20}" y1="${y}" x2="${w + 10}" y2="${y}" stroke="${C.ink}" stroke-width="4"/>` +
      `<path d="M ${w + 26} ${y} l -18 -10 l 0 20 z" fill="${C.ink}"/>`;
    if (el.dataset.unitAt) {
      html += `<line x1="${X(0)}" y1="${y}" x2="${X(1)}" y2="${y}" stroke="${C.primary}" stroke-width="12" stroke-linecap="round" pathLength="1" data-fx="draw" data-dur="0.8" data-at="${el.dataset.unitAt}"/>`;
    }
    const ticksAt = el.dataset.ticksAt;
    for (let k = 0; k <= (to - from) * div; k++) {
      const v = from + k / div, whole = Math.abs(v - Math.round(v)) < 1e-9;
      const hh = whole ? 22 : 13;
      const at = !whole && ticksAt ? ` data-fx="fade" data-at="${shift(ticksAt, k * 0.06)}"` : '';
      html += `<line x1="${X(v)}" y1="${y - hh}" x2="${X(v)}" y2="${y + hh}" stroke="${C.ink}" stroke-width="${whole ? 4 : 3}"${at}/>`;
    }
    (el.dataset.labels || '').split(',').filter(Boolean).forEach(v => {
      html += `<text x="${X(+v)}" y="${y + 62}" text-anchor="middle" font-family="Source Serif 4, serif" font-size="40" fill="${C.ink}">${v.replace('-', '−')}</text>`;
    });
    // метод интервалов: data-crit="-1:o,3:c" (o — выколота, c — закрашена), data-signs="+,-,+" — знаки на интервалах
    // слева направо (с data-signs-at — по очереди справа налево), data-loops="3" — «петелька» над точкой чётной кратности
    const crit = (el.dataset.crit || '').split(',').filter(Boolean).map(s => { const [v, t] = s.split(':'); return { v: +v, t }; });
    if (crit.length) {
      const signs = (el.dataset.signs || '').split(',').filter(Boolean), cv = crit.map(c => c.v);
      const mids = [(from + cv[0]) / 2, ...cv.slice(1).map((v, i) => (v + cv[i]) / 2), (cv[cv.length - 1] + to) / 2];
      signs.forEach((s, i) => {
        const k = signs.length - 1 - i;
        const at = el.dataset.signsAt ? ` data-fx="pop" data-at="${shift(el.dataset.signsAt, k * 0.5)}"` : '';
        const plus = s.trim() === '+';
        html += `<text x="${X(mids[i])}" y="${y - 30}" text-anchor="middle" font-family="Source Serif 4, serif" font-size="64" font-weight="600" fill="${plus ? C.green : '#ef2c2c'}"${at}>${plus ? '+' : '−'}</text>`;
      });
      (el.dataset.loops || '').split(',').filter(Boolean).forEach(v => {
        const x = X(+v);
        html += `<path d="M ${x - 34} ${y - 8} C ${x - 34} ${y - 60}, ${x + 34} ${y - 60}, ${x + 34} ${y - 8}" fill="none" stroke="${C.primary}" stroke-width="4"/>`;
      });
      crit.forEach(c => {
        html += `<circle cx="${X(c.v)}" cy="${y}" r="14" fill="${c.t === 'c' ? C.primary : '#fff'}" stroke="${C.primary}" stroke-width="5"/>`;
      });
    }
    // промежутки со штриховкой: data-spans="2,inf,o,c;-inf,5,c,o" — концы (число или ±inf), o/c — выколот/закрашен;
    // каждый следующий промежуток штрихуется выше и своим цветом; data-spans-at — по очереди (через 1 с)
    (el.dataset.spans || '').split(';').filter(Boolean).forEach((sp, i) => {
      const [a, b, lc, rc] = sp.split(',').map(s => s.trim());
      const col = [C.primary, C.green, '#e9a23b'][i % 3], hh = 34 + i * 26;
      const xa = a === '-inf' ? pad - 20 : X(+a), xb = b === 'inf' ? w + 10 : X(+b);
      const id = `hatch${Math.random().toString(36).slice(2, 8)}`;
      const at = el.dataset.spansAt ? ` data-fx="fade" data-at="${shift(el.dataset.spansAt, i * 1.0)}"` : '';
      let g = `<pattern id="${id}" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="16" stroke="${col}" stroke-width="4"/></pattern>`;
      g += `<rect x="${xa}" y="${y - hh}" width="${xb - xa}" height="${hh}" fill="url(#${id})" opacity=".55"/>`;
      g += `<line x1="${xa}" y1="${y - hh}" x2="${xb}" y2="${y - hh}" stroke="${col}" stroke-width="4"/>`;
      if (a !== '-inf') g += `<line x1="${xa}" y1="${y}" x2="${xa}" y2="${y - hh}" stroke="${col}" stroke-width="4"/><circle cx="${xa}" cy="${y}" r="13" fill="${lc === 'c' ? col : '#fff'}" stroke="${col}" stroke-width="5"/>`;
      if (b !== 'inf') g += `<line x1="${xb}" y1="${y}" x2="${xb}" y2="${y - hh}" stroke="${col}" stroke-width="4"/><circle cx="${xb}" cy="${y}" r="13" fill="${rc === 'c' ? col : '#fff'}" stroke="${col}" stroke-width="5"/>`;
      html += `<g${at}>${g}</g>`;
    });
    // несколько точек сразу: data-points="1/2,3/4,7/4" (дроби или числа), появляются по очереди с data-points-at;
    // data-ring="6/6" — эту точку обвести
    const frac = (s) => { const [p, q] = s.split('/'); return q ? +p / +q : +p; };
    (el.dataset.points || '').split(',').filter(Boolean).forEach((s, i) => {
      const at = el.dataset.pointsAt ? ` data-fx="pop" data-at="${shift(el.dataset.pointsAt, i * 0.35)}"` : '';
      const ring = s === el.dataset.ring;
      html += `<g${at}><circle cx="${X(frac(s))}" cy="${y}" r="13" fill="${C.primary}"/>` +
        (ring ? `<circle cx="${X(frac(s))}" cy="${y}" r="30" fill="none" stroke="${C.primary}" stroke-width="4"/>` : '') + '</g>';
    });
    // выколотые точки: data-holes="2,-1" (с data-holes-at)
    (el.dataset.holes || '').split(',').filter(Boolean).forEach((s, i) => {
      const at = el.dataset.holesAt ? ` data-fx="pop" data-at="${shift(el.dataset.holesAt, i * 0.35)}"` : '';
      html += `<circle cx="${X(frac(s))}" cy="${y}" r="14" fill="#fff" stroke="${C.primary}" stroke-width="5"${at}/>`;
    });
    // прыжки дугами: data-jumps="0>-3,-3>-8" (откуда>куда), по очереди с data-jumps-at; влево — красным, вправо — зелёным
    (el.dataset.jumps || '').split(',').filter(Boolean).forEach((j, i) => {
      const [a, b] = j.split('>').map(Number);
      const x0 = X(a), x1 = X(b), h = Math.min(110, 30 + Math.abs(x1 - x0) * 0.25), color = b < a ? '#ef2c2c' : C.green;
      const at = el.dataset.jumpsAt ? shift(el.dataset.jumpsAt, i * 1.1) : '0';
      html += `<path d="M ${x0} ${y - 12} Q ${(x0 + x1) / 2} ${y - 12 - 2 * h} ${x1} ${y - 12}" fill="none" stroke="${color}" stroke-width="6" stroke-linecap="round" pathLength="1" data-fx="draw" data-dur="0.8" data-at="${at}"/>` +
        `<circle cx="${x1}" cy="${y}" r="13" fill="${color}" data-fx="pop" data-at="${shift(at, 0.75)}"/>`;
    });
    // подписи точек над прямой: data-tags="-2.5:A;3:B" (через «;» — в подписях бывают десятичные запятые)
    (el.dataset.tags || '').split(';').filter(Boolean).forEach((t) => {
      const [v, name] = t.split(':');
      html += `<text x="${X(frac(v))}" y="${y - 40}" text-anchor="middle" font-family="Source Serif 4, serif" font-style="italic" font-size="40" fill="${C.primary}">${name}</text>`;
    });
    const walk = +(el.dataset.walk || 0);
    if (walk && el.dataset.walkAt) {
      // точка «шагает»: на каждой засечке появляется и гаснет, на последней остаётся
      for (let k = 1; k <= walk; k++) {
        const last = k === walk, cue = shift(el.dataset.walkAt, (k - 1) * 0.45);
        html += `<circle cx="${X(from + k / div)}" cy="${y}" r="${last ? 15 : 11}" fill="${last ? C.primary : 'rgba(18,25,243,.35)'}" data-fx="pop" data-at="${cue}"/>`;
      }
      if (el.dataset.pointLabel) {
        html += `<foreignObject x="${X(from + walk / div) - 70}" y="${y - 150}" width="140" height="110" data-fx="rise" data-at="${shift(el.dataset.walkAt, walk * 0.45)}">` +
          `<div xmlns="http://www.w3.org/1999/xhtml" class="m" style="font-size: 46px; color: ${C.primary}; text-align: center">${el.dataset.pointLabel}</div></foreignObject>`;
      }
    }
    el.innerHTML = svg(w + 40, 150, html);
  }

  const ICONS = {
    choco: `<rect x="2" y="10" width="76" height="52" rx="8" fill="#6b3e26"/><g stroke="#4a2a19" stroke-width="3"><line x1="27" y1="10" x2="27" y2="62"/><line x1="53" y1="10" x2="53" y2="62"/><line x1="2" y1="36" x2="78" y2="36"/></g>`,
    person: `<circle cx="40" cy="18" r="14" fill="${C.primary}"/><path d="M14 72 C 14 44, 66 44, 66 72 Z" fill="${C.primary}"/>`,
    cube: `<rect x="10" y="10" width="60" height="60" rx="10" fill="${C.primary}" fill-opacity=".85"/>`,
    coin: `<circle cx="40" cy="40" r="30" fill="#f2b62f" stroke="#c98d0f" stroke-width="4"/>`,
    bottle: `<rect x="30" y="2" width="20" height="12" rx="3" fill="${C.primary}"/><path d="M32 14 h16 v10 q12 6 12 20 v28 q0 6 -6 6 h-28 q-6 0 -6 -6 v-28 q0 -14 12 -20 z" fill="#e9ecff" stroke="${C.primary}" stroke-width="3"/><rect x="23" y="40" width="34" height="34" rx="4" fill="#ffb347" opacity=".9"/>`,
    apple: `<circle cx="40" cy="44" r="28" fill="#e2483d"/><path d="M40 16 q 6 -10 14 -8" stroke="#3b7d2c" stroke-width="5" fill="none"/>`,
  };
  function icons(el) {
    const n = +el.dataset.n, icon = ICONS[el.dataset.icon || 'cube'], gap = 24, s = +(el.dataset.size || 80);
    let html = '';
    for (let i = 0; i < n; i++) {
      const at = el.dataset.at ? ` data-fx="pop" data-at="${shift(el.dataset.at, i * 0.12)}"` : '';
      html += `<g transform="translate(${i * (s + gap)} 0) scale(${s / 80})"><g${at}>${icon}</g></g>`;
    }
    el.removeAttribute('data-at');
    el.innerHTML = svg(n * (s + gap) - gap, s, html);
  }

  // координатная плоскость:
  //   <div class="fig-plot" data-x="-5,5" data-y="-4,6" data-w="800" data-h="640" data-labels="1"
  //        data-fns="x*x+3; 1/x|green" data-fns-at="1;2:гипербола"
  //        data-pts="3,2,A; -4,-1,B" data-pts-at="2" data-proj="x|-4,5; y|3,6" data-proj-at="3"
  //        data-vlines="3" data-hlines="0"></div>
  //   fns — выражения JS от x через «;», после «|» цвет (green/red/orange); рисуются линией (draw);
  //   pts — точки «x,y,подпись» с пунктиром до осей; proj — «тень» на ось x или y (отрезок [a; b], o — выколото)
  function plot(el) {
    const [x0, x1] = (el.dataset.x || '-5,5').split(',').map(Number), [y0, y1] = (el.dataset.y || '-5,5').split(',').map(Number);
    const w = +(el.dataset.w || 800), h = +(el.dataset.h || 640);
    const X = (v) => (v - x0) / (x1 - x0) * w, Y = (v) => h - (v - y0) / (y1 - y0) * h;
    const col = { green: C.green, red: '#ef2c2c', orange: '#e9a23b' };
    let html = '';
    // сетка
    for (let v = Math.ceil(x0); v <= x1; v++) html += `<line x1="${X(v)}" y1="0" x2="${X(v)}" y2="${h}" stroke="${C.line}" stroke-width="1.5"/>`;
    for (let v = Math.ceil(y0); v <= y1; v++) html += `<line x1="0" y1="${Y(v)}" x2="${w}" y2="${Y(v)}" stroke="${C.line}" stroke-width="1.5"/>`;
    // оси
    html += `<line x1="0" y1="${Y(0)}" x2="${w + 10}" y2="${Y(0)}" stroke="${C.ink}" stroke-width="4"/><path d="M ${w + 26} ${Y(0)} l -18 -10 l 0 20 z" fill="${C.ink}"/>`;
    html += `<line x1="${X(0)}" y1="${h}" x2="${X(0)}" y2="-10" stroke="${C.ink}" stroke-width="4"/><path d="M ${X(0)} -26 l -10 18 l 20 0 z" fill="${C.ink}"/>`;
    html += `<text x="${w + 20}" y="${Y(0) + 46}" font-family="Source Serif 4, serif" font-style="italic" font-size="40" fill="${C.ink}">x</text>`;
    html += `<text x="${X(0) + 18}" y="-6" font-family="Source Serif 4, serif" font-style="italic" font-size="40" fill="${C.ink}">y</text>`;
    html += `<text x="${X(0) - 30}" y="${Y(0) + 38}" font-family="Source Serif 4, serif" font-size="32" fill="${C.ink}">0</text>`;
    if (el.dataset.labels) {
      html += `<text x="${X(1)}" y="${Y(0) + 38}" text-anchor="middle" font-family="Source Serif 4, serif" font-size="32" fill="${C.ink}">1</text>`;
      html += `<text x="${X(0) - 26}" y="${Y(1) + 10}" font-family="Source Serif 4, serif" font-size="32" fill="${C.ink}">1</text>`;
    }
    const cues = (s) => (s || '').split(';').map(t => t.trim());
    // графики
    const fnCues = cues(el.dataset.fnsAt);
    (el.dataset.fns || '').split(';').filter(s => s.trim()).forEach((s, i) => {
      const [expr, c] = s.split('|').map(t => t.trim());
      const f = new Function('x', `with (Math) { return ${expr}; }`);
      const segs = []; let cur = [];
      const N = 600;
      for (let k = 0; k <= N; k++) {
        const x = x0 + (x1 - x0) * k / N; let yv;
        try { yv = f(x); } catch (e) { yv = NaN; }
        const ok = isFinite(yv) && yv > y0 - (y1 - y0) && yv < y1 + (y1 - y0);
        if (ok) cur.push(`${X(x).toFixed(1)} ${Y(yv).toFixed(1)}`);
        if ((!ok || (cur.length > 1 && Math.abs(yv - f(x - (x1 - x0) / N)) > (y1 - y0))) && cur.length) { if (cur.length > 1) segs.push(cur); cur = ok ? [cur.pop()] : []; }
      }
      if (cur.length > 1) segs.push(cur);
      const at = fnCues[i] ? ` data-at="${fnCues[i]}"` : '';
      html += `<g clip-path="url(#clip${el.__id})">` + segs.map(sg => `<path d="M ${sg.join(' L ')}" fill="none" stroke="${col[c] || C.primary}" stroke-width="6" stroke-linejoin="round"${at ? ' pathLength="1" data-fx="draw" data-dur="1.2"' + at : ''}/>`).join('') + '</g>';
    });
    // вертикальные / горизонтальные пунктиры (асимптоты, уровни)
    (el.dataset.vlines || '').split(';').filter(Boolean).forEach(v => { html += `<line x1="${X(+v)}" y1="0" x2="${X(+v)}" y2="${h}" stroke="#ef2c2c" stroke-width="3" stroke-dasharray="12 10"/>`; });
    (el.dataset.hlines || '').split(';').filter(Boolean).forEach(v => { html += `<line x1="0" y1="${Y(+v)}" x2="${w}" y2="${Y(+v)}" stroke="#ef2c2c" stroke-width="3" stroke-dasharray="12 10"/>`; });
    // тени на оси
    const projCues = cues(el.dataset.projAt);
    (el.dataset.proj || '').split(';').filter(s => s.trim()).forEach((s, i) => {
      const [ax, rng] = s.trim().split('|');
      const [a, b] = rng.split(',');
      const at = projCues[i] ? ` data-fx="fade" data-at="${projCues[i]}"` : '';
      const va = a === '-inf' ? (ax === 'x' ? x0 : y0) : parseFloat(a), vb = b === 'inf' ? (ax === 'x' ? x1 : y1) : parseFloat(b);
      const open = (t) => t.endsWith('o');
      if (ax === 'x') html += `<g${at}><line x1="${X(va)}" y1="${Y(0)}" x2="${X(vb)}" y2="${Y(0)}" stroke="#e9a23b" stroke-width="14" stroke-linecap="round" opacity=".85"/>` +
        (a !== '-inf' ? `<circle cx="${X(va)}" cy="${Y(0)}" r="12" fill="${open(a) ? '#fff' : '#e9a23b'}" stroke="#e9a23b" stroke-width="5"/>` : '') +
        (b !== 'inf' ? `<circle cx="${X(vb)}" cy="${Y(0)}" r="12" fill="${open(b) ? '#fff' : '#e9a23b'}" stroke="#e9a23b" stroke-width="5"/>` : '') + '</g>';
      else html += `<g${at}><line x1="${X(0)}" y1="${Y(va)}" x2="${X(0)}" y2="${Y(vb)}" stroke="#e9a23b" stroke-width="14" stroke-linecap="round" opacity=".85"/>` +
        (a !== '-inf' ? `<circle cx="${X(0)}" cy="${Y(va)}" r="12" fill="${open(a) ? '#fff' : '#e9a23b'}" stroke="#e9a23b" stroke-width="5"/>` : '') +
        (b !== 'inf' ? `<circle cx="${X(0)}" cy="${Y(vb)}" r="12" fill="${open(b) ? '#fff' : '#e9a23b'}" stroke="#e9a23b" stroke-width="5"/>` : '') + '</g>';
    });
    // точки
    const ptCues = cues(el.dataset.ptsAt);
    (el.dataset.pts || '').split(';').filter(s => s.trim()).forEach((s, i) => {
      const [px, py, name] = s.split(',').map(t => t.trim());
      const cx = X(+px), cy = Y(+py), at = (ptCues[i] || ptCues[0]) ? ` data-at="${ptCues[i] || shift(ptCues[0], i * 0.8)}"` : '';
      html += `<g${at}><line x1="${cx}" y1="${cy}" x2="${cx}" y2="${Y(0)}" stroke="${C.primary}" stroke-width="3" stroke-dasharray="8 8"/>` +
        `<line x1="${cx}" y1="${cy}" x2="${X(0)}" y2="${cy}" stroke="${C.primary}" stroke-width="3" stroke-dasharray="8 8"/>` +
        `<circle cx="${cx}" cy="${cy}" r="13" fill="${C.primary}"/>` +
        (name ? `<text x="${cx + 18}" y="${cy - 16}" font-family="Source Serif 4, serif" font-style="italic" font-size="42" fill="${C.primary}">${name}</text>` : '') + '</g>';
    });
    html = `<defs><clipPath id="clip${el.__id}"><rect x="0" y="0" width="${w}" height="${h}"/></clipPath></defs>` + html;
    el.innerHTML = svg(w + 40, h, html);
  }
  let plotId = 0;
  document.querySelectorAll('.fig-plot').forEach(el => { el.__id = ++plotId; plot(el); });

  document.querySelectorAll('.fig-pie').forEach(pie);
  document.querySelectorAll('.fig-bar').forEach(bar);
  document.querySelectorAll('.fig-line').forEach(line);
  document.querySelectorAll('.fig-icons').forEach(icons);
})();
