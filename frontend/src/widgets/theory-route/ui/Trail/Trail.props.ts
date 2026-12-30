import type { LearningProgress, Topic } from '../../../../entities/curriculum';
import type { DrillNumber } from '../../../../entities/drill';

export interface TrailProps {
    progress: LearningProgress;
    /** Отработки прототипов второй части — пункты после вех № 13–19 */
    drills?: DrillNumber[];
    selected: Topic | null;
    selectedDrill?: number | null;
    onSelect: (topic: Topic) => void;
    onSelectDrill?: (number: number) => void;
}
