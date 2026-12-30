import type { JSX } from 'react';
import { AuthTrigger } from '../../../../features/auth';
import { Container, Marquee } from '../../../../shared/ui';
import s from '../landing.module.css';
import styles from './TrialCta.module.css';

const WORDS = ['7 ДНЕЙ БЕСПЛАТНО', 'БЕЗ КАРТЫ', 'МАТЕМАТИКА · РУССКИЙ · ИНФОРМАТИКА · ФИЗИКА', 'СТАРТ В ЛЮБОЙ МОМЕНТ'];

/** Призыв перед подвалом на всех публичных страницах */
export const TrialCta = ({ trialDays = 7 }: { trialDays?: number }): JSX.Element => (
    <section className={styles.trial} id="trial">
        <Container className={styles.content}>
            <p className={`${s.eyebrow} ${styles.eyebrow}`}>Пробная неделя</p>
            <h2>{trialDays} дней<br />бесплатно<span className={styles.dot}>.</span></h2>
            <p className={styles.text}>
                Полный доступ ко всем четырём предметам: математика, русский, информатика, физика. Входной тест, уроки,
                домашка, нарешка и пробник на время. Без карты и автосписаний — продолжать или нет, решите по результату.
            </p>
            <AuthTrigger size="xl" radius={18} arrow="right">Начать бесплатную неделю</AuthTrigger>
            <p className={styles.phone}>
                Или позвони <a href="tel:+78000000000">8 (800) 000-00-00</a> — подберём программу
            </p>
        </Container>
        <Marquee items={WORDS} separator="✦" speed={50} className={styles.marquee} textClassName={styles.marqueeText} />
    </section>
);
