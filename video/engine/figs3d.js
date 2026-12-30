// Пространственные чертежи для роликов стереометрии. Новый файл рядом с figs.js, движок не меняет.
// Подключается в <head> (до inline-скриптов сцен и до stage.js):
//   <script src="../../engine/figs3d.js"></script>
// В сцене:
//   <div id="f1"></div>
//   <script>Fig3D('#f1', {w: 700, h: 600}, f => {
//     f.cube('ABCDA₁B₁C₁D₁', 4, {at: '0+0.3'});          // куб, невидимые рёбра — пунктиром, сами
//     f.seg('A', 'B', {color: 'blue', w: 9, at: '1:пересекающиеся'});
//     f.right('B', 'A', 'B₁', {at: '4'});                // значок прямого угла в вершине B
//   });</script>
//
// Координаты: x — вправо, y — вглубь, z — вверх. Единицы любые: чертёж сам вписывается в w×h (отступ pad).
// Вид: {view: 'oblique', k: 0.5, a: 40} — фронтальная (кабинетная) проекция, как в учебнике (по умолчанию);
//      {view: 'ortho', az: 25, el: 20} — ортогональная с поворотом и наклоном камеры, градусы.
// Опции почти у всех примитивов: at (метка data-at), fx (тип появления), color (ink|blue|green|red|orange|muted|#hex),
// w (толщина), dash (true — пунктир), label/lpos (подпись и её сторона: n ne e se s sw w nw или [dx, dy]).
// Сплошные линии появляются «рисованием» (draw), пунктирные и заливки — проявлением (fade): CSS движка
// у draw перебивает stroke-dasharray, поэтому пунктир с draw не рисуется.
//
// Примитивы (имена точек — строки, координаты — [x, y, z]; везде, где ждут точку, можно и то и другое):
//   f.pt(name, [x,y,z])                         объявить точку (без отрисовки)
//   f.point(name, opts)                         точка-кружок с подписью (label по умолчанию = name; label:'' — без)
//   f.seg(a, b, opts)                           отрезок; opts.ext = [t0, t1] — продлить за концы (доли длины); arrow — стрелка на конце
//   f.plane([p1,p2,p3,p4], opts)                многоугольник-плоскость: заливка fill (по умолчанию голубая), label 'α' у 1-й вершины
//                                               under: true — нарисовать под всем, что уже добавлено (заливка грани куба)
//   f.para(o, u, v, opts)                       параллелограмм o, o+u, o+u+v, o+v (вектора u, v)
//   f.axes(o, len, opts)                        оси Ox, Oy, Oz из точки o: len — число или [lx, ly, lz]; neg — [nx, ny, nz] продлить в минус; names
//   f.poly(faces, opts)                         выпуклый многогранник: faces — ['ABCD', 'A₁B₁C₁D₁', …] или массивы имён;
//                                               рёбра на задних гранях пунктиром; opts.labels — подписать вершины
//   f.cube(names, a, opts) / f.box(names, [a,b,c], opts)   ABCD — низ (A спереди слева, B спереди справа), A₁B₁C₁D₁ — верх
//   f.pyramid(baseNames, apex, basePts, apexPt, opts)       пирамида: основание и вершина
//   f.right(v, a, b, opts)                      значок прямого угла в v между лучами va и vb (size, px)
//   f.angle(v, a, b, opts)                      дуга угла в v (r, px; opts.fill — закрасить сектор)
//   f.text(p, text, opts)                       подпись в точке (dx, dy — сдвиг в px; size)
//   f.raw(fn)                                   своё: fn(P) → строка SVG, P([x,y,z]) → [px, py]
// Тела вращения (ось по z; c — центр нижнего основания; opts.fill — заливка, opts.names — объявить точки-центры):
//   f.circle(c, r, opts)                        горизонтальная окружность; back: true — дальняя половина пунктиром; fill — диск
//   f.cylinder(c, R, h, opts)                   names: ['O', 'O₁']; → {bottom, top, sil: [t1, t2] — углы образующих-контуров, рад}
//   f.cone(c, R, h, opts)                       h < 0 — вершиной вниз; names: ['O', 'S']; → {base, apex, sil}
//   f.sphere(c, R, opts)                        контур + экватор (equator: false — без); names: ['O']
//   f.onCircle(c, r, deg) → [x,y,z]             точка окружности: 0° — вправо, −90° — к зрителю (в кабинетной проекции)
// Вспомогательные: f.P(name) → [x,y,z], f.mid(a,b), f.lerp(a,b,t), f.add(a,v), f.sub(a,b), f.foot(p) (на z=0),
// f.toPx(vec) → {dx, dy} — сдвиг в пикселях (только внутри f.raw: масштаб известен после build).
// Горизонтальные плоскости в кабинетной проекции сжаты по глубине вдвое и больше: берите v по y в 1,5–2 раза длиннее u.
(() => {
  const NS = 'http://www.w3.org/2000/svg';
  const COL = { ink: '#171819', blue: '#1219F3', green: '#007c49', red: '#ef2c2c', orange: '#e8890c', muted: '#6c7077' };
  const col = c => COL[c] || c || COL.ink;
  const DIRS = { n: [0, -1], ne: [0.75, -0.75], e: [1, 0], se: [0.75, 0.75], s: [0, 1], sw: [-0.75, 0.75], w: [-1, 0], nw: [-0.75, -0.75] };
  const add = (a, b) => a.map((x, i) => x + b[i]), sub = (a, b) => a.map((x, i) => x - b[i]);
  const mul = (a, k) => a.map(x => x * k), dot = (a, b) => a.reduce((s, x, i) => s + x * b[i], 0);
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const norm = a => mul(a, 1 / (Math.hypot(...a) || 1));
  const f1 = x => x.toFixed(1);
  const names = s => Array.isArray(s) ? s : s.match(/[A-Za-zА-Яа-я][₀-₉0-9'′]*/g);

  function Fig3D(sel, opt, build) {
    const el = typeof sel === 'string' ? document.querySelector(sel) : sel;
    const o = Object.assign({ w: 700, h: 600, pad: 50, view: 'oblique', k: 0.5, a: 40, az: 25, el: 20 }, opt || {});
    // базис проекции: экранные оси ex, ey и направление на зрителя wv
    let ex, ey, wv;
    if (o.view === 'ortho') {
      const az = o.az * Math.PI / 180, el_ = o.el * Math.PI / 180;
      wv = [Math.cos(el_) * Math.sin(az), -Math.cos(el_) * Math.cos(az), Math.sin(el_)];
      ex = [Math.cos(az), Math.sin(az), 0];
      ey = cross(wv, ex);
    } else {
      const a = o.a * Math.PI / 180;
      ex = [1, o.k * Math.cos(a), 0]; ey = [0, o.k * Math.sin(a), 1];
      wv = norm([o.k * Math.cos(a), -1, o.k * Math.sin(a)]);
    }
    const raw = p => [dot(p, ex), -dot(p, ey)];
    const pts = {}, items = [], extent = [];
    const P = p => typeof p === 'string' ? (pts[p] || (() => { throw new Error('Fig3D: нет точки ' + p); })()) : p;
    const reach = (...ps) => ps.forEach(p => extent.push(P(p)));
    const attrs = (op, fx) => (op.at !== undefined ? ` data-at="${op.at}" data-fx="${op.fx || fx}"` : '') + (op.attrs ? ' ' + op.attrs : '');
    let S = 1, OX = 0, OY = 0;
    const px = p => { const [x, y] = raw(P(p)); return [OX + S * x, OY + S * y]; };
    const center = () => { const c = extent.reduce((s, p) => add(s, p), [0, 0, 0]); return mul(c, 1 / (extent.length || 1)); };
    const labelSvg = (x, y, text, op, color) => {
      const size = op.size || 40;
      return `<text x="${f1(x)}" y="${f1(y)}" fill="${color}" text-anchor="middle" dominant-baseline="middle" ` +
        `style="font-family:var(--font-serif);font-style:italic;font-size:${size}px;paint-order:stroke;stroke:#fff;stroke-width:9px;stroke-linejoin:round"` +
        `${attrs(op, 'fade')}>${text}</text>`;
    };
    // сторона подписи: явная lpos или «от центра чертежа»
    const offset = (p, lpos, dist) => {
      if (Array.isArray(lpos)) return lpos;
      if (lpos && DIRS[lpos]) return mul(DIRS[lpos], dist);
      const [x, y] = px(p), [cx, cy] = px(center());
      const d = norm([x - cx, y - cy, 0]);
      return [d[0] * dist, d[1] * dist];
    };

    // окружности тел вращения: горизонтальная окружность, видимые дуги — линией, невидимые — пунктиром
    const TS = Array.from({ length: 120 }, (_, i) => 2 * Math.PI * i / 120);
    const circ = (c, r, t) => add(P(c), [r * Math.cos(t), r * Math.sin(t), 0]);
    const runs = vis => {
      const n = vis.length, s = vis.findIndex((v, i) => v !== vis[(i + n - 1) % n]);
      if (s < 0) return [{ v: vis[0], idx: [...Array(n + 1).keys()].map(i => i % n) }];
      const out = []; let cur = { v: vis[s], idx: [s] };
      for (let k = 1; k <= n; k++) {
        const i = (s + k) % n; cur.idx.push(i);
        if (vis[i] !== cur.v) { out.push(cur); cur = { v: vis[i], idx: [i] }; }
      }
      return out;
    };
    const ring = (c, r, visFn, op) => {
      reach(...TS.filter((_, i) => i % 10 === 0).map(t => circ(c, r, t)));
      items.push(() => runs(TS.map(visFn)).map(R => {
        const d = 'M' + R.idx.map(i => px(circ(c, r, TS[i])).map(f1).join(' ')).join(' L'), cl = col(op.color);
        if (R.v) return `<path d="${d}" pathLength="1" fill="none" stroke="${cl}" stroke-width="${op.w || 5}" stroke-linecap="round" stroke-linejoin="round"${attrs(op, 'draw')}/>`;
        if (op.hidden === false) return '';
        return `<path d="${d}" fill="none" stroke="${cl}" stroke-width="3" stroke-dasharray="14 10"${attrs(op, 'fade')}/>`;
      }).join(''));
    };
    const fillAttrs = op => `fill="${col(op.fill === true ? (op.color || 'blue') : op.fill)}" fill-opacity="${op.fillOpacity || 0.08}" stroke="none"`;
    const disk = (c, r, op) => items.push(() =>
      `<path d="M${TS.map(t => px(circ(c, r, t)).map(f1).join(' ')).join(' L')} Z" ${fillAttrs(op)}${attrs(op, 'fade')}/>`);
    const hull = (ps, op) => items.push(() => {   // выпуклая оболочка проекции — заливка тела
      const q = ps.map(px).sort((a, b) => a[0] - b[0] || a[1] - b[1]);
      const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
      const half = arr => { const h = []; arr.forEach(p => { while (h.length > 1 && cr(h[h.length - 2], h[h.length - 1], p) <= 0) h.pop(); h.push(p); }); h.pop(); return h; };
      const hl = half(q).concat(half(q.slice().reverse()));
      return `<path d="M${hl.map(p => p.map(f1).join(' ')).join(' L')} Z" ${fillAttrs(op)}${attrs(op, 'fade')}/>`;
    });

    const f = {
      P, add, sub, mid: (a, b) => mul(add(P(a), P(b)), 0.5), lerp: (a, b, t) => add(P(a), mul(sub(P(b), P(a)), t)),
      foot: p => [P(p)[0], P(p)[1], 0],
      toPx: v => { const [x, y] = raw(v); return { dx: +(S * x).toFixed(1), dy: +(S * y).toFixed(1) }; },
      pt(name, p) { pts[name] = p; return p; },
      point(name, op = {}) {
        reach(name);
        items.push(() => {
          const [x, y] = px(name), c = col(op.color);
          const lab = op.label === undefined ? (typeof name === 'string' ? name : '') : op.label;
          let s = `<circle cx="${f1(x)}" cy="${f1(y)}" r="${op.r || 9}" fill="${c}"${attrs(op, 'pop')}/>`;
          if (lab) { const [dx, dy] = offset(name, op.lpos, op.ldist || 30); s += labelSvg(x + dx, y + dy, lab, op, c); }
          return s;
        });
      },
      seg(a, b, op = {}) {
        let A = P(a), B = P(b);
        if (op.ext) { const d = sub(B, A); A = sub(A, mul(d, op.ext[0])); B = add(B, mul(d, op.ext[1])); }
        reach(A, B);
        items.push(() => {
          const [x1, y1] = px(A), [x2, y2] = px(B), c = col(op.color), w = op.w || (op.dash ? 3 : 5);
          const dash = op.dash ? ` stroke-dasharray="${op.dash === true ? '14 10' : op.dash}"` : '';
          let s = `<path d="M${f1(x1)} ${f1(y1)} L${f1(x2)} ${f1(y2)}"${op.dash ? '' : ' pathLength="1"'} fill="none" stroke="${c}" ` +
            `stroke-width="${w}" stroke-linecap="round"${dash}${op.opacity ? ` stroke-opacity="${op.opacity}"` : ''}${attrs(op, op.dash ? 'fade' : 'draw')}/>`;
          if (op.arrow) {
            const u = norm([x2 - x1, y2 - y1, 0]), L = 8 + w * 3, q = [x2 - u[0] * L, y2 - u[1] * L];
            s += `<path d="M${f1(x2)} ${f1(y2)} L${f1(q[0] - u[1] * L * .5)} ${f1(q[1] + u[0] * L * .5)} L${f1(q[0] + u[1] * L * .5)} ${f1(q[1] - u[0] * L * .5)} Z" fill="${c}"${attrs(op, 'fade')}/>`;
          }
          if (op.label) {
            const t = op.lt === undefined ? 0.5 : op.lt, m = add(A, mul(sub(B, A), t));
            const [mx, my] = px(m), n = norm([-(y2 - y1), x2 - x1, 0]);
            const [dx, dy] = Array.isArray(op.lpos) ? op.lpos : (op.lpos && DIRS[op.lpos]) ? mul(DIRS[op.lpos], 32) : mul(n, op.lside === -1 ? -30 : 30);
            s += labelSvg(mx + dx, my + dy, op.label, op, c);
          }
          return s;
        });
      },
      plane(corners, op = {}) {
        reach(...corners);
        items[op.under ? 'unshift' : 'push'](() => {
          const c = col(op.color || 'blue');
          const d = corners.map((p, i) => (i ? 'L' : 'M') + px(p).map(f1).join(' ')).join(' ') + ' Z';
          let s = `<path d="${d}" fill="${op.fill || c}" fill-opacity="${op.fillOpacity || 0.1}" stroke="${c}" stroke-width="${op.w || 3}" ` +
            `stroke-linejoin="round"${attrs(op, 'fade')}/>`;
          if (op.label) {
            const i = op.li || 0, [x, y] = px(corners[i]), [cx, cy] = px(corners[(i + 2) % corners.length]);
            const d2 = norm([cx - x, cy - y, 0]), k = op.ldist || 46;
            s += labelSvg(x + d2[0] * k, y + d2[1] * k, op.label, Object.assign({ size: 44 }, op), c);
          }
          return s;
        });
      },
      para(o_, u, v, op) { const O = P(o_); f.plane([O, add(O, u), add(add(O, u), v), add(O, v)], op); },
      axes(o_, len, op = {}) {   // оси координат из o: стрелки и подписи x, y, z (тема 4.13)
        const O = P(o_), L = Array.isArray(len) ? len : [len, len, len], neg = op.neg || [0, 0, 0], nm = op.names || ['x', 'y', 'z'];
        [0, 1, 2].forEach(i => {
          const e = [0, 0, 0]; e[i] = 1; const tip = add(O, mul(e, L[i])), c = col(op.color || 'muted');
          f.seg(add(O, mul(e, -neg[i])), tip, { at: op.at, color: op.color || 'muted', w: op.w || 3, arrow: true });
          items.push(() => { const [x1, y1] = px(O), [x2, y2] = px(tip), u = norm([x2 - x1, y2 - y1, 0]), d = op.ldist || 30;
            return labelSvg(x2 + u[0] * d, y2 + u[1] * d, nm[i], op, c); });
        });
      },
      poly(faces, op = {}) {
        const fs = faces.map(names), all = [...new Set(fs.flat())];
        const c = mul(all.map(P).reduce((s, p) => add(s, p), [0, 0, 0]), 1 / all.length);
        const front = fs.map(fc => {
          const [a, b, d] = fc.map(P);
          let n = cross(sub(b, a), sub(d, a));
          if (dot(n, sub(a, c)) < 0) n = mul(n, -1);
          return dot(n, wv) > 1e-9;
        });
        const edges = new Map();
        fs.forEach((fc, i) => fc.forEach((v, j) => {
          const u = fc[(j + 1) % fc.length], key = [v, u].sort().join('|');
          const e = edges.get(key) || { a: v, b: u, vis: false };
          e.vis = e.vis || front[i]; edges.set(key, e);
        }));
        const skip = new Set((op.skip || []).map(s => names(s).sort().join('|')));
        [...edges.entries()].sort((x, y) => x[1].vis - y[1].vis).forEach(([key, e]) => {
          if (skip.has(key)) return;
          f.seg(e.a, e.b, { at: op.at, color: op.color, dash: !e.vis, w: e.vis ? (op.w || 5) : 3 });
        });
        if (op.labels !== false) all.forEach(v => f.point(v, { r: op.r || 0.01, at: op.at, color: op.color, lpos: (op.lpos || {})[v], size: op.size }));
        f._lastHidden = [...edges.values()].filter(e => !e.vis).map(e => e.a + e.b);
        return all;
      },
      box(nm, [a, b, h], op = {}) {
        const [A, B, C, D, A1, B1, C1, D1] = names(nm);
        const o_ = op.origin || [0, 0, 0];
        [[A, 0, 0, 0], [B, a, 0, 0], [C, a, b, 0], [D, 0, b, 0], [A1, 0, 0, h], [B1, a, 0, h], [C1, a, b, h], [D1, 0, b, h]]
          .forEach(([n, x, y, z]) => f.pt(n, add(o_, [x, y, z])));
        return f.poly([[A, B, C, D], [A1, B1, C1, D1], [A, B, B1, A1], [B, C, C1, B1], [C, D, D1, C1], [D, A, A1, D1]], op);
      },
      cube(nm, a, op) { return f.box(nm, [a, a, a], op); },
      pyramid(base, apex, basePts, apexPt, op = {}) {
        const bs = names(base);
        bs.forEach((n, i) => f.pt(n, basePts[i])); f.pt(apex, apexPt);
        return f.poly([bs, ...bs.map((n, i) => [n, bs[(i + 1) % bs.length], apex])], op);
      },
      right(v, a, b, op = {}) {
        items.push(() => {
          const V = P(v), size = (op.size || 26) / S;
          const e1 = norm(sub(P(a), V)), e2 = norm(sub(P(b), V));
          const q = [add(V, mul(e1, size)), add(add(V, mul(e1, size)), mul(e2, size)), add(V, mul(e2, size))].map(px);
          return `<path d="M${q.map(p => p.map(f1).join(' ')).join(' L')}" fill="none" stroke="${col(op.color)}" stroke-width="${op.w || 3.5}"${attrs(op, 'fade')}/>`;
        });
      },
      angle(v, a, b, op = {}) {
        items.push(() => {
          const V = P(v), r = (op.r || 46) / S, e1 = norm(sub(P(a), V)), u2 = norm(sub(P(b), V));
          const th = Math.acos(Math.max(-1, Math.min(1, dot(e1, u2)))), e2 = norm(sub(u2, mul(e1, dot(e1, u2))));
          const arc = [];
          for (let i = 0; i <= 24; i++) { const t = th * i / 24; arc.push(px(add(V, add(mul(e1, r * Math.cos(t)), mul(e2, r * Math.sin(t)))))); }
          const c = col(op.color || 'red'), d = 'M' + arc.map(p => p.map(f1).join(' ')).join(' L');
          let s = '';
          if (op.fill) s += `<path d="M${px(V).map(f1).join(' ')} L${d.slice(1)} Z" fill="${c}" fill-opacity=".18" stroke="none"${attrs(op, 'fade')}/>`;
          s += `<path d="${d}" pathLength="1" fill="none" stroke="${c}" stroke-width="${op.w || 4}"${attrs(op, 'draw')}/>`;
          if (op.label) {
            const m = arc[12], [vx, vy] = px(V), n = norm([m[0] - vx, m[1] - vy, 0]), k = op.ldist || 30;
            s += labelSvg(m[0] + n[0] * k, m[1] + n[1] * k, op.label, Object.assign({ size: 34 }, op), c);
          }
          return s;
        });
      },
      // --- тела вращения (ось вертикальна, добавлено в теме 4.9) ---
      onCircle: (c, r, deg) => circ(c, r, deg * Math.PI / 180),
      circle(c, r, op = {}) {
        const vis = op.vis || (op.back ? t => dot([Math.cos(t), Math.sin(t), 0], wv) >= 0 : () => true);
        if (op.fill) disk(c, r, op);
        ring(c, r, vis, op);
      },
      cylinder(c, R, h, op = {}) {
        const C = P(c), T = add(C, [0, 0, h]);
        if (op.names) { f.pt(op.names[0], C); f.pt(op.names[1], T); }
        const side = t => dot([Math.cos(t), Math.sin(t), 0], wv) > 0, wz = wv[2];
        if (op.fill) hull([...TS.map(t => circ(C, R, t)), ...TS.map(t => circ(T, R, t))], op);
        ring(C, R, t => side(t) || -wz > 0, op);
        ring(T, R, t => side(t) || wz > 0, op);
        const phi = Math.atan2(wv[1], wv[0]), sil = [phi + Math.PI / 2, phi - Math.PI / 2];
        sil.forEach(t => f.seg(circ(C, R, t), circ(T, R, t), { at: op.at, color: op.color, w: op.w }));
        return { bottom: C, top: T, sil };
      },
      cone(c, R, h, op = {}) {   // h < 0 — вершиной вниз
        const C = P(c), A = add(C, [0, 0, h]), sg = Math.sign(h), ah = Math.abs(h);
        if (op.names) { f.pt(op.names[0], C); f.pt(op.names[1], A); }
        const rho = Math.hypot(wv[0], wv[1]), phi = Math.atan2(wv[1], wv[0]);
        const side = t => ah * (Math.cos(t) * wv[0] + Math.sin(t) * wv[1]) + R * sg * wv[2] > 0;
        if (op.fill) hull([...TS.map(t => circ(C, R, t)), A], op);
        ring(C, R, t => side(t) || -sg * wv[2] > 0, op);
        const q = -R * sg * wv[2] / (ah * rho || 1e-9);
        const sil = Math.abs(q) < 1 ? [phi + Math.acos(q), phi - Math.acos(q)] : [];
        sil.forEach(t => f.seg(circ(C, R, t), A, { at: op.at, color: op.color, w: op.w }));
        return { base: C, apex: A, sil };
      },
      sphere(c, R, op = {}) {
        const C = P(c);
        if (op.names) f.pt(op.names[0], C);
        const e1 = norm(Math.hypot(wv[0], wv[1]) > 1e-6 ? cross(wv, [0, 0, 1]) : [1, 0, 0]), e2 = cross(wv, e1);
        const outline = TS.map(t => add(C, add(mul(e1, R * Math.cos(t)), mul(e2, R * Math.sin(t)))));
        reach(...outline);
        if (op.fill) hull(outline, op);
        items.push(() => `<path d="M${outline.concat([outline[0]]).map(p => px(p).map(f1).join(' ')).join(' L')}" pathLength="1" fill="none" ` +
          `stroke="${col(op.color)}" stroke-width="${op.w || 5}" stroke-linejoin="round"${attrs(op, 'draw')}/>`);
        if (op.equator !== false) ring(C, R, t => dot([Math.cos(t), Math.sin(t), 0], wv) >= 0, Object.assign({}, op, { w: op.ew || 3.5 }));
        return { center: C };
      },
      text(p, text, op = {}) {
        items.push(() => { const [x, y] = px(p); return labelSvg(x + (op.dx || 0), y + (op.dy || 0), text, op, col(op.color)); });
      },
      raw(fn) { items.push(() => fn(px)); },
    };
    build(f);
    // вписать чертёж в рамку
    const xy = extent.map(raw), xs = xy.map(p => p[0]), ys = xy.map(p => p[1]);
    const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
    S = o.scale || Math.min((o.w - 2 * o.pad) / ((x1 - x0) || 1), (o.h - 2 * o.pad) / ((y1 - y0) || 1));
    OX = (o.w - S * (x1 + x0)) / 2; OY = (o.h - S * (y1 + y0)) / 2;
    el.innerHTML = `<svg xmlns="${NS}" width="${o.w}" height="${o.h}" viewBox="0 0 ${o.w} ${o.h}" style="flex:none;overflow:visible">` +
      items.map(fn => fn()).join('') + '</svg>';
    el.style.flex = 'none';
    return f;
  }
  window.Fig3D = Fig3D;
})();
