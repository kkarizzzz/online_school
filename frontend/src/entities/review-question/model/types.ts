export type ReviewQuestionKind = 'theory' | 'calc';

/** Вопрос быстрого повторения. options[0] — правильный ответ, формулы — LaTeX в $...$ */
export interface ReviewQuestionDto {
    topic: string;
    kind: ReviewQuestionKind;
    q: string;
    options: string[];
    explain: string;
    /** Уровень программы: 0 — База … 3 — Профиль; null — общий вопрос без уровня */
    level?: number | null;
    /** Урок, из сценария которого взят вопрос */
    lesson?: string | null;
    /** Лёгкий вопрос в одно действие — режим «Разминка» */
    easy?: boolean;
    /** Чертёж к вопросу: путь к SVG */
    figure?: string | null;
}

export interface ReviewQuestion extends ReviewQuestionDto {
    id: number;
}
