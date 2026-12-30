import type { DetailedHTMLProps, HTMLAttributes } from "react";
import type { Role } from "../../../../entities/user";
import type { AuthMode } from "../../model/types";


export interface CodeStepProps extends DetailedHTMLProps<HTMLAttributes<HTMLDivElement>, HTMLDivElement> {
    mode: AuthMode;
    phoneNumber: string;
    firstName?: string;
    role?: Role;
    onChangeNumber: () => void;
    /** Куда перейти после входа, по умолчанию — профиль */
    redirectTo?: string;
    /** Вызывается после входа, перед переходом (например, закрыть окно) */
    onDone?: () => void;
}