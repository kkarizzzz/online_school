import { useEffect, useRef, type CSSProperties, type HTMLAttributes, type JSX } from 'react';
import { cn } from '../../lib/cn';
import styles from './Reveal.module.css';

type RevealTag = 'div' | 'li' | 'article' | 'section' | 'figure' | 'aside' | 'ol' | 'ul';

type RevealProps = HTMLAttributes<HTMLElement> & {
    as?: RevealTag;
    /** Задержка появления, мс — чтобы карточки в ряду появлялись по очереди */
    delay?: number;
};

/** Блок, который плавно появляется, когда доходит до экрана. При prefers-reduced-motion — сразу */
export const Reveal = ({ as = 'div', delay = 0, className, style, children, ...props }: RevealProps): JSX.Element => {
    const ref = useRef<HTMLDivElement>(null);

    useEffect(() => {
        const el = ref.current;
        if (!el) return;
        if (!('IntersectionObserver' in window)) {
            el.classList.add(styles.visible);
            return;
        }
        const observer = new IntersectionObserver(([entry]) => {
            if (!entry.isIntersecting) return;
            el.classList.add(styles.visible);
            observer.disconnect();
        }, { threshold: 0.12 });
        observer.observe(el);
        return () => observer.disconnect();
    }, []);

    // Тег выбирается снаружи; для типов ref все они — HTMLElement, поэтому сводим к div
    const Tag = as as 'div';

    return (
        <Tag
            ref={ref}
            className={cn(styles.reveal, className)}
            style={{ ...style, '--reveal-delay': `${delay}ms` } as CSSProperties}
            {...props}
        >
            {children}
        </Tag>
    );
};
