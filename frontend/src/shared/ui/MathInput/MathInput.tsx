import katex from 'katex';
import 'katex/dist/katex.min.css';
import { ArrowLeft, ArrowRight, Delete, Keyboard } from 'lucide-react';
import { useMemo, useRef, useState, type JSX, type MouseEvent } from 'react';
import { cn, MathParseError, mathToTex, parseMath } from '../../lib';
import styles from './MathInput.module.css';
import type { MathInputMode, MathInputProps } from './MathInput.props';

/** Клавиша: вставка текста (back — на сколько символов вернуть курсор) или действие */
interface Key {
    label: string;
    insert?: string;
    back?: number;
    action?: 'left' | 'right' | 'del';
    kind?: 'fn' | 'op' | 'nav';
    title?: string;
}

const k = (label: string, insert = label, back = 0, kind?: Key['kind'], title?: string): Key => ({ label, insert, back, kind, title });
const fn = (name: string, title?: string): Key => k(name, `${name}()`, 1, 'fn', title);
const LEFT: Key = { label: '←', action: 'left', kind: 'nav', title: 'Курсор влево' };
const RIGHT: Key = { label: '→', action: 'right', kind: 'nav', title: 'Курсор вправо' };
const DEL: Key = { label: '⌫', action: 'del', kind: 'nav', title: 'Стереть' };

type TabId = '123' | 'abc' | 'fx';

const DIGITS: Key[] = [
    k('7'), k('8'), k('9'), k('÷', '/', 0, 'op', 'Деление или дробь'), k('(', '(', 0, 'op'), k(')', ')', 0, 'op'), DEL,
    k('4'), k('5'), k('6'), k('×', '*', 0, 'op', 'Умножение'), k('xⁿ', '^()', 1, 'op', 'Степень'), k('x²', '^2', 0, 'op', 'Квадрат'), k('√', '√()', 1, 'fn', 'Квадратный корень'),
    k('1'), k('2'), k('3'), k('−', '-', 0, 'op'), k('|x|', '||', 1, 'fn', 'Модуль'), k('π', 'π', 0, 'fn'), LEFT,
    k('0'), k(',', ','), k('+', '+', 0, 'op'), k('x'), k('y'), k('a'), RIGHT,
];

const NUMBER_DIGITS: Key[] = DIGITS.map((key) => (['x', 'y', 'a'].includes(key.label)
    ? { x: k('e', 'e', 0, 'fn', 'Число e'), y: k('n!', '!', 0, 'op', 'Факториал'), a: k('°', '·π/180', 0, 'op', 'Градусы → радианы') }[key.label] as Key
    : key));

const LETTERS: Key[] = [
    ...'abcdkmn'.split('').map((c) => k(c)),
    ...'pqrstuv'.split('').map((c) => k(c)),
    k('w'), k('x'), k('y'), k('z'), k('(', '(', 0, 'op'), k(')', ')', 0, 'op'), DEL,
    k('xⁿ', '^()', 1, 'op', 'Степень'), k('x²', '^2', 0, 'op'), k('×', '*', 0, 'op'), k('÷', '/', 0, 'op'), k('−', '-', 0, 'op'), LEFT, RIGHT,
];

const FUNCTIONS: Key[] = [
    fn('sin'), fn('cos'), fn('tg'), fn('ctg'), fn('ln', 'Натуральный логарифм'), fn('lg', 'Десятичный логарифм'), k('logₐ', 'log_()()', 3, 'fn', 'Логарифм по основанию: log_(основание)(число)'),
    fn('arcsin'), fn('arccos'), fn('arctg'), k('√', '√()', 1, 'fn'), k('∛', '^(1/3)', 0, 'fn', 'Кубический корень: x^(1/3)'), k('e', 'e', 0, 'fn'), k('π', 'π', 0, 'fn'),
    k('|x|', '||', 1, 'fn'), k('(', '(', 0, 'op'), k(')', ')', 0, 'op'), k('xⁿ', '^()', 1, 'op'), k('n!', '!', 0, 'op'), LEFT, RIGHT,
];

const TABS: Record<MathInputMode, { id: TabId; label: string; keys: Key[] }[]> = {
    number: [
        { id: '123', label: '123', keys: NUMBER_DIGITS },
        { id: 'fx', label: 'f(x)', keys: FUNCTIONS },
    ],
    expr: [
        { id: '123', label: '123', keys: DIGITS },
        { id: 'abc', label: 'abc', keys: LETTERS },
        { id: 'fx', label: 'f(x)', keys: FUNCTIONS },
    ],
};

const renderTex = (tex: string): string => katex.renderToString(tex, { throwOnError: false });


