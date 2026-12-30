// Общее для трёх страниц: шапка, подвал, призыв, окно регистрации, тема, появление блоков, бегущие строки, отсчёт до ЕГЭ.
// Страница говорит, кто она, через <body data-page="home|graduates|parents">.
// Скрипт страницы (graduates.js, parents.js) подключается раньше: он дорисовывает свои блоки, а этот файл потом
// расставляет иконки и включает появление.

(() => {
const LOGO = '../../../frontend/src/shared/assets/icons/logo.svg';

// Вкладки кабинета — ведут в соседние концепты
const CABINET = {
    theory: '../../theory_page/static/index.html',
    lesson: '../../lesson_page/static/index.html?id=1.10.2',
    homework: '../../homework_page/static/index.html',
    bank: '../../bank_page/static/index.html',
    practice: 'http://localhost:8100',
    variants: '../../variants_page/static/index.html',
    review: '../../review_page/static/index.html',
};

// Меню шапки: «Преподаватели» и «Психологи» убраны, вместо них — «Обучение»
const MENU = [
    { id: 'learning', href: 'index.html#learning', label: 'Обучение' },
    { id: 'graduates', href: 'graduates.html', label: 'Выпускникам' },
    { id: 'parents', href: 'parents.html', label: 'Родителям' },
    { id: 'pricing', href: 'index.html#pricing', label: 'Тарифы' },
];

// Ориентировочное начало основного периода ЕГЭ: по расписанию прошлых лет — начало июня
const EXAM_DATE = new Date('2027-06-01T10:00:00+03:00');

// Кнопки «7 дней бесплатно», вкладки обучения и пример урока открывают окно регистрации, «Войти» — окно входа.
// Атрибуты: data-auth="register|login", data-auth-reason — что человек хотел открыть (подпись в окне).
const REGISTER = 'href="#register" data-auth="register"';
const LOGIN = 'href="#login" data-auth="login"';

const page = document.body.dataset.page;

function renderHeader() {
    const links = MENU.map((m) =>
        `<a href="${m.href}"${m.id === page ? ' aria-current="page"' : ''}>${m.label}</a>`).join('');

    document.getElementById('header').outerHTML = `
    <header class="header" id="header">
        <div class="container header-inner">
            <a href="index.html" class="logo" aria-label="Из нуля в сотку — на главную">
                <img src="${LOGO}" alt=""><span>Из нуля в сотку</span>
            </a>
            <nav class="nav" aria-label="Основное меню">${links}</nav>
            <div class="header-actions">
                <button type="button" class="icon-btn" id="theme-toggle" aria-label="Сменить тему">
                    <i data-lucide="moon" class="theme-dark-hidden"></i>
                    <i data-lucide="sun" class="theme-light-hidden"></i>
                </button>
                <a class="icon-btn header-login" ${LOGIN} aria-label="Войти" title="Войти"><i data-lucide="log-in"></i></a>
                <a class="btn btn-primary btn-s header-login" ${REGISTER}>7 дней бесплатно</a>
                <button type="button" class="icon-btn burger" id="burger" aria-label="Открыть меню" aria-expanded="false" aria-controls="mobile-menu">
                    <i data-lucide="menu"></i>
                </button>
            </div>
        </div>
        <div class="mobile-menu" id="mobile-menu">
            <nav aria-label="Меню">${links}<a class="btn btn-primary" ${REGISTER}>7 дней бесплатно</a><a class="btn btn-outline" ${LOGIN}>Войти</a></nav>
        </div>
    </header>`;
}

function renderTrial() {
    const el = document.getElementById('trial');
    if (!el) return;
    el.outerHTML = `
    <section class="trial" id="trial">
        <div class="container">
            <p class="eyebrow">Пробная неделя</p>
            <h2>7 дней<br>бесплатно<span class="dot">.</span></h2>
            <p>Полный доступ ко всем четырём предметам: математика, русский, информатика, физика. Входной тест, уроки,
                домашка, нарешка и пробник на время. Без карты и автосписаний — продолжать или нет, решите по результату.</p>
            <a class="btn btn-primary btn-xl" ${REGISTER}>Начать бесплатную неделю<i data-lucide="arrow-right"></i></a>
            <p class="trial-phone">Или позвони <a href="tel:+78000000000">8 (800) 000-00-00</a> — подберём программу</p>
        </div>
        <div class="marquee" style="--speed:50s"><div class="marquee-track" data-marquee>
            <span class="marquee-item">7 ДНЕЙ БЕСПЛАТНО</span>
            <span class="marquee-item">БЕЗ КАРТЫ</span>
            <span class="marquee-item">МАТЕМАТИКА · РУССКИЙ · ИНФОРМАТИКА · ФИЗИКА</span>
            <span class="marquee-item">СТАРТ В ЛЮБОЙ МОМЕНТ</span>
        </div></div>
    </section>`;
}

function renderFooter() {
    document.getElementById('footer').outerHTML = `
    <footer class="footer" id="footer">
        <div class="container">
            <div class="footer-hero">
                <h2>Путь<span class="serif-i">к сотке.</span></h2>
                <a class="btn btn-primary btn-xl" ${REGISTER}>Начать обучение<i data-lucide="arrow-up-right"></i></a>
            </div>
            <div class="footer-grid">
                <div class="footer-col">
                    <a href="index.html" class="logo"><img src="${LOGO}" alt=""><span>Из нуля в сотку</span></a>
                    <p style="margin-top:12px;color:var(--text-secondary)">Онлайн-школа ЕГЭ — 2027</p>
                </div>
                <div class="footer-col">
                    <h3>Меню</h3>
                    <ul>${MENU.map((m) => `<li><a href="${m.href}">${m.label}</a></li>`).join('')}</ul>
                </div>
                <div class="footer-col">
                    <h3>Контакты</h3>
                    <ul>
                        <li>Москва, ул. Академическая, 1</li>
                        <li><a href="tel:+78000000000">8 (800) 000-00-00</a></li>
                        <li><a href="mailto:support@zero-to-hundred.ru">support@zero-to-hundred.ru</a></li>
                    </ul>
                </div>
                <div class="footer-col">
                    <h3>Режим работы</h3>
                    <ul class="footer-hours">
                        <li><span>Пн–Пт</span><span>09:00 — 21:00</span></li>
                        <li><span>Сб–Вс</span><span>10:00 — 18:00</span></li>
                    </ul>
                </div>
            </div>
            <div class="footer-bottom">
                <span>© ${new Date().getFullYear()} Из нуля в сотку. Все права защищены.</span>
                <span><a href="#">Политика конфиденциальности</a> · <a href="#">Оферта</a></span>
            </div>
        </div>
        <div class="footer-mark" aria-hidden="true">100</div>
    </footer>
    <p class="demo-note">Концепт главной: данные на странице — заглушки, цены — пример, регистрация — макет: подойдёт любой код из 4 цифр, после него — кабинет из соседних концептов.</p>`;
}

function initTheme() {
    document.getElementById('theme-toggle').addEventListener('click', () => {
        const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
        document.documentElement.dataset.theme = next;
        try { localStorage.setItem('concept-theme', next); } catch { /* приватный режим */ }
    });
}

function initHeader() {
    const header = document.getElementById('header');
    const onScroll = () => header.classList.toggle('is-scrolled', window.scrollY > 20);
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });

    const burger = document.getElementById('burger');
    const menu = document.getElementById('mobile-menu');
    const setOpen = (open) => {
        menu.classList.toggle('is-open', open);
        burger.setAttribute('aria-expanded', String(open));
        burger.setAttribute('aria-label', open ? 'Закрыть меню' : 'Открыть меню');
    };
    burger.addEventListener('click', () => setOpen(!menu.classList.contains('is-open')));
    menu.addEventListener('click', (e) => { if (e.target.closest('a')) setOpen(false); });
}

