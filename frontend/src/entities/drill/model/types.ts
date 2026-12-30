// Отработка прототипов второй части (№ 14–20)

export type PrototypeStatus = 'learning' | 'mastered';

/** Самооценка после сверки с решением и критериями */
export type DrillResult = 'solved' | 'partial' | 'failed';

/** Что делать дальше: следующий прототип, похожая задача или теория номера */
export type DrillAction = 'next_prototype' | 'similar' | 'theory';

export interface Prototype {
    topicId: number;
    name: string;
    taskCount: number;
    /** null — прототип ещё не начат */
    status: PrototypeStatus | null;
    attempts: number;
    solved: number;
    /** Освоен, но пора повторить */
    reviewDue: boolean;
}

export interface TheoryLink {
    topicId: string;
    name: string;
    lessonId: string;
}

export interface DrillNumber {
    number: number;
    title: string;
    maxScore: number;
    prototypes: Prototype[];
    theory: TheoryLink[];
}

export interface DrillTask {
    taskId: number;
    /** Начать с подсказки первого шага */
    guided: boolean;
}

export interface DrillStep {
    action: DrillAction;
    guided: boolean;
    message: string;
    prototype: Prototype;
}

/** Прототип освоен и не просится на повторение */
export const isMastered = (p: Prototype): boolean => p.status === 'mastered' && !p.reviewDue;
