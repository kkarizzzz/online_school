import type { ReviewQuestion } from '../model/types';

export interface ReviewQuestionRepository {
    getQuestions(): Promise<ReviewQuestion[]>;
    /** Случайные лёгкие вопросы для разминки */
    getWarmup(count: number): Promise<ReviewQuestion[]>;
}
