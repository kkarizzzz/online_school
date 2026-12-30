// Концепт «Быстрое повторение по урокам»: вопросы только из пройденных уроков теории.
// Режимы: всё пройденное (слабые вопросы чаще), свежие уроки, работа над ошибками и одна тема.
// Вопрос с ошибкой возвращается через несколько карточек. Прогресс по теории в концепте задаётся
// демо-селектом, на сайте он придёт с сервера (пройденные уроки ученика).

const DATA = window.REVIEW_DATA;
const QUESTIONS = DATA.questions;
const LETTERS = ['А', 'Б', 'В', 'Г', 'Д'];
const RETRY_AFTER = [3, 5];  // через сколько карточек вернуть вопрос с ошибкой
const FRESH_LESSONS = 8;     // сколько последних уроков в режиме «Свежие уроки»
const HISTORY_LIMIT = 50;
const RECENT_SHOWN = 5;
const KEY = {
    passed: 'concept-review2:passed',
    sessions: 'concept-review2:sessions',
    qstats: 'concept-review2:qstats',
};
const LESSON_URL = (id) => `../../lesson_page/static/index.html?id=${encodeURIComponent(id)}`;

// Уроки по порядку дороги и где какой урок/тема
const LESSONS = DATA.topics.flatMap((t) => t.lessons.map((l) => ({ ...l, topic: t.id })));
const LESSON_INDEX = new Map(LESSONS.map((l, i) => [l.id, i]));
const LESSON_BY_ID = new Map(LESSONS.map((l) => [l.id, l]));
const TOPIC_BY_ID = new Map(DATA.topics.map((t) => [t.id, t]));

const MODES = {
    all: {
        label: 'Всё пройденное', icon: 'shuffle', accent: true,
        desc: 'Вопросы по всем пройденным урокам. Где ошибались — спросим чаще.',
    },
    fresh: {
        label: 'Свежие уроки', icon: 'sparkles',
        desc: `Последние ${FRESH_LESSONS} пройденных уроков — закрепить, пока не забылось.`,
    },
    weak: {
        label: 'Работа над ошибками', icon: 'target',
        desc: 'Только вопросы, на которых вы ошибались и ещё не исправились.',
    },
};

const state = {
    mode: null,      // all | fresh | weak | topic
    topic: null,     // id темы для режима topic
    pool: [],
    queue: [],       // { id, retry }
    current: null,   // { id, retry, order, picked, hinted }
    lastId: null,
    count: 0,
    session: null,
};

const $ = (id) => document.getElementById(id);
const icons = () => lucide.createIcons();
const tx = (s) => window.mathText(s);

const plural = (n, one, few, many) => {
    const m10 = n % 10, m100 = n % 100;
    if (m10 === 1 && m100 !== 11) return one;
    if (m10 >= 2 && m10 <= 4 && (m100 < 12 || m100 > 14)) return few;
    return many;
};

