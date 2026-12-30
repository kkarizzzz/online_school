import type { Lesson } from './Lesson';
import { Topic } from './Topic';
import type { CurriculumDto, ExamTaskDto } from './types';

/**
 * Программа курса: единая дорога тем → уроки.
 * Порядок тем задан источником — это и есть рекомендуемый путь подготовки.
 */
export class Curriculum {
    readonly topics: Topic[];
    readonly lessons: Lesson[];
    readonly examTasks: ExamTaskDto[];

    private readonly lessonIndex: Map<string, Lesson>;
    private readonly topicIndex: Map<string, Topic>;
    private readonly unlocks: Map<Topic, ExamTaskDto[]>;

    constructor(dto: CurriculumDto, examTasks: ExamTaskDto[] = []) {
        let seq = 0;
        this.topics = dto.topics.map((t, i) => {
            const topic = new Topic(t, i + 1, seq);
            seq += topic.lessons.length;
            return topic;
        });
        this.lessons = this.topics.flatMap((t) => t.lessons);

        this.lessonIndex = new Map(this.lessons.map((l) => [l.id, l]));
        this.topicIndex = new Map(this.topics.map((t) => [t.id, t]));

        // Задание ЕГЭ «открывается» после последней на дороге темы, которая к нему готовит
        this.examTasks = examTasks;
        this.unlocks = new Map();
        for (const task of examTasks) {
            const last = this.topics.findLast((t) => t.examTasks.includes(task.number));
            if (last) this.unlocks.set(last, [...(this.unlocks.get(last) ?? []), task]);
        }
    }

    /** Задания ЕГЭ, которые открываются после этой темы */
    unlockedAfter(topic: Topic): ExamTaskDto[] {
        return this.unlocks.get(topic) ?? [];
    }

    lesson(id: string): Lesson | undefined {
        return this.lessonIndex.get(id);
    }

    topic(id: string): Topic | undefined {
        return this.topicIndex.get(id);
    }

    /** Следующий урок по программе (или null, если этот последний) */
    lessonAfter(lesson: Lesson): Lesson | null {
        return this.lessons[lesson.seq + 1] ?? null;
    }
}
