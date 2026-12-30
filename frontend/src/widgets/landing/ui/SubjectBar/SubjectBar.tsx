import type { JSX } from 'react';
import type { SubjectExam, SubjectId } from '../../../../entities/landing';
import { Container } from '../../../../shared/ui';
import { SUBJECT_LOOK } from '../../lib/subjectIcons';
import styles from './SubjectBar.module.css';

type SubjectBarProps = {
    subjects: SubjectExam[];
    value: SubjectId;
    onChange: (id: SubjectId) => void;
};

/** Выбор предмета, закреплённый под шапкой: от него зависят план, карта и калькулятор */
export const SubjectBar = ({ subjects, value, onChange }: SubjectBarProps): JSX.Element => (
    <div className={styles.bar}>
        <Container>
            <div className={styles.tabs} role="tablist" aria-label="Предмет">
                {subjects.map((subject) => {
                    const Icon = SUBJECT_LOOK[subject.id].icon;
                    return (
                        <button
                            key={subject.id}
                            type="button"
                            role="tab"
                            aria-selected={subject.id === value}
                            onClick={() => onChange(subject.id)}
                        >
                            <Icon size={16} />{subject.label}
                        </button>
                    );
                })}
            </div>
        </Container>
    </div>
);
