import type { HTMLAttributes } from 'react';

export interface WarmupCardProps extends HTMLAttributes<HTMLElement> {
    /** Сколько вопросов подгружать за раз */
    batch?: number;
}
