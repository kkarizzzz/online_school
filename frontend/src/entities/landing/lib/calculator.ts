import type { SubjectExam } from '../model/types';

/** Сколько баллов взято за каждый номер, если набирать primary баллов по «самому дешёвому» пути */
export const distribute = (subject: SubjectExam, primary: number): Map<number, number> => {
    const got = new Map<number, number>();
    let left = primary;
    for (const step of subject.order) {
        if (left <= 0) break;
        const take = Math.min(step.points, left);
        got.set(step.number, (got.get(step.number) ?? 0) + take);
        left -= take;
    }
    return got;
};

/** [1, 2, 3, 5, 7, 8] → «1–3, 5, 7–8» */
export const ranges = (nums: number[]): string => {
    const out: [number, number][] = [];
    for (const n of nums) {
        const last = out.at(-1);
        if (last && n === last[1] + 1) last[1] = n;
        else out.push([n, n]);
    }
    return out.map(([a, b]) => (a === b ? `${a}` : `${a}–${b}`)).join(', ');
};

/** Подсказка под калькулятором: какие номера решить без ошибок и какие — частично */
export const scoreHint = (subject: SubjectExam, primary: number, got: Map<number, number>): string => {
    if (primary === 0) return 'Ноль — это старт, а не приговор. Первые номера обычно закрываются за полтора месяца.';
    if (primary >= subject.maxScore) return 'Это все баллы экзамена — 100 тестовых. Мы в вас верим.';

    const full = subject.numbers.filter((n) => got.get(n.number) === n.maxScore).map((n) => n.number);
    const partial = subject.numbers.filter((n) => {
        const g = got.get(n.number) ?? 0;
        return g > 0 && g < n.maxScore;
    });

    let text = full.length ? `Без ошибок: № ${ranges(full)}` : 'Пока ни одного номера целиком';
    if (partial.length) {
        text += `; частично: ${partial.map((n) => `№ ${n.number} — ${got.get(n.number)} из ${n.maxScore}`).join(', ')}`;
    }
    return `${text}.`;
};

/** 1490 → «1 490» */
export const formatPrice = (value: number): string => value.toLocaleString('ru-RU').replace(/\s/g, ' ');
