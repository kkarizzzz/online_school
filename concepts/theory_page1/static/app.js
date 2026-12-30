// Концепт 1 «Тропа»: извилистая дорога тем с вехами заданий ЕГЭ и карточкой выбранной темы
const R = window.Road;
const $ = (id) => document.getElementById(id);
const trail = $('trail');
const current = R.next ? R.next.topic : R.topics.at(-1);

/* ------------------------------ пункты тропы ------------------------------ */

const stops = [{ kind: 'start' }];
R.topics.forEach((t) => {
    stops.push({ kind: 'topic', topic: t });
    (R.unlocks[t.order] || []).forEach((n) => stops.push({ kind: 'ms', n, topic: t }));
});
stops.push({ kind: 'finish' });

const stopHtml = (s) => {
    if (s.kind === 'start') {
        return `<div class="stop stop-flag"><span class="node node-flag done"><i data-lucide="footprints"></i></span>
            <div class="cap"><b>Старт</b><span>Обыкновенные дроби — с них всё начинается</span></div></div>`;
    }
    if (s.kind === 'finish') {
        return `<div class="stop stop-flag"><span class="node node-flag ${R.next ? '' : 'done'}"><i data-lucide="trophy"></i></span>
            <div class="cap"><b>Финиш</b><span>Вся программа ЕГЭ — дальше варианты</span></div></div>`;
    }
    if (s.kind === 'ms') {
        const open = R.status(s.topic) === 'done';
        return `<div class="stop stop-ms ${open ? 'open' : ''}"><span class="node node-ms"><i data-lucide="${open ? 'flag' : 'lock'}"></i></span>
            <div class="cap"><b>${open ? 'Открыто' : 'Откроется'} задание №${s.n}</b><span>${R.exam[s.n]}</span></div></div>`;
    }
    const t = s.topic;
    const st = R.status(t);
    const d = R.doneIn(t);
    const isCur = t === current && R.next;
    const inner = st === 'done' ? '<i data-lucide="check"></i>' : isCur ? '<i data-lucide="play"></i>' : t.order;
    return `<div class="stop stop-topic" id="t-${t.order}">
        <button type="button" class="node ${st} ${isCur ? 'current' : ''}" data-order="${t.order}"
            style="--p:${(d / t.lessons.length) * 100}%" aria-label="Тема ${t.order}: ${t.name}">${inner}
            ${isCur ? '<span class="here">Вы здесь</span>' : ''}</button>
        <div class="cap"><b>${t.name}</b><span>Тема ${t.order} · ${d}/${t.lessons.length} уроков${t.tasks.map((n) => ` · №${n}`).join('')}</span></div>
    </div>`;
};

trail.insertAdjacentHTML('beforeend', stops.map(stopHtml).join(''));

/* ------------------------------ изгибы и полотно дороги ------------------------------ */

function layout() {
    const w = trail.clientWidth;
    const narrow = w < 620;
    trail.classList.toggle('narrow', narrow);
    const amp = narrow ? 22 : Math.min(150, (w - 520) / 2 + 60);
    const rows = [...trail.querySelectorAll('.stop')];
    rows.forEach((row, i) => {
        const x = Math.round(Math.sin(i * 0.8) * amp);
        row.style.setProperty('--x', `${x}px`);
        row.classList.toggle('cap-left', !narrow && x > 0);
    });

    // Центры точек → плавная кривая
    const box = trail.getBoundingClientRect();
    const pts = rows.map((row) => {
        const r = row.querySelector('.node').getBoundingClientRect();
        return [r.left + r.width / 2 - box.left, r.top + r.height / 2 - box.top];
    });
    const curve = (ps) => ps.map(([x, y], i) => {
        if (!i) return `M${x},${y}`;
        const [px, py] = ps[i - 1];
        const dy = (y - py) / 2;
        return `C${px},${py + dy} ${x},${y - dy} ${x},${y}`;
    }).join(' ');

    const curIdx = rows.findIndex((r) => r.querySelector('.node.current'));
    const doneTo = curIdx >= 0 ? curIdx : rows.length - 1;
    const svg = $('trail-svg');
    svg.setAttribute('viewBox', `0 0 ${box.width} ${box.height}`);
    svg.innerHTML = `
        <path class="road" d="${curve(pts)}"/>
        <path class="road-done" d="${curve(pts.slice(0, doneTo + 1))}"/>
        <path class="road-line" d="${curve(pts)}"/>`;
}

/* ------------------------------ карточка темы ------------------------------ */