// Бегущая строка: содержимое удваивается, анимация сдвигает на половину
function initMarquees() {
    document.querySelectorAll('[data-marquee]').forEach((track) => {
        const items = track.innerHTML;
        track.innerHTML = items.repeat(4);
    });
}

function initReveal() {
    const items = document.querySelectorAll('.reveal');
    if (!('IntersectionObserver' in window)) { items.forEach((el) => el.classList.add('is-visible')); return; }
    const io = new IntersectionObserver((entries) => {
        entries.forEach((e) => {
            if (!e.isIntersecting) return;
            e.target.classList.add('is-visible');
            io.unobserve(e.target);
        });
    }, { threshold: 0.12 });
    items.forEach((el) => io.observe(el));
}

const DAY = 24 * 60 * 60 * 1000;

function plural(n, one, few, many) {
    const m10 = n % 10, m100 = n % 100;
    if (m10 === 1 && m100 !== 11) return one;
    if (m10 >= 2 && m10 <= 4 && (m100 < 12 || m100 > 14)) return few;
    return many;
}

// [data-countdown="days"] — число дней; [data-countdown-label] — «дней/дня/день»
function initCountdown() {
    const days = Math.max(0, Math.ceil((EXAM_DATE - Date.now()) / DAY));
    document.querySelectorAll('[data-countdown="days"]').forEach((el) => { el.textContent = days; });
    document.querySelectorAll('[data-countdown-label]').forEach((el) => {
        el.textContent = `${plural(days, 'день', 'дня', 'дней')} до ЕГЭ`;
    });
}

