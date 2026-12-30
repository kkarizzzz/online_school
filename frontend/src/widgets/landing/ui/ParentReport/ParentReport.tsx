import { ArrowRight } from 'lucide-react';
import type { JSX } from 'react';
import LogoIcon from '../../../../shared/assets/icons/logo.svg?react';
import { Button, Container, Reveal } from '../../../../shared/ui';
import s from '../landing.module.css';
import styles from './ParentReport.module.css';

/** Пример недельного отчёта родителю */
export const ParentReport = (): JSX.Element => (
    <section className={s.section} id="report">
        <Container className={styles.wrap}>
            <Reveal>
                <p className={s.eyebrow}>§ 02 · Отчёт за неделю</p>
                <div className={s.rule} />
                <h2 className={s.h2}>Пять минут<br />в <span className={s.accent}>воскресенье.</span></h2>
                <p className={`${s.lead} ${styles.lead}`}>
                    Раз в неделю приходит короткая сводка на почту или в Telegram: сколько занимался, что сдал, как
                    изменился балл и на что обратить внимание. Если что-то пошло не так — отчёт скажет об этом первым.
                </p>
            </Reveal>

            <Reveal as="article" delay={100} className={`${s.card} ${styles.report}`}>
                <div className={styles.top}>
                    <LogoIcon className={styles.logo} aria-hidden="true" />
                    <div><b>Из нуля в сотку</b><small>Отчёт за 29 сентября — 5 октября</small></div>
                </div>
                <div className={styles.body}>
                    <h4>Хорошая неделя: Алексей занимался 5 дней из 7</h4>
                    <div className={styles.kpis}>
                        <div><b>4 ч 20 м</b><span>в кабинете</span></div>
                        <div><b>6</b><span>уроков</span></div>
                        <div><b>2 / 2</b><span>ДЗ в срок</span></div>
                        <div><b>72</b><span>пробник</span> <em>+6</em></div>
                    </div>
                    <div className={styles.note}>
                        <b>Обратите внимание:</b> математика, номер 9 (производная) — 4 ошибки из 10; русский,
                        пунктуация — 3 из 8. Обе темы уже добавлены в быстрое повторение и в домашку на следующую неделю.
                    </div>
                    <Button as="a" href="#dashboard" variant="outline" size="s" radius={14} className={styles.btn}>
                        Открыть кабинет родителя<ArrowRight size={16} />
                    </Button>
                </div>
            </Reveal>
        </Container>
    </section>
);
