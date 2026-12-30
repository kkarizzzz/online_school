import { ArrowUpRight, ChartNoAxesColumn, ChevronDown, Flame, History, ListChecks, Repeat, Shuffle, Target } from 'lucide-react';
import { useState, type JSX } from 'react';
import { cn, percent, plural } from '../../../../shared/lib';
import { MODE_ICONS } from '../../lib/modeIcons';
import { ReviewMode } from '../../model/ReviewMode';
import styles from './ReviewStart.module.css';
import type { ReviewStartProps } from './ReviewStart.props';

const accuracyTone = (p: number): string => (p >= 80 ? styles.ok : p >= 50 ? styles.warn : styles.bad);

const formatWhen = (ts: number): string => {
    const d = new Date(ts);
    const time = d.toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' });
    const dayStart = (x: Date) => new Date(x.getFullYear(), x.getMonth(), x.getDate()).getTime();
    const days = Math.round((dayStart(new Date()) - dayStart(d)) / 86400000);
    if (days === 0) return `Сегодня, ${time}`;
    if (days === 1) return `Вчера, ${time}`;
    return `${d.toLocaleDateString('ru-RU', { day: 'numeric', month: 'short' })}, ${time}`;
};

const RECENT_SHOWN = 5;


/** Стартовый экран: одна кнопка «Начать повторение» по всем пройденным темам и статистика; последние повторения — по кнопке */
export const ReviewStart = ({ history, onStart }: ReviewStartProps): JSX.Element => {
    const [recentOpen, setRecentOpen] = useState(false);
    const summary = history.summary();
    const last = history.recent(1)[0];

    return (
        <section className={styles.start}>
            <button type="button" className={styles.hero} onClick={onStart}>
                <span className={styles.glow} />
                <span className={styles.heroHead}>
                    <span className={styles.heroIcon}><Shuffle size={28} /></span>
                    <span className={styles.heroArrow}><ArrowUpRight size={24} /></span>
                </span>
                <span className={styles.heroBody}>
                    <span className={styles.heroTitle}>Начать повторение</span>
                    <span className={styles.heroDesc}>
                        Вопросы по всем темам, которые вы уже прошли: формулы, вычисления и задачи по чертежам вперемешку.
                    </span>
                </span>
                {last && (
                    <span className={styles.heroFoot}>В прошлый раз {percent(last.correct, last.answers)}% верных</span>
                )}
            </button>

            <section className={cn('glass', styles.history)} aria-labelledby="review-history-title">
                <h2 className={styles.historyTitle} id="review-history-title">Ваша статистика</h2>

                {!summary ? (
                    <div className={styles.historyEmpty}>
                        <ChartNoAxesColumn size={22} />
                        <p>Здесь появится статистика, когда вы ответите хотя бы на один вопрос.</p>
                    </div>
                ) : (
                    <>
                        <div className={styles.tiles}>
                            <Tile icon={<Repeat size={20} />} value={summary.sessions} label={plural(summary.sessions, 'повторение', 'повторения', 'повторений')} />
                            <Tile icon={<ListChecks size={20} />} value={summary.answers} label={plural(summary.answers, 'ответ', 'ответа', 'ответов')} />
                            <Tile icon={<Target size={20} />} value={`${summary.accuracy}%`} label="точность" />
                            <Tile icon={<Flame size={20} />} value={summary.bestStreak} label="лучшая серия" hot />
                        </div>

                        <button
                            type="button"
                            className={styles.recentToggle}
                            aria-expanded={recentOpen}
                            aria-controls="review-recent"
                            onClick={() => setRecentOpen((open) => !open)}
                        >
                            <History size={16} />
                            Последние повторения
                            <ChevronDown size={16} className={cn(styles.chevron, { [styles.chevronOpen]: recentOpen })} />
                        </button>

                        {recentOpen && (
                            <ul className={styles.recent} id="review-recent">
                                {history.recent(RECENT_SHOWN).map((s) => {
                                    const mode = ReviewMode.find(s.mode);
                                    const Icon = MODE_ICONS[s.mode];
                                    const p = percent(s.correct, s.answers);
                                    return (
                                        <li key={s.id} className={styles.recentRow}>
                                            <span className={styles.recentIcon}><Icon size={17} /></span>
                                            <span className={styles.recentText}>
                                                <span className={styles.recentMode}>{mode?.isMix ? 'Повторение' : mode?.label}</span>
                                                <span className={styles.recentWhen}>{formatWhen(s.started)}</span>
                                            </span>
                                            <span className={styles.recentCount}>{s.correct} из {s.answers}</span>
                                            <span className={cn(styles.pill, accuracyTone(p))}>{p}%</span>
                                        </li>
                                    );
                                })}
                            </ul>
                        )}
                    </>
                )}
            </section>
        </section>
    );
};


interface TileProps {
    icon: JSX.Element;
    value: number | string;
    label: string;
    hot?: boolean;
}

const Tile = ({ icon, value, label, hot }: TileProps): JSX.Element => (
    <div className={cn(styles.tile, { [styles.tileHot]: hot })}>
        {icon}
        <span className={styles.tileValue}>{value}</span>
        <span className={styles.tileLabel}>{label}</span>
    </div>
);
