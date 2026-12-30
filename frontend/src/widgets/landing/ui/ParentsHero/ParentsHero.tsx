import { BookOpen, ShieldCheck, Sigma, Terminal, TrendingUp } from 'lucide-react';
import type { CSSProperties, JSX } from 'react';
import { AuthTrigger } from '../../../../features/auth';
import { Button, Container, Reveal } from '../../../../shared/ui';
import heroStyles from '../HomeHero/HomeHero.module.css';
import s from '../landing.module.css';
import styles from './ParentsHero.module.css';

const PROGRESS = [
    { icon: Sigma, label: 'Математика', pct: 34 },
    { icon: BookOpen, label: 'Русский', pct: 52 },
    { icon: Terminal, label: 'Информатика', pct: 21 },
];

/** «Видно, как идёт подготовка»: справа — пример кабинета родителя */
export const ParentsHero = ({ trialDays }: { trialDays: number }): JSX.Element => (
    <section className={heroStyles.hero}>
        <Container className={heroStyles.grid}>
            <div>
                <p className={s.eyebrow}>Родителям</p>
                <div className={s.rule} />
                <h1 className={styles.title}>Видно, как идёт подготовка. <span className={s.accent}>Без допросов.</span></h1>
                <p className={heroStyles.desc}>
                    Отдельный кабинет родителя показывает то же, что видит ученик: занятия по дням, домашние задания
                    и сроки, результаты пробников и темы, где пока проседает — по каждому предмету. Ничего не нужно
                    спрашивать за ужином.
                </p>
                <div className={s.actions}>
                    <AuthTrigger size="l" radius={16} arrow="right" authedTo="/profile">{trialDays} дней бесплатно</AuthTrigger>
                    <Button as="a" href="#report" variant="outline" size="l" radius={16}>Пример отчёта</Button>
                </div>
                <p className={s.heroNote}><ShieldCheck size={16} />Без карты и автосписаний. В конце недели — отчёт «было → стало» вам на почту</p>
            </div>

            <Reveal className={heroStyles.mock} aria-label="Пример кабинета родителя">
                <span className={heroStyles.floating}><span className={heroStyles.dot} />Сегодня занимался 42 мин</span>
                <div className={s.mockCard}>
                    <span className={s.mockLabel}>Программа · по плану к 15 октября</span>
                    <ul className={heroStyles.subjects}>
                        {PROGRESS.map(({ icon: Icon, label, pct }) => (
                            <li key={label}>
                                <span><Icon size={15} />{label}</span>
                                <span className={s.progress} style={{ '--p': `${pct}%` } as CSSProperties}><span /></span>
                                <b>{pct}%</b>
                            </li>
                        ))}
                    </ul>
                </div>
                <div className={heroStyles.split}>
                    <div className={`${s.mockCard} ${heroStyles.stat}`}>
                        <span className={s.mockLabel}>Домашки</span>
                        <b>9 / 10</b>
                        <small>сданы в срок</small>
                    </div>
                    <div className={`${s.mockCard} ${heroStyles.stat}`}>
                        <span className={s.mockLabel}>Последний пробник</span>
                        <b>72</b>
                        <small><span className={`${s.chip} ${s.chipDone}`}><TrendingUp size={13} />+6</span></small>
                    </div>
                </div>
            </Reveal>
        </Container>
    </section>
);
