import { ArrowRight, BookOpen, ClipboardList, FolderOpen, Layers, Repeat, Zap, type LucideIcon } from 'lucide-react';
import type { CSSProperties, JSX, ReactNode } from 'react';
import { Link } from 'react-router';
import { useAuthGate } from '../../../../features/auth';
import { Container, Reveal } from '../../../../shared/ui';
import s from '../landing.module.css';
import { SectionHead } from '../SectionHead/SectionHead';
import styles from './LearningSection.module.css';

type Tool = {
    icon: LucideIcon;
    color: string;
    title: string;
    /** Подпись в окне регистрации: «Чтобы открыть «…»» */
    reason: string;
    route: string;
    text: string;
    link: string;
    preview: ReactNode;
};

const TOOLS: Tool[] = [
    {
        icon: BookOpen, color: 'var(--b1)', title: 'Теория', reason: 'Теорию', route: '/profile/learning/theory', link: 'Открыть маршрут',
        text: 'Маршрут по программе: каждая тема — серия роликов по 60–90 секунд, после каждого вопрос на понимание, в конце практика.',
        preview: <div className={styles.steps}>{[1, 1, 1, 1, 0, 0, 0].map((on, i) => <i key={i} className={on ? styles.on : undefined} />)}</div>,
    },
    {
        icon: ClipboardList, color: 'var(--b2)', title: 'Домашнее задание', reason: 'Домашнее задание', route: '/profile/learning/homework', link: 'Посмотреть ДЗ',
        text: 'Подборки по пройденным темам со сроком сдачи. Ответы сохраняются сразу, после сдачи — разбор каждой задачи.',
        preview: <div className={styles.answer}><span>№ 4</span><span>ответ: 0,25</span><span className={styles.ok}>✓ верно</span></div>,
    },
    {
        icon: Layers, color: 'var(--b3)', title: 'Банк заданий', reason: 'Банк заданий', route: '/profile/learning/task-bank', link: 'В банк',
        text: 'Все прототипы ЕГЭ по номерам и темам каждого предмета. Фильтры по сложности, отметки «решено» — номер закрывается полностью.',
        preview: <div className={styles.nums}>{Array.from({ length: 10 }, (_, i) => <span key={i} className={i < 6 ? styles.on : undefined}>{i + 1}</span>)}</div>,
    },
    {
        icon: Zap, color: 'var(--b4)', title: 'Нарешка', reason: 'Нарешку', route: '/profile/learning/practice', link: 'Решать',
        text: 'Бесконечная лента задач одного номера: решил — следующая. Лучший способ довести номер до автоматизма за 15 минут в день.',
        preview: <div className={styles.answer}><span>№ 6 · серия</span><span className={styles.ok}>8 подряд</span></div>,
    },
    {
        icon: FolderOpen, color: 'var(--b5)', title: 'Каталог вариантов', reason: 'Каталог вариантов', route: '/profile/learning/variants', link: 'К вариантам',
        text: 'Полные варианты в формате экзамена: на время или в режиме отработки. После — тестовый балл и разбор ошибок.',
        preview: <div className={styles.timer}><span>осталось</span><b>2:47:12</b></div>,
    },
    {
        icon: Repeat, color: 'var(--b1)', title: 'Быстрое повторение', reason: 'Быстрое повторение', route: '/profile/learning/quick-review', link: 'Повторить',
        text: 'Пять минут на микс вопросов по теории и правилам с вариантами ответа — чтобы формулы и нормы не забывались.',
        preview: <div className={styles.options}>{['log₂8 = 4', 'log₂8 = 3', 'log₂8 = 6', 'log₂8 = 2'].map((o, i) => <span key={o} className={i === 1 ? styles.on : undefined}>{o}</span>)}</div>,
    },
];

const ToolBody = ({ tool, index }: { tool: Tool; index: number }): JSX.Element => {
    const Icon = tool.icon;
    return (
        <>
            <span className={styles.top}>
                <span className={s.toolIcon}><Icon size={22} /></span>
                <span className={styles.num}>{String(index + 1).padStart(2, '0')}</span>
            </span>
            <h3>{tool.title}</h3>
            <p>{tool.text}</p>
            <span className={styles.preview}>{tool.preview}</span>
            <span className={styles.link}>{tool.link}<ArrowRight size={16} /></span>
        </>
    );
};

/** Шесть вкладок кабинета: гостю карточка открывает регистрацию, ученику — саму вкладку */
export const LearningSection = (): JSX.Element => {
    const { isAuthed, openAuth } = useAuthGate();

    return (
        <section className={`${s.section} ${s.sectionAlt}`} id="learning">
            <Container>
                <SectionHead
                    eyebrow="§ 02 · Обучение"
                    title={<>Шесть инструментов —<br /><span className={s.accent}>одна цель.</span></>}
                    aside="Каждая вкладка кабинета отвечает за свой этап: понять тему, закрепить её, отработать номер до автоматизма и проверить себя в формате экзамена. Во всех четырёх предметах."
                />
                <div className={styles.grid}>
                    {TOOLS.map((tool, i) => (
                        <Reveal key={tool.title} delay={(i % 3) * 80} className={styles.cell} style={{ '--c': tool.color } as CSSProperties}>
                            {isAuthed ? (
                                <Link to={tool.route} className={`${s.card} ${styles.tool}`}>
                                    <ToolBody tool={tool} index={i} />
                                </Link>
                            ) : (
                                <button type="button" className={`${s.card} ${styles.tool}`} onClick={() => openAuth('register', tool.reason)}>
                                    <ToolBody tool={tool} index={i} />
                                </button>
                            )}
                        </Reveal>
                    ))}
                </div>
            </Container>
        </section>
    );
};
