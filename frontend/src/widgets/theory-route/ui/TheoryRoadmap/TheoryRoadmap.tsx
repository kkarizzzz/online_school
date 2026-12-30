import { useState, type JSX } from 'react';
import type { Topic } from '../../../../entities/curriculum';
import { useDrillNumbers } from '../../../../entities/drill';
import { DrillCard } from '../DrillCard/DrillCard';
import { RankCard } from '../RankCard/RankCard';
import { TopicCard } from '../TopicCard/TopicCard';
import { Trail } from '../Trail/Trail';
import styles from './TheoryRoadmap.module.css';
import type { TheoryRoadmapProps } from './TheoryRoadmap.props';

/** Что открыто в карточке справа: тема дороги или отработка прототипов номера */
type Selection = { kind: 'topic'; topic: Topic } | { kind: 'drill'; number: number };


/** Вкладка «Теория»: одна извилистая тропа от дробей до задачи №19, отработка прототипов второй части, звание и карточка */
export const TheoryRoadmap = ({ progress }: TheoryRoadmapProps): JSX.Element => {
    const { curriculum, nextLesson } = progress;
    const current = nextLesson?.topic ?? curriculum.topics.at(-1)!;
    const { data: drills } = useDrillNumbers();
    const [selected, setSelected] = useState<Selection>({ kind: 'topic', topic: current });
    const [sheetOpen, setSheetOpen] = useState(false);

    const select = (next: Selection) => {
        setSelected(next);
        setSheetOpen(true);
    };

    const locate = () => {
        setSelected({ kind: 'topic', topic: current });
        document.getElementById(`topic-${current.id}`)?.scrollIntoView({ behavior: 'smooth', block: 'center' });
    };

    const drill = selected.kind === 'drill' ? drills?.find((d) => d.number === selected.number) : undefined;

    return (
        <div className={styles.layout}>
            <section className={styles.road} aria-label="Дорога подготовки">
                <Trail
                    progress={progress}
                    drills={drills}
                    selected={selected.kind === 'topic' ? selected.topic : null}
                    selectedDrill={selected.kind === 'drill' ? selected.number : null}
                    onSelect={(topic) => select({ kind: 'topic', topic })}
                    onSelectDrill={(number) => select({ kind: 'drill', number })}
                />
            </section>

            <aside className={styles.side}>
                <RankCard progress={progress} onLocate={locate} />
                {drill ? (
                    <DrillCard key={`drill-${drill.number}`} drill={drill} open={sheetOpen} onClose={() => setSheetOpen(false)} />
                ) : selected.kind === 'topic' && (
                    <TopicCard
                        key={selected.topic.id}
                        topic={selected.topic}
                        progress={progress}
                        open={sheetOpen}
                        onClose={() => setSheetOpen(false)}
                    />
                )}
            </aside>
        </div>
    );
};
