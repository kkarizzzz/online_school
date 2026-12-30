import { ArrowRight, CheckCheck, Route, Timer } from 'lucide-react';
import type { CSSProperties, JSX } from 'react';
import { Link } from 'react-router';
import { Button, Container, Reveal } from '../../../../shared/ui';
import s from '../landing.module.css';
import { SectionHead } from '../SectionHead/SectionHead';
import styles from './ParentPromise.module.css';

const ITEMS = [
    { icon: Route, color: 'var(--b1)', title: 'Программа по шагам', text: 'Вся подготовка разбита на короткие уроки по плану ЕГЭ. Ребёнок всегда знает, что делать сегодня, а вы — насколько он идёт по графику.' },
    { icon: CheckCheck, color: 'var(--b3)', title: 'Проверка сразу', text: 'Тестовые задания проверяются мгновенно, сочинение и вторая часть — экспертами с комментариями. Ошибки не копятся до пробника.' },
    { icon: Timer, color: 'var(--b5)', title: 'Пробники как на экзамене', text: 'Полное время экзамена, тестовый балл по шкале ФИПИ. К июню формат экзамена уже привычный.' },
];

/** Как устроено обучение — коротко для родителя */
export const ParentPromise = (): JSX.Element => (
    <section className={`${s.section} ${s.sectionAlt}`}>
        <Container>
            <SectionHead
                eyebrow="§ 03 · Как мы учим"
                title={<>Понятная система<br />вместо <span className={s.accent}>«сиди и решай».</span></>}
                aside={
                    <Button as={Link} to="/#learning" variant="outline" size="m" radius={16} className={styles.btn}>
                        Все вкладки обучения<ArrowRight size={18} />
                    </Button>
                }
            />
            <ul className={styles.list}>
                {ITEMS.map(({ icon: Icon, color, title, text }, i) => (
                    <Reveal as="li" key={title} delay={i * 80} className={`${s.card} ${styles.item}`}>
                        <span className={s.toolIcon} style={{ '--c': color } as CSSProperties}><Icon size={22} /></span>
                        <h4>{title}</h4>
                        <p>{text}</p>
                    </Reveal>
                ))}
            </ul>
        </Container>
    </section>
);
