import type { CSSProperties, JSX } from 'react';
import type { SubjectExam } from '../../../../entities/landing';
import { Container, Reveal } from '../../../../shared/ui';
import { SUBJECT_LOOK } from '../../lib/subjectIcons';
import s from '../landing.module.css';
import { SectionHead } from '../SectionHead/SectionHead';
import styles from './SubjectsSection.module.css';

/** «Четыре экзамена — один кабинет»: формат каждого экзамена */
export const SubjectsSection = ({ subjects }: { subjects: SubjectExam[] }): JSX.Element => (
    <section className={s.section} id="subjects">
        <Container>
            <SectionHead
                eyebrow="§ 01 · Предметы"
                title={<>Четыре экзамена —<br /><span className={s.accent}>один кабинет.</span></>}
                aside="Одна система для всех предметов: те же вкладки, тот же ритм, общий прогресс. Можно начать с одного предмета и добавить второй в любой момент."
            />
            <div className={styles.grid}>
                {subjects.map((subject, i) => {
                    const { icon: Icon, color } = SUBJECT_LOOK[subject.id];
                    const [tasks, points] = subject.facts;
                    const hours = `${Math.floor(subject.durationMin / 60)}:${String(subject.durationMin % 60).padStart(2, '0')}`;
                    return (
                        <Reveal as="article" key={subject.id} delay={i * 80}
                            className={`${s.card} ${styles.subject}`} style={{ '--c': color } as CSSProperties}>
                            <span className={s.toolIcon}><Icon size={22} /></span>
                            <h3>{subject.label}</h3>
                            <p>{subject.description}</p>
                            <dl>
                                <div><dt>заданий</dt><dd>{tasks.value}</dd></div>
                                <div><dt>первичных</dt><dd>{points.value}</dd></div>
                                <div><dt>время</dt><dd>{hours}</dd></div>
                            </dl>
                        </Reveal>
                    );
                })}
            </div>
            <p className={s.finePrint}>Математика — по спецификации ФИПИ 2027, остальные предметы — по спецификациям ФИПИ 2026.</p>
        </Container>
    </section>
);
