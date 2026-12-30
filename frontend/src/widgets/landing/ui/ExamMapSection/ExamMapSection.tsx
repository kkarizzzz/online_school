import type { CSSProperties, JSX } from 'react';
import type { SubjectExam } from '../../../../entities/landing';
import { cn, plural } from '../../../../shared/lib';
import { Container } from '../../../../shared/ui';
import s from '../landing.module.css';
import { SectionHead } from '../SectionHead/SectionHead';
import styles from './ExamMapSection.module.css';

const pointsWord = (n: number) => plural(n, 'балл', 'балла', 'баллов');

/** Все номера экзамена по частям. Карточки — справка, не ссылки */
export const ExamMapSection = ({ subject }: { subject: SubjectExam }): JSX.Element => {
    const total = subject.numbers.length;

    return (
        <section className={s.section} id="map">
            <Container>
                <SectionHead
                    eyebrow="§ 02 · Карта экзамена"
                    title={<>{total} {plural(total, 'номер', 'номера', 'номеров')},<br /><span className={s.accent}>{subject.maxScore}</span> первичных {pointsWord(subject.maxScore)}.</>}
                    aside="Под каждый номер в кабинете — уроки, прототипы в банке и нарешка. Чем больше баллов за номер, тем ярче рамка."
                />
                {subject.parts.map((part, partIdx) => (
                    <div key={part.part} className={styles.part}>
                        <h3>
                            {part.title}{' '}
                            <small>№ {part.first === part.last ? part.first : `${part.first}–${part.last}`} · {part.caption}</small>
                        </h3>
                        <div className={styles.grid}>
                            {subject.numbers.filter((n) => n.part === part.part).map((n) => (
                                <div key={n.number} className={cn(s.card, styles.cell, { [styles.part2]: partIdx > 0 })}
                                    style={{ '--w': Math.min(n.maxScore, 4) } as CSSProperties}>
                                    <span className={styles.n}><b>{n.number}</b><span>{n.maxScore} {pointsWord(n.maxScore)}</span></span>
                                    <span className={styles.t}>{n.title}</span>
                                </div>
                            ))}
                        </div>
                    </div>
                ))}
                <p className={s.finePrint}>
                    {subject.id === 'math'
                        ? 'Структура — по спецификации КИМ ЕГЭ 2027, утверждённой ФИПИ; названия заданий упрощены.'
                        : 'Структура — по спецификациям ФИПИ 2026; названия заданий упрощены.'}
                </p>
            </Container>
        </section>
    );
};
