import type { ReviewQuestion } from '../../../entities/review-question';

/**
 * Вопросы по темам, которые ученик уже прошёл на своём этапе.
 * Заглушка: прогресс по темам пока не учитывается — в повторение идут все вопросы.
 */
export const passedQuestions = (questions: ReviewQuestion[]): ReviewQuestion[] => questions;
