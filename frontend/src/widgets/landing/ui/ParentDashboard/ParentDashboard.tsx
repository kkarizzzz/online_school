import { Activity, ClipboardList, Target, TrendingUp, type LucideIcon } from 'lucide-react';
import type { CSSProperties, JSX, ReactNode } from 'react';
import { Container, Reveal } from '../../../../shared/ui';
import s from '../landing.module.css';
import { SectionHead } from '../SectionHead/SectionHead';
import styles from './ParentDashboard.module.css';

// Пример кабинета родителя — иллюстрация, не данные ученика
const WEEK = [
    { day: 'Пн', min: 45 }, { day: 'Вт', min: 62 }, { day: 'Ср', min: 30 }, { day: 'Чт', min: 74 },
    { day: 'Пт', min: 0 }, { day: 'Сб', min: 52 }, { day: 'Вс', min: 21 },
];

const MOCKS = [
    { label: '14.09', score: 48 }, { label: '28.09', score: 55 }, { label: '05.10', score: 58 },
    { label: '19.10', score: 66 }, { label: '02.11', score: 72 },
];

const HOMEWORK = [
    { title: 'Математика · логарифмические уравнения', status: 'до 13 окт', tone: 'warn' },
    { title: 'Математика · производная', status: 'просрочено', tone: 'bad' },
    { title: 'Русский · Н и НН в суффиксах', status: '8 из 9 верно', tone: 'done' },
] as const;

const TOPICS = [
    { title: 'Математика · № 1 Планиметрия', p: 92 },
    { title: 'Русский · № 9–12 Орфография', p: 85 },
    { title: 'Информатика · № 5 Алгоритмы', p: 74 },
    { title: 'Русский · № 16–21 Пунктуация', p: 58 },
    { title: 'Математика · № 9 Производная', p: 40 },
];

const toneClass = { warn: s.chipWarn, bad: s.chipBad, done: s.chipDone };
const topicColor = (p: number) => (p >= 80 ? 'var(--done)' : p >= 60 ? 'var(--warn)' : 'var(--bad)');

const Card = ({ title, sub, icon: Icon, color, children }: { title: string; sub: string; icon: LucideIcon; color: string; children: ReactNode }) => (
    <article className={`${s.card} ${styles.card}`}>
        <div className={styles.head}>
            <div><h3>{title}</h3><p>{sub}</p></div>
            <span className={`${s.toolIcon} ${styles.icon}`} style={{ '--c': color } as CSSProperties}><Icon size={20} /></span>
        </div>
        {children}
    </article>
);

/** Линия баллов за пробники */
const MockChart = (): JSX.Element => {
    const W = 400, H = 170, padX = 18, top = 22, bottom = 26, min = 40, max = 100;
    const x = (i: number) => padX + i * (W - padX * 2) / (MOCKS.length - 1);
    const y = (v: number) => top + (1 - (v - min) / (max - min)) * (H - top - bottom);
    const pts = MOCKS.map((m, i) => [x(i), y(m.score)] as const);
    const line = pts.map(([px, py], i) => `${i ? 'L' : 'M'}${px.toFixed(1)} ${py.toFixed(1)}`).join(' ');
    const area = `${line} L${pts[pts.length - 1][0].toFixed(1)} ${H - bottom} L${pts[0][0].toFixed(1)} ${H - bottom} Z`;

    return (
        <svg className={styles.chart} viewBox={`0 0 ${W} ${H}`} role="img" aria-label="Баллы за пробники: от 48 до 72">
            {[50, 70, 90].map((v) => (
                <g key={v}>
                    <line className={styles.gridLine} x1={0} x2={W} y1={y(v)} y2={y(v)} />
                    <text x={W} y={y(v) - 4} textAnchor="end">{v}</text>
                </g>
            ))}
            <path className={styles.area} d={area} />
            <path className={styles.line} d={line} />
            {pts.map(([px, py], i) => (
                <g key={MOCKS[i].label}>
                    <circle className={styles.pt} cx={px} cy={py} r={4.5} />
                    <text className={styles.val} x={px} y={py - 10} textAnchor="middle">{MOCKS[i].score}</text>
                    <text x={px} y={H - 6} textAnchor="middle">{MOCKS[i].label}</text>
                </g>
            ))}
        </svg>
    );
};

/** Четыре вопроса родителя — четыре блока кабинета */
export const ParentDashboard = (): JSX.Element => {
    const maxMin = Math.max(...WEEK.map((d) => d.min));
    const total = WEEK.reduce((sum, d) => sum + d.min, 0);
    const days = WEEK.filter((d) => d.min).length;

    return (
        <section className={`${s.section} ${s.sectionAlt}`} id="dashboard">
            <Container>
                <SectionHead
                    eyebrow="§ 01 · Кабинет родителя"
                    title={<>Четыре вопроса —<br /><span className={s.accent}>четыре ответа.</span></>}
                    aside="Данные берутся прямо из вкладки «Обучение» ученика: ничего не нужно заполнять вручную, и ничего нельзя «подкрутить»."
                />
                <Reveal className={styles.grid}>
                    <Card title="Занимается ли?" sub={`${Math.floor(total / 60)} ч ${total % 60} мин · ${days} дней из 7`} icon={Activity} color="var(--b1)">
                        <div className={s.week}>
                            {WEEK.map((d) => (
                                <div key={d.day} title={`${d.min} мин`}>
                                    <i className={d.min ? undefined : s.weekZero} style={{ '--h': `${d.min ? Math.round(d.min / maxMin * 100) : 4}%` } as CSSProperties} />
                                    <span>{d.day}</span>
                                </div>
                            ))}
                        </div>
                    </Card>

                    <Card title="Делает ли домашку?" sub="Октябрь · 10 заданий по двум предметам" icon={ClipboardList} color="var(--b2)">
                        <div className={s.stats}>
                            <div><b className={styles.done}>7</b><span>сдано</span></div>
                            <div><b>2</b><span>в работе</span></div>
                            <div><b className={styles.bad}>1</b><span>просрочено</span></div>
                        </div>
                        <div>
                            {HOMEWORK.map((h) => (
                                <div key={h.title} className={styles.hwLine}>
                                    <span>{h.title}</span>
                                    <span className={`${s.chip} ${toneClass[h.tone]}`}>{h.status}</span>
                                </div>
                            ))}
                        </div>
                    </Card>

                    <Card title="Растёт ли балл?" sub="Математика · пробники в формате ЕГЭ" icon={TrendingUp} color="var(--b5)">
                        <MockChart />
                    </Card>

                    <Card title="Где проседает?" sub="Доля верных ответов по номерам всех предметов" icon={Target} color="var(--b3)">
                        <div className={styles.topics}>
                            {TOPICS.map((t) => (
                                <div key={t.title} className={styles.topic}>
                                    <span>{t.title}</span>
                                    <b style={{ color: topicColor(t.p) }}>{t.p}%</b>
                                    <span className={styles.topicBar}>
                                        <span style={{ width: `${t.p}%`, background: topicColor(t.p) }} />
                                    </span>
                                </div>
                            ))}
                        </div>
                    </Card>
                </Reveal>
            </Container>
        </section>
    );
};
