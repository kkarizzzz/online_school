import type { JSX } from 'react';
import { AuthTrigger } from '../../../../features/auth';
import { Container, Reveal } from '../../../../shared/ui';
import s from '../landing.module.css';
import { SectionHead } from '../SectionHead/SectionHead';
import styles from './LessonSection.module.css';

const STEPS = [
    { title: 'Короткие ролики', text: 'Тема разбита на несколько видео по 60–90 секунд, в каждом — одна мысль. Не нужно держать внимание 40 минут.' },
    { title: 'Вопрос после каждого', text: 'Посмотрел ролик — ответил на вопрос. Ошибся — ролик можно пересмотреть сразу, не ища нужную минуту.' },
    { title: 'Практика', text: 'Задачи из банка по теме урока с мгновенной проверкой ответа.' },
    { title: 'Повторение', text: 'Тема возвращается в быстрое повторение и домашку через несколько дней.' },
];

/** Как устроен урок: короткие ролики → вопрос → практика → повторение */
export const LessonSection = (): JSX.Element => (
    <section className={s.section}>
        <Container>
            <SectionHead
                eyebrow="§ 03 · Один урок"
                title={<>90 секунд на мысль.<br />Тема — <span className={s.accent}>за вечер.</span></>}
                aside={
                    <AuthTrigger variant="outline" size="m" radius={16} arrow="right" reason="пример урока" authedTo="/profile/learning/theory">
                        Открыть пример урока
                    </AuthTrigger>
                }
            />
            <ol className={styles.flow}>
                {STEPS.map((step, i) => (
                    <Reveal as="li" key={step.title} delay={i * 80} className={i === 0 ? styles.active : undefined}>
                        <span className={styles.num}>{String(i + 1).padStart(2, '0')}</span>
                        <h4>{step.title}</h4>
                        <p>{step.text}</p>
                    </Reveal>
                ))}
            </ol>
        </Container>
    </section>
);
