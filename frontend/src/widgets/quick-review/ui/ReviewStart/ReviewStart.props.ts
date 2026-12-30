import type { ReviewHistory } from '../../model/ReviewHistory';

export interface ReviewStartProps {
    history: ReviewHistory;
    onStart: () => void;
}
