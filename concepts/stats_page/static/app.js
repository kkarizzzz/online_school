(() => {
    const S = window.STATS;
    const $ = (id) => document.getElementById(id);
    const icon = (name) => `<i data-lucide="${name}"></i>`;
    const fmt = (n) => n.toLocaleString('ru-RU');
    const plural = (n, one, few, many) => {
        const m10 = n % 10, m100 = n % 100;
        if (m10 === 1 && m100 !== 11) return one;
        if (m10 >= 2 && m10 <= 4 && (m100 < 12 || m100 > 14)) return few;
        return many;
    };
    const longDate = (iso) => new Date(iso).toLocaleDateString('ru-RU', { day: 'numeric', month: 'long', year: 'numeric' });
    const dayMonth = (iso) => new Date(iso).toLocaleDateString('ru-RU', { day: 'numeric', month: 'short' }).replace('.', '');
    const store = {
        get: (k) => { try { return localStorage.getItem(k); } catch { return null; } },
        set: (k, v) => { try { v == null ? localStorage.removeItem(k) : localStorage.setItem(k, v); } catch { /* приватное окно */ } },
    };
    const AVATAR_KEY = 'concept-stats:avatar';

    const ACH = window.ACHIEVEMENTS;
    const byId = Object.fromEntries(ACH.map((a) => [a.id, a]));
    const isUnlocked = (a) => Boolean(a.at);
    const hidden = (a) => a.secret && !isUnlocked(a);

    // ------------------------------ тема ------------------------------
    $('theme-toggle').addEventListener('click', () => {
        const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
        document.documentElement.dataset.theme = next;
        store.set('concept-theme', next);
    });

    // ------------------------------ аватар ------------------------------
    const initials = `${S.user.firstName[0]}${S.user.lastName[0]}`.toUpperCase();
    let currentAvatar = byId[store.get(AVATAR_KEY)] && isUnlocked(byId[store.get(AVATAR_KEY)]) ? store.get(AVATAR_KEY) : null;

    // Иконка медали; секретная до получения — знак вопроса
    const glyph = (a) => icon(hidden(a) ? 'circle-help' : a.icon);

    const renderUserAvatar = () => {
        const html = currentAvatar ? glyph(byId[currentAvatar]) : `<span>${initials}</span>`;
        $('user-avatar').innerHTML = html;
        $('header-avatar').innerHTML = html;
        lucide.createIcons();
    };

    const setAvatar = (id) => {
        currentAvatar = id;
        store.set(AVATAR_KEY, id);
        renderUserAvatar();
        renderAchievements();
    };

    // ------------------------------ ProfileSummary ------------------------------
    $('user-name').textContent = `${S.user.firstName} ${S.user.lastName}`;
    $('user-meta').textContent = [`${S.profile.grade} класс`, `ЕГЭ ${S.profile.examYear}`, `с ${longDate(S.profile.createdAt)}`].join(' · ');
    $('rank').innerHTML = `${icon('trending-up')}<span>Рейтинг: Топ ${S.rankPercent}%</span>`;

    // ------------------------------ MetricsGrid ------------------------------
    const weekSum = (k) => S.week.reduce((s, d) => s + d[k], 0);
    const delta = (n, unit = '') => (n > 0 ? `+${fmt(n)}${unit} за неделю` : 'за неделю — пока ничего');
    const metrics = [
        { icon: 'clock', label: 'Часов на платформе', value: fmt(Math.round(S.totals.seconds / 3600)), delta: delta(Math.round(weekSum('hours')), ' ч') },
        { icon: 'book-open-check', label: 'Пройдено уроков', value: fmt(S.totals.lessonsDone), delta: delta(weekSum('lessonsDone')) },
        { icon: 'circle-check', label: 'Решено задач', value: fmt(S.totals.tasksSolved), delta: delta(weekSum('correct')) },
        { icon: 'flame', label: 'Серия дней', value: S.streak, delta: `${plural(S.streak, 'день', 'дня', 'дней')} подряд` },
    ];
    $('metrics').innerHTML = metrics.map((m) => `
        <div class="card glass">
            <div class="stat-icon">${icon(m.icon)}</div>
            <div class="stat-info">
                <span class="stat-value">${m.value}</span>
                <span class="stat-label">${m.label}</span>
            </div>
            <span class="stat-delta">${m.delta}</span>
        </div>`).join('');

    // ------------------------------ SubjectProgress ------------------------------
    const bar = (value, max, cls = '') => `<div class="bar ${cls}"><span style="width:${Math.min(100, value / max * 100)}%"></span></div>`;
    $('subjects').innerHTML = S.subjects.map((s) => `
        <div>
            <div class="subject-head">
                <span class="subject-name">${s.subject}</span>
                <span class="counter">${fmt(s.tasksSolved)} / ${fmt(s.taskCount)}</span>
            </div>
            ${bar(s.tasksSolved, s.taskCount)}
        </div>`).join('');

    // ------------------------------ LineChart ------------------------------
    const drawChart = () => {
        const el = $('chart');
        const width = el.clientWidth, height = el.clientHeight;
        const m = { top: 20, right: 20, bottom: 40, left: 20 };
        const iw = width - m.left - m.right, ih = height - m.top - m.bottom;
        const max = Math.max(...S.week.map((d) => d.hours)) * 1.2;
        const pts = S.week.map((d, i) => [m.left + iw * i / (S.week.length - 1), m.top + ih - d.hours / max * ih]);

        // Монотонная кривая, как curveMonotoneX
        const n = pts.length;
        const dx = pts.slice(1).map((p, i) => p[0] - pts[i][0]);
        const sl = pts.slice(1).map((p, i) => (p[1] - pts[i][1]) / dx[i]);
        const t = pts.map((_, i) => {
            if (i === 0) return sl[0];
            if (i === n - 1) return sl[n - 2];
            return sl[i - 1] * sl[i] <= 0 ? 0 : (sl[i - 1] + sl[i]) / 2;
        });
        let line = `M${pts[0][0]},${pts[0][1]}`;
        for (let i = 0; i < n - 1; i++) {
            const h = dx[i] / 3;
            line += ` C${pts[i][0] + h},${pts[i][1] + t[i] * h} ${pts[i + 1][0] - h},${pts[i + 1][1] - t[i + 1] * h} ${pts[i + 1][0]},${pts[i + 1][1]}`;
        }
        const area = `${line} L${pts[n - 1][0]},${m.top + ih} L${pts[0][0]},${m.top + ih}Z`;

        el.innerHTML = `<svg width="${width}" height="${height}">
            <defs><linearGradient id="area-gradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="var(--primary)" stop-opacity=".25"/><stop offset="100%" stop-color="var(--primary)" stop-opacity="0"/>
            </linearGradient></defs>
            <path d="${area}" fill="url(#area-gradient)"/>
            <path d="${line}" fill="none" stroke="var(--primary)" stroke-width="3"/>
            ${pts.map(([x, y], i) => `
                <text x="${x}" y="${m.top + ih + 24}" text-anchor="middle" font-size="12" fill="var(--text-secondary)" font-family="var(--font-sans)">${S.week[i].day}</text>
                <circle class="pt" data-i="${i}" cx="${x}" cy="${y}" r="3.5" fill="var(--bg-primary)" stroke="var(--primary)" stroke-width="2"/>
                <rect class="hit" data-i="${i}" x="${x - iw / (n - 1) / 2}" y="0" width="${iw / (n - 1)}" height="${m.top + ih}" fill="transparent"/>`).join('')}
        </svg><div class="chart-tip glass" hidden></div>`;

        const tip = el.querySelector('.chart-tip');
        el.querySelectorAll('.hit').forEach((r) => {
            const i = +r.dataset.i, c = el.querySelector(`.pt[data-i="${i}"]`);
            r.addEventListener('mouseenter', () => {
                c.setAttribute('r', 6); c.setAttribute('stroke-width', 3);
                tip.hidden = false;
                tip.style.left = `${pts[i][0]}px`; tip.style.top = `${pts[i][1]}px`;
                tip.innerHTML = `${String(S.week[i].hours).replace('.', ',')} <small>ч</small>`;
            });
            r.addEventListener('mouseleave', () => { c.setAttribute('r', 3.5); c.setAttribute('stroke-width', 2); tip.hidden = true; });
        });
    };
    new ResizeObserver(drawChart).observe($('chart'));

    // ------------------------------ HomeworkOverview ------------------------------
    const hw = S.homework;
    const onTime = hw.done - hw.late;
    const pct = Math.round(onTime / (hw.done + hw.overdue) * 100);
    const ring = (value, size = 200, stroke = 16) => {
        const r = (size - stroke) / 2, c = 2 * Math.PI * r;
        return `<div class="ring" style="width:${size}px;height:${size}px">
            <svg width="${size}" height="${size}" aria-hidden="true">
                <circle class="ring-bg" cx="${size / 2}" cy="${size / 2}" r="${r}" stroke-width="${stroke}"/>
                <circle class="ring-fg" cx="${size / 2}" cy="${size / 2}" r="${r}" stroke-width="${stroke}" stroke-dasharray="${c}" stroke-dashoffset="${c - value / 100 * c}"/>
            </svg>
            <div class="ring-content"><span class="ring-value">${value}%</span><span class="ring-label">сдано вовремя</span></div>
        </div>`;
    };
    $('homework').innerHTML = `${ring(pct)}
        <div class="legend">
            <div class="legend-item"><span class="legend-dot primary"></span>Сдано — ${hw.done}</div>
            <div class="legend-item"><span class="legend-dot"></span>Просрочено — ${hw.overdue}</div>
            ${hw.current ? `<div class="legend-item"><span class="legend-dot"></span>Ждут выполнения — ${hw.current}</div>` : ''}
        </div>`;

    // ------------------------------ MockExamsOverview ------------------------------
    const exams = S.mockExams.slice(-4).reverse();
    const avg = Math.round(exams.reduce((s, e) => s + e.score, 0) / exams.length);
    $('mock-avg').innerHTML = `<span>Средний балл</span><span class="mock-avg-value">${avg}</span>`;
    $('mocks').innerHTML = exams.map((e) => `
        <div class="mock-card">
            <span class="mock-name">${e.title} · ${dayMonth(e.submittedAt)}</span>
            <div class="mock-score">${e.score}<small> / 100</small></div>
            ${bar(e.score, 100)}
        </div>`).join('');

    // =============================== Достижения ===============================
    let filter = store.get('concept-stats:filter') || 'all';
    const rarityColor = (a) => window.RARITY[a.rarity].color;

    $('rarity-legend').innerHTML = Object.values(window.RARITY)
        .map((r) => `<span style="--c:${r.color}"><i></i>${r.label}</span>`).join('');

    const badge = (a) => {
        const open = isUnlocked(a);
        const [cur, max] = a.progress;
        const title = hidden(a) ? 'Секретное достижение' : a.title;
        const desc = hidden(a) ? a.hint : a.desc;
        return `<button type="button" class="badge ${open ? 'unlocked' : 'locked'}" data-ach="${a.id}" style="--rarity:${rarityColor(a)}"
                    title="${open ? '' : 'Достижение пока не получено'}">
            ${currentAvatar === a.id ? `<span class="ach-current" title="Сейчас на аватарке">${icon('check')}</span>` : ''}
            <span class="ach-avatar">
                ${glyph(a)}
                ${open ? '' : `<span class="ach-lock">${icon('lock')}</span>`}
            </span>
            <span>
                <h3 class="badge-title">${title}</h3>
                <p class="badge-desc">${desc}</p>
            </span>
            ${!open && !a.secret ? `<span class="badge-progress">${bar(cur, max, 'bar-s')}<span class="badge-progress-text">${fmt(cur)} / ${fmt(max)}</span></span>` : ''}
        </button>`;
    };

    const counts = (list) => `${list.filter(isUnlocked).length} из ${list.length}`;

    const renderAchievements = () => {
        const opened = ACH.filter(isUnlocked).length;
        $('ach-subtitle').textContent = `Открыто ${opened} из ${ACH.length} медалей · за каждую — аватарка для профиля`;

        $('ach-filters').innerHTML = [{ id: 'all', label: 'Все', list: ACH }, ...window.CATEGORIES.map((c) => ({ ...c, list: ACH.filter((a) => a.cat === c.id) }))]
            .map((c) => `<button type="button" role="tab" class="chip ${filter === c.id ? 'active' : ''}" aria-selected="${filter === c.id}" data-filter="${c.id}">
                ${c.label} <small>${c.list.filter(isUnlocked).length}/${c.list.length}</small></button>`).join('');

        const cats = filter === 'all' ? window.CATEGORIES : window.CATEGORIES.filter((c) => c.id === filter);
        $('ach-list').innerHTML = cats.map((c) => {
            // Сначала полученные, затем — ближе всего к получению
            const list = ACH.filter((a) => a.cat === c.id)
                .sort((x, y) => (isUnlocked(y) - isUnlocked(x)) || (y.progress[0] / y.progress[1] - x.progress[0] / x.progress[1]));
            return `<div class="ach-group">
                ${filter === 'all' ? `<div class="ach-group-head">${c.label} <small>${counts(list)}</small></div>` : ''}
                <div class="ach-grid">${list.map(badge).join('')}</div>
            </div>`;
        }).join('');
        lucide.createIcons();
    };

    $('ach-filters').addEventListener('click', (e) => {
        const b = e.target.closest('[data-filter]');
        if (!b) return;
        filter = b.dataset.filter;
        store.set('concept-stats:filter', filter);
        renderAchievements();
    });

    $('ach-list').addEventListener('click', (e) => {
        const b = e.target.closest('[data-ach]');
        if (b) openAchievement(b.dataset.ach);
    });

    // ------------------------------ карточка достижения ------------------------------
    let shownAch = null;
    const openAchievement = (id) => {
        shownAch = id;
        const a = byId[id];
        const open = isUnlocked(a);
        const r = window.RARITY[a.rarity];
        const [cur, max] = a.progress;
        const cat = window.CATEGORIES.find((c) => c.id === a.cat).label;
        const share = a.share < 1 ? `${String(a.share).replace('.', ',')}%` : `${a.share}%`;

        let action;
        if (!open) action = `<button type="button" class="btn" disabled>${icon('lock')}Аватарка откроется вместе с достижением</button>`;
        else if (currentAvatar === id) action = `<button type="button" class="btn btn-ghost" data-set="">${icon('rotate-ccw')}Вернуть инициалы</button>`;
        else action = `<button type="button" class="btn" data-set="${id}">${icon('user-round-check')}Поставить на аватарку</button>`;

        $('ach-modal-body').className = 'modal-body detail';
        $('ach-modal-body').style.setProperty('--rarity', r.color);
        $('ach-modal-body').innerHTML = `
            <button type="button" class="modal-close" data-close aria-label="Закрыть">${icon('x')}</button>
            <div class="detail-avatar ${open ? '' : 'locked'}">${glyph(a)}</div>
            <span class="rarity-chip">${r.label} · ${cat}</span>
            <h2 class="modal-title">${hidden(a) ? 'Секретное достижение' : a.title}</h2>
            <p class="detail-desc">${hidden(a) ? a.hint : a.desc}</p>
            <div class="detail-facts">
                ${open
                    ? `<div class="fact"><b>${longDate(a.at).replace(' г.', '')}</b><span>получено</span></div>`
                    : a.secret
                        ? `<div class="fact"><b>Не получено</b><span>условие откроется вместе с медалью</span></div>`
                        : `<div class="fact"><b>${fmt(cur)} / ${fmt(max)}</b><span>прогресс</span>${bar(cur, max, 'bar-s')}</div>`}
                <div class="fact"><b>${share}</b><span>учеников получили</span></div>
            </div>
            ${action}`;
        lucide.createIcons();
        if (!$('ach-modal').open) $('ach-modal').showModal();
    };

    $('ach-modal').addEventListener('click', (e) => {
        const set = e.target.closest('[data-set]');
        // Карточку перерисовываем, чтобы кнопка сменилась на «Вернуть инициалы» и обратно
        if (set) { setAvatar(set.dataset.set || null); openAchievement(shownAch); return; }
        if (e.target.closest('[data-close]') || e.target === $('ach-modal')) $('ach-modal').close();
    });

    // ------------------------------ выбор аватарки ------------------------------
    const renderPicker = () => {
        const opened = ACH.filter(isUnlocked);
        $('picker-subtitle').textContent = `Открыто ${opened.length} из ${ACH.length}. Новые аватарки дают достижения — нажмите на закрытую, чтобы узнать, за что.`;
        const pick = (a) => {
            const open = isUnlocked(a);
            return `<button type="button" class="pick ${open ? '' : 'locked'} ${currentAvatar === a.id ? 'current' : ''}" data-pick="${a.id}"
                        style="--rarity:${rarityColor(a)}" title="${hidden(a) ? 'Секретное достижение' : a.title}">
                <span class="pick-img">${glyph(a)}</span>
                ${hidden(a) ? '???' : a.title}
            </button>`;
        };
        const sorted = [...ACH].sort((x, y) => isUnlocked(y) - isUnlocked(x));
        $('picker').innerHTML = `<button type="button" class="pick ${currentAvatar ? '' : 'current'}" data-pick="">
                <span class="pick-img">${initials}</span>Инициалы</button>${sorted.map(pick).join('')}`;
        lucide.createIcons();
    };

    const openPicker = () => { renderPicker(); $('avatar-modal').showModal(); };
    $('user-avatar').addEventListener('click', openPicker);
    $('header-avatar').addEventListener('click', openPicker);

    $('avatar-modal').addEventListener('click', (e) => {
        const p = e.target.closest('[data-pick]');
        if (p) {
            const id = p.dataset.pick;
            if (!id || isUnlocked(byId[id])) { setAvatar(id || null); $('avatar-modal').close(); }
            else { $('avatar-modal').close(); openAchievement(id); }
            return;
        }
        if (e.target.closest('[data-close]') || e.target === $('avatar-modal')) $('avatar-modal').close();
    });

    renderUserAvatar();
    renderAchievements();
    lucide.createIcons();
})();
