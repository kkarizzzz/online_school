// Тексты уроков -> HTML: копия логики frontend/src/shared/ui/MathText/MathText.tsx,
// чтобы вопросы выглядели как на сайте (дроби «2/3» через KaTeX, теги sub/sup/b/i, формулы в $...$).

(() => {
    const escapeHtml = (s) => s.replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    const allowSimpleTags = (escaped) => escaped.replace(/&lt;(\/?)(sub|sup|b|i)&gt;/g, '<$1$2>');
    const renderTex = (tex) => katex.renderToString(tex, { throwOnError: false });
    const renderPlain = (text) => allowSimpleTags(escapeHtml(text)).replace(/\n/g, '<br>');

    const FRACTION_ATOM = String.raw`\([^()\n]{1,30}\)|[−-]?(?:√\d+|\d+(?:[.,]\d+)?(?:[a-zA-Zπ]{1,2})?|[a-zA-Zπ]{1,2})[²³ⁿ]?`;
    const PLAIN_FRACTION = new RegExp(
        String.raw`(?<![\p{L}\d/.,])(?:(\d+)[^\S\n])?(${FRACTION_ATOM})\/(${FRACTION_ATOM})(?![\p{L}\d/(]|[.,]\d)`,
        'gu',
    );

    const atomTex = (atom) => atom
        .replace(/^\((.*)\)$/, '$1')
        .replace(/−/g, '-')
        .replace(/√(\d+)/g, '\\sqrt{$1}')
        .replace(/π/g, '\\pi ')
        .replace(/²/g, '^2')
        .replace(/³/g, '^3')
        .replace(/ⁿ/g, '^n')
        .replace(/(\d),(\d)/g, '$1{,}$2');

    const renderText = (text) => {
        let html = '';
        let last = 0;
        for (const m of text.matchAll(PLAIN_FRACTION)) {
            const [whole, int, num, den] = m;
            html += renderPlain(text.slice(last, m.index));
            const mixed = int !== undefined && /^\d+$/.test(num) && /^\d+$/.test(den);
            if (int !== undefined && !mixed) html += renderPlain(`${int} `);
            html += renderTex(`${mixed ? int : ''}\\dfrac{${atomTex(num)}}{${atomTex(den)}}`);
            last = m.index + whole.length;
        }
        return html + renderPlain(text.slice(last));
    };

    window.mathText = (src) => (src || '')
        .split(/(\$[^$]+\$)/g)
        .map((part) => (part.length > 2 && part.startsWith('$') && part.endsWith('$')
            ? renderTex(part.slice(1, -1))
            : renderText(part)))
        .join('');
})();
