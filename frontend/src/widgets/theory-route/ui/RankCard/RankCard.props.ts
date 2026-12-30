import type { LearningProgress } from '../../../../entities/curriculum';

export interface RankCardProps {
    progress: LearningProgress;
    onLocate?: () => void;
}
