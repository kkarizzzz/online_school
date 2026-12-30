import type { ReviewQuestion } from '../../../entities/review-question';

export type ReviewModeId = 'warmup' | 'theory' | 'calc' | 'mix';

/** Режим повторения: какие вопросы попадают в ленту */
export class ReviewMode {
    readonly id: ReviewModeId;
    readonly label: string;
    readonly description: string;

    private constructor(id: ReviewModeId, label: string, description: string) {
        this.id = id;
        this.label = label;
        this.description = description;
    }

    static readonly all: readonly ReviewMode[] = [
        new ReviewMode('warmup', 'Разминка', 'Лёгкие вопросы в одно действие: решаются в уме и освежают старые темы.'),
        new ReviewMode('theory', 'Теория', 'Формулы, определения и свойства — проверить, что база в голове.'),
        new ReviewMode('calc', 'Вычисления', 'Задачи на счёт в несколько действий: уравнения, проценты, корни, производные.'),
        new ReviewMode('mix', 'Микс', 'Все вопросы вперемешку: разминка, теория и вычисления по всем темам.'),
    ];

    /** Повторение со стартового экрана: все вопросы вперемешку */
    static get mix(): ReviewMode {
        return ReviewMode.all.find((m) => m.isMix) as ReviewMode;
    }

    static find(id: string | null): ReviewMode | null {
        return ReviewMode.all.find((m) => m.id === id) ?? null;
    }

    /** «Микс» — главный режим, выделяется на старте */
    get isMix(): boolean {
        return this.id === 'mix';
    }

    /** Разминка — только лёгкие вопросы, теория и вычисления — только вопросы из уроков, микс — все */
    includes(question: ReviewQuestion): boolean {
        if (this.isMix) return true;
        if (this.id === 'warmup') return Boolean(question.easy);
        return !question.easy && question.kind === this.id;
    }

    poolOf(questions: ReviewQuestion[]): ReviewQuestion[] {
        return questions.filter((q) => this.includes(q));
    }
}
