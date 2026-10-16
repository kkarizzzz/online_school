import {
    evaluateMath, mathEquivalent, mathIsExpanded, mathIsFactored, mathSize, mathVariables, tryParseMath, type MathNode,
} from '../../../shared/lib';
import type { InputItemDto } from '../../../entities/lesson';

export interface MathCheck {
    ok: boolean;
    /** Ввод не удалось понять — это не ошибка ученика, попытка не засчитывается */
    error?: string;
}

/**
 * На сколько узлов ответ может быть длиннее самого длинного из равносильных эталонов.
 * Другие допустимые формы (2(a + b) и 2a + 2b) автор перечисляет в answer.
 */
const SIMPLER_SLACK = 1;

const EMPTY: MathCheck = { ok: false, error: 'Введите ответ.' };
const UNREADABLE: MathCheck = { ok: false, error: 'Не получается прочитать запись — проверьте скобки и знаки.' };

/** Проверка ответа ученика: число (в том числе 2√2, π/3, log_2 5) или выражение с буквами */
export class MathAnswer {
    static matchesNumber(raw: string, accepted: string[]): MathCheck {
        if (!raw.trim()) return EMPTY;
        const node = tryParseMath(raw);
        if (!node) return UNREADABLE;
        if (mathVariables(node).size) {
            return { ok: false, error: 'Ответ должен быть числом: например 2, 1,5, 3/2 или 2√2.' };
        }
        const value = evaluateMath(node);
        if (!Number.isFinite(value)) return { ok: false, error: 'У этого выражения нет значения — проверьте запись.' };
        return { ok: accepted.some((a) => MathAnswer.same(node, a)) };
    }

    /**
     * Равносильная запись засчитывается, но если она заметно длиннее эталона
     * (например, переписано само условие «упростите …»), просим упростить до конца.
     * form требует вид ответа: раскрытые скобки или произведение множителей.
     */
    static matchesExpression(raw: string, accepted: string[], form?: InputItemDto['form']): MathCheck {
        if (!raw.trim()) return EMPTY;
        const node = tryParseMath(raw);
        if (!node) return UNREADABLE;
        const matches = accepted
            .map((a) => tryParseMath(a))
            .filter((expected): expected is MathNode => !!expected && mathEquivalent(node, expected));
        if (!matches.length) return { ok: false };
        if (form === 'expanded' && !mathIsExpanded(node)) {
            return { ok: false, error: 'Значение верное, но скобки ещё не раскрыты.' };
        }
        if (form === 'factored' && !mathIsFactored(node)) {
            return { ok: false, error: 'Значение верное, но выражение нужно записать произведением множителей.' };
        }
        if (mathSize(node) > Math.max(...matches.map(mathSize)) + SIMPLER_SLACK) {
            return { ok: false, error: 'Запись верная, но не упрощена до конца — раскройте скобки и приведите подобные.' };
        }
        return { ok: true };
    }

    private static same(node: MathNode, answer: string): boolean {
        const expected = tryParseMath(answer);
        return !!expected && mathEquivalent(node, expected);
    }
}
