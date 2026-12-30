import type { LearningProgress, Topic } from '../../../../entities/curriculum';

export interface TopicCardProps {
    topic: Topic;
    progress: LearningProgress;
    /** На узком экране карточка — шторка снизу */
    open: boolean;
    onClose: () => void;
}
