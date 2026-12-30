import { BookOpen, Eye, Library, PlayCircle, ShieldCheck, Sigma, Timer, TrendingUp } from 'lucide-react';
import type { CSSProperties, JSX } from 'react';
import { AuthTrigger } from '../../../../features/auth';
import { Button, Container, Reveal } from '../../../../shared/ui';
import s from '../landing.module.css';
import styles from './HomeHero.module.css';

const progress = (pct: number) => ({ '--p': `${pct}%` }) as CSSProperties;

const STATS = [
    { icon: PlayCircle, text: 'Уроки по 90 секунд' },
    { icon: Library, text: '4 предмета ЕГЭ' },
    { icon: Timer, text: 'Пробники на время' },
    { icon: Eye, text: 'Кабинет родителя' },
];

/** Первый экран: вместо фото — кусок кабинета, главный призыв — бесплатная неделя */
export const HomeHero = ({ trialDays }: { trialDays: number }): JSX.Element => (
    <section className={styles.hero}>
        <Container className={styles.grid}>
            <div>
                <p className={s.eyebrow}>ЕГЭ 2027 · математика · русский · информатика · физика</p>
                <div className={s.rule} />
                <h1 className={styles.title}>
                    <span>Твой путь</span>
                    <span>к заветной</span>
                    <span>
                        <span className={styles.underline}>
                            сотне.
                            <svg viewBox="0 0 200 20" preserveAspectRatio="none" aria-hidden="true">
                                <path d="M3 14 C 50 4, 120 4, 197 10" fill="none" stroke="currentColor" strokeWidth="5" strokeLinecap="round" />
                            </svg>
                        </span>
                    </span>
                </h1>
                <p className={styles.desc}>
                    Четыре предмета в одном кабинете. Каждая тема — серия коротких роликов по 60–90 секунд
                    с вопросом после каждого, дальше домашка, банк заданий по всем номерам и пробники на время.
                    Ответы проверяются сразу — видно, что уже получается, а что нужно повторить.
                </p>
                <div className={s.actions}>
                    <AuthTrigger size="l" radius={16} arrow="right">{trialDays} дней бесплатно</AuthTrigger>
                    <Button as="a" href="#learning" variant="outline" size="l" radius={16}>Как устроено обучение</Button>
                </div>
                <p className={s.heroNote}><ShieldCheck size={16} />Без карты и автосписаний · все 4 предмета · полный доступ</p>
                <ul className={styles.stats}>
                    {STATS.map(({ icon: Icon, text }) => (
                        <li key={text}><Icon size={15} />{text}</li>
                    ))}
                </ul>
            </div>

            <Reveal className={styles.mock} aria-label="Пример кабинета ученика">
                <span className={styles.floating}><span className={styles.dot} />12 дней подряд</span>

                <div className={`${s.mockCard} ${styles.lesson}`}>
                    <span className={s.mockLabel}>Математика · следующий урок 1.10.2</span>
                    <h3>Логарифмы: свойства и переход к новому основанию</h3>
                    <div className={styles.clips} aria-label="Ролики урока: 3 из 6 просмотрено">
                        {[1, 1, 1, 2, 0, 0].map((state, i) => (
                            <i key={i} className={state === 1 ? styles.clipOn : state === 2 ? styles.clipCur : undefined} />
                        ))}
                    </div>
                    <div className={styles.meta}>6 роликов по 60–90 секунд · вопрос после каждого · практика</div>
                </div>

                <div className={s.mockCard}>
                    <span className={s.mockLabel}>Ваш прогресс</span>
                    <ul className={styles.subjects}>
                        <li><span><Sigma size={15} />Математика</span><span className={s.progress} style={progress(34)}><span /></span><b>34%</b></li>
                        <li><span><BookOpen size={15} />Русский</span><span className={s.progress} style={progress(52)}><span /></span><b>52%</b></li>
                    </ul>
                </div>

                <div className={styles.split}>
                    <div className={`${s.mockCard} ${styles.stat}`}>
                        <span className={s.mockLabel}>Домашка</span>
                        <b>3 / 10</b>
                        <small>до 13 октября, 23:59</small>
                    </div>
                    <div className={`${s.mockCard} ${styles.stat}`}>
                        <span className={s.mockLabel}>Пробник</span>
                        <b>72</b>
                        <small><span className={`${s.chip} ${s.chipDone}`}><TrendingUp size={13} />+6 за месяц</span></small>
                    </div>
                </div>
            </Reveal>
        </Container>
    </section>
);
