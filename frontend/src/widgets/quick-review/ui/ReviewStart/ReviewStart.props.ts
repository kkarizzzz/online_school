import type { ReviewQuestion } from '../../../../entities/review-question';
import type { ReviewHistory } from '../../model/ReviewHistory';
import type { ReviewLevelId } from '../../model/ReviewLevel';
import type { ReviewMode } from '../../model/ReviewMode';

export interface ReviewStartProps {
    questions: ReviewQuestion[];
    history: ReviewHistory;
    level: ReviewLevelId;
    onLevel: (level: ReviewLevelId) => void;
    onStart: (mode: ReviewMode) => void;
}
