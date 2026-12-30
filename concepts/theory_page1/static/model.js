// Модель дороги для концепта «Тропа»: статусы тем, следующий урок, вехи ЕГЭ
(function () {
    const { topics, exam } = window.ROAD;
    const lessons = topics.flatMap((t) => t.lessons);

    // ?progress=N — демо: пройдены первые N% уроков дороги (100 — вся дорога). Без параметра — демо-прогресс из road.js
    const demo = new URLSearchParams(location.search).get('progress');
    const demoPc = demo === null ? null : Math.min(100, Math.max(0, Number(demo) || 0));
    const done = new Set(demoPc === null
        ? window.ROAD.done
        : lessons.slice(0, Math.round((lessons.length * demoPc) / 100)).map((l) => l.id));

    topics.forEach((t, i) => {
        t.order = i + 1;
        t.lessons.forEach((l, j) => { l.topic = t; l.index = j + 1; l.label = `${t.order}.${j + 1}`; });
    });

    const next = lessons.find((l) => !done.has(l.id)) || null;

    const doneIn = (t) => t.lessons.filter((l) => done.has(l.id)).length;
    const status = (t) => {
        const d = doneIn(t);
        if (d === t.lessons.length) return 'done';
        return d || (next && next.topic === t) ? 'progress' : 'todo';
    };

    // Задание ЕГЭ «открывается» после последней темы, которая к нему готовит
    const unlocks = {};
    Object.keys(exam).forEach((n) => {
        const last = [...topics].reverse().find((t) => t.tasks.includes(+n));
        if (last) (unlocks[last.order] ||= []).push(+n);
    });

    const examTopics = (n) => topics.filter((t) => t.tasks.includes(n));
    const examReady = (n) => {
        const ls = examTopics(n).flatMap((t) => t.lessons);
        return ls.length ? ls.filter((l) => done.has(l.id)).length / ls.length : 0;
    };

    const plural = (n, one, few, many) => {
        const m10 = n % 10, m100 = n % 100;
        return m10 === 1 && m100 !== 11 ? one : m10 >= 2 && m10 <= 4 && (m100 < 12 || m100 > 14) ? few : many;
    };

    window.Road = {
        topics, lessons, exam, next, unlocks, demoPc,
        isDone: (l) => done.has(l.id),
        doneIn, status, examTopics, examReady,
        doneCount: lessons.filter((l) => done.has(l.id)).length,
        doneTopics: topics.filter((t) => status(t) === 'done').length,
        percent: Math.round((lessons.filter((l) => done.has(l.id)).length / lessons.length) * 100),
        lessonHref: (l) => `../../lesson_page/static/index.html?id=${l.id}`,
        plural,
        pl: (n, one, few, many) => `${n} ${plural(n, one, few, many)}`,
    };

    // Тема страницы, общая с остальными концептами
    window.toggleTheme = () => {
        const t = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
        document.documentElement.dataset.theme = t;
        try { localStorage.setItem('concept-theme', t); } catch { /* приватный режим */ }
    };
})();

// Список уроков темы
window.renderLessons = (topic) => {
    const R = window.Road;
    return `<ul class="lessons">${topic.lessons.map((l) => {
        const ok = R.isDone(l), nx = R.next === l;
        const cls = ok ? 'is-done' : nx ? 'is-next' : '';
        const ico = ok ? 'circle-check' : nx ? 'circle-play' : 'circle';
        return `<li><a class="lesson ${cls}" href="${R.lessonHref(l)}"><i data-lucide="${ico}"></i>
            <span class="l-name"><span class="l-num">${l.label}</span>${l.name}</span>
            <span class="l-side">${ok ? 'пройден' : nx ? 'дальше →' : l.min + ' мин'}</span></a></li>`;
    }).join('')}</ul>`;
};

