import { Check, PenLine } from 'lucide-react';
import { useState, type CSSProperties, type JSX } from 'react';
import { formatPrice, type Addon, type Tariff } from '../../../../entities/landing';
import { AuthTrigger } from '../../../../features/auth';
import { cn } from '../../../../shared/lib';
import { Container, Reveal } from '../../../../shared/ui';
import s from '../landing.module.css';
import { SectionHead } from '../SectionHead/SectionHead';
import styles from './PricingSection.module.css';

type Period = 'month' | 'year';

type PricingSectionProps = {
    tariffs: Tariff[];
    addon: Addon;
    yearDiscount: number;
    trialDays: number;
    eyebrow?: string;
};

/** Подписка за число предметов, скидка за оплату до экзамена, экспертная проверка — отдельно */
export const PricingSection = ({ tariffs, addon, yearDiscount, trialDays, eyebrow = '§ 06 · Тарифы' }: PricingSectionProps): JSX.Element => {
    const [period, setPeriod] = useState<Period>('month');

    return (
        <section className={s.section} id="pricing">
            <Container>
                <SectionHead
                    eyebrow={eyebrow}
                    title={<>Платите за предметы,<br />а не за <span className={s.accent}>«пакеты».</span></>}
                    aside={
                        <div className={styles.billing} role="radiogroup" aria-label="Период оплаты">
                            <button type="button" role="radio" aria-checked={period === 'month'} onClick={() => setPeriod('month')}>
                                Помесячно
                            </button>
                            <button type="button" role="radio" aria-checked={period === 'year'} onClick={() => setPeriod('year')}>
                                До экзамена <span className={`${s.chip} ${s.chipDone}`}>−{yearDiscount}%</span>
                            </button>
                        </div>
                    }
                />

                <div className={styles.tiers}>
                    {tariffs.map((t, i) => (
                        <Reveal as="article" key={t.id} delay={i * 80} className={cn(s.card, styles.tier, { [styles.featured]: t.featured })}>
                            {t.badge && <span className={styles.badge}>{t.badge}</span>}
                            <div>
                                <p className={styles.eyebrow}>{t.eyebrow}</p>
                                <h3 className={styles.name}>{t.name}</h3>
                            </div>
                            <div className={styles.price}>
                                <b>{formatPrice(period === 'month' ? t.priceMonth : t.priceYear)}</b>
                                <span>₽ / мес</span>
                                {t.oldPrice && <s>{formatPrice(t.oldPrice)}</s>}
                            </div>
                            <ul className={styles.features}>
                                {t.features.map((f) => <li key={f}><Check size={17} />{f}</li>)}
                            </ul>
                            <AuthTrigger
                                variant={t.featured ? 'primary' : 'outline'} size="m" radius={16}
                                arrow={t.featured ? 'right' : 'none'} className={styles.cta}
                            >
                                Начать с {trialDays} дней бесплатно
                            </AuthTrigger>
                        </Reveal>
                    ))}
                </div>

                <Reveal className={`${s.card} ${styles.addon}`}>
                    <span className={s.toolIcon} style={{ '--c': 'var(--b2)' } as CSSProperties}><PenLine size={22} /></span>
                    <div>
                        <h4>{addon.title}</h4>
                        <p>
                            {addon.text} <b>{formatPrice(addon.priceOne)} ₽</b> за работу или <b>{formatPrice(addon.pricePack)} ₽</b> за
                            пакет из {addon.packSize}.
                        </p>
                    </div>
                </Reveal>
                <p className={s.finePrint}>«До экзамена» — оплата сразу до июня со скидкой. Каждый тариф начинается с {trialDays} бесплатных дней.</p>
            </Container>
        </section>
    );
};
