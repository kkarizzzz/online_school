// Тексты вопросов -> HTML. Формулы в $...$ рендерит KaTeX, как на сайте. Кроме того, математика, набранная обычным
// текстом, превращается в формулы: корни √(x² − 9), ⁵√32, дроби (a + b)/2, степени 32^(3/5), логарифмы и тригонометрия,
// системы { x + y = 5; x − y = 1 }, векторы AB⃗. Выражение с буквами (√(x + 6) = x) выводится формулой целиком, чтобы
// буквы в нём были одинаковыми. Числа и вычисления без букв остаются обычным текстом.
// Всё, что разобрать нельзя (км/ч, обычные слова), остаётся текстом.

(() => {
    const escapeHtml = (s) => s.replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    const allowSimpleTags = (escaped) => escaped.replace(/&lt;(\/?)(sub|sup|b|i)&gt;/g, '<$1$2>');
    const renderPlain = (text) => allowSimpleTags(escapeHtml(text)).replace(/\n/g, '<br>');
    // короткая формула помечена \u0001…\u0002: знак препинания после неё не должен уходить на новую строку
    const renderTex = (tex) => {
        const html = katex.renderToString(tex, { throwOnError: false });
        return tex.length < 40 ? `\u0001${html}\u0002` : html;
    };

    const SUP = Object.fromEntries([...'⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻ⁿˣ'].map((c, i) => [c, '0123456789+-nx'[i]]));
    const SUB = Object.fromEntries([...'₀₁₂₃₄₅₆₇₈₉₊₋ₙₐₓ'].map((c, i) => [c, '0123456789+-nax'[i]]));
    const GREEK = {
        α: '\\alpha', β: '\\beta', γ: '\\gamma', δ: '\\delta', ε: '\\varepsilon', λ: '\\lambda', μ: '\\mu', ξ: '\\xi',
        π: '\\pi', ρ: '\\rho', σ: '\\sigma', τ: '\\tau', φ: '\\varphi', ϕ: '\\varphi', ψ: '\\psi', ω: '\\omega', θ: '\\theta', η: '\\eta', ν: '\\nu',
        Δ: '\\Delta', Σ: '\\Sigma', Ω: '\\Omega', '∞': '\\infty',
    };
    const OPS = {
        '+': '+', '−': '-', '-': '-', '–': '-', '·': '\\cdot ', '⋅': '\\cdot ', '×': '\\times ', ':': '\\mathbin{:}', '=': '=', '<': '\\lt ', '>': '\\gt ',
        '≤': '\\le ', '≥': '\\ge ', '≠': '\\ne ', '≈': '\\approx ', '±': '\\pm ', '∓': '\\mp ', ',': ',\\ ', ';': ';\\ ', '…': '\\ldots ', '∈': '\\in ',
        '∪': '\\cup ', '∩': '\\cap ', '→': '\\to ', '⊥': '\\perp ', '∥': '\\parallel ', '⋮': '\\mathrel{\\vdots}',
    };
    const FUNCS = {
        arcsin: '\\arcsin', arccos: '\\arccos', arcctg: '\\operatorname{arcctg}', arctg: '\\operatorname{arctg}', sin: '\\sin', cos: '\\cos',
        ctg: '\\operatorname{ctg}', tg: '\\operatorname{tg}', log: '\\log', lg: '\\lg', ln: '\\ln', mod: '\\operatorname{mod}',
    };
    const FUNC_RE = /(?:arcsin|arccos|arcctg|arctg|sin|cos|ctg|tg|log|lg|ln|mod)(?![a-z])/y;
    // 1 000 000 | 3,14 | 0,(7) | 25
    const NUMBER_RE = /\d{1,3}(?: \d{3})+(?!\d)|\d+[.,]\d*\(\d+\)|\d+(?:[.,]\d+)?/y;
    const MIXED_RE = / (\d+)\/(\d+)(?![\p{L}\d/^(²³]|[.,]\d)/uy;
    const VULGAR = { '½': [1, 2], '⅓': [1, 3], '⅔': [2, 3], '¼': [1, 4], '¾': [3, 4] };
    const CLOSE = { '(': ')', '[': ']', '{': '}' };

    /** Разбор с места pos. Каждый метод возвращает { tex, … } или null и тогда не сдвигает pos.
     *  rich — внутри встретились корень, дробь или степень, то есть обычным текстом это не показать */
    class Parser {
        constructor(s, script = false) { this.s = s; this.pos = 0; this.rich = false; this.script = script; }

        match(re) {
            re.lastIndex = this.pos;
            const m = re.exec(this.s);
            if (m) this.pos += m[0].length;
            return m;
        }

        attempt(fn) {
            const { pos, rich } = this;
            const r = fn();
            if (r === null) { this.pos = pos; this.rich = rich; }
            return r;
        }

        frac(a, b) {
            this.rich = true;
            return `${this.script ? '\\tfrac' : '\\dfrac'}{${a}}{${b}}`;
        }

        /** Текст внутри скобок, тегов и показателей: целиком математика или null */
        inner(text, script = this.script) {
            const p = new Parser(text, script);
            const tex = p.expression();
            if (tex === null) return null;
            this.rich ||= p.rich;
            return tex;
        }

        expression() {
            let tex = '';
            while (this.pos < this.s.length) {
                const c = this.s[this.pos];
                if (/\s/.test(c)) { this.pos++; continue; }
                const t = this.term();
                if (t) { tex += (tex && /[\w}]$/.test(tex) ? '\\,' : '') + t.tex; continue; }
                if (c in OPS && !this.s.startsWith('<s', this.pos) && !this.s.startsWith('</', this.pos)) { tex += OPS[c]; this.pos++; continue; }
                return null;
            }
            return tex.trim() ? tex : null;
        }

        /** Группа в скобках: { tex — со скобками, bare — без них } */
        group() {
            const open = this.s[this.pos];
            if (!CLOSE[open]) return null;
            const gap = this.interval() || this.system();
            if (gap) return gap;
            let depth = 0;
            for (let i = this.pos; i < this.s.length; i++) {
                if (this.s[i] === open) depth++;
                else if (this.s[i] === CLOSE[open] && --depth === 0) {
                    const bare = this.inner(this.s.slice(this.pos + 1, i));
                    if (bare === null) return null;
                    this.pos = i + 1;
                    return { tex: open === '{' ? `\\left\\{${bare}\\right\\}` : `\\left${open}${bare}\\right${CLOSE[open]}`, bare: open === '{' ? undefined : bare };
                }
            }
            return null;
        }

        /** Промежуток с разными скобками: (0; 5], [0; 2π) */
        interval() {
            return this.attempt(() => {
                const m = this.match(/([([])([^()[\]{};]+;[^()[\]{};]+)([)\]])/y);
                if (!m || CLOSE[m[1]] === m[3]) return null;
                const t = this.inner(m[2]);
                return t && { tex: `\\left${m[1]}${t}\\right${m[3]}` };
            });
        }

        /** Система: { x + y = 5; x − y = 1 } — уравнения одно под другим с фигурной скобкой */
        system() {
            return this.attempt(() => {
                const m = this.match(/\{([^{}]*[=<>≤≥][^{}]*)\}/y);
                if (!m) return null;
                const rows = [''];
                let depth = 0;
                for (const c of m[1]) {
                    if ('(['.includes(c)) depth++;
                    if (')]'.includes(c)) depth--;
                    if (c === ';' && !depth) rows.push('');
                    else rows[rows.length - 1] += c;
                }
                const tex = rows.map((x) => this.inner(x.trim()));
                if (tex.includes(null)) return null;
                this.rich = true;
                return { tex: `\\begin{cases}${tex.join('\\\\[2pt]')}\\end{cases}` };
            });
        }

        /** То, что стоит после √, ^ или _: скобки там только группируют */
        operand(script) {
            const was = this.script;
            this.script = script;
            const r = this.attempt(() => {
                const g = this.group();
                if (g) return g.bare;
                const sign = script ? this.match(/[−-]/y) : null;
                const p = this.root() || this.number() || this.letters(1) || this.abs();
                return p ? (sign ? '-' : '') + p.tex : null;
            });
            this.script = was;
            return r;
        }

        root() {
            return this.attempt(() => {
                const m = this.match(/([²³⁴⁵⁶⁷⁸⁹ⁿ]?)√|[∛∜]/y);
                if (!m) return null;
                const index = m[0] === '∛' ? '3' : m[0] === '∜' ? '4' : SUP[m[1]] || '';
                this.match(/ /y);
                // под корнем без скобок — одно число, буква или вложенный корень со степенью: √x³ не пишут, пишут √(x³)
                const arg = this.operand(this.script);
                if (arg === null) return null;
                this.rich = true;
                return { tex: `\\sqrt${index ? `[${index}]` : ''}{${arg}}` };
            });
        }

        number() {
            const c = this.s[this.pos];
            if (VULGAR[c]) { this.pos++; return { tex: this.frac(...VULGAR[c]), kind: 'number' }; }
            if (this.match(/0⃗/y)) { this.rich = true; return { tex: '\\overrightarrow{0}', kind: 'letters' }; }
            const m = this.match(NUMBER_RE);
            if (!m) return null;
            return { tex: m[0].replace(/,/g, '{,}').replace(/ /g, '\\,'), kind: 'number', plain: /^\d+$/.test(m[0]) };
        }

        /** «?» на месте числителя: 3 + ?/(x + 1) */
        unknown() { return this.match(/\?(?=\/)/y) ? { tex: '?', kind: 'number' } : null; }

        letters(max = Infinity) {
            const v = this.match(/([A-Z])(₁?)([A-Z])(₁?)⃗/y);
            if (v) { this.rich = true; return { tex: `\\overrightarrow{${v[1]}${v[2] && '_1'}${v[3]}${v[4] && '_1'}}`, kind: 'letters' }; }
            let tex = '';
            let n = 0;
            for (; n < max; n++) {
                const c = this.s[this.pos];
                if (!c || !(/[a-zA-Z]/.test(c) || GREEK[c])) break;
                FUNC_RE.lastIndex = this.pos;
                if (FUNC_RE.test(this.s)) break;
                this.rich = true;  // x, y, a, π — везде одинаковые
                tex += GREEK[c] ? `${GREEK[c]} ` : c;
                this.pos++;
                if (/[₀-₎ₐₓₙ′⃗²³⁰¹⁴-⁹⁻ⁿˣ^_<]/.test(this.s[this.pos] || '')) { n++; break; }
            }
            if (!n) return null;
            if (this.match(/⃗/y)) tex = `\\overrightarrow{${tex}}`;
            return { tex, kind: 'letters' };
        }

        /** Индексы, степени, градусы, штрихи, факториал */
        postfix(tex) {
            for (let m; ;) {
                if ((m = this.match(/[⁰¹²³⁴-⁹⁺⁻ⁿˣ]+(?!√)/y))) {
                    this.rich = true;
                    tex = `${tex}^{${[...m[0]].map((c) => SUP[c]).join('')}}`;
                }
                else if ((m = this.match(/([₀-₉]+)\/([₀-₉]+)/y))) {  // log₁/₇
                    const [a, b] = [m[1], m[2]].map((x) => [...x].map((c) => SUB[c]).join(''));
                    this.rich = true;
                    tex += `_{\\tfrac{${a}}{${b}}}`;
                } else if ((m = this.match(/_([\p{Script=Cyrillic}]+)/uy))) {  // v_ср
                    this.rich = true;
                    tex += `_{\\text{${m[1]}}}`;
                } else if ((m = this.match(/([₀-₉]+),([₀-₉]+)/y))) {  // log₀,₅
                    tex += `_{${[m[1], m[2]].map((x) => [...x].map((c) => SUB[c]).join('')).join('{,}')}}`;
                } else if ((m = this.match(/[₀-₉₊₋ₙₐₓ]+/y))) tex += `_{${[...m[0]].map((c) => SUB[c]).join('')}}`;
                else if ((m = this.match(/<(sup|sub)>(.*?)<\/\1>(?!<\/)/y)) || (m = this.match(/<(sup|sub)>(.*)<\/\1>/y))) {
                    const t = this.inner(m[2], true);
                    if (t === null) return null;
                    tex += `${m[1] === 'sup' ? '^' : '_'}{${t}}`;
                } else if ((m = this.match(/[\^_]/y))) {
                    const t = this.operand(true);
                    if (t === null) return null;
                    this.rich = true;
                    tex += `${m[0]}{${t}}`;
                } else if (this.match(/°/y)) tex += '^{\\circ}';
                else if (this.match(/′/y)) tex += "'";
                else if (this.match(/!/y)) tex += '!';
                else return tex;
                // вторая степень подряд (x′² и т. п.): группируем, чтобы KaTeX не ругался на двойной индекс
                if (/\^\{[^{}]*\}$|'$/.test(tex) && /[⁰¹²³⁴-⁹⁻^°]/.test(this.s[this.pos] || '')) tex = `{${tex}}`;
            }
        }

        func() {
            return this.attempt(() => {
                const m = this.match(FUNC_RE);
                if (!m) return null;
                this.rich = true;  // логарифмы и тригонометрия всегда формулой, чтобы выглядели одинаково
                const name = this.postfix(FUNCS[m[0]]);
                if (name === null) return null;
                // аргумент: в скобках или произведение без пробелов: sin(π/3), log₃ 25, cos 2α; может и отсутствовать (1/tg)
                const arg = this.attempt(() => {
                    const space = Boolean(this.match(/ /y));
                    if (!space && this.s[this.pos] === '(') {
                        const g = this.group();
                        return g && this.postfix(g.tex);
                    }
                    const p = this.product();
                    if (!p) return null;
                    // sin x/2 — это синус от x/2, но sin x/cos x и sin x/(x − 1) — дробь целиком
                    if (space && this.s[this.pos] === '/') {
                        const f = this.attempt(() => {
                            this.pos++;
                            if (!/\d/.test(this.s[this.pos] || '')) return null;
                            const d = this.denominator();
                            return d && this.frac(p.bare, d.bare);
                        });
                        if (f) return f;
                    }
                    return p.tex;
                });
                return { tex: arg === null ? name : `${name} ${arg}`, kind: 'func' };
            });
        }

        abs() {
            return this.attempt(() => {
                const m = this.match(/\|([^|]+)\|/y);
                const t = m && this.inner(m[1]);
                return t ? { tex: `\\left|${t}\\right|` } : null;
            });
        }

        /** ∠ABC, △ABC */
        named() {
            return this.attempt(() => {
                const m = this.match(/[∠△]/y);
                if (m) this.rich = true;
                const t = m && (this.letters() || this.number());
                const tex = t && this.postfix(t.tex);
                return tex ? { tex: `${m[0] === '∠' ? '\\angle' : '\\triangle'} ${tex}` } : null;
            });
        }

        primary() {
            const start = this.pos;
            const p = this.root() || this.number() || this.unknown() || this.func() || this.named() || this.letters() || this.group() || this.abs();
            if (!p) return null;
            const tex = p.kind === 'func' ? p.tex : this.postfix(p.tex);
            if (tex === null) { this.pos = start; return null; }
            // bare — без внешних скобок: у числителя и знаменателя они не нужны
            return { ...p, tex, bare: p.bare !== undefined && tex === p.tex ? p.bare : tex };
        }

        /** Произведение без знаков и пробелов: 2√7, 5π, 4(a − 1)(a + 1) */
        product() {
            return this.attempt(() => {
                let r = this.primary();
                if (!r) return null;
                for (;;) {
                    const next = this.attempt(() => {
                        const p = this.primary();
                        return p && !(p.kind === 'number') ? p : null;
                    });
                    if (!next) return r;
                    r = { tex: `${r.tex} ${next.tex}`, bare: `${r.tex} ${next.tex}`, kind: 'product' };
                }
            });
        }

        /** Знаменатель: одна группа, корень, функция или число с буквами. 1/2(x + 1) — это половина от скобки */
        denominator() {
            return this.attempt(() => {
                const a = this.primary();
                if (!a) return null;
                if (a.kind === 'letters' && this.s[this.pos] === '(') {  // 1/f(x)
                    const g = this.primary();
                    return g && { bare: `${a.tex} ${g.tex}` };
                }
                if (a.kind !== 'number') return a;
                const b = this.root() || this.letters();
                if (!b) return a;
                const tex = this.postfix(b.tex);
                return tex === null ? null : { bare: `${a.tex} ${tex}` };
            });
        }

        /** Произведение или дробь */
        term() {
            return this.attempt(() => {
                const start = this.pos;
                const whole = this.number();
                if (whole?.plain) {
                    const m = this.match(MIXED_RE);
                    if (m) return { tex: `${whole.tex}\\,${this.frac(m[1], m[2])}` };
                }
                this.pos = start;
                const a = this.product();
                if (!a) return null;
                let { tex, bare } = a;
                for (;;) {
                    const next = this.attempt(() => {
                        if (!this.match(/\s?\/\s?(?!\/)/y)) return null;
                        const d = this.denominator();
                        return d && this.frac(bare, d.bare);
                    });
                    if (!next) return { tex };
                    tex = next;
                    bare = next;
                }
            });
        }
    }

    Object.assign(Parser.prototype, {
        /** Знак перед выражением: −x, ±√7. Дефис внутри слов (n-угольник, 2-й) знаком не считаем */
        sign() {
            const m = this.match(/[−±∓]\s?|(?<![\p{L}\d)])-/uy);
            return m ? OPS[m[0][0]] : '';
        },

        /** Выражение целиком: слагаемые, равенства, неравенства. Останавливается на словах и знаках препинания */
        chain() {
            return this.attempt(() => {
                const first = this.sign();
                const t = this.term();
                if (!t) return null;
                let tex = first + t.tex;
                for (;;) {
                    const next = this.attempt(() => {
                        // двоеточие — деление, только если вокруг пробелы: «Найдите x: …» — это не оно
                        const m = this.match(/ : |\s?(?!<\/?[a-z]+>)[+−·⋅×=<>≤≥≠≈±∓∈∪∩→⊥∥⋮-]\s?/y);
                        if (!m) return null;
                        const op = OPS[m[0].trim()];
                        if (/=/.test(m[0])) {
                            const q = this.match(/…|\?(?![/(])/y);
                            if (q) return { tex: `${op}${q[0] === '…' ? '\\ldots' : '\\,?'}`, last: true };
                        }
                        const sign = this.sign();
                        const b = this.term();
                        return b && !isCyrillic(this.s[this.pos]) ? { tex: op + sign + b.tex } : null;
                    });
                    if (!next) return { tex };
                    tex += next.tex;
                    if (next.last) return { tex };
                }
            });
        },
    });

    // векторы без стрелки: «длину вектора AB», «AC₁ = (1; 1; 1)»
    const arrows = (text) => text
        .replace(/(вектор(?:а|у|ом|е|ы|ов|ам)?\s+(?:[A-Z]₁?[A-Z]₁?⃗?(?: и |, ))?)([A-Z]₁?[A-Z]₁?)(?![A-Z₁⃗])/g, '$1$2⃗')
        .replace(/(?<![A-Z₁|])([A-Z]₁?[A-Z]₁?)(?= = \([^()]*;[^()]*\))/g, '$1⃗');
    // римские цифры четвертей — не переменные
    const ROMAN = String.raw`(?<![A-Za-z])(?:[IVX]{2,}|I(?=\s*(?:четверт|и I|,|—|:|$)))(?![A-Za-z])`;
    const WORD_RE = new RegExp(String.raw`[\p{Script=Cyrillic}]+|°C|<\/?[a-z]+>|${ROMAN}`, 'uy');
    // дробь словами: «масса вещества / масса раствора», «(вода/раствор)»; единицы вроде км/ч и л/мин короче и сюда не попадают
    const WORDS = String.raw`[\p{Script=Cyrillic}]{3,}(?: [\p{Script=Cyrillic}]+)*`;
    const WORD_FRACTION_RE = new RegExp(String.raw`(${WORDS}) ?\/ ?(${WORDS})(?=\s*(?:[.,;)=]|$))`, 'uy');
    const isCyrillic = (c) => /\p{Script=Cyrillic}/u.test(c || '');

    /** Обычный текст: находим куски математики, которым нужна формула, остальное выводим как есть */
    const renderText = (text) => {
        const p = new Parser(text);
        let html = '';
        let plain = '';
        while (p.pos < text.length) {
            const wf = p.match(WORD_FRACTION_RE);
            if (wf) {
                html += renderPlain(plain) + renderTex(`\\dfrac{\\text{${wf[1]}}}{\\text{${wf[2]}}}`);
                plain = '';
                continue;
            }
            const word = p.match(WORD_RE);
            if (word) { plain += word[0]; continue; }
            const start = p.pos;
            p.rich = false;
            const t = p.chain();
            if (!t) { plain += text[start]; p.pos = start + 1; continue; }
            // 1/3й, км/ч и подобное не трогаем
            if (!p.rich || isCyrillic(text[p.pos])) { plain += text.slice(start, p.pos); continue; }
            html += renderPlain(plain) + renderTex(t.tex);
            plain = '';
        }
        return html + renderPlain(plain);
    };

    // внутри $...$ тоже встречаются дроби через косую черту: $3/4$; стрелку вектора рисуем одинаково с AB⃗
    const texFractions = (tex) => tex.replace(/\\vec\s*(?:\{(\w+)\}|(\w))/g, '\\overrightarrow{$1$2}').replace(/(?<![\w}\\.,/])(\d+)\/(\d+)(?![\w{.,/])/g, '\\dfrac{$1}{$2}');

    window.mathText = (src) => (src || '')
        .replace(/(\$[^$]+\$)|\{,\}/g, (m, tex) => tex || ',')
        .replace(/(\$[^$]+\$)|\\dfrac\{\d+\}\{\d+\}|\\pi(?![a-z])/g, (m, tex) => tex || `$${m}$`)  // \dfrac и \pi, забытые вне $...$
        .split(/(\$[^$]+\$)/g)
        .map((part) => (part.length > 2 && part.startsWith('$') && part.endsWith('$') ? renderTex(texFractions(part.slice(1, -1))) : renderText(arrows(part))))
        .join('')
        .replace(/\u0001([^\u0001\u0002]*)\u0002([.,;:?!)»]+)/g, '<span style="white-space:nowrap">$1$2</span>')
        .replace(/[\u0001\u0002]/g, '');
})();
