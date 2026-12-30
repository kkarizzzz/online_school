import { useState, type JSX } from 'react';
import { distribute, scoreHint, type SubjectExam } from '../../../../entities/landing';
import { cn, plural } from '../../../../shared/lib';
import { Container, Reveal } from '../../../../shared/ui';
import s from '../landing.module.css';
import styles from './ScoreCalculator.module.css';

/** Сколько решить на нужный балл: ползунок первичных баллов → тестовый балл и номера, которые нужно взять */
export const ScoreCalculator = ({ subject }: { subject: SubjectExam }): JSX.Element => {
    // Доля от максимума: при смене предмета ползунок остаётся на той же доле пути
    const [share, setShare] = useState(0.44);
    const max = subject.maxScore;
    const primary = Math.round(share * max);
    const got = distribute(subject, primary);
    const test = subject.scale[Math.min(primary, subject.scale.length - 1)] ?? 0;

    const firstPart = subject.parts[0];
    const firstPartMax = subject.numbers.filter((n) => n.part === firstPart?.part).reduce((sum, n) => sum + n.maxScore, 0);

    return (
        <section className={`${s.section} ${s.sectionAlt}`} id="calc">
            <Container>
                <Reveal className={`${s.card} ${styles.calc}`}>
                    <div>
                        <p className={s.eyebrow}>§ 03 · Калькулятор</p>
                        <div className={s.rule} />
                        <h2 className={`${s.h2} ${styles.title}`}>Сколько нужно решить по {subject.nameDative}?</h2>
                        <p className={s.lead}>
                            Двигайте ползунок — покажем тестовый балл и самый короткий путь к нему: сначала задания, где
                            баллы даются легче всего, потом — сложные.
                        </p>
                        <label htmlFor="calc-range" className={`${s.mockLabel} ${styles.label}`}>Первичные баллы</label>
                        <input
                            id="calc-range"
                            type="range"
                            min={0}
                            max={max}
                            value={primary}
                            onChange={(e) => setShare(Number(e.target.value) / max)}
                            className={styles.range}
                        />
                        <div className={styles.scale}>
                            <span>0</span>
                            {firstPart && <span>{firstPartMax} — {firstPart.title.toLowerCase()}</span>}
                            <span>{max}</span>
                        </div>
                    </div>

                    <div>
                        <div className={styles.out}>
                            <div className={styles.big}><b>{test}</b><small>тестовых {plural(test, 'балл', 'балла', 'баллов')}</small></div>
                            <div className={cn(styles.big, styles.prim)}><b>{primary}</b><small>первичных из {max}</small></div>
                        </div>
                        <div className={styles.bar} style={{ gridTemplateColumns: `repeat(${subject.numbers.length}, 1fr)` }} aria-hidden="true">
                            {subject.numbers.map((n) => {
                                const g = got.get(n.number) ?? 0;
                                return (
                                    <i key={n.number} title={`№ ${n.number} · ${n.maxScore} ${plural(n.maxScore, 'балл', 'балла', 'баллов')}`}
                                        className={cn({
                                            [styles.part2]: n.part !== firstPart?.part,
                                            [styles.on]: g === n.maxScore,
                                            [styles.half]: g > 0 && g < n.maxScore,
                                        })} />
                                );
                            })}
                        </div>
                        <div className={styles.scale}><span>№ 1</span><span>№ {subject.numbers.length}</span></div>
                        <p className={styles.hint} aria-live="polite">{scoreHint(subject, primary, got)}</p>
                        <p className={styles.note}>{subject.scaleNote}</p>
                    </div>
                </Reveal>
            </Container>
        </section>
    );
};
