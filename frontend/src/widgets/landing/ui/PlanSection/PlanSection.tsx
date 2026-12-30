import type { JSX } from 'react';
import type { PlanStage, SubjectExam } from '../../../../entities/landing';
import { cn } from '../../../../shared/lib';
import { Container } from '../../../../shared/ui';
import s from '../landing.module.css';
import { SectionHead } from '../SectionHead/SectionHead';
import styles from './PlanSection.module.css';

/** Месяц от начала учебного года: сентябрь — 0, июнь — 9 */
const schoolIndex = (month: number) => (month - 9 + 12) % 12;

/** Формат экзамена и пять этапов подготовки; текущий этап — по сегодняшней дате */
export const PlanSection = ({ subject, stages }: { subject: SubjectExam; stages: PlanStage[] }): JSX.Element => {
    const now = schoolIndex(new Date().getMonth() + 1);

    return (
        <section className={`${s.section} ${s.sectionAlt}`} id="plan">
            <Container>
                <SectionHead
                    eyebrow="§ 01 · План"
                    title={<>Пять этапов<br />до <span className={s.accent}>экзамена.</span></>}
                    aside="Каждому этапу — свои вкладки кабинета. Пропустили месяц — план в кабинете сдвинется сам, без «догоняния» всего за выходные."
                />
                <div className={styles.facts}>
                    {subject.facts.map((f) => <div key={f.label}><b>{f.value}</b><span>{f.label}</span></div>)}
                </div>
                <ol className={styles.plan}>
                    {stages.map((stage, i) => {
                        const step = subject.plan[i];
                        if (!step) return null;
                        const [from, to] = [schoolIndex(stage.months[0]), schoolIndex(stage.months[stage.months.length - 1])];
                        const isNow = now >= from && now <= to;
                        const isPast = now > to;
                        return (
                            <li key={stage.label} className={cn(s.card, styles.item, { [styles.now]: isNow, [styles.past]: isPast })}>
                                <span className={styles.top}>
                                    <span className={styles.when}>{stage.label}</span>
                                    {isNow && <span className={`${s.chip} ${s.chipPrimary}`}>Сейчас</span>}
                                </span>
                                <h4>{step.title}</h4>
                                <p>{step.text}</p>
                                <span className={styles.tabs}>
                                    {step.tabs.map((t) => <span key={t} className={`${s.chip} ${s.chipPrimary}`}>{t}</span>)}
                                </span>
                            </li>
                        );
                    })}
                </ol>
            </Container>
        </section>
    );
};
