import { ShieldCheck } from 'lucide-react';
import type { JSX } from 'react';
import { AuthTrigger } from '../../../../features/auth';
import { plural } from '../../../../shared/lib';
import { Button, Container, Reveal } from '../../../../shared/ui';
import { useCountdown } from '../../lib/useCountdown';
import s from '../landing.module.css';
import styles from './GraduatesHero.module.css';

const SESSIONS_PER_WEEK = 3;
const pad = (n: number) => String(n).padStart(2, '0');

/** Таймер до экзамена: тикает каждую секунду, светлый в светлой теме и тёмный — в тёмной */
const ExamTimer = ({ examDate, note }: { examDate: Date; note: string }): JSX.Element => {
    const { days, hours, minutes, seconds } = useCountdown(examDate);
    const weeks = Math.floor(days / 7);
    const cells = [
        { value: String(days), label: plural(days, 'день', 'дня', 'дней') },
        { value: pad(hours), label: plural(hours, 'час', 'часа', 'часов') },
        { value: pad(minutes), label: plural(minutes, 'минута', 'минуты', 'минут') },
        { value: pad(seconds), label: plural(seconds, 'секунда', 'секунды', 'секунд') },
    ];

    return (
        <Reveal as="aside" className={`${s.card} ${styles.clock}`} aria-label="Отсчёт до экзамена">
            <span className={s.mockLabel}>{note}</span>
            <div className={styles.cells} role="timer" aria-live="off">
                {cells.map((c) => <div key={c.label}><b>{c.value}</b><span>{c.label}</span></div>)}
            </div>
            <p className={styles.sum}>
                ≈ {weeks} {plural(weeks, 'неделя', 'недели', 'недель')} — это {weeks * SESSIONS_PER_WEEK} занятий на предмет при трёх в неделю
            </p>
            <p className={styles.small}>
                Расписание по предметам Рособрнадзор публикует зимой — отсчёт обновится. При трёх занятиях в неделю на
                предмет программа проходится к апрелю, остаток — на варианты.
            </p>
        </Reveal>
    );
};

export const GraduatesHero = ({ examDate, examDateNote, trialDays }: { examDate: Date; examDateNote: string; trialDays: number }): JSX.Element => (
    <section className={styles.hero}>
        <Container className={styles.grid}>
            <div>
                <p className={s.eyebrow}>Выпускникам · ЕГЭ 2027</p>
                <div className={s.rule} />
                <h1 className={styles.title}>До экзамена — один учебный год. <span className={s.accent}>Хватит.</span></h1>
                <p className={styles.desc}>
                    Если идти по плану. Математика, русский, информатика или физика — ниже план по месяцам, карта всех
                    номеров экзамена и калькулятор: сколько нужно решить, чтобы получить свой результат.
                </p>
                <div className={s.actions}>
                    <AuthTrigger size="l" radius={16} arrow="right">{trialDays} дней бесплатно</AuthTrigger>
                    <Button as="a" href="#calc" variant="outline" size="l" radius={16}>Посчитать баллы</Button>
                </div>
                <p className={s.heroNote}><ShieldCheck size={16} />Первая неделя начинается с входного теста — сразу увидите стартовый балл</p>
            </div>
            <ExamTimer examDate={examDate} note={examDateNote} />
        </Container>
    </section>
);