/* ------------------------------ звания ------------------------------ */
(function () {
    const R = window.Road;
    // Порог — доля пройденных уроков дороги, %
    const RANKS = [
        { name: 'Новичок', from: 0, icon: 'sprout', c: '#2fa86a', text: 'Первые шаги по дороге' },
        { name: 'Ученик', from: 10, icon: 'book-open', c: '#1b9aaa', text: 'База уже под ногами' },
        { name: 'Умник', from: 25, icon: 'lightbulb', c: '#4b55f0', text: 'Фундамент 7–9 класса покорён' },
        { name: 'Знаток', from: 45, icon: 'brain', c: '#8a4fe8', text: 'Первая часть ЕГЭ — своя территория' },
        { name: 'Мастер', from: 65, icon: 'zap', c: '#e86a2c', text: 'Вторая часть больше не пугает' },
        { name: 'Гуру', from: 85, icon: 'crown', c: '#d49a00', text: 'Почти вся программа за плечами' },
        { name: 'Сотка', from: 100, icon: 'trophy', c: '#c9a227', text: 'Дорога пройдена целиком' },
    ];
    const pc = (R.doneCount / R.lessons.length) * 100;
    const idx = RANKS.reduce((acc, r, i) => (pc >= r.from ? i : acc), 0);
    const next = RANKS[idx + 1] || null;
    const needFor = (r) => Math.ceil((r.from / 100) * R.lessons.length);

    Object.assign(R, {
        ranks: RANKS,
        rank: RANKS[idx],
        rankIndex: idx,
        nextRank: next,
        toNextRank: next ? needFor(next) - R.doneCount : 0,
        // Доля пути от текущего звания до следующего
        rankProgress: next ? (R.doneCount - needFor(RANKS[idx])) / (needFor(next) - needFor(RANKS[idx])) : 1,
    });

    // Аватар звания: круг в тоне звания и тонкая иконка
    window.rankPic = (rank, { locked = false, cls = '' } = {}) =>
        `<span class="rank-pic ${locked ? 'locked' : ''} ${cls}" style="--c:${rank.c}" role="img" aria-label="Звание «${rank.name}»">
            <i data-lucide="${locked ? 'lock' : rank.icon}"></i></span>`;

    // Карточка звания: аватар, название, сколько до следующего и шкала из ступеней-званий
    window.renderRank = () => {
        const r = R.rank;
        const nx = R.nextRank;
        const steps = R.ranks.slice(0, -1).map((x, i) => {
            const fill = i < R.rankIndex ? 100 : i === R.rankIndex ? Math.round(R.rankProgress * 100) : 0;
            return `<span class="rank-step" title="${x.name} → ${R.ranks[i + 1].name}"><i style="width:${fill}%"></i></span>`;
        }).join('');
        return `
            <div class="rank-main" style="--c:${r.c}">
                ${window.rankPic(r, { cls: 'rank-pic-lg' })}
                <div class="rank-info">
                    <p class="label">Звание</p>
                    <p class="rank-name">${r.name}</p>
                    <p class="muted small">${nx ? `До «${nx.name}» — ${R.pl(R.toNextRank, 'урок', 'урока', 'уроков')}` : r.text}</p>
                </div>
            </div>
            <div class="rank-scale" style="--c:${r.c}" aria-label="Шкала званий">
                <div class="rank-steps">${steps}</div>
                <div class="rank-names">${R.ranks.map((x, i) => `<span class="${i === R.rankIndex ? 'rank-now' : i < R.rankIndex ? 'past' : ''}">${x.name}</span>`).join('')}</div>
            </div>`;
    };

    // Переключатель демо-прогресса: ссылки на ту же страницу с ?progress=
    window.renderDemoSwitch = () => {
        const opts = [[null, 'Как у ученика'], [0, '0%'], [50, '50%'], [100, '100%']];
        return `<span class="label">Демо-прогресс</span>${opts.map(([v, label]) =>
            `<a href="${v === null ? location.pathname : `?progress=${v}`}" class="${R.demoPc === v ? 'on' : ''}">${label}</a>`).join('')}`;
    };
})();