/** Поле для математического ответа: экранная клавиатура и предпросмотр формулы */
export const MathInput = ({
    value, onChange, mode = 'number', solved, disabled, className, placeholder, ...props
}: MathInputProps): JSX.Element => {
    const inputRef = useRef<HTMLInputElement>(null);
    const [open, setOpen] = useState(false);
    const [tab, setTab] = useState<TabId>('123');
    const tabs = TABS[mode];
    const keys = (tabs.find((t) => t.id === tab) ?? tabs[0]).keys;

    const preview = useMemo(() => {
        if (!value.trim()) return null;
        try {
            return { html: renderTex(mathToTex(parseMath(value))) };
        } catch (e) {
            return { error: e instanceof MathParseError ? e.message : 'Не получается разобрать запись' };
        }
    }, [value]);

    const setCaret = (pos: number) => {
        requestAnimationFrame(() => {
            const el = inputRef.current;
            if (!el) return;
            el.focus();
            el.setSelectionRange(pos, pos);
        });
    };

    const press = (key: Key) => {
        const el = inputRef.current;
        const start = el?.selectionStart ?? value.length;
        const end = el?.selectionEnd ?? value.length;
        if (key.action === 'left') return setCaret(Math.max(0, start - 1));
        if (key.action === 'right') return setCaret(Math.min(value.length, end + 1));
        if (key.action === 'del') {
            if (start !== end) {
                onChange(value.slice(0, start) + value.slice(end));
                return setCaret(start);
            }
            if (start === 0) return setCaret(0);
            // пустая пара скобок или модуля стирается целиком
            const pair = value.slice(start - 1, start + 1);
            const cut = pair === '()' || pair === '||' ? 1 : 0;
            onChange(value.slice(0, start - 1) + value.slice(end + cut));
            return setCaret(start - 1);
        }
        const text = key.insert ?? key.label;
        onChange(value.slice(0, start) + text + value.slice(end));
        setCaret(start + text.length - (key.back ?? 0));
    };

    // клавиши не забирают фокус у поля — курсор остаётся на месте
    const keepFocus = (e: MouseEvent) => e.preventDefault();

    return (
        <div className={cn(styles.wrap, className)}>
            <div className={cn(styles.field, { [styles.solved]: solved })}>
                <input
                    ref={inputRef}
                    type="text"
                    autoComplete="off"
                    autoCapitalize="off"
                    spellCheck={false}
                    // открытая экранная клавиатура заменяет системную на телефоне
                    inputMode={open ? 'none' : mode === 'number' ? 'decimal' : 'text'}
                    value={value}
                    onChange={(e) => onChange(e.target.value)}
                    disabled={disabled}
                    placeholder={placeholder}
                    {...props}
                />
                {!disabled && (
                    <button
                        type="button"
                        className={cn(styles.toggle, { [styles.toggleOn]: open })}
                        onMouseDown={keepFocus}
                        onClick={() => { setOpen(!open); inputRef.current?.focus(); }}
                        aria-pressed={open}
                        title={open ? 'Скрыть клавиатуру' : 'Математическая клавиатура'}
                    >
                        <Keyboard size={18} />
                    </button>
                )}
            </div>

            {/* строка предпросмотра есть всегда, пока открыта клавиатура: клавиши не прыгают при вводе */}
            {!disabled && (preview || open) && (
                preview?.html
                    ? <div className={styles.preview} aria-label="Как прочитан ответ" dangerouslySetInnerHTML={{ __html: preview.html }} />
                    : <div className={cn(styles.preview, styles.previewError)}>{preview?.error ?? 'Здесь появится формула'}</div>
            )}

            {open && !disabled && (
                <div className={styles.keyboard} onMouseDown={keepFocus}>
                    <div className={styles.tabs} role="tablist">
                        {tabs.map((t) => (
                            <button
                                key={t.id}
                                type="button"
                                role="tab"
                                aria-selected={tab === t.id}
                                className={cn(styles.tab, { [styles.tabOn]: tab === t.id })}
                                onClick={() => setTab(t.id)}
                            >
                                {t.label}
                            </button>
                        ))}
                    </div>
                    <div className={styles.keys}>
                        {keys.map((key, i) => (
                            <button
                                key={`${tab}-${i}`}
                                type="button"
                                title={key.title}
                                className={cn(styles.key, key.kind && styles[key.kind])}
                                onClick={() => press(key)}
                            >
                                {key.action === 'left' ? <ArrowLeft size={17} />
                                    : key.action === 'right' ? <ArrowRight size={17} />
                                        : key.action === 'del' ? <Delete size={17} />
                                            : key.label}
                            </button>
                        ))}
                    </div>
                </div>
            )}
        </div>
    );
};
