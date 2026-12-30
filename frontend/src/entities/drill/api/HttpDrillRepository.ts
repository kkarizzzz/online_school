import { API, apiClient } from '../../../shared/api';
import type { DrillAction, DrillNumber, DrillResult, DrillStep, DrillTask, Prototype, PrototypeStatus } from '../model/types';
import type { DrillRepository } from './DrillRepository';

interface PrototypeDto {
    topic_id: number;
    name: string;
    task_count: number;
    status: PrototypeStatus | null;
    attempts: number;
    solved: number;
    review_due: boolean;
}

interface DrillNumberDto {
    number: number;
    title: string;
    max_score: number;
    prototypes: PrototypeDto[];
    theory: { topic_id: string; name: string; lesson_id: string }[];
}

interface DrillStepDto {
    action: DrillAction;
    guided: boolean;
    message: string;
    prototype: PrototypeDto;
}

const prototype = (p: PrototypeDto): Prototype => ({
    topicId: p.topic_id, name: p.name, taskCount: p.task_count, status: p.status,
    attempts: p.attempts, solved: p.solved, reviewDue: p.review_due,
});

export class HttpDrillRepository implements DrillRepository {
    async getNumbers(): Promise<DrillNumber[]> {
        const { data } = await apiClient.get<DrillNumberDto[]>(API.drill.numbers);
        return data.map((n) => ({
            number: n.number, title: n.title, maxScore: n.max_score,
            prototypes: n.prototypes.map(prototype),
            theory: n.theory.map((t) => ({ topicId: t.topic_id, name: t.name, lessonId: t.lesson_id })),
        }));
    }

    async nextTask(topicId: number): Promise<DrillTask> {
        const { data } = await apiClient.get<{ task_id: number; guided: boolean }>(API.drill.task(topicId));
        return { taskId: data.task_id, guided: data.guided };
    }

    async sendResult(topicId: number, taskId: number, result: DrillResult): Promise<DrillStep> {
        const { data } = await apiClient.post<DrillStepDto>(API.drill.result(topicId), { task_id: taskId, result });
        return { action: data.action, guided: data.guided, message: data.message, prototype: prototype(data.prototype) };
    }
}