function shuffle(arr) {
    const a = [...arr];
    for (let i = a.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
}

const randInt = (min, max) => min + Math.floor(Math.random() * (max - min + 1));
const percent = (part, total) => (total ? Math.round((part / total) * 100) : 0);
const accuracyLevel = (p) => (p >= 80 ? 'ok' : p >= 50 ? 'warn' : 'bad');

// ----------------------------------- хранилище -----------------------------------

function load(key, fallback) {
    try {
        const v = JSON.parse(localStorage.getItem(key));
        return v ?? fallback;
    } catch {
        return fallback;
    }
}

function save(key, value) {
    try { localStorage.setItem(key, JSON.stringify(value)); } catch { /* приватный режим */ }
}

/** Индекс последнего пройденного урока в дороге (по умолчанию пройдено всё — доступны все темы) */
function passedIndex() {
    const id = load(KEY.passed, null);
    if (LESSON_INDEX.has(id)) return LESSON_INDEX.get(id);
    return LESSONS.length - 1;
}

const passedLessons = () => new Set(LESSONS.slice(0, passedIndex() + 1).map((l) => l.id));

/** Статистика по вопросам: { id: { seen, right, wrong, lastOk } } */
const qstats = () => load(KEY.qstats, {});

function recordAnswer(id, ok) {
    const all = qstats();
    const s = all[id] ?? { seen: 0, right: 0, wrong: 0, lastOk: null };
    s.seen += 1;
    s[ok ? 'right' : 'wrong'] += 1;
    s.lastOk = ok;
    all[id] = s;
    save(KEY.qstats, all);
}

const isWeak = (s) => s && s.lastOk === false;

function saveSession() {
    const s = state.session;
    const list = load(KEY.sessions, []).filter((x) => x.id !== s.id);
    list.push({ id: s.id, mode: s.mode, topic: s.topic, started: s.started, answers: s.answers, correct: s.correct, bestStreak: s.bestStreak });
    save(KEY.sessions, list.slice(-HISTORY_LIMIT));
}

// ----------------------------------- пулы вопросов -----------------------------------

function poolOf(mode, topic) {
    const passed = passedLessons();
    const inPassed = QUESTIONS.map((q, i) => i).filter((i) => passed.has(QUESTIONS[i].lesson));
    if (mode === 'all') return inPassed;
    if (mode === 'topic') return inPassed.filter((i) => QUESTIONS[i].topic === topic);
    if (mode === 'weak') {
        const st = qstats();
        return inPassed.filter((i) => isWeak(st[QUESTIONS[i].id]));
    }
    if (mode === 'fresh') {
        const last = passedIndex();
        const fresh = new Set(LESSONS.slice(Math.max(0, last - FRESH_LESSONS + 1), last + 1).map((l) => l.id));
        return inPassed.filter((i) => fresh.has(QUESTIONS[i].lesson));
    }
    return [];
}

/** Порядок круга: случайный, но с весами — новые и «ошибочные» вопросы раньше, уверенно решённые позже */
function orderRound(ids) {
    const st = qstats();
    const weight = (i) => {
        const s = st[QUESTIONS[i].id];
        if (!s) return 2;                                   // ещё не видели
        if (s.lastOk === false) return 4;                   // последняя попытка с ошибкой
        return 1 + s.wrong / (s.seen + 1);                  // когда-то ошибались — чуть чаще
    };
    return ids
        .map((i) => ({ i, key: Math.random() ** (1 / weight(i)) }))
        .sort((a, b) => b.key - a.key)
        .map((x) => x.i);
}

// ----------------------------------- старт -----------------------------------

function formatWhen(ts) {
    const d = new Date(ts);
    const time = d.toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' });
    const dayStart = (x) => new Date(x.getFullYear(), x.getMonth(), x.getDate()).getTime();
    const days = Math.round((dayStart(new Date()) - dayStart(d)) / 86400000);
    if (days === 0) return `Сегодня, ${time}`;
    if (days === 1) return `Вчера, ${time}`;
    return `${d.toLocaleDateString('ru-RU', { day: 'numeric', month: 'short' })}, ${time}`;
}

const sessionTitle = (s) => (s.mode === 'topic' ? TOPIC_BY_ID.get(s.topic)?.name ?? 'Тема' : MODES[s.mode]?.label ?? '');
const sessionIcon = (s) => (s.mode === 'topic' ? 'book-open' : MODES[s.mode]?.icon ?? 'repeat');

function renderProgress() {
    const idx = passedIndex();
    const lesson = LESSONS[idx];
    const topic = TOPIC_BY_ID.get(lesson.topic);
    const n = idx + 1;
    $('progress-value').innerHTML = `
        <b>${n} ${plural(n, 'урок', 'урока', 'уроков')}</b> из ${LESSONS.length}
        <span class="progress-last">· последний: ${lesson.id} ${lesson.name} (${topic.name})</span>`;
    $('progress-fill').style.width = `${(n / LESSONS.length) * 100}%`;

    const sel = $('passed-select');
    if (!sel.options.length) {
        sel.innerHTML = DATA.topics.map((t) => `
            <optgroup label="${t.id} ${t.name}">
                ${t.lessons.map((l) => `<option value="${l.id}">${l.id} ${l.name}</option>`).join('')}
            </optgroup>`).join('');
        sel.addEventListener('change', () => {
            save(KEY.passed, sel.value);
            showStart();
        });
    }
    sel.value = lesson.id;
}

function renderModes(sessions) {
    $('modes').innerHTML = Object.entries(MODES).map(([key, m]) => {
        const n = poolOf(key).length;
        const last = sessions.filter((s) => s.mode === key).at(-1);
        const lastText = key === 'weak' && !n
            ? 'Ошибок нет'
            : last ? `В прошлый раз ${percent(last.correct, last.answers)}%` : 'Ещё не проходили';
        return `
            <button type="button" class="mode-card ${m.accent ? 'accent' : ''}" data-mode="${key}" ${n ? '' : 'disabled'}>
                <span class="glow"></span>
                <span class="mode-head">
                    <span class="mode-ico"><i data-lucide="${m.icon}"></i></span>
                    <span class="mode-arrow"><i data-lucide="arrow-up-right"></i></span>
                </span>
                <span class="mode-body">
                    <span class="mode-title">${m.label}</span>
                    <span class="mode-desc">${m.desc}</span>
                </span>
                <span class="mode-foot">
                    <span>${n} ${plural(n, 'вопрос', 'вопроса', 'вопросов')}</span>
                    <span class="dot">·</span>
                    <span>${lastText}</span>
                </span>
            </button>`;
    }).join('');
    $('modes').querySelectorAll('[data-mode]').forEach((btn) => {
        btn.addEventListener('click', () => startFeed(btn.dataset.mode));
    });
}

function renderTopics() {
    const passed = passedLessons();
    const st = qstats();
    const rows = DATA.topics
        .map((t) => {
            const lessons = t.lessons.filter((l) => passed.has(l.id));
            if (!lessons.length) return null;
            const qs = QUESTIONS.filter((q) => q.topic === t.id && passed.has(q.lesson));
            const seen = qs.filter((q) => st[q.id]);
            const right = seen.filter((q) => st[q.id].lastOk).length;
            const weak = seen.filter((q) => isWeak(st[q.id])).length;
            const partial = lessons.length < t.lessons.length;
            return { t, lessons, qs, seen, right, weak, partial };
        })
        .filter(Boolean)
        .reverse(); // свежие темы сверху

    $('topics-sub').textContent = `${rows.length} ${plural(rows.length, 'тема', 'темы', 'тем')}`;
    $('topics').innerHTML = rows.map((r) => {
        const p = percent(r.right, r.seen.length);
        const status = !r.seen.length
            ? '<span class="pill none" title="Ещё не повторяли">—</span>'
            : `<span class="pill ${accuracyLevel(p)}">${p}%</span>`;
        return `
            <li>
                <button type="button" class="topic-row" data-topic="${r.t.id}">
                    <span class="topic-id">${r.t.id}</span>
                    <span class="topic-text">
                        <span class="topic-name">${r.t.name}</span>
                        <span class="topic-meta">
                            ${r.lessons.length}${r.partial ? ` из ${r.t.lessons.length}` : ''} ${plural(r.lessons.length, 'урок', 'урока', 'уроков')}
                            · ${r.qs.length} ${plural(r.qs.length, 'вопрос', 'вопроса', 'вопросов')}
                            ${r.weak ? `· <span class="topic-weak">${r.weak} с ошибкой</span>` : ''}
                        </span>
                    </span>
                    ${status}
                    <i data-lucide="chevron-right" class="topic-go"></i>
                </button>
            </li>`;
    }).join('');
    $('topics').querySelectorAll('[data-topic]').forEach((btn) => {
        btn.addEventListener('click', () => startFeed('topic', btn.dataset.topic));
    });
}

function historyHtml(sessions) {
    if (!sessions.length) {
        return `
            <div class="history-empty">
                <i data-lucide="chart-no-axes-column"></i>
                <p>Здесь появится статистика, когда вы ответите хотя бы на один вопрос.</p>
            </div>`;
    }
    const answers = sessions.reduce((sum, s) => sum + s.answers, 0);
    const correct = sessions.reduce((sum, s) => sum + s.correct, 0);
    const best = Math.max(...sessions.map((s) => s.bestStreak));
    const tiles = [
        { icon: 'repeat', value: sessions.length, label: plural(sessions.length, 'повторение', 'повторения', 'повторений') },
        { icon: 'list-checks', value: answers, label: plural(answers, 'ответ', 'ответа', 'ответов') },
        { icon: 'target', value: `${percent(correct, answers)}%`, label: 'точность' },
        { icon: 'flame', value: best, label: 'лучшая серия', cls: 'streak' },
    ];
    const recent = sessions.slice(-RECENT_SHOWN).reverse();
    return `
        <div class="tiles">
            ${tiles.map((t) => `
                <div class="tile ${t.cls ?? ''}">
                    <i data-lucide="${t.icon}"></i>
                    <span class="tile-value">${t.value}</span>
                    <span class="tile-label">${t.label}</span>
                </div>`).join('')}
        </div>
        <h3 class="c-title">Последние</h3>
        <ul class="recent">
            ${recent.map((s) => {
                const p = percent(s.correct, s.answers);
                return `
                    <li class="recent-row">
                        <span class="recent-ico"><i data-lucide="${sessionIcon(s)}"></i></span>
                        <span class="recent-text">
                            <span class="recent-mode">${sessionTitle(s)}</span>
                            <span class="recent-when">${formatWhen(s.started)}</span>
                        </span>
                        <span class="recent-count">${s.correct} из ${s.answers}</span>
                        <span class="pill ${accuracyLevel(p)}">${p}%</span>
                    </li>`;
            }).join('')}
        </ul>`;
}

function showStart() {
    state.mode = null;
    state.current = null;
    history.replaceState(null, '', location.pathname);

    const sessions = load(KEY.sessions, []);
    renderProgress();
    renderModes(sessions);
    renderTopics();
    $('history').innerHTML = historyHtml(sessions);
    showScreen('start');
    icons();
}

function showScreen(name) {
    $('start').hidden = name !== 'start';
    $('feed').hidden = name !== 'feed';
    window.scrollTo({ top: 0 });
}

// ----------------------------------- лента -----------------------------------

function startFeed(mode, topic = null) {
    const pool = poolOf(mode, topic);
    if (!pool.length) { showStart(); return; }

    state.mode = mode;
    state.topic = topic;
    state.pool = pool;
    state.queue = [];
    state.lastId = null;
    state.count = 0;
    state.session = { id: Date.now(), mode, topic, started: Date.now(), answers: 0, correct: 0, streak: 0, bestStreak: 0 };
    history.replaceState(null, '', mode === 'topic' ? `?mode=topic&t=${topic}` : `?mode=${mode}`);

    const label = mode === 'topic' ? `${topic} ${TOPIC_BY_ID.get(topic).name}` : MODES[mode].label;
    const icon = mode === 'topic' ? 'book-open' : MODES[mode].icon;
    $('feed-mode').innerHTML = `
        <span class="fm-ico ${MODES[mode]?.accent ? 'accent' : ''}"><i data-lucide="${icon}"></i></span>
        <span class="fm-text">
            <span class="fm-label">Повторение · ${pool.length} ${plural(pool.length, 'вопрос', 'вопроса', 'вопросов')}</span>
            <span class="fm-name">${label}</span>
        </span>`;

    renderStats();
    showScreen('feed');
    showCard();
}

function nextQuestion() {
    if (!state.queue.length) {
        // В «Работе над ошибками» исправленные вопросы уходят из круга
        if (state.mode === 'weak') {
            const st = qstats();
            const left = state.pool.filter((i) => isWeak(st[QUESTIONS[i].id]));
            if (!left.length) return null;
            state.pool = left;
        }
        const ids = orderRound(state.pool);
        if (ids[0] === state.lastId && ids.length > 1) ids.push(ids.shift());
        state.queue = ids.map((id) => ({ id, retry: false }));
    }
    const item = state.queue.shift();
    state.lastId = item.id;
    return item;
}

function scheduleRetry(id) {
    state.queue = state.queue.filter((q) => q.id !== id);
    const pos = Math.min(randInt(...RETRY_AFTER) - 1, state.queue.length);
    state.queue.splice(pos, 0, { id, retry: true });
}

function showDone() {
    const s = state.session;
    $('slot').innerHTML = `
        <article class="glass card done-card">
            <span class="done-ico"><i data-lucide="party-popper"></i></span>
            <h2 class="card-title">Все ошибки исправлены</h2>
            <p class="description">За это повторение ${s.correct} из ${s.answers} верно. Продолжите по всему пройденному.</p>
            <div class="done-actions">
                <button type="button" class="btn btn-primary" id="to-all">Всё пройденное<i data-lucide="arrow-right"></i></button>
                <button type="button" class="chip-btn" id="to-start">К режимам</button>
            </div>
        </article>`;
    $('to-all').addEventListener('click', () => startFeed('all'));
    $('to-start').addEventListener('click', showStart);
    icons();
}

function showCard() {
    const item = nextQuestion();
    if (!item) { state.current = null; showDone(); return; }
    const q = QUESTIONS[item.id];
    const lesson = LESSON_BY_ID.get(q.lesson);
    const topic = TOPIC_BY_ID.get(q.topic);
    state.count += 1;
    state.current = { ...item, order: shuffle(q.options.map((_, i) => i)), picked: null };

    $('slot').innerHTML = `
        <article class="glass card q-card">
            <div class="q-head">
                <span class="q-num">Вопрос ${state.count}</span>
                <span class="tag" title="${topic.name}">${topic.name}</span>
                <span class="tag kind-theory" title="Урок ${lesson.id}"><i data-lucide="play"></i>${lesson.id} ${lesson.name}</span>
                ${item.retry ? '<span class="tag retry"><i data-lucide="rotate-ccw"></i>Повтор ошибки</span>' : ''}
            </div>

            <p class="q-text">${tx(q.q)}</p>

            <div class="options ${q.options.length === 3 ? 'three' : ''}" role="group" aria-label="Варианты ответа">
                ${state.current.order.map((oi, pos) => `
                    <button type="button" class="option" data-opt="${oi}">
                        <span class="opt-letter">${LETTERS[pos]}</span>
                        <span class="opt-text">${tx(q.options[oi])}</span>
                    </button>`).join('')}
            </div>

            <div class="q-hint" id="hint"></div>
            <div class="q-feedback" id="feedback"></div>

            <div class="q-foot" id="foot">
                <span class="key-hint">Клавиши <kbd>1</kbd>–<kbd>${q.options.length}</kbd> выбирают ответ</span>
                <span class="foot-btns">
                    ${q.hint ? '<button type="button" class="chip-btn" id="hint-btn"><i data-lucide="lightbulb"></i>Подсказка</button>' : ''}
                    <button type="button" class="chip-btn" id="dont-know"><i data-lucide="circle-help"></i>Не знаю</button>
                </span>
            </div>
        </article>`;

    $('slot').querySelectorAll('[data-opt]').forEach((btn) => {
        btn.addEventListener('click', () => answer(Number(btn.dataset.opt)));
    });
    $('dont-know').addEventListener('click', () => answer(-1));
    $('hint-btn')?.addEventListener('click', (e) => {
        $('hint').innerHTML = `<div class="fb hint"><i data-lucide="lightbulb"></i><div>${tx(q.hint)}</div></div>`;
        e.currentTarget.remove();
        icons();
    });
    icons();
}

/** opt — индекс варианта в банке (0 — правильный), -1 — «Не знаю» */
function answer(opt) {
    const cur = state.current;
    if (!cur || cur.picked !== null) return;
    cur.picked = opt;

    const q = QUESTIONS[cur.id];
    const lesson = LESSON_BY_ID.get(q.lesson);
    const ok = opt === 0;
    const s = state.session;
    s.answers += 1;
    if (ok) {
        s.correct += 1;
        s.streak += 1;
        s.bestStreak = Math.max(s.bestStreak, s.streak);
    } else {
        s.streak = 0;
        scheduleRetry(cur.id);
    }
    recordAnswer(q.id, ok);
    saveSession();
    renderStats(ok);

    const card = $('slot').querySelector('.q-card');
    card.classList.add(ok ? 'is-ok' : opt === -1 ? 'is-shown' : 'is-bad');
    card.querySelectorAll('[data-opt]').forEach((btn) => {
        const oi = Number(btn.dataset.opt);
        btn.disabled = true;
        if (oi === 0) {
            btn.classList.add('is-right');
            btn.insertAdjacentHTML('beforeend', '<i data-lucide="check"></i>');
        } else if (oi === opt) {
            btn.classList.add('is-wrong');
            btn.insertAdjacentHTML('beforeend', '<i data-lucide="x"></i>');
        }
    });
    $('hint').innerHTML = '';

    const title = ok
        ? `Верно!${s.streak >= 3 ? ` Серия ${s.streak} 🔥` : ''}`
        : opt === -1 ? 'Правильный ответ отмечен зелёным.' : 'Неверно.';
    const note = ok ? '' : '<span class="fb-note">Этот вопрос вернётся через пару карточек.</span>';
    $('feedback').innerHTML = `
        <div class="fb ${ok ? 'ok' : opt === -1 ? 'shown' : 'bad'}">
            <i data-lucide="${ok ? 'circle-check' : opt === -1 ? 'info' : 'circle-x'}"></i>
            <div><b>${title}</b> ${tx(q.explain)} ${note}</div>
        </div>`;

    $('foot').innerHTML = `
        <a class="chip-btn" href="${LESSON_URL(lesson.id)}" target="_blank" rel="noopener">
            <i data-lucide="play"></i>${ok ? 'Урок' : 'Пересмотреть урок'}
        </a>
        <button type="button" class="btn btn-primary" id="next">Дальше<i data-lucide="arrow-right"></i></button>`;
    $('next').addEventListener('click', showCard);
    icons();
    $('next').focus({ preventScroll: true });
}

function renderStats(bump) {
    const s = state.session;
    $('stat-total').textContent = s.answers;
    $('stat-accuracy').textContent = s.answers ? `${percent(s.correct, s.answers)}%` : '—';
    $('stat-streak').textContent = s.streak;
    if (bump) {
        const el = $('stat-streak').closest('.stat');
        el.classList.remove('bump');
        void el.offsetWidth;
        el.classList.add('bump');
    }
}

// ----------------------------------- клавиатура -----------------------------------

document.addEventListener('keydown', (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey || e.target.closest?.('input, textarea, select')) return;
    const cur = state.current;
    if (!cur || $('feed').hidden) return;

    if (cur.picked === null) {
        const pos = Number(e.key) - 1;
        if (pos >= 0 && pos < cur.order.length) answer(cur.order[pos]);
    } else if (e.key === 'Enter') {
        e.preventDefault();
        showCard();
    }
});

// ----------------------------------- тема и старт -----------------------------------

$('theme-toggle').addEventListener('click', () => {
    const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.theme = next;
    try { localStorage.setItem('concept-theme', next); } catch { /* приватный режим */ }
});

$('back').addEventListener('click', showStart);

// ?mode=all|fresh|weak или ?mode=topic&t=1.1 — продолжить после перезагрузки
const params = new URLSearchParams(location.search);
const initialMode = params.get('mode');
if (MODES[initialMode]) startFeed(initialMode);
else if (initialMode === 'topic' && TOPIC_BY_ID.has(params.get('t'))) startFeed('topic', params.get('t'));
else showStart();
