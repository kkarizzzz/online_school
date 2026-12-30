import { Circle, CircleCheck, CirclePlay } from 'lucide-react';
import type { JSX } from 'react';
import { Link } from 'react-router';
import { lessonRoute } from '../../../../entities/lesson';
import { cn } from '../../../../shared/lib';
import styles from './LessonList.module.css';
import type { LessonListProps } from './LessonList.props';


/** Уроки темы со статусами; каждый ведёт на страницу урока */
export const LessonList = ({ topic, progress }: LessonListProps): JSX.Element => (
    <ul className={styles.list}>
        {topic.lessons.map((lesson) => {
            const ok = progress.isDone(lesson);
            const next = progress.isNext(lesson);
            const Icon = ok ? CircleCheck : next ? CirclePlay : Circle;
            return (
                <li key={lesson.id}>
                    <Link to={lessonRoute(lesson.id)} className={cn(styles.lesson, { [styles.done]: ok, [styles.next]: next })}>
                        <Icon size={18} className={styles.icon} />
                        <span className={styles.name}><span className={styles.num}>{lesson.label}</span>{lesson.name}</span>
                        <span className={styles.side}>{ok ? 'пройден' : next ? 'дальше →' : `${lesson.minutes} мин`}</span>
                    </Link>
                </li>
            );
        })}
    </ul>
);