// ===================================== регистрация и вход =====================================
// Как pages/auth: телефон (+ имя и роль при регистрации) → код из СМС → кабинет. Здесь — модальное окно,
// код не отправляется: подходит любой из 4 цифр.

const CODE_RESEND = 60;

const authState = { mode: 'register', step: 'phone', name: '', phone: '', role: 'student', reason: '', timer: null };

/** «+7 (999) 123-45-67» из любого ввода — как formatPhone во frontend */
function formatPhone(value) {
    let d = value.replace(/\D/g, '');
    if (!d) return '';
    if (d[0] === '8' || d[0] === '7') d = d.slice(1);
    d = d.slice(0, 10);
    let out = '+7';
    if (d.length) out += ` (${d.slice(0, 3)}`;
    if (d.length >= 3) out += ')';
    if (d.length > 3) out += ` ${d.slice(3, 6)}`;
    if (d.length > 6) out += `-${d.slice(6, 8)}`;
    if (d.length > 8) out += `-${d.slice(8, 10)}`;
    return out;
}

const phoneDigits = (value) => value.replace(/\D/g, '').replace(/^[78]/, '');
const escapeAttr = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

function renderAuthDialog() {
    document.body.insertAdjacentHTML('beforeend', `
    <dialog class="auth" id="auth" aria-labelledby="auth-title">
        <button type="button" class="icon-btn auth-close" data-auth-close aria-label="Закрыть"><i data-lucide="x"></i></button>
        <div class="auth-body" id="auth-body"></div>
    </dialog>`);
}

