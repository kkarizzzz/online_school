import { useEffect, useState } from 'react';

const SECOND = 1000;
const DAY = 24 * 60 * 60 * SECOND;

export type Countdown = { days: number; hours: number; minutes: number; seconds: number; totalDays: number };

const split = (target: Date, now: number): Countdown => {
    const left = Math.max(0, target.getTime() - now);
    return {
        days: Math.floor(left / DAY),
        hours: Math.floor(left / 3_600_000) % 24,
        minutes: Math.floor(left / 60_000) % 60,
        seconds: Math.floor(left / SECOND) % 60,
        totalDays: Math.ceil(left / DAY),
    };
};

/** Сколько осталось до даты. tick — как часто обновлять: секунда для таймера, минута для «N дней» */
export const useCountdown = (target: Date, tick = SECOND): Countdown => {
    const [now, setNow] = useState(() => Date.now());

    useEffect(() => {
        const id = setInterval(() => setNow(Date.now()), tick);
        return () => clearInterval(id);
    }, [tick]);

    return split(target, now);
};
