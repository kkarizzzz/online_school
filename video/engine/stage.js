// Движок роликов теории. Ролик — это набор <section class="scene"> внутри #stage.
// Озвучка пишется прямо в сцене: <p class="say" data-sub="текст для субтитров">текст для голоса</p>.
// Тайминг не задаётся в секундах, он привязан к фразам:
//   data-at="0"         — начало сцены
//   data-at="2"         — начало 2-й фразы сцены
//   data-at="2+0.6"     — через 0,6 с после начала 2-й фразы
//   data-at="2~0.5"     — середина 2-й фразы
//   data-at="2:восьми"  — момент, когда в 2-й фразе звучит «восьми» (оценка по длине текста)
// Те же метки используются и в других атрибутах:
//   data-hl      — подсветка маркером (.hl) или зачёркивание (.strike), с «пульсом»
//   data-circle  — обвести элемент «от руки» (data-circle-color="red" — красным)
//   data-focus   — камера наезжает на элемент; держит до data-focus-end или до начала следующей фразы
//                  (data-zoom — свой масштаб)
//   data-fx      — тип появления: rise | card | pop | write | words | left | right | blur | ghost | draw | fade | nudge
//                  (fade — только прозрачность; nudge — виден сразу, по метке сдвигается на data-dx/data-dy)
//                  (draw — SVG-линии с pathLength="1" прорисовываются за data-dur секунд, по умолчанию 1,2)
//                  (по умолчанию выбирается по классу: .h → words, .step → write, .chip/.answer → pop, .card → card)
// У сцены: data-trans — переход в эту сцену: wipe (шторка, по умолчанию) | fade | iris (раскрытие кругом,
//   data-origin="x% y%") | zoom (наезд с размытием) | slide (новая сцена выталкивает старую);
//   data-tail / data-min — паузы, data-poster — кадр для обложки.
//   data-shine — по карточке один раз пробегает блик (метка как у data-at).
// Реальные длительности фраз (из TTS) build.py передаёт через __setVoice; в превью они оцениваются по длине текста.
(() => {
  // GAP — пауза между фразами, Q_GAP — после вопроса (дать ученику подумать)
  const GAP = 0.65, Q_GAP = 1.2, LEAD = 0.6, TAIL = 0.9, LAST_TAIL = 2.5, CPS = 14;
  const gapAfter = (text) => (/[?？]\s*$/.test(text) ? Q_GAP : GAP);
  const WIPE = 0.7, CAM = 0.9, TR = 0.9;
  const FX_TRANS = ['iris', 'zoom', 'slide'];   // переходы, при которых старая сцена ещё видна под новой

  const stage = document.getElementById('stage');
  // верхней плашки (бренд и счётчик сцен) нет — кадр целиком отдан содержанию
  stage.insertAdjacentHTML('afterbegin',
    '<div class="dots" id="dots"></div><div class="blob" id="blob"></div><div class="noise"></div>');
  stage.insertAdjacentHTML('beforeend', '<div class="progress"></div><div class="wipe" id="wipe"><span></span></div>');

  // --- мини-разметка формул: log_{a}b, x^{k}, \frac{p}{q}; одиночные латинские буквы — курсивом
  function tex(s) {
    let out = '', i = 0;
    const grp = () => {
      while (s[i] === ' ') i++;
      if (s[i] !== '{') return s[i++] || '';
      let d = 0, st = ++i;
      for (; i < s.length; i++) {
        if (s[i] === '{') d++;
        else if (s[i] === '}') { if (d === 0) break; d--; }
      }
      return s.slice(st, i++);
    };
    while (i < s.length) {
      const c = s[i];
      if (s.startsWith('\\frac', i)) { i += 5; const a = grp(), b = grp(); out += `<span class="fr"><span>${tex(a)}</span><span>${tex(b)}</span></span>`; }
      else if (s.startsWith('\\sqrt', i)) { i += 5; out += `<span class="sq"><svg viewBox="0 0 10 20" preserveAspectRatio="none"><path d="M0.3 12.5 L3 11 L6.2 19.4 L10 0.5"/></svg><span>${tex(grp())}</span></span>`; }
      else if (c === '_') { i++; out += `<sub>${tex(grp())}</sub>`; }
      else if (c === '^') { i++; out += `<sup>${tex(grp())}</sup>`; }
      else if (c === '<') { const j = s.indexOf('>', i); out += s.slice(i, j + 1); i = j + 1; }
      else if (c === '&') { const j = s.indexOf(';', i); out += s.slice(i, j + 1); i = j + 1; }
      else if (/[a-z]/.test(c)) {
        let j = i; while (j < s.length && /[a-z]/.test(s[j])) j++;
        const w = s.slice(i, j); out += (w === 'log' || w === 'ln') ? w : w.replace(/./g, ch => `<i>${ch}</i>`); i = j;
      }
      else { out += c; i++; }
    }
    return out;
  }
  document.querySelectorAll('.m').forEach(el => { el.innerHTML = tex(el.innerHTML); });

  // --- эффекты появления
  const fxOf = (el) => el.dataset.fx || (
    el.classList.contains('h') ? 'words' :
    el.classList.contains('step') ? 'write' :
    el.classList.contains('chip') || el.classList.contains('answer') ? 'pop' :
    el.classList.contains('ghost') ? 'ghost' :
    el.classList.contains('card') ? 'card' : 'rise');

  function splitWords(el) {
    [...el.childNodes].forEach(n => {
      if (n.nodeType === 3) {
        const frag = document.createDocumentFragment();
        n.textContent.split(/(\s+)/).forEach(part => {
          if (!part) return;
          if (/^\s+$/.test(part)) frag.append(part);
          else frag.append(Object.assign(document.createElement('span'), { className: 'w', textContent: part }));
        });
        n.replaceWith(frag);
      } else if (n.nodeType === 1 && n.tagName !== 'BR') splitWords(n);
    });
  }

  const CIRCLE = 'M 52 5 C 84 4, 98 28, 97 51 C 96 77, 72 96, 47 95 C 19 94, 3 74, 4 49 C 5 23, 27 7, 58 8';
  document.querySelectorAll('[data-circle]').forEach(el => {
    if (getComputedStyle(el).position === 'static') el.style.position = 'relative';
    if (getComputedStyle(el).display === 'inline') el.style.display = 'inline-block';
    const color = el.dataset.circleColor === 'red' ? 'var(--dark-red)' : 'var(--primary)';
    el.insertAdjacentHTML('beforeend',
      `<svg class="circ" viewBox="0 0 100 100" preserveAspectRatio="none"><path d="${CIRCLE}" pathLength="1" style="stroke:${color}"/></svg>`);
  });
  // размер овала — по реальной рамке элемента (после загрузки шрифтов, из layout)
  function sizeCircles() {
    document.querySelectorAll('.circ').forEach(svg => {
      const host = svg.parentElement, r = host.getBoundingClientRect(), fs = parseFloat(getComputedStyle(host).fontSize);
      let w = r.width / kScale, h = r.height / kScale, top = 0;
      if (h < fs * 0.5) { h = fs * 1.0; top = -fs * 0.62; }   // символ в sup/sub: высота строки нулевая
      const ew = Math.max(w * 1.25, h * 1.05) + 24, eh = h * 1.3 + 20;
      Object.assign(svg.style, { left: `${(w - ew) / 2}px`, top: `${top + (h - eh) / 2}px`, width: `${ew}px`, height: `${eh}px` });
    });
  }

  // --- фразы озвучки и анимируемые элементы
  const scenes = [...document.querySelectorAll('.scene')];
  const clean = (s) => s.replace(/\s+/g, ' ').trim();
  const beats = scenes.map(s => [...s.querySelectorAll('.say')].map(p => ({
    text: clean(p.textContent),
    sub: p.dataset.sub ? clean(p.dataset.sub) : null,
  })));
  const items = scenes.map(s => [...s.querySelectorAll('[data-at]')].map(el => {
    const fx = fxOf(el);
    if (fx === 'words') splitWords(el);
    return { el, fx, words: fx === 'words' ? [...el.querySelectorAll('.w')] : null };
  }));
  const hls = scenes.map(s => [...s.querySelectorAll('[data-hl]')]);
  const circles = scenes.map(s => [...s.querySelectorAll('[data-circle]')].map(el => ({ el, path: el.querySelector('.circ path') })));
  const focuses = scenes.map(s => [...s.querySelectorAll('[data-focus]')]);
  const shines = scenes.map(s => [...s.querySelectorAll('[data-shine]')]);

  const CUE = /^(\d+)(?::([^~+-]+))?(?:~([\d.]+))?([+-][\d.]+)?$/;
  function cue(spec, s, k) {
    const m = spec.trim().match(CUE);
    if (!m) throw new Error(`Сцена ${k + 1}: не понимаю тайминг «${spec}»`);
    const n = +m[1], off = m[4] ? +m[4] : 0;
    if (n === 0) return off;
    const b = s._beats[n - 1];
    if (!b) throw new Error(`Сцена ${k + 1}: нет фразы ${n} (тайминг «${spec}»)`);
    let frac = m[3] ? +m[3] : 0;
    if (m[2]) {
      const text = beats[k][n - 1].text.toLowerCase(), idx = text.indexOf(m[2].trim().toLowerCase());
      if (idx < 0) throw new Error(`Сцена ${k + 1}: во фразе ${n} нет слова «${m[2]}»`);
      frac = idx / text.length;
    }
    return b.t0 + b.d * frac + off;
  }
  // конец фокуса по умолчанию — начало следующей фразы после той, к которой привязан фокус
  function cueEnd(spec, s) {
    const n = +spec.trim().match(CUE)[1];
    return n < s._beats.length ? s._beats[n].t0 - 0.15 : s._dur - 0.5;
  }

  // --- камера: состояние {z, x, y} — масштаб и сдвиг сцены
  const ID = { z: 1, x: 0, y: 0 };
  const lerp = (a, b, p) => ({ z: a.z + (b.z - a.z) * p, x: a.x + (b.x - a.x) * p, y: a.y + (b.y - a.y) * p });
  let kScale = 1;
  // рамка содержимого: объединение дочерних элементов (строка .step растянута на всю карточку, а формула — нет)
  function contentRect(el) {
    const kids = [...el.children].filter(c => !c.classList.contains('circ') && !c.classList.contains('say'));
    if (!kids.length) return el.getBoundingClientRect();
    const rs = kids.map(c => c.getBoundingClientRect());
    const l = Math.min(...rs.map(r => r.left)), t = Math.min(...rs.map(r => r.top));
    const r = Math.max(...rs.map(r => r.right)), b = Math.max(...rs.map(r => r.bottom));
    return { left: l, top: t, width: r - l, height: b - t };
  }
  function target(el, s) {
    const sr = s.getBoundingClientRect(), r = contentRect(el);
    const w = r.width / kScale, h = r.height / kScale;
    const cx = (r.left - sr.left) / kScale + w / 2, cy = (r.top - sr.top) / kScale + h / 2;
    const z = el.dataset.zoom ? +el.dataset.zoom : Math.max(1.12, Math.min(1.45, 0.7 * 1920 / w, 0.62 * 1080 / h));
    const x = Math.max(1920 * (1 - z), Math.min(0, 960 - z * cx));
    const y = Math.max(1080 * (1 - z), Math.min(0, 580 - z * cy));
    return { z, x, y };
  }

  let DURATION = 0, EVENTS = [];
  function layout(durs) {
    sizeCircles();
    let acc = 0;
    const events = [];
    scenes.forEach((s, k) => {
      let t = LEAD;
      s._beats = beats[k].map((b, i) => {
        const d = durs ? durs[k][i] : b.text.length / CPS;
        const r = { t0: t, d };
        t += d + gapAfter(b.text);
        return r;
      });
      const last = k === scenes.length - 1;
      const tail = s.dataset.tail ? +s.dataset.tail : (last ? LAST_TAIL : TAIL);
      s._start = acc;
      s._dur = Math.max(t - (beats[k].length ? gapAfter(beats[k][beats[k].length - 1].text) : 0) + tail, s.dataset.min ? +s.dataset.min : 0);
      s._trans = k > 0 ? (s.dataset.trans || 'wipe') : null;
      s._wipe = s._trans === 'wipe';
      s._fx = FX_TRANS.includes(s._trans);
      acc += s._dur;

      items[k].forEach(it => { it.t = cue(it.el.dataset.at, s, k); });
      hls[k].forEach(el => { el._t = cue(el.dataset.hl, s, k); });
      circles[k].forEach(c => { c.t = cue(c.el.dataset.circle, s, k); });
      shines[k].forEach(el => { el._t = cue(el.dataset.shine, s, k); });

      // камера: замеряем элементы без трансформаций
      s.style.transform = 'none';
      items[k].forEach(it => { it.el.style.transform = 'none'; });
      const shots = focuses[k].map(el => {
        const t0 = cue(el.dataset.focus, s, k);
        const t1 = el.dataset.focusEnd ? cue(el.dataset.focusEnd, s, k) : cueEnd(el.dataset.focus, s);
        return { t0, t1: Math.max(t1, t0 + CAM), to: target(el, s) };
      }).sort((a, b) => a.t0 - b.t0);
      // если следующий наезд начинается почти сразу — камера переезжает напрямую, без отъезда
      const cam = [];
      shots.forEach((sh, i) => {
        cam.push({ t: sh.t0, to: sh.to });
        const next = shots[i + 1];
        if (!next || next.t0 - sh.t1 > 1.2) cam.push({ t: sh.t1, to: ID });
      });
      let from = ID;
      cam.forEach((c, i) => {
        c.from = from;
        const next = cam[i + 1];
        const p = next ? ease2(clamp((next.t - c.t) / CAM)) : 1;
        from = lerp(c.from, c.to, p);
      });
      s._cam = cam;

      // звуки
      const at = (t, kind) => events.push({ t: s._start + t, kind });
      if (s._wipe || s._fx) events.push({ t: s._start, kind: 'whoosh' });
      items[k].forEach(it => {
        if (it.el.classList.contains('answer')) at(it.t, 'chime');
        else if (it.fx === 'card') at(it.t, 'tick');
      });
      hls[k].forEach(el => { if (el.classList.contains('strike')) at(el._t, 'scratch'); });
      circles[k].forEach(c => at(c.t, 'pen'));
    });
    DURATION = acc;
    events.sort((a, b) => a.t - b.t);
    EVENTS = events.filter((e, i) => !events.slice(0, i).some(p => p.kind === e.kind && e.t - p.t < 0.15));
    return {
      duration: DURATION,
      starts: scenes.map(s => s._beats.map(b => s._start + b.t0)),
      events: EVENTS,
      poster: (() => { const s = scenes.find(x => 'poster' in x.dataset) || scenes[0]; return s._start + s._dur - 0.7; })(),
    };
  }

  const clamp = (x) => Math.max(0, Math.min(1, x));
  const ease = (x) => 1 - Math.pow(1 - x, 3);
  function ease2(x) { return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; }
  const back = (x) => { const c = 1.9; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };

  function camAt(s, lt) {
    let st = ID;
    for (const c of s._cam) {
      if (lt < c.t) break;
      st = lerp(c.from, c.to, ease2(clamp((lt - c.t) / CAM)));
    }
    return st;
  }

  function show(it, lt) {
    const el = it.el, dt = lt - it.t;
    switch (it.fx) {
      case 'words': {
        el.style.opacity = dt < 0 ? 0 : 1;
        it.words.forEach((w, i) => {
          const p = ease(clamp((dt - i * 0.07) / 0.5));
          w.style.opacity = p;
          w.style.transform = `translateY(${(1 - p) * 0.45}em)`;
          w.style.filter = p < 1 ? `blur(${(1 - p) * 8}px)` : '';
        });
        return;
      }
      case 'write': {
        const dur = el.dataset.dur ? +el.dataset.dur : Math.max(0.55, Math.min(1.3, el.offsetWidth / 800));
        const p = ease2(clamp(dt / dur)), x = -5 + 115 * p;
        el.style.opacity = dt < 0 ? 0 : 1;
        el.style.clipPath = p < 1 ? `polygon(-5% -40%, ${x}% -40%, ${x}% 140%, -5% 140%)` : '';
        el.style.transform = `translateX(${(1 - ease(clamp(dt / 0.5))) * 14}px)`;
        return;
      }
      case 'pop': {
        const p = clamp(dt / 0.5);
        el.style.opacity = clamp(dt / 0.12);
        el.style.transform = `scale(${0.35 + 0.65 * back(p)})`;
        return;
      }
      case 'card': {
        const p = ease(clamp(dt / 0.7));
        el.style.opacity = p;
        el.style.transform = `translateY(${(1 - p) * 60}px) scale(${0.93 + 0.07 * p})`;
        return;
      }
      case 'left': case 'right': {
        const p = ease(clamp(dt / 0.6));
        el.style.opacity = p;
        el.style.transform = `translateX(${(1 - p) * (it.fx === 'left' ? -90 : 90)}px)`;
        return;
      }
      case 'blur': {
        const p = ease(clamp(dt / 0.7));
        el.style.opacity = p;
        el.style.filter = p < 1 ? `blur(${(1 - p) * 16}px)` : '';
        el.style.transform = `scale(${1.12 - 0.12 * p})`;
        return;
      }
      case 'fade': {
        el.style.opacity = ease(clamp(dt / 0.45));
        return;
      }
      case 'nudge': {
        // элемент виден всё время, в момент метки сдвигается на data-dx / data-dy
        const p = ease2(clamp(dt / 0.6));
        el.style.opacity = 1;
        el.style.transform = `translate(${(+el.dataset.dx || 0) * p}px, ${(+el.dataset.dy || 0) * p}px)`;
        return;
      }
      case 'draw': {
        const p = ease2(clamp(dt / (el.dataset.dur ? +el.dataset.dur : 1.2)));
        el.style.opacity = dt < 0 ? 0 : 1;
        [el, ...el.querySelectorAll('[pathLength]')].forEach(x => { if (x.hasAttribute('pathLength')) x.style.strokeDashoffset = 1 - p; });
        return;
      }
      case 'ghost': {
        const p = ease(clamp(dt / 1.4));
        el.style.opacity = p;
        el.style.transform = `translate(${-lt * 7}px, ${(1 - p) * 80}px) rotate(${-2 + lt * 0.08}deg)`;
        return;
      }
      default: {
        const p = ease(clamp(dt / 0.6));
        el.style.opacity = p;
        el.style.transform = `translateY(${(1 - p) * 30}px)`;
      }
    }
  }

  const progress = stage.querySelector('.progress');
  const blob = document.getElementById('blob');
  const dots = document.getElementById('dots');
  const wipe = document.getElementById('wipe');

  function render(t) {
    let wipeU = -1;
    scenes.forEach((s, k) => {
      const lt = t - s._start;
      const next = scenes[k + 1];
      const nextFx = next && next._fx;
      const end = s._dur + (nextFx ? TR : next && !next._wipe ? 0.25 : 0);
      if (s._wipe && Math.abs(lt) < WIPE / 2) wipeU = (lt + WIPE / 2) / WIPE;
      let vis = lt < 0 || lt > end ? 0 : 1;
      if (vis && k > 0 && s._trans === 'fade') vis = clamp(lt / 0.35);
      if (vis && next && next._trans === 'fade') vis = Math.min(vis, clamp((end - lt) / 0.45));
      s.style.opacity = vis;
      s.style.visibility = vis > 0 ? 'visible' : 'hidden';
      if (!vis) return;

      const c = camAt(s, lt);
      const drift = 1 + 0.03 * clamp(lt / s._dur);
      const enter = s._wipe ? (1 - ease(clamp(lt / 0.6))) * 60 : 0;
      // переходы: входящая сцена (первые TR секунд) и уходящая (пока под ней раскрывается следующая)
      let pre = '', filter = '', clip = '';
      const pin = s._fx && lt < TR ? ease2(clamp(lt / TR)) : null;
      const pout = nextFx && lt > s._dur ? ease2(clamp((lt - s._dur) / TR)) : null;
      if (pin !== null) {
        if (s._trans === 'iris') clip = `circle(${pin * 150}% at ${s.dataset.origin || '50% 50%'})`;
        if (s._trans === 'zoom') { pre = `translate(960px, 540px) scale(${1.18 - 0.18 * pin}) translate(-960px, -540px) `; filter = `blur(${(1 - pin) * 18}px)`; vis = Math.min(vis, pin * 1.4); }
        if (s._trans === 'slide') pre = `translateX(${(1 - pin) * 1920}px) `;
      }
      if (pout !== null) {
        if (next._trans === 'zoom') { pre = `translate(960px, 540px) scale(${1 + 0.25 * pout}) translate(-960px, -540px) `; vis = Math.min(vis, 1 - pout); filter = `blur(${pout * 10}px)`; }
        if (next._trans === 'slide') pre = `translateX(${-pout * 640}px) `;
        if (next._trans === 'iris') pre = `translate(960px, 540px) scale(${1 - 0.06 * pout}) translate(-960px, -540px) `;
      }
      s.style.opacity = vis;
      s.style.clipPath = clip;
      s.style.filter = filter;
      s.classList.toggle('opaque', pin !== null && s._trans !== 'zoom');
      s.style.transform = `${pre}translate(${c.x + enter}px, ${c.y}px) scale(${c.z}) translate(960px, 540px) scale(${drift}) translate(-960px, -540px)`;
      if (k === 0 || lt >= 0) dots.style.transform = `translate(${c.x * 0.15}px, ${c.y * 0.15}px)`;

      items[k].forEach(it => show(it, lt));
      hls[k].forEach(el => {
        const dt = lt - el._t;
        el.style.setProperty('--p', ease(clamp(dt / 0.45)));
        if (el.classList.contains('hl')) el.style.transform = `scale(${1 + 0.16 * Math.sin(Math.PI * clamp(dt / 0.55))})`;
      });
      circles[k].forEach(ci => { ci.path.style.strokeDashoffset = 1 - ease2(clamp((lt - ci.t) / 0.7)); });
      shines[k].forEach(el => el.style.setProperty('--shine', clamp((lt - el._t) / 0.9)));
    });
    wipe.style.visibility = wipeU < 0 ? 'hidden' : 'visible';
    if (wipeU >= 0) wipe.style.transform = `translateX(${(ease2(wipeU) * 2 - 1) * 135}%) skewX(-14deg)`;
    progress.style.width = (t / DURATION * 100) + '%';
    blob.style.left = (1100 + 260 * Math.sin(t / 9)) + 'px';
    blob.style.top = (-320 + 200 * Math.cos(t / 11)) + 'px';
  }

  window.__beats = () => beats;
  window.__setVoice = (durs) => layout(durs);
  window.__render = render;

  // --- превью в браузере: пробел — пауза, ←/→ — перемотка на 5 с, ?t=секунды
  const capture = new URLSearchParams(location.search).has('capture');
  function fit() {
    kScale = capture ? 1 : Math.min(innerWidth / 1920, innerHeight / 1080);
    stage.style.transform = `scale(${kScale})`;
    stage.style.left = capture ? '0' : (innerWidth - 1920 * kScale) / 2 + 'px';
    stage.style.top = capture ? '0' : (innerHeight - 1080 * kScale) / 2 + 'px';
  }
  addEventListener('resize', fit); fit();
  layout(null);
  if (!capture) {
    let t = +(new URLSearchParams(location.search).get('t') || 0), playing = true, prev = performance.now();
    addEventListener('keydown', e => {
      if (e.code === 'Space') playing = !playing;
      if (e.code === 'ArrowRight') t = Math.min(DURATION, t + 5);
      if (e.code === 'ArrowLeft') t = Math.max(0, t - 5);
    });
    const loop = (now) => { if (playing) t = Math.min(DURATION, t + (now - prev) / 1000); prev = now; render(t); requestAnimationFrame(loop); };
    document.fonts.ready.then(() => { layout(null); requestAnimationFrame(loop); });
  } else render(0);
})();