function authPhoneStep() {
    const isRegister = authState.mode === 'register';
    const sub = isRegister
        ? (authState.reason
            ? `Чтобы открыть «${escapeAttr(authState.reason)}», создайте аккаунт — первые 7 дней бесплатно.`
            : 'Первые 7 дней — бесплатно, без карты и автосписаний.')
        : 'Отправим код в СМС на ваш номер.';
    return `
    <form class="auth-form" id="auth-form" novalidate>
        <img src="${LOGO}" alt="" class="auth-logo">
        <h2 class="auth-title" id="auth-title">${isRegister ? 'Регистрация' : 'Вход в аккаунт'}</h2>
        <p class="auth-sub">${sub}</p>
        ${isRegister ? `
        <label class="field"><span>Ваше имя</span>
            <input name="name" type="text" autocomplete="given-name" placeholder="Например, Алексей" value="${escapeAttr(authState.name)}">
            <em class="field-error" data-error="name"></em></label>` : ''}
        <label class="field"><span>Номер телефона</span>
            <input name="phone" type="tel" inputmode="tel" autocomplete="tel" placeholder="+7 (___) ___-__-__" value="${escapeAttr(authState.phone)}">
            <em class="field-error" data-error="phone"></em></label>
        ${isRegister ? `
        <div class="roles" role="radiogroup" aria-label="Кто вы">
            <label><input type="radio" name="role" value="student" ${authState.role === 'student' ? 'checked' : ''}><span><i data-lucide="graduation-cap"></i>Я ученик</span></label>
            <label><input type="radio" name="role" value="parent" ${authState.role === 'parent' ? 'checked' : ''}><span><i data-lucide="users"></i>Я родитель</span></label>
        </div>` : ''}
        <button type="submit" class="btn btn-primary auth-submit">${isRegister ? 'Получить код' : 'Войти'}<i data-lucide="arrow-right"></i></button>
        ${isRegister ? '<p class="auth-fine">Нажимая «Получить код», вы принимаете <a href="#">оферту</a> и <a href="#">политику конфиденциальности</a>.</p>' : ''}
        <p class="auth-switch">${isRegister
            ? 'Уже есть аккаунт? <button type="button" class="link-btn" data-auth-mode="login">Войти</button>'
            : 'Нет аккаунта? <button type="button" class="link-btn" data-auth-mode="register">Зарегистрируйтесь</button>'}</p>
    </form>`;
}

function authCodeStep() {
    return `
    <form class="auth-form" id="auth-form" novalidate>
        <img src="${LOGO}" alt="" class="auth-logo">
        <h2 class="auth-title" id="auth-title">Введите код</h2>
        <p class="auth-sub">Код отправлен на ${escapeAttr(authState.phone)}</p>
        <label class="field"><span>Код из СМС</span>
            <input name="code" type="text" inputmode="numeric" autocomplete="one-time-code" maxlength="4" placeholder="• • • •" class="code-input">
            <em class="field-error" data-error="code"></em></label>
        <button type="submit" class="btn btn-primary auth-submit">Подтвердить</button>
        <div class="auth-row">
            <span id="auth-resend"></span>
            <button type="button" class="link-btn muted" data-auth-step="phone">Изменить номер</button>
        </div>
    </form>`;
}

function authDoneStep() {
    const isRegister = authState.mode === 'register';
    const parent = authState.role === 'parent';
    const hello = authState.name ? `${escapeAttr(authState.name)}, добро пожаловать!` : 'Добро пожаловать!';
    const text = !isRegister
        ? 'Продолжим с того места, где остановились.'
        : parent
            ? 'Пробная неделя началась. Пригласите ребёнка из кабинета — и увидите его прогресс.'
            : 'Пробная неделя началась: 7 дней полного доступа ко всем предметам. Начнём с входного теста.';
    return `
    <div class="auth-form auth-done">
        <span class="auth-done-icon"><i data-lucide="party-popper"></i></span>
        <h2 class="auth-title" id="auth-title">${isRegister ? hello : 'С возвращением!'}</h2>
        <p class="auth-sub">${text}</p>
        <a class="btn btn-primary auth-submit" href="${CABINET.theory}">В кабинет<i data-lucide="arrow-right"></i></a>
    </div>`;
}

function renderAuthStep() {
    clearInterval(authState.timer);
    const body = document.getElementById('auth-body');
    body.innerHTML = { phone: authPhoneStep, code: authCodeStep, done: authDoneStep }[authState.step]();
    window.lucide?.createIcons();
    if (authState.step === 'code') startResendTimer();
    (body.querySelector('input:not([type=radio])') || body.querySelector('.auth-submit'))?.focus();
}

