import type { LearningProgress, Topic } from '../../../../entities/curriculum';

export interface LessonListProps {
    topic: Topic;
    progress: LearningProgress;
}
