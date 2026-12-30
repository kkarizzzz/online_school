import katex from 'katex';
import 'katex/dist/katex.min.css';
import { useMemo, type JSX } from 'react';
import type { MathTextProps } from './MathText.props';

const escapeHtml = (s: string): string =>
    s.replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c] as string));

/** Безопасная разметка, которая встречается в текстах уроков: log<sub>2</sub>, x<sup>2</sup>, <b>не</b> */
const allowSimpleTags = (escaped: string): string =>
    escaped.replace(/&lt;(\/?)(sub|sup|b|i)&gt;/g, '<$1$2>');

const renderTex = (tex: string): string => katex.renderToString(tex, { throwOnError: false });

const renderPlain = (text: string): string => allowSimpleTags(escapeHtml(text)).replace(/\n/g, '<br>');

/** Часть дроби: число (2, 0,5), латинская буква или пара букв (a, Ac), π, корень (√2), с коэффициентом (5π, 2a)
 *  и степенью (aⁿ, x²), либо выражение в скобках без вложенных скобок: (a + b) */
const FRACTION_ATOM = String.raw`\([^()\n]{1,30}\)|[−-]?(?:√\d+|\d+(?:[.,]\d+)?(?:[a-zA-Zπ]{1,2})?|[a-zA-Zπ]{1,2})[²³ⁿ]?`;

/** Дроби, записанные в тексте через косую черту: «2/3», «a/b», «π/6», «(a + b)/2», смешанные «1 2/3».
 *  Рядом не должно быть букв, цифр и других косых черт — так не задеваются «км/ч», даты и десятичные дроби */
const PLAIN_FRACTION = new RegExp(
    String.raw`(?<![\p{L}\d/.,])(?:(\d+)[^\S\n])?(${FRACTION_ATOM})\/(${FRACTION_ATOM})(?![\p{L}\d/(]|[.,]\d)`,
    'gu',
);

/** Запись из текста → TeX: π, √, степени, десятичная запятая; внешние скобки у числителя и знаменателя не нужны */
const atomTex = (atom: string): string =>
    atom
        .replace(/^\((.*)\)$/, '$1')
        .replace(/−/g, '-')
        .replace(/√(\d+)/g, '\\sqrt{$1}')
        .replace(/π/g, '\\pi ')
        .replace(/²/g, '^2')
        .replace(/³/g, '^3')
        .replace(/ⁿ/g, '^n')
        .replace(/(\d),(\d)/g, '$1{,}$2');

/** Обычный текст: дроби → формулы KaTeX, остальное экранируется */
const renderText = (text: string): string => {
    let html = '';
    let last = 0;
    for (const m of text.matchAll(PLAIN_FRACTION)) {
        const [whole, int, num, den] = m;
        html += renderPlain(text.slice(last, m.index));
        // целая часть смешанного числа — только у дроби из чисел; иначе это просто число перед дробью
        const mixed = int !== undefined && /^\d+$/.test(num) && /^\d+$/.test(den);
        if (int !== undefined && !mixed) html += renderPlain(`${int} `);
        html += renderTex(`${mixed ? int : ''}\\dfrac{${atomTex(num)}}{${atomTex(den)}}`);
        last = m.index + whole.length;
    }
    return html + renderPlain(text.slice(last));
};

/** Строка с формулами в $...$ → HTML: текст экранируется (перевод строки → <br>, теги sub/sup/b/i остаются),
 *  формулы и дроби вида «1 2/3» рендерит KaTeX */
const renderInlineMath = (src: string): string =>
    src
        .split(/(\$[^$]+\$)/g)
        .map((part) => (part.length > 2 && part.startsWith('$') && part.endsWith('$')
            ? renderTex(part.slice(1, -1))
            : renderText(part)))
        .join('');


export const MathText = ({ text, ...props }: MathTextProps): JSX.Element => {
    const html = useMemo(() => renderInlineMath(text), [text]);

    return <span dangerouslySetInnerHTML={{ __html: html }} {...props} />;
};
