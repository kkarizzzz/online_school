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

/** Дроби, записанные в тексте через косую черту: «2/3», смешанные «1 2/3». Рядом не должно быть цифр, запятых и
 *  других косых черт, чтобы не задеть десятичные дроби, даты и «км/ч» */
const PLAIN_FRACTION = /(?<![\d.,/])(?:(\d+)[^\S\n])?(\d+)\/(\d+)(?![\d.,/])/g;

/** Обычный текст: дроби → формулы KaTeX, остальное экранируется */
const renderText = (text: string): string => {
    let html = '';
    let last = 0;
    for (const m of text.matchAll(PLAIN_FRACTION)) {
        const [whole, int, num, den] = m;
        html += renderPlain(text.slice(last, m.index));
        html += renderTex(`${int ?? ''}\\dfrac{${num}}{${den}}`);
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
