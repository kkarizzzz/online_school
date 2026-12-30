import { BookOpen, Brain, Crown, Lightbulb, LocateFixed, Sprout, Trophy, Zap, type LucideIcon } from 'lucide-react';
import type { CSSProperties, JSX } from 'react';
import { RANKS, type RankInfo } from '../../../../entities/curriculum';
import { cn, pluralize } from '../../../../shared/lib';
import styles from './RankCard.module.css';
import type { RankCardProps } from './RankCard.props';

const ICONS: Record<RankInfo['icon'], LucideIcon> = {
    'sprout': Sprout, 'book-open': BookOpen, 'lightbulb': Lightbulb, 'brain': Brain, 'zap': Zap, 'crown': Crown, 'trophy': Trophy,
};


/** Звание ученика вместо процента: аватар, путь до следующего звания и шкала всех званий */
export const RankCard = ({ progress, onLocate }: RankCardProps): JSX.Element => {
    const rank = progress.rank;
    const { info, next } = rank;
    const Icon = ICONS[info.icon];
    const { curriculum } = progress;
    const topics = progress.countTopics(curriculum.topics);

    return (
        <section className={cn('glass', styles.card)} style={{ '--c': info.color } as CSSProperties} aria-label="Звание">
            <div className={styles.main}>
                <span className={styles.avatar}><Icon size={28} strokeWidth={1.75} /></span>
                <div className={styles.info}>
                    <p className={styles.label}>Звание</p>
                    <p className={styles.name}>{info.name}</p>
                    <p className={styles.muted}>
                        {next ? `До «${next.name}» — ${pluralize(rank.lessonsToNext, 'урок', 'урока', 'уроков')}` : info.text}
                    </p>
                </div>
            </div>

            <div className={styles.scale}>
                <div className={styles.steps}>
                    {RANKS.slice(0, -1).map((r, i) => {
                        const fill = i < rank.index ? 100 : i === rank.index ? Math.round(rank.progress * 100) : 0;
                        return <span key={r.name} className={styles.step} title={`${r.name} → ${RANKS[i + 1].name}`}><i style={{ width: `${fill}%` }} /></span>;
                    })}
                </div>
                <div className={styles.names}>
                    {RANKS.map((r, i) => (
                        <span key={r.name} className={cn({ [styles.now]: i === rank.index })}>{r.name}</span>
                    ))}
                </div>
            </div>

            <div className={styles.foot}>
                <p className={styles.muted}>
                    {topics.done} из {topics.total} тем &middot; {progress.completedCount} из {curriculum.lessons.length} уроков
                </p>
                {onLocate && (
                    <button type="button" className={styles.locate} onClick={onLocate}>
                        <LocateFixed size={18} />Где я
                    </button>
                )}
            </div>
        </section>
    );
};
