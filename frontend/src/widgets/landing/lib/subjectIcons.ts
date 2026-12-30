import { Atom, BookOpen, Sigma, Terminal, type LucideIcon } from 'lucide-react';
import type { SubjectId } from '../../../entities/landing';

/** Иконка и цвет ветки для предмета — как в SUBJECTS кабинета */
export const SUBJECT_LOOK: Record<SubjectId, { icon: LucideIcon; color: string }> = {
    math: { icon: Sigma, color: 'var(--b1)' },
    russian: { icon: BookOpen, color: 'var(--b2)' },
    informatics: { icon: Terminal, color: 'var(--b3)' },
    physics: { icon: Atom, color: 'var(--b4)' },
};
