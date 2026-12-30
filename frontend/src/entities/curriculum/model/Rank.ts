import type { LearningProgress } from './LearningProgress';

export interface RankInfo {
    name: string;
    /** С какой доли пройденных уроков дороги даётся звание, % */
    from: number;
    /** Иконка lucide */
    icon: 'sprout' | 'book-open' | 'lightbulb' | 'brain' | 'zap' | 'crown' | 'trophy';
    color: string;
    text: string;
}

export const RANKS: readonly RankInfo[] = [
    { name: 'Новичок', from: 0, icon: 'sprout', color: '#2fa86a', text: 'Первые шаги по дороге' },
    { name: 'Ученик', from: 10, icon: 'book-open', color: '#1b9aaa', text: 'База уже под ногами' },
    { name: 'Умник', from: 25, icon: 'lightbulb', color: '#4b55f0', text: 'Фундамент 7–9 класса покорён' },
    { name: 'Знаток', from: 45, icon: 'brain', color: '#8a4fe8', text: 'Первая часть ЕГЭ — своя территория' },
    { name: 'Мастер', from: 65, icon: 'zap', color: '#e86a2c', text: 'Вторая часть больше не пугает' },
    { name: 'Гуру', from: 85, icon: 'crown', color: '#d49a00', text: 'Почти вся программа за плечами' },
    { name: 'Сотка', from: 100, icon: 'trophy', color: '#c9a227', text: 'Дорога пройдена целиком' },
];

/** Звание ученика по пройденной части дороги */
export class Rank {
    readonly index: number;
    readonly info: RankInfo;
    readonly next: RankInfo | null;
    /** Сколько уроков осталось до следующего звания */
    readonly lessonsToNext: number;
    /** Доля пути от текущего звания до следующего, 0–1 */
    readonly progress: number;

    constructor(progress: LearningProgress) {
        const total = progress.curriculum.lessons.length;
        const done = progress.completedCount;
        const need = (r: RankInfo) => Math.ceil((r.from / 100) * total);

        this.index = RANKS.reduce((acc, r, i) => (done >= need(r) ? i : acc), 0);
        this.info = RANKS[this.index];
        this.next = RANKS[this.index + 1] ?? null;
        this.lessonsToNext = this.next ? need(this.next) - done : 0;
        this.progress = this.next ? (done - need(this.info)) / (need(this.next) - need(this.info)) : 1;
    }
}
