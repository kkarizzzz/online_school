import type { JSX } from 'react';
import { cn } from '../../../../shared/lib';
import styles from './QuestionFigure.module.css';

interface QuestionFigureProps {
    src: string;
    className?: string;
}

/** Чертёж к вопросу: чёрные линии на прозрачном фоне, в тёмной теме инвертируется */
export const QuestionFigure = ({ src, className }: QuestionFigureProps): JSX.Element => (
    <img className={cn(styles.figure, className)} src={src} alt="Чертёж к вопросу" loading="lazy" />
);
