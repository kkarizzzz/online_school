import type { InputHTMLAttributes } from 'react';

/** Что вводит ученик: число (можно с корнями, π, log) или выражение с буквами */
export type MathInputMode = 'number' | 'expr';

export interface MathInputProps extends Omit<InputHTMLAttributes<HTMLInputElement>, 'value' | 'onChange'> {
    value: string;
    onChange: (value: string) => void;
    mode?: MathInputMode;
    /** Поле подсвечено как верный ответ */
    solved?: boolean;
}
