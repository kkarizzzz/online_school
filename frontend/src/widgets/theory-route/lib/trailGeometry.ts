import type { Curriculum, ExamTaskDto, Topic } from '../../../entities/curriculum';
import type { DrillNumber } from '../../../entities/drill';

/** Пункт тропы: старт, тема, веха задания ЕГЭ, отработка прототипов второй части или финиш */
export type Stop =
    | { kind: 'start' }
    | { kind: 'topic'; topic: Topic }
    | { kind: 'milestone'; task: ExamTaskDto; topic: Topic }
    | { kind: 'drill'; drill: DrillNumber }
    | { kind: 'finish' };

export interface PlacedStop {
    stop: Stop;
    /** Центр точки */
    x: number;
    y: number;
    /** Подпись слева от точки (при изгибе вправо) */
    captionLeft: boolean;
    captionMax: number;
}

export interface TrailGeometry {
    stops: PlacedStop[];
    height: number;
    narrow: boolean;
}

const HEIGHT: Record<Stop['kind'], number> = { start: 100, topic: 112, milestone: 92, drill: 104, finish: 100 };
const PAD = 24;
const NARROW = 620;
const CAPTION_GAP = 52;

/** После вехи номера второй части — его отработка прототипов */
export const buildStops = (curriculum: Curriculum, drills: DrillNumber[] = []): Stop[] => [
    { kind: 'start' },
    ...curriculum.topics.flatMap((topic): Stop[] => [
        { kind: 'topic', topic },
        ...curriculum.unlockedAfter(topic).flatMap((task): Stop[] => {
            const drill = drills.find((d) => d.number === task.number && d.prototypes.length > 0);
            return [{ kind: 'milestone', task, topic }, ...(drill ? [{ kind: 'drill', drill } as Stop] : [])];
        }),
    ]),
    { kind: 'finish' },
];

/** Раскладка тропы по ширине: синусоида по центру, на узком экране — у левого края */
export const layoutTrail = (stops: Stop[], width: number): TrailGeometry => {
    const narrow = width < NARROW;
    const amp = narrow ? 22 : Math.min(150, (width - 520) / 2 + 60);
    const axis = narrow ? 48 : width / 2;

    let y = PAD;
    const placed = stops.map((stop, i): PlacedStop => {
        const h = HEIGHT[stop.kind];
        const dx = Math.round(Math.sin(i * 0.8) * amp);
        const x = axis + dx;
        const captionLeft = !narrow && dx > 0;
        const captionMax = narrow ? width - x - CAPTION_GAP - 8 : Math.min(260, (captionLeft ? x : width - x) - CAPTION_GAP - 8);
        const p = { stop, x, y: y + h / 2, captionLeft, captionMax };
        y += h;
        return p;
    });

    return { stops: placed, height: y + PAD, narrow };
};

/** Плавная кривая через центры точек */
export const curvePath = (points: { x: number; y: number }[]): string =>
    points.map(({ x, y }, i) => {
        if (!i) return `M${x},${y}`;
        const prev = points[i - 1];
        const dy = (y - prev.y) / 2;
        return `C${prev.x},${prev.y + dy} ${x},${y - dy} ${x},${y}`;
    }).join(' ');