function startResendTimer() {
    clearInterval(authState.timer);
    let left = CODE_RESEND;
    const box = document.getElementById('auth-resend');
    const tick = () => {
        if (left > 0) {
            box.textContent = `Повторно через ${left} сек`;
            left -= 1;
            return;
        }
        clearInterval(authState.timer);
        box.innerHTML = '<button type="button" class="link-btn" data-auth-resend>Отправить код повторно</button>';
    };
    tick();
    authState.timer = setInterval(tick, 1000);
}

function showError(name, text) {
    const el = document.querySelector(`#auth [data-error="${name}"]`);
    if (!el) return;
    el.textContent = text;
    el.previousElementSibling.toggleAttribute('aria-invalid', Boolean(text));
}

function submitAuth(form) {
    const data = new FormData(form);
    if (authState.step === 'phone') {
        const isRegister = authState.mode === 'register';
        authState.name = String(data.get('name') || '').trim();
        authState.phone = formatPhone(String(data.get('phone') || ''));
        authState.role = String(data.get('role') || 'student');
        const nameOk = !isRegister || authState.name.length >= 2;
        const phoneOk = phoneDigits(authState.phone).length === 10;
        showError('name', nameOk ? '' : 'Введите имя');
        showError('phone', phoneOk ? '' : 'Введите номер полностью');
        if (!nameOk || !phoneOk) return;
        authState.step = 'code';
    } else if (authState.step === 'code') {
        if (!/^\d{4}$/.test(String(data.get('code') || '').trim())) return showError('code', 'Код — 4 цифры из СМС');
        authState.step = 'done';
    }
    renderAuthStep();
}

function openAuth(mode, reason = '') {
    Object.assign(authState, { mode, reason, step: 'phone' });
    const dialog = document.getElementById('auth');
    if (!dialog.open) dialog.showModal();
    renderAuthStep();
    document.body.classList.add('is-locked');
}

function onAuthClosed() {
    clearInterval(authState.timer);
    document.body.classList.remove('is-locked');
    if (/^#(register|login)$/.test(location.hash)) history.replaceState(null, '', location.pathname + location.search);
}

function closeAuth() {
    document.getElementById('auth').close();
    onAuthClosed();
}

function initAuth() {
    renderAuthDialog();
    const dialog = document.getElementById('auth');

    // Любая кнопка с data-auth на странице — открыть окно вместо перехода
    document.addEventListener('click', (e) => {
        const trigger = e.target.closest('[data-auth]');
        if (!trigger) return;
        e.preventDefault();
        document.getElementById('mobile-menu')?.classList.remove('is-open');
        openAuth(trigger.dataset.auth, trigger.dataset.authReason || '');
    });

    dialog.addEventListener('click', (e) => {
        if (e.target === dialog || e.target.closest('[data-auth-close]')) return closeAuth();
        const mode = e.target.closest('[data-auth-mode]');
        if (mode) {
            Object.assign(authState, { mode: mode.dataset.authMode, step: 'phone' });
            return renderAuthStep();
        }
        if (e.target.closest('[data-auth-step]')) {
            authState.step = 'phone';
            return renderAuthStep();
        }
        if (e.target.closest('[data-auth-resend]')) startResendTimer();
    });
    dialog.addEventListener('submit', (e) => { e.preventDefault(); submitAuth(e.target); });
    dialog.addEventListener('input', (e) => {
        if (e.target.name === 'phone') e.target.value = formatPhone(e.target.value);
        if (e.target.name === 'code') e.target.value = e.target.value.replace(/\D/g, '').slice(0, 4);
        if (e.target.name && e.target.name !== 'role') showError(e.target.name, '');
    });
    // Esc закрывает окно сам — здесь только уборка
    dialog.addEventListener('close', onAuthClosed);

    // Ссылка вида page.html#register открывает окно сразу
    if (location.hash === '#register' || location.hash === '#login') openAuth(location.hash.slice(1));
}

renderHeader();
renderTrial();
renderFooter();
initTheme();
initHeader();
initMarquees();
initCountdown();
initAuth();
window.lucide?.createIcons();
initReveal();
})();
