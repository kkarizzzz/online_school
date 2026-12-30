/*
 * Заглушка статистики ученика — те же поля, что отдаёт GET /stats/me (entities/stats),
 * и расширенный словарь достижений.
 *
 * Достижение:
 *   id       — код (первые шесть совпадают с ACHIEVEMENTS_DICT во фронтенде)
 *   cat      — раздел (CATEGORIES)
 *   rarity   — common | rare | epic | legendary
 *   title, desc
 *   progress — [сейчас, нужно]; получено, если at задан
 *   at       — дата получения (ISO) или null
 *   share    — у скольких процентов учеников оно есть
 *   secret   — условие скрыто, пока не получено
 *   icon     — иконка lucide: значок медали и аватарка, которую она открывает
 */

window.STATS = {
    user: { firstName: 'Алина', lastName: 'Смирнова' },
    profile: { grade: 11, examYear: 2027, createdAt: '2026-09-03' },
    rankPercent: 12,
    streak: 12,
    totals: { seconds: 86 * 3600 + 1200, lessonsDone: 48, tasksSolved: 1284 },
    week: [
        { day: 'Пн', hours: 1.5, lessonsDone: 1, correct: 14 },
        { day: 'Вт', hours: 0.8, lessonsDone: 0, correct: 9 },
        { day: 'Ср', hours: 2.1, lessonsDone: 2, correct: 22 },
        { day: 'Чт', hours: 1.2, lessonsDone: 1, correct: 11 },
        { day: 'Пт', hours: 0.4, lessonsDone: 0, correct: 4 },
        { day: 'Сб', hours: 2.6, lessonsDone: 1, correct: 28 },
        { day: 'Вс', hours: 1.4, lessonsDone: 0, correct: 9 },
    ],
    subjects: [
        { subject: 'Математика', tasksSolved: 1146, taskCount: 3480 },
        { subject: 'Информатика', tasksSolved: 138, taskCount: 1450 },
    ],
    homework: { done: 23, late: 2, overdue: 1, current: 2 },
    mockExams: [
        { title: 'Вариант 7', submittedAt: '2026-10-04', score: 68 },
        { title: 'Вариант 9', submittedAt: '2026-10-12', score: 74 },
        { title: 'Вариант 12', submittedAt: '2026-10-19', score: 72 },
        { title: 'Вариант 15', submittedAt: '2026-10-27', score: 86 },
    ],
};

window.CATEGORIES = [
    { id: 'streak', label: 'Регулярность' },
    { id: 'tasks', label: 'Задачи' },
    { id: 'mastery', label: 'Мастерство' },
    { id: 'theory', label: 'Теория' },
    { id: 'mock', label: 'Пробники' },
    { id: 'hw', label: 'ДЗ и время' },
    { id: 'secret', label: 'Секретные' },
];

window.RARITY = {
    common: { label: 'Обычное', color: '#5b8def' },
    rare: { label: 'Редкое', color: '#12a26b' },
    epic: { label: 'Эпическое', color: '#8a3ffc' },
    legendary: { label: 'Легендарное', color: '#f0a500' },
};

