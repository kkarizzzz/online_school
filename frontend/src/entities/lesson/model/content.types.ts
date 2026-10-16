// Содержимое урока: короткие ролики с вопросами и блоки задач на закрепление.
// В тексте вопросов допускается простая разметка: <sub>, <sup>, <b>.

export interface ChoiceItemDto {
    type: 'choice';
    q: string;
    options: string[];
    correct: number;     // индекс верного варианта
    explain: string;
}

export interface InputItemDto {
    /**
     * input — ответ-число: «2», «1,5», «3/2», а также «2√2», «π/3», «log_2(5)».
     * expr — ответ-выражение с буквами («a^2 + 2ab + b^2»): засчитывается любая
     * равносильная запись, сравнение — подстановкой значений.
     */
    type: 'input' | 'expr';
    q: string;
    answer: string[];    // любой из вариантов
    /** Только для expr: в каком виде нужен ответ — раскрыты скобки или разложено на множители */
    form?: 'expanded' | 'factored';
    hint?: string;
    explain: string;
}

export type LessonItemDto = ChoiceItemDto | InputItemDto;

export interface VideoStepDto {
    kind: 'video';
    title: string;
    src: string;
    poster: string;
    duration: number;    // секунды
    transcript: string[];
    ready?: boolean;     // false — ролик ещё не смонтирован, вместо плеера показывается текст сценария
    questions: LessonItemDto[];
}

export interface PracticeStepDto {
    kind: 'practice';
    title: string;
    intro: string;
    tasks: LessonItemDto[];
}

export type LessonStepDto = VideoStepDto | PracticeStepDto;

export interface LessonContentDto {
    title: string;
    goal: string;
    steps: LessonStepDto[];
}
