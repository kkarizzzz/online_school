import type { ReviewQuestion } from '../../../entities/review-question';

/** Уровень программы для ленты повторения; null — все уровни вместе */
export type ReviewLevelId = number | null;

export interface ReviewLevelOption {
    id: ReviewLevelId;
    label: string;
    hint: string;
}

/** Уровни как в программе курса (curriculum.levels) */
export const REVIEW_LEVELS: readonly ReviewLevelOption[] = [
    { id: null, label: 'Все уровни', hint: 'Вперемешку всё, что есть' },
    { id: 0, label: 'База', hint: '1–6 класс' },
    { id: 1, label: 'Фундамент', hint: '7–9 класс' },
    { id: 2, label: 'База ЕГЭ', hint: 'Задания 1–12' },
    { id: 3, label: 'Профиль', hint: 'Задания 13–19' },
];

export const findLevel = (raw: string | null): ReviewLevelId => {
    const n = raw === null ? NaN : Number(raw);
    return REVIEW_LEVELS.some((l) => l.id === n) ? n : null;
};

export const levelLabel = (id: ReviewLevelId): string =>
    REVIEW_LEVELS.find((l) => l.id === id)?.label ?? REVIEW_LEVELS[0].label;

/** Вопросы уровня; общие вопросы без уровня попадают только в «Все уровни» */
export const questionsOfLevel = (questions: ReviewQuestion[], level: ReviewLevelId): ReviewQuestion[] =>
    level === null ? questions : questions.filter((q) => q.level === level);
