import { Activity, ArrowRight, Calculator, CalendarCheck, ClipboardCheck, Mail, Map as MapIcon } from 'lucide-react';
import type { CSSProperties, JSX } from 'react';
import { Link } from 'react-router';
import { plural } from '../../../../shared/lib';
import { Button, Container, Reveal } from '../../../../shared/ui';
import { useCountdown } from '../../lib/useCountdown';
import s from '../landing.module.css';
import { SectionHead } from '../SectionHead/SectionHead';
import styles from './AudienceSection.module.css';

const WEEK = [60, 85, 40, 100, 0, 70, 30];
const WEEK_DAYS = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс'];

/** Тизеры страниц «Выпускникам» и «Родителям» */
export const AudienceSection = ({ examDate }: { examDate: Date }): JSX.Element => {
    const { totalDays } = useCountdown(examDate, 60_000);

    return (
        <section className={`${s.section} ${s.sectionAlt}`} id="audience">
            <Container>
                <SectionHead
                    eyebrow="§ 05 · Для кого"
                    title={<>Ученику — план.<br />Родителю — <span className={s.accent}>спокойствие.</span></>}
                />
                <div className={styles.grid}>
                    <Reveal as="article" className={`${styles.aud} ${styles.dark}`}>
                        <span className={`${s.mockLabel} ${styles.darkLabel}`}>Выпускникам</span>
                        <div className={styles.countdown}>
                            <b>{totalDays}</b>
                            <span>{plural(totalDays, 'день', 'дня', 'дней')} до ЕГЭ</span>
                        </div>
                        <h3>Успеть всё — по плану, а не в мае.</h3>
                        <ul className={styles.points}>
                            <li><CalendarCheck size={18} />План по месяцам для каждого предмета</li>
                            <li><MapIcon size={18} />Карта номеров и что в кабинете под каждый</li>
                            <li><Calculator size={18} />Калькулятор: сколько решить на нужный балл</li>
                        </ul>
                        <Button as={Link} to="/graduates" variant="outline" size="m" radius={16} className={styles.btn}>
                            План подготовки<ArrowRight size={18} />
                        </Button>
                    </Reveal>

                    <Reveal as="article" delay={100} className={`${s.card} ${styles.aud}`}>
                        <span className={s.mockLabel}>Родителям</span>
                        <div className={s.week} style={{ height: 96 }} aria-label="Занятия по дням недели">
                            {WEEK.map((h, i) => (
                                <div key={WEEK_DAYS[i]}>
                                    <i className={h ? undefined : s.weekZero} style={{ '--h': `${h || 4}%` } as CSSProperties} />
                                    <span>{WEEK_DAYS[i]}</span>
                                </div>
                            ))}
                        </div>
                        <h3>Видно, как идёт подготовка — без допросов.</h3>
                        <ul className={styles.points}>
                            <li><Activity size={18} />Занятия по дням и предметам</li>
                            <li><ClipboardCheck size={18} />Домашки: что сдано, что просрочено</li>
                            <li><Mail size={18} />Отчёт за неделю — каждое воскресенье</li>
                        </ul>
                        <Button as={Link} to="/parents" variant="outline" size="m" radius={16} className={styles.btn}>
                            Кабинет родителя<ArrowRight size={18} />
                        </Button>
                    </Reveal>
                </div>
            </Container>
        </section>
    );
};
