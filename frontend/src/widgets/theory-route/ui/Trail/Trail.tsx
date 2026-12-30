import { Check, Crosshair, Flag, Footprints, Lock, Play, Trophy } from 'lucide-react';
import { useEffect, useLayoutEffect, useMemo, useRef, useState, type CSSProperties, type JSX } from 'react';
import { isMastered } from '../../../../entities/drill';
import { cn } from '../../../../shared/lib';
import { buildStops, curvePath, layoutTrail, type PlacedStop } from '../../lib/trailGeometry';
import styles from './Trail.module.css';
import type { TrailProps } from './Trail.props';


/** Тропа подготовки: темы извилистой дорогой, между ними — вехи заданий ЕГЭ */
export const Trail = ({ progress, drills, selected, selectedDrill, onSelect, onSelectDrill }: TrailProps): JSX.Element => {
    const ref = useRef<HTMLDivElement>(null);
    const [width, setWidth] = useState(0);
    const scrolled = useRef(false);

    const { curriculum, nextLesson } = progress;
    const current = nextLesson?.topic ?? null;
    const stops = useMemo(() => buildStops(curriculum, drills), [curriculum, drills]);
    const geo = useMemo(() => layoutTrail(stops, width), [stops, width]);

    // Ширина сразу при монтировании, дальше — по ResizeObserver
    useLayoutEffect(() => {
        const el = ref.current;
        if (!el) return;
        setWidth(el.clientWidth);
        const ro = new ResizeObserver(([entry]) => setWidth(Math.round(entry.contentRect.width)));
        ro.observe(el);
        return () => ro.disconnect();
    }, []);

    // Один раз после первой раскладки показываем, где ученик сейчас
    useEffect(() => {
        if (!width || scrolled.current || !current) return;
        scrolled.current = true;
        document.getElementById(`topic-${current.id}`)?.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }, [width, current]);

    const curIdx = geo.stops.findIndex((p) => p.stop.kind === 'topic' && p.stop.topic === current);
    const road = curvePath(geo.stops);
    const done = curvePath(geo.stops.slice(0, (curIdx >= 0 ? curIdx : geo.stops.length - 1) + 1));

    const renderStop = (p: PlacedStop, i: number) => {
        const pos = { '--x': `${p.x}px`, '--y': `${p.y}px`, '--cap': `${p.captionMax}px` } as CSSProperties;
        const capCls = cn(styles.cap, { [styles.capLeft]: p.captionLeft });
        const { stop } = p;

        if (stop.kind === 'start' || stop.kind === 'finish') {
            const isStart = stop.kind === 'start';
            return (
                <div key={i} className={styles.stop} style={pos}>
                    <span className={cn(styles.node, styles.flag, { [styles.done]: isStart || progress.isFinished })}>
                        {isStart ? <Footprints size={26} /> : <Trophy size={26} />}
                    </span>
                    <div className={capCls}>
                        <b>{isStart ? 'Старт' : 'Финиш'}</b>
                        <span>{isStart ? 'Обыкновенные дроби — с них всё начинается' : 'Вся программа ЕГЭ — дальше варианты'}</span>
                    </div>
                </div>
            );
        }

        if (stop.kind === 'drill') {
            const { drill } = stop;
            const mastered = drill.prototypes.filter(isMastered).length;
            const total = drill.prototypes.length;
            const started = drill.prototypes.some((p) => p.attempts > 0);
            const state = mastered === total ? styles.done : started ? styles.drillStarted : '';
            return (
                <div key={i} className={styles.stop} style={pos}>
                    <button
                        type="button"
                        className={cn(styles.node, styles.drill, state, { [styles.selected]: selectedDrill === drill.number })}
                        style={{ '--p': `${(mastered / total) * 100}%` } as CSSProperties}
                        onClick={() => onSelectDrill?.(drill.number)}
                        aria-label={`Отработка прототипов №${drill.number}`}
                    >
                        {mastered === total ? <Check size={24} /> : <Crosshair size={24} />}
                    </button>
                    <div className={capCls}>
                        <b>Отработка №{drill.number}</b>
                        <span>Прототипы: освоено {mastered} из {total}</span>
                    </div>
                </div>
            );
        }

        if (stop.kind === 'milestone') {
            const open = progress.statusOf(stop.topic) === 'done';
            return (
                <div key={i} className={cn(styles.stop, { [styles.msOpen]: open })} style={pos}>
                    <span className={cn(styles.node, styles.milestone)}>{open ? <Flag size={22} /> : <Lock size={22} />}</span>
                    <div className={capCls}>
                        <b>{open ? 'Открыто' : 'Откроется'} задание №{stop.task.number}</b>
                        <span>{stop.task.title}</span>
                    </div>
                </div>
            );
        }

        const { topic } = stop;
        const status = progress.statusOf(topic);
        const doneCount = progress.doneIn(topic);
        const total = topic.lessons.length;
        const isCurrent = topic === current;
        return (
            <div key={i} className={styles.stop} style={pos}>
                <button
                    type="button"
                    id={`topic-${topic.id}`}
                    className={cn(styles.node, styles[status], { [styles.current]: isCurrent, [styles.selected]: topic === selected && !isCurrent })}
                    style={{ '--p': `${(doneCount / total) * 100}%` } as CSSProperties}
                    onClick={() => onSelect(topic)}
                    aria-label={`Тема ${topic.order}: ${topic.name}`}
                >
                    {status === 'done' ? <Check size={28} /> : isCurrent ? <Play size={34} className={styles.play} /> : topic.order}
                    {isCurrent && <span className={styles.here}>Вы здесь</span>}
                </button>
                <div className={cn(capCls, { [styles.capWide]: isCurrent })}>
                    <b>{topic.name}</b>
                    <span>
                        Тема {topic.order} &middot; {doneCount}/{total} уроков{topic.examTasks.map((n) => ` · №${n}`).join('')}
                    </span>
                </div>
            </div>
        );
    };

    return (
        <div ref={ref} className={cn(styles.trail, { [styles.narrow]: geo.narrow })} style={{ height: geo.height }}>
            {width > 0 && (
                <>
                    <svg className={styles.svg} viewBox={`0 0 ${width} ${geo.height}`} aria-hidden="true">
                        <path className={styles.road} d={road} />
                        <path className={styles.roadDone} d={done} />
                        <path className={styles.roadLine} d={road} />
                    </svg>
                    {geo.stops.map(renderStop)}
                </>
            )}
        </div>
    );
};
