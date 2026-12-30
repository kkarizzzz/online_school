import { ChevronDown, X } from 'lucide-react';
import { useState, type JSX } from 'react';
import { Link } from 'react-router';
import { lessonRoute } from '../../../../entities/lesson';
import { cn } from '../../../../shared/lib';
import { Button, ProgressBar } from '../../../../shared/ui';
import { LessonList } from '../LessonList/LessonList';
import styles from './TopicCard.module.css';
import type { TopicCardProps } from './TopicCard.props';

const STATUS = { done: 'Пройдена', progress: 'В процессе', todo: 'Впереди' };


/**
 * Карточка выбранной темы. У текущей темы видно только урок, который идёт сейчас,
 * остальные уроки — под стрелкой; у других тем список уроков открыт сразу.
 */
export const TopicCard = ({ topic, progress, open, onClose }: TopicCardProps): JSX.Element => {
    const now = progress.nextLesson?.topic === topic ? progress.nextLesson : null;
    const [expanded, setExpanded] = useState(!now);

    const status = progress.statusOf(topic);
    const done = progress.doneIn(topic);
    const total = topic.lessons.length;
    const nextHere = topic.lessons.find((l) => !progress.isDone(l));

    return (
        <section className={cn('glass', styles.card, { [styles.open]: open })} aria-labelledby="topic-card-title">
            <div className={styles.head}>
                <span className={cn(styles.num, styles[status])}>{topic.order}</span>
                <div className={styles.titles}>
                    <p className={styles.label}>Тема {topic.order} из {progress.curriculum.topics.length} &middot; {STATUS[status]}</p>
                    <h2 className={styles.title} id="topic-card-title">{topic.name}</h2>
                </div>
                <button type="button" className={styles.close} onClick={onClose} aria-label="Закрыть"><X size={22} /></button>
            </div>

            <div className={styles.prog}>
                <ProgressBar value={done} max={total} tone={status === 'done' ? 'done' : 'primary'} />
                <span>{done}/{total}</span>
            </div>

            {topic.examTasks.length > 0 && (
                <p className={styles.tasks}>
                    Готовит к {topic.examTasks.map((n) => <span key={n} className={styles.tag}>№{n}</span>)}
                </p>
            )}

            {now && (
                <div className={styles.now}>
                    <p className={styles.label}>Сейчас &middot; урок {now.index} из {total}</p>
                    <p className={styles.nowName}>{now.name}</p>
                    <Button as={Link} to={lessonRoute(now.id)} size="l" disableJump className={styles.cta}>Продолжить</Button>
                </div>
            )}

            <button type="button" className={styles.toggle} aria-expanded={expanded} onClick={() => setExpanded((v) => !v)}>
                <span>{now ? 'Все уроки темы' : 'Уроки темы'}</span>
                <span className={styles.count}>{done}/{total}</span>
                <ChevronDown size={20} className={styles.chev} />
            </button>
            {expanded && <LessonList topic={topic} progress={progress} />}

            {!now && nextHere && (
                <Button as={Link} to={lessonRoute(nextHere.id)} variant="soft" size="m" disableJump className={styles.cta}>
                    {done ? 'Продолжить тему' : 'Начать тему'}
                </Button>
            )}
        </section>
    );
};
