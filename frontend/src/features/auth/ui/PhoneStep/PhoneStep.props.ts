import type { DetailedHTMLProps, HTMLAttributes, ReactNode } from "react";
import type { AuthMode, AuthValues } from "../../model/types";


export interface PhoneStepProps extends DetailedHTMLProps<HTMLAttributes<HTMLDivElement>, HTMLDivElement> {
    mode: AuthMode;
    onSuccess: (data: AuthValues) => void;
    /** Подпись под заголовком */
    subtitle?: ReactNode;
    /** Переключить вход ↔ регистрацию на месте (в окне). Без него — ссылки на /login и /register */
    onSwitchMode?: (mode: AuthMode) => void;
}