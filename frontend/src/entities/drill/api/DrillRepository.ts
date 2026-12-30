import type { DrillNumber, DrillResult, DrillStep, DrillTask } from '../model/types';

export interface DrillRepository {
    /** Номера второй части с прототипами, прогрессом и темами теории */
    getNumbers(): Promise<DrillNumber[]>;
    /** Следующая задача прототипа без повторов */
    nextTask(topicId: number): Promise<DrillTask>;
    /** Самооценка попытки → следующий шаг сценария */
    sendResult(topicId: number, taskId: number, result: DrillResult): Promise<DrillStep>;
}