const nowLesson = (l) => `
    <div class="now-lesson">
        <p class="label">Сейчас · урок ${l.index} из ${l.topic.lessons.length}</p>
        <p class="now-name">${l.name}</p>
        <a class="cta" href="${R.lessonHref(l)}">Продолжить</a>
    </div>`;

function renderTopic(t) {
    const st = R.status(t);
    const d = R.doneIn(t);
    const nextHere = t.lessons.find((l) => !R.isDone(l));
    const stLabel = { done: 'Пройдена', progress: 'В процессе', todo: 'Впереди' }[st];
    // У текущей темы видно только урок, который идёт сейчас; остальные — под стрелкой
    const isNow = !!R.next && R.next.topic === t;
    $('topic-card').innerHTML = `
        <div class="tc-head">
            <span class="tc-num ${st}">${t.order}</span>
            <div>
                <p class="label">Тема ${t.order} из ${R.topics.length} · ${stLabel}</p>
                <h2 class="card-title">${t.name}</h2>
            </div>
            <button type="button" class="icon-btn tc-close" aria-label="Закрыть"><i data-lucide="x"></i></button>
        </div>
        <div class="tc-prog"><div class="bar ${st === 'done' ? 'done' : ''}"><i style="width:${(d / t.lessons.length) * 100}%"></i></div>
            <span class="mono small">${d}/${t.lessons.length}</span></div>
        ${t.tasks.length ? `<p class="tc-tasks">Готовит к ${t.tasks.map((n) => `<span class="tag">№${n}</span>`).join(' ')}</p>` : ''}
        ${isNow ? nowLesson(R.next) : ''}
        <button type="button" class="lessons-toggle" aria-expanded="${!isNow}">
            <span>${isNow ? 'Все уроки темы' : 'Уроки темы'}</span><span class="mono small">${d}/${t.lessons.length}</span><i data-lucide="chevron-down"></i>
        </button>
        <div class="lessons-wrap" ${isNow ? 'hidden' : ''}>${window.renderLessons(t)}</div>
        ${!isNow && nextHere ? `<a class="btn btn-ghost" href="${R.lessonHref(nextHere)}">${d ? 'Продолжить тему' : 'Начать тему'}<i data-lucide="arrow-right"></i></a>` : ''}`;
    trail.querySelectorAll('.node.selected').forEach((n) => n.classList.remove('selected'));
    trail.querySelector(`.node[data-order="${t.order}"]`)?.classList.add('selected');
    lucide.createIcons();
}

/* ------------------------------ сводка ------------------------------ */

$('rank').innerHTML = window.renderRank();
$('demo-switch').innerHTML = window.renderDemoSwitch();
$('st-sub').textContent = `${R.doneTopics} из ${R.topics.length} тем · ${R.doneCount} из ${R.lessons.length} уроков`;

/* ------------------------------ события ------------------------------ */

const scrollTo = (t) => $(`t-${t.order}`)?.scrollIntoView({ behavior: 'smooth', block: 'center' });

trail.addEventListener('click', (e) => {
    const node = e.target.closest('.node[data-order]');
    if (!node) return;
    renderTopic(R.topics[node.dataset.order - 1]);
    $('topic-card').classList.add('open');
});

$('topic-card').addEventListener('click', (e) => {
    if (e.target.closest('.tc-close')) $('topic-card').classList.remove('open');
    const toggle = e.target.closest('.lessons-toggle');
    if (toggle) {
        const open = toggle.getAttribute('aria-expanded') !== 'true';
        toggle.setAttribute('aria-expanded', open);
        toggle.nextElementSibling.hidden = !open;
    }
});

$('locate').addEventListener('click', () => { renderTopic(current); scrollTo(current); });

$('search').addEventListener('input', (e) => {
    const q = e.target.value.trim().toLowerCase();
    let first = null;
    R.topics.forEach((t) => {
        const hit = !q || t.name.toLowerCase().includes(q) || t.lessons.some((l) => l.name.toLowerCase().includes(q));
        $(`t-${t.order}`).classList.toggle('dim', !hit);
        if (q && hit && !first) first = t;
    });
    trail.classList.toggle('searching', !!q);
    if (first) { renderTopic(first); scrollTo(first); }
});

let raf = 0;
new ResizeObserver(() => { cancelAnimationFrame(raf); raf = requestAnimationFrame(layout); }).observe(trail);

renderTopic(current);
lucide.createIcons();
layout();
document.fonts?.ready.then(layout);
setTimeout(() => scrollTo(current), 50);
