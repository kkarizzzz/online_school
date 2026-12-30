import { ArrowRight } from 'lucide-react';
import type { JSX, ReactNode } from 'react';
import { Link } from 'react-router';
import type { Results, Review, SubjectId } from '../../../../entities/landing';
import { Button, Container, Reveal } from '../../../../shared/ui';
import s from '../landing.module.css';
import { SectionHead } from '../SectionHead/SectionHead';
import styles from './ResultsSection.module.css';

const SUBJECT_NAMES: Record<SubjectId, string> = {
    math: 'математика',
    russian: 'русский язык',
    informatics: 'информатика',
    physics: 'физика',
};

type ResultsSectionProps = {
    reviews: Review[];
    /** Цифры выпуска над отзывами — на странице «Выпускникам» */
    results?: Results;
    /** Сколько отзывов показать; без ограничения — все */
    limit?: number;
    eyebrow: string;
    title: ReactNode;
    /** Кнопка «Все результаты» — на главной */
    withLink?: boolean;
    alt?: boolean;
    id?: string;
};

/** «Было → стало»: тестовый балл, с какого начинали, и отзыв */
export const ResultsSection = ({ reviews, results, limit, eyebrow, title, withLink, alt, id }: ResultsSectionProps): JSX.Element => (
    <section className={`${s.section} ${alt ? s.sectionAlt : ''}`} id={id}>
        <Container>
            <SectionHead
                eyebrow={eyebrow}
                title={title}
                aside={withLink && (
                    <Button as={Link} to="/graduates#results" variant="outline" size="m" radius={16} className={styles.all}>
                        Все результаты<ArrowRight size={18} />
                    </Button>
                )}
            />
            {results && (
                <Reveal className={`${s.stats} ${styles.stats}`}>
                    <div><b className={s.accent}>{results.avgScore}</b><span>средний балл</span></div>
                    <div><b className={s.accent}>{results.share90}%</b><span>сдали на 90+</span></div>
                    <div><b className={s.accent}>+{results.growth}</b><span>рост от первого пробника</span></div>
                </Reveal>
            )}
            <div className={styles.reviews}>
                {reviews.slice(0, limit).map((r, i) => (
                    <Reveal as="figure" key={r.name} delay={(i % 3) * 80} className={`${s.card} ${styles.review}`}>
                        <div className={styles.score}>
                            <b>{r.score}</b>
                            <span>{SUBJECT_NAMES[r.subject]} · было {r.before}</span>
                        </div>
                        <blockquote>«{r.text}»</blockquote>
                        <figcaption><b>{r.name}</b><span>{r.university}</span></figcaption>
                    </Reveal>
                ))}
            </div>
        </Container>
    </section>
);
