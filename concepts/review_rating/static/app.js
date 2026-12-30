// Оценка вопросов «Быстрого повторения»: обзор тем, список с карточками и лента по одному вопросу.
// Вопросы и оценки отдаёт concepts/review_rating/server.py; экран и фильтры лежат в адресе (#list?topic=1.1…),
// поэтому перезагрузка возвращает туда же.

(() => {
    const LETTERS = ['А', 'Б', 'В', 'Г', 'Д', 'Е'];
    const VERDICTS = {
        keep: { label: 'Оставить', icon: 'Check', key: 'Q' },
        fix: { label: 'Исправить', icon: 'Pencil', key: 'W' },
        remove: { label: 'Убрать', icon: 'Trash2', key: 'E' },
    };
    const REASONS = [
        ['error', 'Ошибка'], ['unclear', 'Непонятно'], ['easy', 'Слишком легко'],
        ['hard', 'Слишком сложно'], ['figure', 'Плохой рисунок'], ['offtopic', 'Не по теме'],
    ];
    const FEW = { bank: 5, concept: 2 };  // «мало вопросов в уроке» по умолчанию: меньше этого числа
    const FILTERS = ['task', 'topic', 'lesson', 'rating', 'source', 'figure', 'level', 'q'];
    const PAGE = 20;
    const MORE_EXAMPLES = 6;

    const SHOW_ALL = new URLSearchParams(location.search).get('all') === '1';  // ?all=1 — вместе с базовыми темами

    const $ = (id) => document.getElementById(id);
    const view = $('view');
    const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    const num = (n) => n.toLocaleString('ru-RU');
    const plural = (n, one, few, many) => {
        const m10 = n % 10, m100 = n % 100;
        if (m10 === 1 && m100 !== 11) return one;
        return m10 >= 2 && m10 <= 4 && (m100 < 12 || m100 > 14) ? few : many;
    };
    const count = (n, ...forms) => `${num(n)} ${plural(n, ...forms)}`;
    const questionsN = (n) => count(n, 'вопрос', 'вопроса', 'вопросов');

    // Без интернета (KaTeX и иконки берутся с CDN) страница остаётся рабочей: формулы видны исходным текстом
    const tx = (s) => (window.katex ? window.mathText(s) : esc(s));
    const iconCache = {};
    const ic = (name) => {
        if (!window.lucide?.icons?.[name]) return '';
        iconCache[name] ??= lucide.createElement(lucide.icons[name]).outerHTML;
        return iconCache[name];
    };

    const store = {
        get(key, fallback) { try { return JSON.parse(localStorage.getItem(`concept-review-rating:${key}`)) ?? fallback; } catch { return fallback; } },
        set(key, value) { try { localStorage.setItem(`concept-review-rating:${key}`, JSON.stringify(value)); } catch { /* приватное окно */ } },
    };

    // ------------------------------ сервер ------------------------------

    async function api(path, params) {
        const query = params ? `?${new URLSearchParams(SHOW_ALL ? { ...params, all: 1 } : params)}` : '';
        let res;
        try { res = await fetch(`/api/${path}${query}`); } catch { setOnline(false); throw new Error('Сервер не отвечает'); }
        const body = await res.json().catch(() => null);
        if (!body) { setOnline(false); throw new Error('Страница открыта не через свой сервер'); }
        setOnline(true);
        if (!res.ok) throw new Error(body.error || `Ошибка ${res.status}`);
        return body;
    }

    let online = true;
    function setOnline(value) {
        online = value;
        paintSaveState();
    }

    // ------------------------------ оценки ------------------------------

    const ratings = new Map();  // ключ -> { verdict, reasons, comment, changed }
    const dirty = new Map();    // ключ -> номер правки, которая ещё не записана сервером
    const saved = new Set();    // записаны в этот заход — показываем «Сохранено»
    let editNo = 0;
    let saving = null;
    let saveError = '';
    let retryTimer = 0;

    const EMPTY = { verdict: null, reasons: [], comment: '' };
    const ratingOf = (key) => ratings.get(key) || EMPTY;

    /** Оценка с сервера. Несохранённую правку на странице она не затирает */
    function remember(key, rating) {
        if (dirty.has(key)) return;
        if (rating) ratings.set(key, rating); else ratings.delete(key);
    }

    function rememberUnit(u) {
        remember(u.key, u.rating);
        if (u.type === 'prototype') u.examples.forEach((e) => remember(e.key, e.rating));
    }

    /** Меняет оценку и ставит её в очередь на запись. delay — для комментария, чтобы не писать на каждую букву */
    function change(key, patch, delay = 0) {
        ratings.set(key, { ...ratingOf(key), ...patch, changed: false });
        dirty.set(key, ++editNo);
        saved.delete(key);
        paintRating(key);
        paintSaveState();
        clearTimeout(retryTimer);
        if (delay) retryTimer = setTimeout(flush, delay); else return flush();
    }

    /** Пишет очередь по одной оценке. true — всё записано */
    function flush() {
        clearTimeout(retryTimer);
        saving ??= (async () => {
            saveError = '';
            for (const key of [...dirty.keys()]) {
                const version = dirty.get(key);
                const { verdict, reasons, comment } = ratingOf(key);
                try {
                    const res = await fetch('/api/rate', {
                        method: 'POST', keepalive: true, headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ key, verdict, reasons, comment }),
                    });
                    const body = await res.json().catch(() => ({}));
                    if (!body.saved) throw new Error(body.error || 'Страница открыта не через свой сервер');
                    online = true;
                } catch (e) {
                    if (e instanceof TypeError) { online = false; saveError = 'Сервер не отвечает'; } else saveError = e.message;
                    paintRating(key);
                    if (!online) break;
                    continue;
                }
                if (dirty.get(key) === version) { dirty.delete(key); saved.add(key); }
                paintRating(key);
            }
        })().finally(() => {
            saving = null;
            paintSaveState();
            [...dirty.keys()].forEach(paintRating);
            // правка, сделанная во время записи, уходит сразу; после ошибки — повтор через паузу
            if (dirty.size) { clearTimeout(retryTimer); retryTimer = setTimeout(flush, saveError ? 4000 : 0); }
        });
        return saving.then(() => dirty.size === 0);
    }

    function paintSaveState() {
        const n = dirty.size;
        const bad = !online || Boolean(saveError);
        const el = $('save-state');
        el.className = `save-state ${bad ? 'bad' : n ? 'wait' : 'ok'}`;
        el.innerHTML = bad ? `${ic('CloudOff')}<span>Не сохранено: ${n}</span>`
            : n ? `${ic('Loader')}<span>Сохраняю…</span>` : `${ic('CloudCheck')}<span>Всё сохранено</span>`;
        if (bad && !n) el.innerHTML = `${ic('CloudOff')}<span>Нет связи</span>`;
        const box = $('offline');
        box.hidden = !bad;
        if (!bad) return;
        const what = n ? `<b>${count(n, 'оценка не сохранена', 'оценки не сохранены', 'оценок не сохранено')}.</b>
            Не закрывайте вкладку: как только сервер ответит, запись пройдёт сама.` : '<b>Оценки сейчас не сохраняются.</b>';
        const why = online ? esc(saveError) : 'Сервер не отвечает. Запустите в корне репозитория: <code>python concepts/review_rating/server.py</code>';
        box.innerHTML = `${ic('TriangleAlert')}<div><p>${what}</p><p>${why}</p></div>
            <button type="button" class="chip-btn" data-act="retry">${ic('RefreshCw')}Повторить</button>`;
    }

    async function ping() {
        if (document.hidden) return;
        const was = online;
        try { await api('ping'); } catch { return; }
        if (!was && dirty.size) flush();
    }

    // ------------------------------ блок оценки ------------------------------

    function statusHtml(key) {
        if (dirty.has(key)) {
            return !online || saveError ? `<span class="st bad">${ic('CloudOff')}Не сохранено</span>` : '<span class="st">Сохраняю…</span>';
        }
        if (ratingOf(key).changed) return `<span class="st warn" title="Условие или верный ответ с тех пор другие">${ic('History')}Вопрос изменился после оценки</span>`;
        return saved.has(key) ? `<span class="st ok">${ic('Check')}Сохранено</span>` : '';
    }

    function rateHtml(key, title, withKeys) {
        const r = ratingOf(key);
        const kbd = (k) => (withKeys ? `<kbd>${k}</kbd>` : '');
        return `<div class="rate" data-rate="${esc(key)}">
            <div class="rate-row">
                <span class="c-title">${title}</span>
                <div class="verdicts" role="group" aria-label="${title}">${Object.entries(VERDICTS).map(([v, d]) => `
                    <button type="button" class="verdict v-${v}" data-act="verdict" data-v="${v}">${ic(d.icon)}${d.label}${kbd(d.key)}</button>`).join('')}
                </div>
                <span class="rate-status"></span>
            </div>
            <div class="reasons" role="group" aria-label="Причина">${REASONS.map(([id, label], i) => `
                <button type="button" class="reason" data-act="reason" data-r="${id}">${label}${kbd(i + 1)}</button>`).join('')}
            </div>
            <textarea class="comment" rows="1" maxlength="4000" data-act="comment" aria-label="Комментарий"
                placeholder="Комментарий${withKeys ? ' (C)' : ''}">${esc(r.comment)}</textarea>
        </div>`;
    }

    const flagHtml = (key, withKeys) => `<div class="flag" data-flag="${esc(key)}">
            <button type="button" class="flag-btn" data-act="flag">${ic('Flag')}<span></span>${withKeys ? '<kbd>F</kbd>' : ''}</button>
            <span class="rate-status"></span>
            <textarea class="comment" rows="1" maxlength="4000" data-act="comment" aria-label="Что не так в примере"
                placeholder="Что не так в этом примере">${esc(ratingOf(key).comment)}</textarea>
        </div>`;

    /** Обновляет все блоки оценки с этим ключом на месте: поле комментария не пересоздаётся и не теряет фокус */
    function paintRating(key) {
        const r = ratingOf(key);
        const id = CSS.escape(key);
        document.querySelectorAll(`[data-rate="${id}"]`).forEach((el) => {
            el.querySelectorAll('.verdict').forEach((b) => {
                b.classList.toggle('on', b.dataset.v === r.verdict);
                b.setAttribute('aria-pressed', b.dataset.v === r.verdict);
            });
            el.querySelectorAll('.reason').forEach((b) => {
                b.classList.toggle('on', r.reasons.includes(b.dataset.r));
                b.setAttribute('aria-pressed', r.reasons.includes(b.dataset.r));
            });
            el.querySelector('.reasons').hidden = r.verdict !== 'fix' && r.verdict !== 'remove';
            el.querySelector('.rate-status').innerHTML = statusHtml(key);
            const card = el.closest('.u-card');
            if (card) card.dataset.verdict = r.verdict || '';
        });
        document.querySelectorAll(`[data-flag="${id}"]`).forEach((el) => {
            const on = Boolean(r.verdict);
            el.classList.toggle('on', on);
            el.querySelector('.flag-btn').setAttribute('aria-pressed', on);
            el.querySelector('.flag-btn span').textContent = on ? 'Ошибка в примере отмечена' : 'Ошибка в примере';
            el.querySelector('.comment').hidden = !on;
            el.querySelector('.rate-status').innerHTML = statusHtml(key);
        });
    }

    const paintAll = (root) => {
        root.querySelectorAll('[data-rate]').forEach((el) => paintRating(el.dataset.rate));
        root.querySelectorAll('[data-flag]').forEach((el) => paintRating(el.dataset.flag));
    };

    function setVerdict(key, v) {
        const r = ratingOf(key);
        const next = r.verdict === v ? null : v;
        // причины относятся только к «исправить» и «убрать»
        return change(key, { verdict: next, reasons: next === 'fix' || next === 'remove' ? r.reasons : [] });
    }

    function toggleReason(key, reason) {
        const { reasons } = ratingOf(key);
        return change(key, { reasons: reasons.includes(reason) ? reasons.filter((x) => x !== reason) : [...reasons, reason] });
    }

    function toggleFlag(key) {
        return change(key, ratingOf(key).verdict ? { ...EMPTY } : { verdict: 'fix', reasons: ['error'] });
    }

    // ------------------------------ адрес ------------------------------

    function readRoute() {
        const [screen, query] = location.hash.slice(1).split('?');
        const p = new URLSearchParams(query);
        const route = { screen: ['list', 'feed'].includes(screen) ? screen : 'overview', set: p.get('set') || store.get('set', 'bank') };
        if (route.set !== 'concept') route.set = 'bank';
        FILTERS.forEach((k) => { if (p.get(k)) route[k] = p.get(k); });
        return route;
    }

    function href(screen, params) {
        const p = new URLSearchParams();
        ['set', ...FILTERS].forEach((k) => { if (params[k]) p.set(k, params[k]); });
        return `#${screen}?${p}`;
    }

    const filtersOf = (r) => Object.fromEntries(['set', ...FILTERS].filter((k) => r[k]).map((k) => [k, r[k]]));

    let route = {};
    let overview = null;   // обзор текущего набора: темы, уроки, числа
    let renderNo = 0;      // ответ на устаревший запрос не рисуем

    async function render() {
        const mine = ++renderNo;
        route = readRoute();
        store.set('set', route.set);
        document.querySelectorAll('#sets button').forEach((b) => {
            b.classList.toggle('on', b.dataset.set === route.set);
            b.setAttribute('aria-pressed', b.dataset.set === route.set);
        });
        view.innerHTML = '<p class="loading">Загружаю…</p>';
        try {
            if (dirty.size) await flush();
            const data = await api('overview', { set: route.set });
            if (mine !== renderNo) return;
            overview = data;
            if (route.topic && !topicById(route.topic) && route.screen !== 'overview') renderNoTopic();
            else if (route.screen === 'list') await renderList(mine);
            else if (route.screen === 'feed') await renderFeed(mine);
            else renderOverview();
        } catch (e) {
            if (mine !== renderNo) return;
            view.innerHTML = `<div class="glass card empty">${ic('CloudOff')}<p><b>Не удалось загрузить вопросы.</b><br>${esc(e.message)}</p>
                <button type="button" class="btn btn-primary" data-act="reload">Повторить</button></div>`;
        }
    }

    const allTopics = () => [...overview.topics, ...overview.extra];
    const topicById = (id) => allTopics().find((t) => t.id === id);
    const inTask = (t) => !route.task || t.tasks.map(String).includes(route.task);
    const taskTags = (tasks) => tasks.map((n) => `<span class="task" title="${esc(taskTitle(n))}">№${n}</span>`).join('');
    const taskTitle = (n) => overview.tasks.find((x) => String(x.number) === String(n))?.title || '';
    const taskOptions = () => [['', 'Все номера'], ...overview.tasks.map((x) => [String(x.number), `№${x.number} ${x.title}`])];

    /** Старая ссылка на базовую тему */
    function renderNoTopic() {
        view.innerHTML = `<div class="glass card empty">${ic('BookOpen')}<p><b>Этой темы здесь нет.</b><br>Оцениваем только темы, которые есть в ЕГЭ. Прежние оценки других тем сохранены.</p>
            <a class="btn btn-primary" href="#overview">К темам ЕГЭ</a></div>`;
    }
    const topicCode = (t) => (/^\d+\.\d+$/.test(t.id) ? t.id : '');

    // ------------------------------ обзор ------------------------------

    const few = () => store.get(`few:${route.set}`, FEW[route.set]);
    const lessonState = (l) => (l.questions === 0 ? 'none' : l.questions < few() ? 'few' : 'ok');
    let overviewShow = 'all';
    const openTopics = new Set();

    function renderOverview() {
        const t = overview.total;
        const isBank = route.set === 'bank';
        view.innerHTML = `
            <div class="page-head">
                <div>
                    <p class="eyebrow">Быстрое повторение · ${isBank ? 'Банк сайта' : 'Новый концепт'}</p>
                    <h1 class="title">Какие вопросы есть по темам ЕГЭ</h1>
                </div>
                <div class="head-actions">
                    <a class="btn btn-soft" href="${href('list', { set: route.set, task: route.task })}">${ic('List')}${route.task ? `Вопросы №${esc(route.task)} списком` : 'Все вопросы списком'}</a>
                    <a class="btn btn-primary" href="${href('feed', { set: route.set, task: route.task, rating: 'none' })}">${ic('Play')}Лента неоценённых</a>
                </div>
            </div>

            <section class="tiles">
                <div class="tile"><b>${num(t.questions)}</b><span>${plural(t.questions, 'вопрос', 'вопроса', 'вопросов')}${isBank ? `: ${num(t.fromLessons)} из уроков и ${num(t.generated)} по шаблонам` : ', все из уроков'}</span></div>
                <div class="tile"><b>${num(t.prototypes)}</b><span>${plural(t.prototypes, 'прототип', 'прототипа', 'прототипов')} (шаблонов)</span></div>
                <div class="tile"><b>${num(t.figures)}</b><span>${plural(t.figures, 'вопрос', 'вопроса', 'вопросов')} с рисунком</span></div>
                <div class="tile"><b>${num(t.rated)} из ${num(t.units)}</b><span>карточек оценено</span>${bar(t)}</div>
            </section>
            ${t.rated || t.flagged ? `<p class="verdict-line">
                ${Object.entries(VERDICTS).map(([v, d]) => `<a class="vl v-${v}" href="${href('list', { set: route.set, rating: v })}">${d.label}: <b>${num(t[v])}</b></a>`).join('')}
                ${isBank ? `<a class="vl" href="${href('list', { set: route.set, rating: 'flagged' })}">Примеров с ошибкой: <b>${num(t.flagged)}</b></a>` : ''}</p>` : ''}
            ${overview.stale ? `<p class="note">Исходные файлы изменились, но прочитать их не удалось (${esc(overview.stale)}). Показаны прежние данные, оценки сохраняются.</p>` : ''}
            ${overview.outside ? `<p class="note">${count(overview.outside, 'оценка стоит', 'оценки стоят', 'оценок стоят')} в темах, которых нет в ЕГЭ. Они сохранены, но в прогресс не входят.</p>` : ''}
            ${overview.orphans.length ? `<p class="note">${count(overview.orphans.length, 'оценка относится', 'оценки относятся', 'оценок относятся')} к вопросам, которых в наборах больше нет:
                ${overview.orphans.slice(0, 5).map((k) => `<code>${esc(k)}</code>`).join(', ')}${overview.orphans.length > 5 ? '…' : ''}. В файле они остаются.</p>` : ''}

            <section class="glass card">
                <div class="card-head">
                    <div class="seg small" id="ov-show" role="group" aria-label="Какие темы показать">
                        ${[['all', 'Все темы'], ['gaps', 'Мало вопросов'], ['todo', 'Не всё оценено']].map(([v, l]) => `<button type="button" data-show="${v}">${l}</button>`).join('')}
                    </div>
                    <label class="few-field">Номер ЕГЭ <select data-filter="task">${taskOptions().map(([v, l]) => option(v, l, route.task)).join('')}</select></label>
                    <label class="few-field">Мало — меньше <input type="number" id="few" min="1" max="99" value="${few()}"> вопросов в уроке</label>
                </div>
                <div class="legend">
                    <span><i class="cell ok"></i>вопросов хватает</span><span><i class="cell few"></i>мало</span><span><i class="cell none"></i>нет</span>
                    <span class="muted">Квадрат — урок, нажмите, чтобы открыть его вопросы</span>
                </div>
                <div id="topics"></div>
            </section>`;
        renderTopicTable();
    }

    const bar = (t) => {
        const part = (v) => (t[v] ? `<i class="v-${v}" style="width:${(100 * t[v]) / t.units}%"></i>` : '');
        return `<span class="bar" title="Оставить ${t.keep}, исправить ${t.fix}, убрать ${t.remove}, без оценки ${t.units - t.rated}">${part('keep')}${part('fix')}${part('remove')}</span>`;
    };

    function renderTopicTable() {
        document.querySelectorAll('#ov-show button').forEach((b) => b.classList.toggle('on', b.dataset.show === overviewShow));
        const isBank = route.set === 'bank';
        const pass = (t) => inTask(t) && (overviewShow === 'all'
            || (overviewShow === 'todo' ? t.rated < t.units : t.questions === 0 || t.lessons.some((l) => lessonState(l) !== 'ok')));
        const head = `<div class="t-row t-head"><span>Тема</span><span>Вопросов</span>${isBank ? '<span>Прототипов</span><span>С рисунком</span>' : ''}<span>Оценено</span><span></span></div>`;
        const nums = (x) => `<span class="n" data-l="вопросов">${num(x.questions)}</span>
            ${isBank ? `<span class="n ${x.prototypes ? '' : 'zero'}" data-l="прототипов">${num(x.prototypes)}</span><span class="n ${x.figures ? '' : 'zero'}" data-l="с рисунком">${num(x.figures)}</span>` : ''}
            <span class="n rated" data-l="оценено"><b>${x.rated}</b> из ${x.units}${bar(x)}</span>`;
        const row = (t) => {
            const open = openTopics.has(t.id);
            const gaps = t.lessons.filter((l) => lessonState(l) !== 'ok');
            const link = href('list', { set: route.set, topic: t.id });
            return `<div class="topic ${t.questions ? '' : 'empty-topic'}">
                <div class="t-row">
                    <div class="t-name">
                        ${topicCode(t) ? `<span class="topic-id">${t.id}</span>` : ''}
                        <div><a href="${link}">${esc(t.name)}</a>
                            <span class="t-meta">${taskTags(t.tasks)}${esc(overview.levels[t.level])}${gaps.length ? ` · <em>мало вопросов: ${count(gaps.length, 'урок', 'урока', 'уроков')}</em>` : ''}</span>
                            <span class="cells">${t.lessons.map((l) => `<a class="cell ${lessonState(l)}" href="${href('list', { set: route.set, topic: t.id, lesson: l.id })}"
                                title="${esc(`${l.id} ${l.name}: ${questionsN(l.questions)}`)}" aria-label="${esc(`${l.id} ${l.name}: ${questionsN(l.questions)}`)}"></a>`).join('')}</span>
                        </div>
                    </div>
                    ${nums(t)}
                    <span class="t-act">
                        <a class="icon-btn" href="${href('feed', { set: route.set, topic: t.id })}" title="Лента по теме" aria-label="Лента по теме «${esc(t.name)}»">${ic('Play')}</a>
                        ${t.lessons.length ? `<button type="button" class="icon-btn" data-act="open-topic" data-id="${esc(t.id)}" aria-expanded="${open}" title="Уроки темы" aria-label="Уроки темы «${esc(t.name)}»">${ic(open ? 'ChevronUp' : 'ChevronDown')}</button>` : '<span class="icon-btn"></span>'}
                    </span>
                </div>
                ${open ? `<div class="lessons">${t.lessons.map((l) => `<div class="t-row lesson ${lessonState(l)}">
                    <div class="t-name"><span class="l-id">${l.id}</span><a href="${href('list', { set: route.set, topic: t.id, lesson: l.id })}">${esc(l.name)}</a></div>${nums(l)}<span></span></div>`).join('')}</div>` : ''}
            </div>`;
        };
        const main = overview.topics.filter(pass);
        const extra = overview.extra.filter(pass);
        const nothing = overviewShow === 'gaps' ? `Уроков, где меньше ${count(few(), 'вопроса', 'вопросов', 'вопросов')}, нет.` : 'Всё оценено.';
        $('topics').innerHTML = !main.length && !extra.length ? `<p class="note">${nothing}</p>` : head + main.map(row).join('')
            + (extra.length ? `<h2 class="group-title">Вне программы: без привязки к уроку</h2>${extra.map(row).join('')}` : '');
    }

    // ------------------------------ карточки ------------------------------

    const unitTags = (u) => `
        ${u.tasks.length ? `<span class="tag" title="${esc(u.tasks.map(taskTitle).join(', '))}">ЕГЭ ${u.tasks.map((n) => `№${n}`).join(', ')}</span>` : ''}
        ${u.type === 'prototype' ? `<span class="tag proto">${ic('Layers')}Шаблон · ${questionsN(u.count)}</span>` : `<span class="tag">${ic('BookOpen')}Из урока</span>`}
        <span class="tag">${esc(overview.levels[u.level])}</span>
        ${u.kind ? `<span class="tag">${u.kind === 'theory' ? 'Теория' : 'Вычисления'}</span>` : ''}
        ${u.easy ? '<span class="tag" title="Лёгкий вопрос — идёт в режим «Разминка»">Разминка</span>' : ''}`;

    const twinHtml = (u) => (u.twinVerdict ? `<p class="twin">${ic('Link2')}Этот же вопрос в наборе «${u.set === 'bank' ? 'Новый концепт' : 'Банк сайта'}» оценён: <b>${VERDICTS[u.twinVerdict].label.toLowerCase()}</b></p>` : '');
    const sourceHtml = (u) => `<p class="source"><code>${esc(u.key)}</code> · ${esc(u.source)}</p>`;
    const figureHtml = (e) => (e.figure ? `<img class="figure" src="${esc(e.figure)}" alt="Рисунок к вопросу" loading="lazy">` : '');

    const exampleHtml = (e, isProto) => `<div class="example">
            <p class="ex-q">${tx(e.q)}</p>
            ${figureHtml(e)}
            <ul class="ex-options">${e.options.map((o, i) => `<li class="${i ? '' : 'right'}">${i ? '<span class="dot"></span>' : ic('Check')}<span>${tx(o)}</span>${i ? '' : '<span class="sr">верный</span>'}</li>`).join('')}</ul>
            ${e.hint ? `<p class="ex-note"><b>Подсказка.</b> ${tx(e.hint)}</p>` : ''}
            ${e.explain ? `<p class="ex-note"><b>Пояснение.</b> ${tx(e.explain)}</p>` : '<p class="ex-note missing">Пояснения нет</p>'}
            ${isProto ? flagHtml(e.key) : ''}
        </div>`;

    function moreHtml(u, shown) {
        const left = u.matched - shown;
        const narrowed = u.matched < u.count ? ` · под поиск подходит ${num(u.matched)}` : '';
        return `<span class="muted">Показано ${num(shown)} из ${num(u.matched)}${narrowed}</span>
            ${left > 0 ? `<button type="button" class="chip-btn" data-act="more-examples">${ic('Plus')}Ещё ${count(Math.min(left, MORE_EXAMPLES), 'пример', 'примера', 'примеров')}</button>` : ''}`;
    }

    const unitHtml = (u) => `<article class="glass card u-card" data-key="${esc(u.key)}">
            <div class="tags">${unitTags(u)}</div>
            <div class="examples ${u.type === 'prototype' ? 'grid' : ''}">${u.examples.map((e) => exampleHtml(e, u.type === 'prototype')).join('')}</div>
            ${u.type === 'prototype' ? `<div class="more">${moreHtml(u, u.examples.length)}</div>` : ''}
            ${twinHtml(u)}
            ${rateHtml(u.key, u.type === 'prototype' ? 'Оценка всего шаблона' : 'Оценка')}
            ${sourceHtml(u)}
        </article>`;

    // ------------------------------ список ------------------------------

    const units = new Map();  // карточки на экране: ключ -> данные
    let lastKey = '';         // ключ последней показанной карточки
    let lastGroup = '';
    let pager = null;

    const option = (value, label, current) => `<option value="${esc(value)}"${value === (current || '') ? ' selected' : ''}>${esc(label)}</option>`;

    function filterBar() {
        const isBank = route.set === 'bank';
        const topic = topicById(route.topic);
        const select = (name, label, options) => `<label class="field"><span>${label}</span><select data-filter="${name}">${options.map(([v, l]) => option(v, l, route[name])).join('')}</select></label>`;
        return `<section class="glass card filters">
            <label class="field wide"><span>Поиск по тексту</span><input type="search" id="q" value="${esc(route.q)}" placeholder="Условие, варианты, пояснение или ключ"></label>
            ${select('task', 'Номер ЕГЭ', taskOptions())}
            ${select('topic', 'Тема', [['', 'Все темы'], ...allTopics().filter(inTask).map((t) => [t.id, `${topicCode(t) ? `${t.id} ` : ''}${t.name} (${t.questions})`])])}
            ${topic?.lessons.length ? select('lesson', 'Урок', [['', 'Все уроки'], ...topic.lessons.map((l) => [l.id, `${l.id} ${l.name} (${l.questions})`])]) : ''}
            ${select('rating', 'Оценка', [['', 'Любая'], ['none', 'Без оценки'], ['any', 'С оценкой'], ['keep', 'Оставить'], ['fix', 'Исправить'], ['remove', 'Убрать'], ['comment', 'С комментарием'], ...(isBank ? [['flagged', 'Есть пример с ошибкой']] : [])])}
            ${isBank ? select('source', 'Вид', [['', 'Все'], ['question', 'Из уроков'], ['prototype', 'Шаблоны']]) : ''}
            ${isBank ? select('figure', 'Рисунок', [['', 'Не важно'], ['yes', 'С рисунком'], ['no', 'Без рисунка']]) : ''}
            ${select('level', 'Уровень', [['', 'Все'], ...overview.levels.map((l, i) => [String(i), l]).filter(([i]) => allTopics().some((t) => String(t.level) === i))])}
        </section>`;
    }

    async function renderList(mine) {
        const topic = topicById(route.topic);
        const list = allTopics().filter(inTask);
        const at = list.indexOf(topic);
        const nav = (t, icon, label) => (t ? `<a class="chip-btn" href="${href('list', { ...filtersOf(route), topic: t.id, lesson: '' })}" title="${esc(t.name)}">${icon === 'ArrowLeft' ? ic(icon) : ''}${label}${icon === 'ArrowRight' ? ic(icon) : ''}</a>` : '');
        units.clear();
        lastKey = '';
        lastGroup = '';
        const page = await api('units', { ...filtersOf(route), limit: PAGE });
        if (mine !== renderNo) return;
        view.innerHTML = `
            <div class="page-head">
                <div>
                    <p class="eyebrow"><a href="#overview">Обзор тем</a>${topic ? ` · ${esc(overview.levels[topic.level])}${topic.tasks.length ? ` · ЕГЭ ${topic.tasks.map((n) => `№${n} ${esc(taskTitle(n))}`).join(', ')}` : ''}` : ''}</p>
                    <h1 class="title">${topic ? `${topicCode(topic)} ${esc(topic.name)}` : route.task ? `№${esc(route.task)} ${esc(taskTitle(route.task))}` : 'Все вопросы'}</h1>
                </div>
                <div class="head-actions">
                    ${topic ? nav(list[at - 1], 'ArrowLeft', 'Прошлая тема') + nav(list[at + 1], 'ArrowRight', 'Следующая тема') : ''}
                    <a class="btn btn-primary ${page.total ? '' : 'off'}" href="${href('feed', filtersOf(route))}">${ic('Play')}Показать лентой</a>
                </div>
            </div>
            ${filterBar()}
            <p class="found" role="status">${page.total ? `Найдено: <b>${count(page.total, 'карточка', 'карточки', 'карточек')}</b>, в них ${questionsN(page.questions)}. Оценено карточек: ${num(page.rated)}.` : ''}</p>
            <div id="list"></div>
            <div id="tail" class="tail"></div>`;
        if (!page.total) {
            $('list').innerHTML = `<div class="glass card empty">${ic('SearchX')}<p><b>Таких вопросов нет.</b><br>Измените поиск или сбросьте фильтры.</p>
                <a class="btn btn-soft" href="${href('list', { set: route.set, task: route.task, topic: route.topic })}">Сбросить фильтры</a></div>`;
            return;
        }
        appendUnits(page);
    }

    function appendUnits(page) {
        let html = '';
        for (const u of page.units) {
            units.set(u.key, { ...u, shown: u.examples.length });
            rememberUnit(u);
            const group = u.lesson || u.topic;
            if (group !== lastGroup) {
                html += `<h2 class="lesson-title">${u.lesson ? `<span class="l-id">${u.lesson}</span>${esc(u.lessonName)}` : esc(u.topicName)}${route.topic || !u.lesson ? '' : `<span class="muted">${esc(u.topicName)}</span>`}</h2>`;
                lastGroup = group;
            }
            html += unitHtml(u);
            lastKey = u.key;
        }
        const box = document.createElement('div');
        box.className = 'chunk';
        box.innerHTML = html;
        $('list').append(box);
        paintAll(box);
        pager?.disconnect();
        $('tail').innerHTML = page.more ? `<button type="button" class="btn btn-soft" data-act="more-units">Показать ещё</button>` : '<p class="muted">Это все вопросы по выбранным условиям</p>';
        if (page.more) {
            pager = new IntersectionObserver((entries) => { if (entries.some((e) => e.isIntersecting)) moreUnits(); }, { rootMargin: '900px' });
            pager.observe($('tail'));
        }
    }

    async function moreUnits() {
        const mine = renderNo;
        pager?.disconnect();
        $('tail').innerHTML = '<p class="muted">Загружаю…</p>';
        try {
            const page = await api('units', { ...filtersOf(route), after: lastKey, limit: PAGE });
            if (mine === renderNo) appendUnits(page);
        } catch (e) {
            if (mine === renderNo) $('tail').innerHTML = `<p class="muted">${esc(e.message)}</p><button type="button" class="btn btn-soft" data-act="more-units">Повторить</button>`;
        }
    }

    // условия, которые сужают сами примеры шаблона, а не только список карточек
    const narrow = () => ({
        ...Object.fromEntries(['q', 'figure'].filter((k) => route[k]).map((k) => [k, route[k]])),
        ...(route.rating === 'flagged' ? { rating: 'flagged' } : {}),
    });

    async function moreExamples(button) {
        const card = button.closest('.u-card');
        const u = units.get(card.dataset.key);
        button.disabled = true;
        try {
            const next = await api('unit', { key: u.key, offset: u.shown, limit: MORE_EXAMPLES, ...narrow() });
            rememberUnit(next);
            u.shown += next.examples.length;
            const grid = card.querySelector('.examples');
            grid.insertAdjacentHTML('beforeend', next.examples.map((e) => exampleHtml(e, true)).join(''));
            card.querySelector('.more').innerHTML = moreHtml(u, u.shown);
            paintAll(grid);
        } catch (e) {
            button.disabled = false;
            button.textContent = `${e.message}. Повторить`;
        }
    }

    // ------------------------------ лента ------------------------------

    let feed = null;  // { keys, at, cards: Map(ключ -> карточка) }

    const shuffled = (list) => {
        const a = [...list];
        for (let i = a.length - 1; i > 0; i--) {
            const j = Math.floor(Math.random() * (i + 1));
            [a[i], a[j]] = [a[j], a[i]];
        }
        return a;
    };

    const FEED_RATING = { none: 'без оценки', any: 'с оценкой', keep: '«оставить»', fix: '«исправить»', remove: '«убрать»', comment: 'с комментарием', flagged: 'с отмеченной ошибкой' };

    async function renderFeed(mine) {
        const { keys } = await api('queue', filtersOf(route));
        if (mine !== renderNo) return;
        feed = { keys: store.get('shuffle', false) ? shuffled(keys) : keys, at: 0, cards: new Map() };
        const topic = topicById(route.topic);
        const back = href('list', { ...filtersOf(route), rating: route.rating === 'none' ? '' : route.rating });
        const only = route.rating === 'none';
        view.innerHTML = `
            <div class="feed">
                <div class="glass card feed-bar">
                    <a class="chip-btn" href="${topic || route.task || route.q ? back : '#overview'}">${ic('ArrowLeft')}${topic || route.task || route.q ? 'К списку' : 'К обзору'}</a>
                    <div class="feed-name"><b>${topic ? `${topicCode(topic)} ${esc(topic.name)}` : route.task ? `№${esc(route.task)} ${esc(taskTitle(route.task))}` : 'Все темы ЕГЭ'}</b>
                        <span>${[route.lesson && `урок ${esc(route.lesson)}`, FEED_RATING[route.rating], route.q && `поиск «${esc(route.q)}»`].filter(Boolean).join(' · ') || 'все карточки'}</span></div>
                    <span class="feed-pos" id="feed-pos"></span>
                </div>
                <div class="feed-opts">
                    <label><input type="checkbox" id="only-new" ${only ? 'checked' : ''}>Только без оценки</label>
                    <label><input type="checkbox" id="shuffle" ${store.get('shuffle', false) ? 'checked' : ''}>Вперемешку</label>
                    <label><input type="checkbox" id="auto" ${store.get('auto', true) ? 'checked' : ''}>После «Оставить» — сразу дальше</label>
                </div>
                <div id="slot"></div>
                <p class="keys"><kbd>1</kbd>–<kbd>4</kbd> ответ, после ответа — причина · <kbd>Q</kbd> оставить <kbd>W</kbd> исправить <kbd>E</kbd> убрать ·
                    <kbd>Enter</kbd> дальше <kbd>←</kbd> назад · <kbd>R</kbd> другой пример <kbd>F</kbd> ошибка в примере · <kbd>C</kbd> комментарий, <kbd>Esc</kbd> выйти из него</p>
            </div>`;
        await showCard();
    }

    const loadCard = async (key) => {
        if (feed.cards.has(key)) return feed.cards.get(key);
        const into = feed;
        const u = await api('unit', { key, limit: 4, ...narrow() });
        rememberUnit(u);
        const card = { u, ex: 0, picked: null, order: shuffled(u.examples[0].options.keys()) };
        if (!into.cards.has(key)) into.cards.set(key, card);
        return into.cards.get(key);
    };

    const currentKey = () => feed?.keys[feed.at];
    const currentCard = () => (route.screen === 'feed' && feed ? feed.cards.get(currentKey()) : null);

    async function showCard() {
        const mine = renderNo;
        const key = currentKey();
        $('feed-pos').textContent = key ? `${num(feed.at + 1)} из ${num(feed.keys.length)}` : '';
        if (!key) {
            const n = feed.keys.length;
            $('slot').innerHTML = `<div class="glass card empty">${ic('PartyPopper')}<p><b>${n ? 'Лента закончилась.' : 'Здесь пусто.'}</b><br>
                ${n ? `Просмотрено карточек: ${num(n)}.` : 'По этим условиям карточек нет.'}</p>
                <div class="head-actions">${n ? `<button type="button" class="btn btn-soft" data-act="prev">${ic('ArrowLeft')}К последней</button>` : ''}<a class="btn btn-primary" href="#overview">К обзору тем</a></div></div>`;
            return;
        }
        try {
            await loadCard(key);
        } catch (e) {
            if (mine === renderNo && key === currentKey()) $('slot').innerHTML = `<div class="glass card empty"><p>${esc(e.message)}</p><button type="button" class="btn btn-soft" data-act="again">Повторить</button></div>`;
            return;
        }
        if (mine !== renderNo || key !== currentKey()) return;
        paintCard();
        const next = feed.keys[feed.at + 1];
        if (next) loadCard(next).catch(() => { /* загрузим, когда дойдём */ });
    }

    function paintCard() {
        const c = currentCard();
        const { u } = c;
        const e = u.examples[c.ex];
        const isProto = u.type === 'prototype';
        const answered = c.picked !== null;
        const optionClass = (o) => (!answered ? '' : o === 0 ? 'is-right' : o === c.picked ? 'is-wrong' : '');
        const verdictText = c.picked === 0 ? 'Верно.' : c.picked === -1 ? 'Ответ показан.' : 'Неверно.';
        $('slot').innerHTML = `<article class="glass card u-card q-card" data-key="${esc(u.key)}">
            <div class="tags"><span class="tag lesson-tag">${u.lesson ? `${u.lesson} ${esc(u.lessonName)}` : esc(u.topicName)}</span>${unitTags(u)}</div>
            <p class="q-text">${tx(e.q)}</p>
            ${figureHtml(e)}
            <div class="options">${c.order.map((o, i) => `<button type="button" class="option ${optionClass(o)}" data-act="answer" data-o="${o}" ${answered ? 'disabled' : ''}>
                <span class="opt-letter">${LETTERS[i]}</span><span class="opt-text">${tx(e.options[o])}</span>${answered && o === 0 ? ic('Check') : ''}</button>`).join('')}</div>
            ${answered ? `<div class="fb ${c.picked === 0 ? 'ok' : c.picked === -1 ? 'shown' : 'bad'}"><span><b>${verdictText}</b> ${e.explain ? tx(e.explain) : 'Пояснения нет.'}</span></div>` : ''}
            ${e.hint ? `<p class="ex-note"><b>Подсказка.</b> ${tx(e.hint)}</p>` : ''}
            <div class="q-tools">
                ${answered ? '' : `<button type="button" class="chip-btn" data-act="reveal">${ic('Eye')}Показать ответ<kbd>0</kbd></button>`}
                ${isProto && u.matched > 1 ? `<button type="button" class="chip-btn" data-act="another">${ic('RefreshCw')}Другой пример<kbd>R</kbd></button>` : ''}
                ${isProto ? flagHtml(e.key, true) : ''}
            </div>
            ${twinHtml(u)}
            ${rateHtml(u.key, isProto ? 'Оценка всего шаблона' : 'Оценка', true)}
            <div class="q-foot">
                <button type="button" class="btn btn-soft" data-act="prev" ${feed.at ? '' : 'disabled'}>${ic('ArrowLeft')}Назад</button>
                <button type="button" class="btn btn-primary" data-act="next">Дальше${ic('ArrowRight')}</button>
            </div>
            ${sourceHtml({ ...u, key: e.key })}
        </article>`;
        paintAll($('slot'));
    }

    function answer(o) {
        const c = currentCard();
        if (!c || c.picked !== null) return;
        c.picked = o;
        paintCard();
    }

    async function another() {
        const c = currentCard();
        if (!c || c.u.type !== 'prototype' || c.u.matched < 2) return;
        const { u } = c;
        if (c.ex + 1 === u.examples.length && u.examples.length < u.matched) {
            if (c.busy) return;
            c.busy = true;
            try {
                const next = await api('unit', { key: u.key, offset: u.examples.length, limit: 8, ...narrow() });
                rememberUnit(next);
                u.examples.push(...next.examples);
            } catch { return; } finally { c.busy = false; }
        }
        c.ex = (c.ex + 1) % u.examples.length;
        c.picked = null;
        c.order = shuffled(u.examples[c.ex].options.keys());
        if (currentCard() === c) paintCard();
    }

    function go(step) {
        const at = feed.at + step;
        if (at < 0 || at > feed.keys.length) return;
        feed.at = at;
        scrollTo({ top: 0 });
        showCard();
    }

    async function rateInFeed(v) {
        const key = currentKey();
        const on = ratingOf(key).verdict !== v;
        const ok = await setVerdict(key, v);
        // дальше — только если оценка действительно записана
        if (ok && on && v === 'keep' && store.get('auto', true)) {
            setTimeout(() => { if (route.screen === 'feed' && currentKey() === key && ratingOf(key).verdict === 'keep') go(1); }, 250);
        }
    }

    // ------------------------------ события ------------------------------

    const ACTIONS = {
        retry: () => (dirty.size ? flush() : ping()),
        reload: render,
        verdict: (el) => {
            const key = el.closest('[data-rate]').dataset.rate;
            return route.screen === 'feed' ? rateInFeed(el.dataset.v) : setVerdict(key, el.dataset.v);
        },
        reason: (el) => toggleReason(el.closest('[data-rate]').dataset.rate, el.dataset.r),
        flag: (el) => {
            const box = el.closest('[data-flag]');
            if (ratingOf(box.dataset.flag).verdict) box.querySelector('.comment').value = '';
            toggleFlag(box.dataset.flag);
        },
        'open-topic': (el) => {
            const { id } = el.dataset;
            if (!openTopics.delete(id)) openTopics.add(id);
            renderTopicTable();
            document.querySelector(`[data-act="open-topic"][data-id="${CSS.escape(id)}"]`)?.focus();
        },
        'more-units': moreUnits,
        'more-examples': moreExamples,
        answer: (el) => answer(Number(el.dataset.o)),
        reveal: () => answer(-1),
        another,
        next: () => go(1),
        prev: () => go(-1),
        again: showCard,
    };

    document.addEventListener('click', (ev) => {
        const el = ev.target.closest('[data-act]');
        if (el && el.tagName !== 'TEXTAREA') ACTIONS[el.dataset.act]?.(el);
        const show = ev.target.closest('[data-show]');
        if (show) { overviewShow = show.dataset.show; renderTopicTable(); }
    });

    const grow = (el) => { el.style.height = 'auto'; el.style.height = `${el.scrollHeight + 2}px`; };

    document.addEventListener('input', (ev) => {
        const el = ev.target;
        if (el.dataset.act === 'comment') {
            const box = el.closest('[data-rate], [data-flag]');
            grow(el);
            change(box.dataset.rate || box.dataset.flag, { comment: el.value }, 500);
        }
        if (el.id === 'few' && Number(el.value) >= 1) { store.set(`few:${route.set}`, Number(el.value)); renderTopicTable(); }
        if (el.id === 'q') {
            clearTimeout(searchTimer);
            searchTimer = setTimeout(() => search(el.value), 350);
        }
    });
    document.addEventListener('focusin', (ev) => { if (ev.target.dataset?.act === 'comment') grow(ev.target); });
    document.addEventListener('focusout', (ev) => { if (ev.target.dataset?.act === 'comment' && dirty.size) flush(); });

    let searchTimer = 0;
    async function search(text) {
        if (route.screen !== 'list' || (route.q || '') === text.trim()) return;
        // меняем адрес без новой записи в истории и возвращаем курсор в поле
        history.replaceState(null, '', href('list', { ...route, q: text.trim() }));
        await render();
        const input = $('q');
        if (input) { input.focus(); input.setSelectionRange(input.value.length, input.value.length); }
    }

    document.addEventListener('change', (ev) => {
        const el = ev.target;
        if (el.dataset.filter) {
            const next = { ...route, [el.dataset.filter]: el.value };
            if (el.dataset.filter === 'topic') next.lesson = '';
            // выбранная тема не из этого номера — сбрасываем её, иначе список будет пустым
            if (el.dataset.filter === 'task' && el.value && !topicById(route.topic)?.tasks.map(String).includes(el.value)) { next.topic = ''; next.lesson = ''; }
            location.hash = route.screen === 'overview' ? href('overview', { set: route.set, task: next.task }) : href('list', next);
        }
        if (el.id === 'only-new') location.hash = href('feed', { ...route, rating: el.checked ? 'none' : '' });
        if (el.id === 'shuffle') { store.set('shuffle', el.checked); el.blur(); render(); }
        if (el.id === 'auto') { store.set('auto', el.checked); el.blur(); }
    });

    $('sets').addEventListener('click', (ev) => {
        const set = ev.target.closest('[data-set]')?.dataset.set;
        if (!set || set === route.set) return;
        store.set('set', set);
        // в другом наборе может не быть такой темы и такого фильтра — оставляем только тему программы и поиск
        const keep = /^\d+\.\d+$/.test(route.topic || '') ? { topic: route.topic, lesson: route.lesson } : {};
        const target = route.screen === 'overview' ? href('overview', { set, task: route.task })
            : href(route.screen, { set, task: route.task, ...keep, q: route.q, level: route.level, rating: route.rating === 'flagged' ? '' : route.rating });
        location.hash = target;
    });

    document.addEventListener('keydown', (ev) => {
        if (ev.ctrlKey || ev.metaKey || ev.altKey) return;
        const typing = ev.target.matches('textarea, select, input:not([type="checkbox"])');
        if (typing) {
            if (ev.key === 'Escape' && ev.target.matches('textarea')) ev.target.blur();
            return;
        }
        const c = currentCard();
        if (route.screen !== 'feed' || !feed) return;
        if (ev.code === 'ArrowLeft') { ev.preventDefault(); if (!ev.repeat) go(-1); return; }
        if (!c) return;
        // Enter и пробел на кнопке, выбранной с клавиатуры, нажимают её саму
        const onControl = ev.target.matches('button:focus-visible, a:focus-visible');
        if ((ev.code === 'Enter' || ev.code === 'NumpadEnter') && onControl) return;
        const digit = /^(?:Digit|Numpad)(\d)$/.exec(ev.code)?.[1];
        const action = {
            Enter: () => go(1), NumpadEnter: () => go(1), ArrowRight: () => go(1),
            KeyQ: () => rateInFeed('keep'), KeyW: () => rateInFeed('fix'), KeyE: () => rateInFeed('remove'),
            KeyR: another,
            KeyF: () => document.querySelector('#slot .flag-btn')?.click(),
            KeyC: () => document.querySelector('#slot [data-rate] .comment').focus(),
        }[ev.code];
        if (!action && digit === undefined) return;
        ev.preventDefault();
        if (ev.repeat) return;
        if (action) { action(); return; }
        if (c.picked === null) {
            if (digit === '0') answer(-1);
            else if (c.order[digit - 1] !== undefined) answer(c.order[digit - 1]);
        } else if (REASONS[digit - 1] && ['fix', 'remove'].includes(ratingOf(currentKey()).verdict)) {
            toggleReason(currentKey(), REASONS[digit - 1][0]);
        }
    });

    const themeButton = $('theme-toggle');
    const paintTheme = () => { themeButton.innerHTML = ic(document.documentElement.dataset.theme === 'dark' ? 'Sun' : 'Moon'); };
    themeButton.addEventListener('click', () => {
        const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
        document.documentElement.dataset.theme = next;
        try { localStorage.setItem('concept-theme', next); } catch { /* приватное окно */ }
        paintTheme();
    });

    addEventListener('hashchange', () => { scrollTo({ top: 0 }); render(); });
    addEventListener('beforeunload', (ev) => { if (dirty.size) { flush(); ev.preventDefault(); } });
    setInterval(ping, 10000);

    paintTheme();
    paintSaveState();
    render();
})();