window.ACHIEVEMENTS = [
    // ---------------------------- Регулярность ----------------------------
    { id: 'first_day', cat: 'streak', rarity: 'common', title: 'Первый шаг', desc: 'Первый день занятий',
      progress: [1, 1], at: '2026-09-03', share: 98,
      icon: 'sprout' },
    { id: 'streak_3', cat: 'streak', rarity: 'common', title: 'Разогрев', desc: 'Серия из 3 дней подряд',
      progress: [3, 3], at: '2026-09-05', share: 81,
      icon: 'sparkle' },
    { id: 'streak_7', cat: 'streak', rarity: 'rare', title: 'Огонь недели', desc: 'Серия из 7 дней подряд',
      progress: [7, 7], at: '2026-10-27', share: 46,
      icon: 'flame' },
    { id: 'streak_14', cat: 'streak', rarity: 'rare', title: 'Две недели в строю', desc: 'Серия из 14 дней подряд',
      progress: [12, 14], at: null, share: 27,
      icon: 'calendar-check' },
    { id: 'streak_30', cat: 'streak', rarity: 'epic', title: 'Месяц без пропусков', desc: 'Серия из 30 дней подряд',
      progress: [12, 30], at: null, share: 9,
      icon: 'calendar-days' },
    { id: 'streak_100', cat: 'streak', rarity: 'legendary', title: 'Вечный огонь', desc: 'Серия из 100 дней подряд',
      progress: [12, 100], at: null, share: 1,
      icon: 'flame-kindling' },
    { id: 'early_bird', cat: 'streak', rarity: 'rare', title: 'Ранняя пташка', desc: '5 занятий до 8 утра',
      progress: [3, 5], at: null, share: 18,
      icon: 'sunrise' },
    { id: 'night_owl', cat: 'streak', rarity: 'rare', title: 'Сова', desc: '5 занятий после 23:00',
      progress: [5, 5], at: '2026-10-09', share: 31,
      icon: 'moon-star' },
    { id: 'weekends', cat: 'streak', rarity: 'epic', title: 'Без выходных', desc: 'Занятия 8 выходных подряд',
      progress: [5, 8], at: null, share: 7,
      icon: 'coffee' },

    // ------------------------------- Задачи -------------------------------
    { id: 'first_task', cat: 'tasks', rarity: 'common', title: 'Первое решение', desc: 'Первая верно решённая задача',
      progress: [1, 1], at: '2026-09-03', share: 97,
      icon: 'circle-check' },
    { id: 'tasks_100', cat: 'tasks', rarity: 'common', title: 'Сотня', desc: '100 решённых задач',
      progress: [100, 100], at: '2026-09-14', share: 64,
      icon: 'list-checks' },
    { id: 'tasks_500', cat: 'tasks', rarity: 'rare', title: 'Полтысячи', desc: '500 решённых задач',
      progress: [500, 500], at: '2026-10-02', share: 22,
      icon: 'layers' },
    { id: 'tasks_1000', cat: 'tasks', rarity: 'epic', title: 'Тысячник', desc: '1000 решённых задач',
      progress: [1000, 1000], at: '2026-10-25', share: 8,
      icon: 'mountain' },
    { id: 'tasks_5000', cat: 'tasks', rarity: 'legendary', title: 'Машина', desc: '5000 решённых задач',
      progress: [1284, 5000], at: null, share: 0.4,
      icon: 'mountain-snow' },
    { id: 'sniper', cat: 'tasks', rarity: 'rare', title: 'Снайпер', desc: '50 задач без ошибок',
      progress: [31, 50], at: null, share: 15,
      icon: 'target' },
    { id: 'comeback', cat: 'tasks', rarity: 'common', title: 'Работа над ошибками', desc: '30 задач решены верно после ошибки',
      progress: [30, 30], at: '2026-10-11', share: 52,
      icon: 'rotate-ccw' },
    { id: 'blitz', cat: 'tasks', rarity: 'rare', title: 'Блиц', desc: '20 задач первой части за 15 минут',
      progress: [20, 20], at: '2026-10-18', share: 19,
      icon: 'zap' },
    { id: 'no_hints', cat: 'tasks', rarity: 'epic', title: 'Сама справлюсь', desc: '100 задач подряд без подсказок и решений',
      progress: [64, 100], at: null, share: 6,
      icon: 'lightbulb-off' },

    // ----------------------------- Мастерство -----------------------------
    { id: 'param_guru', cat: 'mastery', rarity: 'epic', title: 'Гуру параметров', desc: '10 верных задач с параметрами',
      progress: [4, 10], at: null, share: 5,
      icon: 'sigma' },
    { id: 'planimetry', cat: 'mastery', rarity: 'rare', title: 'Планиметр', desc: '15 задач по планиметрии второй части',
      progress: [9, 15], at: null, share: 11,
      icon: 'triangle' },
    { id: 'stereometry', cat: 'mastery', rarity: 'rare', title: 'Стереометр', desc: '15 задач по стереометрии второй части',
      progress: [3, 15], at: null, share: 9,
      icon: 'box' },
    { id: 'economics', cat: 'mastery', rarity: 'rare', title: 'Экономист', desc: '10 экономических задач на полный балл',
      progress: [10, 10], at: '2026-10-21', share: 13,
      icon: 'percent' },
    { id: 'numbers', cat: 'mastery', rarity: 'legendary', title: 'Теоретик чисел', desc: '5 задач на теорию чисел на полный балл',
      progress: [1, 5], at: null, share: 0.8,
      icon: 'infinity' },
    { id: 'part_one', cat: 'mastery', rarity: 'epic', title: 'Чистая первая часть', desc: 'Вся первая часть пробника без ошибок',
      progress: [1, 1], at: '2026-10-27', share: 10,
      icon: 'shield-check' },

    // ------------------------------- Теория -------------------------------
    { id: 'pioneer', cat: 'theory', rarity: 'common', title: 'Первопроходец', desc: 'Пройден вводный модуль',
      progress: [1, 1], at: '2026-09-04', share: 88,
      icon: 'compass' },
    { id: 'lessons_10', cat: 'theory', rarity: 'common', title: 'Десять уроков', desc: '10 пройденных уроков теории',
      progress: [10, 10], at: '2026-09-20', share: 58,
      icon: 'book-open' },
    { id: 'lessons_50', cat: 'theory', rarity: 'rare', title: 'Полсотни уроков', desc: '50 пройденных уроков теории',
      progress: [48, 50], at: null, share: 14,
      icon: 'library' },
    { id: 'road_done', cat: 'theory', rarity: 'legendary', title: 'Вся тропа', desc: 'Пройдены все 72 темы теории',
      progress: [31, 72], at: null, share: 2,
      icon: 'graduation-cap' },
    { id: 'formulas', cat: 'theory', rarity: 'rare', title: 'Знаток формул', desc: '500 ответов в быстром повторении',
      progress: [342, 500], at: null, share: 17,
      icon: 'pi' },
    { id: 'review_30', cat: 'theory', rarity: 'epic', title: 'Идеальный повтор', desc: '30 верных ответов подряд в повторении',
      progress: [30, 30], at: '2026-10-15', share: 12,
      icon: 'repeat' },

    // ------------------------------ Пробники ------------------------------
    { id: 'first_mock', cat: 'mock', rarity: 'common', title: 'Первый пробник', desc: 'Сдан первый полный вариант',
      progress: [1, 1], at: '2026-10-04', share: 71,
      icon: 'notebook-pen' },
    { id: 'mock_80', cat: 'mock', rarity: 'rare', title: 'Восемьдесят плюс', desc: 'Пробник на 80 баллов и выше',
      progress: [86, 80], at: '2026-10-27', share: 21,
      icon: 'trending-up' },
    { id: 'mock_90', cat: 'mock', rarity: 'epic', title: 'Почти сотка', desc: 'Пробник на 90 баллов и выше',
      progress: [86, 90], at: null, share: 6,
      icon: 'rocket' },
    { id: 'perfect_score', cat: 'mock', rarity: 'legendary', title: 'Стобалльник', desc: 'Пробник на 100 баллов',
      progress: [86, 100], at: null, share: 0.6,
      icon: 'medal' },
    { id: 'growth', cat: 'mock', rarity: 'rare', title: 'Рывок', desc: '+10 баллов к прошлому пробнику',
      progress: [1, 1], at: '2026-10-27', share: 24,
      icon: 'arrow-up-right' },
    { id: 'timed_5', cat: 'mock', rarity: 'epic', title: 'Марафон на время', desc: '5 полных вариантов на время',
      progress: [4, 5], at: null, share: 11,
      icon: 'timer' },

    // ----------------------------- ДЗ и время -----------------------------
    { id: 'hw_10', cat: 'hw', rarity: 'common', title: 'Пунктуальность', desc: '10 домашних заданий сданы вовремя',
      progress: [10, 10], at: '2026-10-08', share: 47,
      icon: 'clipboard-check' },
    { id: 'hw_perfect', cat: 'hw', rarity: 'rare', title: 'Домашка на 100%', desc: 'Домашнее задание без единой ошибки',
      progress: [1, 1], at: '2026-10-16', share: 29,
      icon: 'star' },
    { id: 'hours_10', cat: 'hw', rarity: 'common', title: 'Десять часов', desc: '10 часов на платформе',
      progress: [10, 10], at: '2026-09-17', share: 66,
      icon: 'clock' },
    { id: 'marathon', cat: 'hw', rarity: 'epic', title: 'Марафонец', desc: '100 часов на платформе',
      progress: [86, 100], at: null, share: 7,
      icon: 'award' },

    // ------------------------------ Секретные -----------------------------
    { id: 'midnight', cat: 'secret', rarity: 'epic', secret: true, title: 'Ровно в полночь', desc: 'Решить задачу в 00:00',
      hint: 'Нужно не спать в нужный момент', progress: [1, 1], at: '2026-10-10', share: 3,
      icon: 'clock-12' },
    { id: 'pi_day', cat: 'secret', rarity: 'legendary', secret: true, title: 'День числа π', desc: 'Заниматься 14 марта',
      hint: 'Откроется в особый для математиков день', progress: [0, 1], at: null, share: 0,
      icon: 'cake' },
    { id: 'answer_42', cat: 'secret', rarity: 'rare', secret: true, title: 'Ответ на главный вопрос', desc: 'Получить ответ 42 в задаче',
      hint: 'Всё дело в одном числе', progress: [0, 1], at: null, share: 4,
      icon: 'telescope' },
];
