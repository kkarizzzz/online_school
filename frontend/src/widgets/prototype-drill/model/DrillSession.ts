import type { DrillNumber, DrillStep, Prototype } from '../../../entities/drill';
import { isMastered } from '../../../entities/drill';
import type { PracticeTask, TaskSolution } from '../../../entities/practice-task';

/** Этап сценария: задача → сверка с решением → следующий шаг */
export type DrillPhase = 'pick' | 'loading' | 'solve' | 'check' | 'step';

export interface DrillState {
    phase: DrillPhase;
    prototypeId: number | null;
    task: PracticeTask | null;
    solution: TaskSolution | null;
    /** Подсказка первого шага видна до решения */
    guided: boolean;
    step: DrillStep | null;
    error: string | null;
}

export const initialState: DrillState = {
    phase: 'pick', prototypeId: null, task: null, solution: null, guided: false, step: null, error: null,
};

/** С чего начать: прототип на повторение, затем начатый, затем первый не освоенный */
export const firstPrototype = (n: DrillNumber): Prototype | null =>
    n.prototypes.find((p) => p.reviewDue)
    ?? n.prototypes.find((p) => p.status === 'learning')
    ?? n.prototypes.find((p) => !isMastered(p))
    ?? null;

/** Следующий прототип после текущего, который ещё не освоен */
export const nextPrototype = (n: DrillNumber, currentId: number): Prototype | null => {
    const i = n.prototypes.findIndex((p) => p.topicId === currentId);
    const order = [...n.prototypes.slice(i + 1), ...n.prototypes.slice(0, i)];
    return order.find((p) => !isMastered(p)) ?? null;
};

/** Подсказка — первый абзац решения */
export const firstStep = (solution: TaskSolution | null): string | null =>
    solution?.solution?.split(/\n\s*\n/).find((part) => part.trim())?.trim() ?? null;

export const STATUS_LABEL = (p: Prototype): string =>
    p.reviewDue ? 'Повторить' : p.status === 'mastered' ? 'Освоен' : p.status === 'learning' ? 'В работе' : 'Не начат';
