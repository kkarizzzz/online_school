import { CircleCheck, CircleDashed, CircleDot, RotateCcw, X } from 'lucide-react';
import type { JSX } from 'react';
import { Link } from 'react-router';
import { drillRoute, isMastered, type Prototype } from '../../../../entities/drill';
import { cn, pluralize } from '../../../../shared/lib';
import { Button, ProgressBar } from '../../../../shared/ui';
import cardStyles from '../TopicCard/TopicCard.module.css';
import styles from './DrillCard.module.css';
import type { DrillCardProps } from './DrillCard.props';

const STATUS = (p: Prototype) =>
    p.reviewDue ? { icon: RotateCcw, label: 'повторить', cls: styles.review }
        : p.status === 'mastered' ? { icon: CircleCheck, label: 'освоен', cls: styles.done }
            : p.status === 'learning' ? { icon: CircleDot, label: 'в работе', cls: styles.learning }
                : { icon: CircleDashed, label: 'не начат', cls: '' };


/** Карточка этапа «Отработка №N»: прототипы номера и их статусы, переход к адаптивной отработке */
export const DrillCard = ({ drill, open, onClose }: DrillCardProps): JSX.Element => {
    const mastered = drill.prototypes.filter(isMastered).length;
    const total = drill.prototypes.length;
    const started = drill.prototypes.some((p) => p.attempts > 0);

    return (
        <section className={cn('glass', cardStyles.card, { [cardStyles.open]: open })} aria-labelledby="drill-card-title">
            <div className={cardStyles.head}>
                <span className={cn(cardStyles.num, styles.num)}>№{drill.number}</span>
                <div className={cardStyles.titles}>
                    <p className={cardStyles.label}>Отработка прототипов &middot; до {pluralize(drill.maxScore, 'балла', 'баллов', 'баллов')}</p>
                    <h2 className={cardStyles.title} id="drill-card-title">{drill.title}</h2>
                </div>
                <button type="button" className={cardStyles.close} onClick={onClose} aria-label="Закрыть"><X size={22} /></button>
            </div>

            <div className={cardStyles.prog}>
                <ProgressBar value={mastered} max={total} tone={mastered === total ? 'done' : 'primary'} />
                <span>{mastered}/{total}</span>
            </div>

            <p className={styles.note}>
                Каждый прототип решается до уверенного результата: с первой попытки или дважды подряд.
                Если не получается — сценарий даст подсказку и отправит к теории.
            </p>

            <ul className={styles.list}>
                {drill.prototypes.map((p) => {
                    const s = STATUS(p);
                    return (
                        <li key={p.topicId} className={cn(styles.proto, s.cls)}>
                            <s.icon size={18} />
                            <span className={styles.name}>{p.name}</span>
                            <span className={styles.state}>{s.label}</span>
                        </li>
                    );
                })}
            </ul>

            <Button as={Link} to={drillRoute(drill.number)} size="l" disableJump className={cardStyles.cta}>
                {mastered === total ? 'Повторить прототипы' : started ? 'Продолжить отработку' : 'Начать отработку'}
            </Button>
        </section>
    );
};
