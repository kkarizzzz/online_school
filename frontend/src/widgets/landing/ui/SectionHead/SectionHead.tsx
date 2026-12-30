import type { JSX, ReactNode } from 'react';
import { Reveal } from '../../../../shared/ui';
import s from '../landing.module.css';

type SectionHeadProps = {
    eyebrow: string;
    title: ReactNode;
    /** Справа от заголовка: подводка или кнопка */
    aside?: ReactNode;
    titleId?: string;
};

/** «§ 01 · Предметы», линия с точкой, крупный заголовок и подводка справа */
export const SectionHead = ({ eyebrow, title, aside, titleId }: SectionHeadProps): JSX.Element => (
    <Reveal className={s.head}>
        <div>
            <p className={s.eyebrow}>{eyebrow}</p>
            <div className={s.rule} />
            <h2 className={s.h2} id={titleId}>{title}</h2>
        </div>
        {typeof aside === 'string' ? <p className={s.lead}>{aside}</p> : aside}
    </Reveal>
);
