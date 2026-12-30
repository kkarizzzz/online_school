import { Ban, ClipboardList, CreditCard, Flag, Library, PlayCircle, Repeat, Save, Timer, TrendingUp, Zap } from 'lucide-react';
import type { JSX } from 'react';
import { AuthTrigger } from '../../../../features/auth';
import { Container, Reveal } from '../../../../shared/ui';
import s from '../landing.module.css';
import { SectionHead } from '../SectionHead/SectionHead';
import styles from './TrialWeekSection.module.css';

const DAYS = [
    { icon: Flag, title: 'Входной тест', text: '15 минут — и видно стартовый балл и план до экзамена.' },
    { icon: PlayCircle, title: 'Первые уроки', text: 'Короткие ролики по самой слабой теме из теста.' },
    { icon: ClipboardList, title: 'Домашка', text: 'С дедлайном и разбором каждой задачи.' },
    { icon: Zap, title: 'Нарешка', text: 'Один номер до автоматизма — серия без ошибок.' },
    { icon: Repeat, title: 'Повторение', text: 'Проверяем, что запомнилось за неделю.' },
    { icon: Timer, title: 'Пробник', text: 'Полный вариант на время, как на экзамене.' },
    { icon: TrendingUp, title: 'Было → стало', text: 'Отчёт ученику и родителю: рост и план дальше.' },
];

const GUARANTEES = [
    { icon: CreditCard, text: 'Без привязки карты' },
    { icon: Ban, text: 'Никаких автосписаний' },
    { icon: Library, text: 'Все 4 предмета' },
    { icon: Save, text: 'Прогресс сохранится после оплаты' },
];

/** Главный призыв страницы: пробная неделя по дням и гарантии */
export const TrialWeekSection = ({ trialDays }: { trialDays: number }): JSX.Element => (
    <section className={`${s.section} ${styles.section}`} id="trial-week">
        <Container>
            <SectionHead
                eyebrow="§ 04 · Пробная неделя"
                title={<>{trialDays} дней бесплатно.<br /><span className={s.accent}>Весь кабинет.</span></>}
                aside="Не демо-урок, а полноценная неделя подготовки по всем четырём предметам. К концу недели у вас будет стартовый балл, план до экзамена и первый результат — по нему и решите, продолжать ли."
            />
            <ol className={styles.days}>
                {DAYS.map(({ icon: Icon, title, text }, i) => (
                    <Reveal as="li" key={title} delay={i * 60} className={`${s.card} ${i === DAYS.length - 1 ? styles.final : ''}`}>
                        <span className={styles.day}>День {i + 1}</span>
                        <Icon size={22} />
                        <h4>{title}</h4>
                        <p>{text}</p>
                    </Reveal>
                ))}
            </ol>
            <Reveal className={styles.cta}>
                <ul className={styles.guarantees}>
                    {GUARANTEES.map(({ icon: Icon, text }) => <li key={text}><Icon size={18} />{text}</li>)}
                </ul>
                <AuthTrigger size="l" radius={18} arrow="right" className={styles.ctaBtn}>Начать бесплатную неделю</AuthTrigger>
            </Reveal>
        </Container>
    </section>
);
