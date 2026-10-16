/**
 * Математические выражения ученика: разбор, вычисление, LaTeX и проверка равносильности.
 *
 * Понимает запись, которую даёт экранная клавиатура и обычный ввод:
 *   2a(b + 1)  x^2  x²  (a+b)^(n−1)  3/4  2,5  √x  √(x+1)  |x|  π  e  n!
 *   sin x  sin(2x)  sin^2 x  cos  tg  ctg  arcsin  arccos  arctg  ln  lg  log_2(8)  log_(a)(b)
 * Умножение можно не писать (2ab, 3(x+1), x sin x). Аргумент функции без скобок —
 * подряд идущие множители: sin 2x = sin(2x).
 * Синтаксис зеркалит video/engine/mathexpr.py, которым проверяются ответы в сценариях.
 */

export type MathNode =
    | { t: 'num'; v: number }
    | { t: 'var'; n: string }
    | { t: 'const'; n: 'pi' | 'e' }
    | { t: 'neg'; a: MathNode }
    | { t: 'bin'; op: '+' | '-' | '*' | '/' | '^'; a: MathNode; b: MathNode; implicit?: boolean }
    | { t: 'fn'; f: string; a: MathNode; base?: MathNode }
    | { t: 'fact'; a: MathNode };

type Token =
    | { k: 'num'; v: number }
    | { k: 'var'; n: string }
    | { k: 'const'; n: 'pi' | 'e' }
    | { k: 'fn'; f: string }
    | { k: 'op'; v: string };

export class MathParseError extends Error {}

/** Имена функций: длинные раньше коротких, синонимы сводятся к одному имени */
const FUNCS: [string, string][] = [
    ['arcsin', 'arcsin'], ['arccos', 'arccos'], ['arctg', 'arctg'], ['arctan', 'arctg'], ['arcctg', 'arcctg'],
    ['sqrt', 'sqrt'], ['abs', 'abs'], ['sin', 'sin'], ['cos', 'cos'], ['tg', 'tg'], ['tan', 'tg'],
    ['ctg', 'ctg'], ['cot', 'ctg'], ['log', 'log'], ['ln', 'ln'], ['lg', 'lg'],
];

const normalize = (src: string): string =>
    src
        .replace(/[−–—]/g, '-')
        .replace(/[·×∙⋅]/g, '*')
        .replace(/[÷:]/g, '/')
        .replace(/²/g, '^2')
        .replace(/³/g, '^3')
        .replace(/π/g, 'pi')
        .replace(/∛/g, '')  // кубический корень вводится как x^(1/3)
        .toLowerCase();

const tokenize = (src: string): Token[] => {
    const s = normalize(src);
    const out: Token[] = [];
    let i = 0;
    while (i < s.length) {
        const c = s[i];
        if (/\s/.test(c)) { i++; continue; }
        const num = /^\d+(?:[.,]\d+)?/.exec(s.slice(i));
        if (num) {
            out.push({ k: 'num', v: Number(num[0].replace(',', '.')) });
            i += num[0].length;
            continue;
        }
        if (c === '√') { out.push({ k: 'fn', f: 'sqrt' }); i++; continue; }
        if (/[a-z]/.test(c)) {
            const rest = s.slice(i);
            if (rest.startsWith('pi')) { out.push({ k: 'const', n: 'pi' }); i += 2; continue; }
            const fn = FUNCS.find(([name]) => rest.startsWith(name));
            if (fn) { out.push({ k: 'fn', f: fn[1] }); i += fn[0].length; continue; }
            out.push(c === 'e' ? { k: 'const', n: 'e' } : { k: 'var', n: c });
            i++;
            continue;
        }
        if ('+-*/^()|_!'.includes(c)) { out.push({ k: 'op', v: c }); i++; continue; }
        throw new MathParseError(`Непонятный символ «${src[i] ?? c}»`);
    }
    return out;
};

class Parser {
    private readonly tokens: Token[];
    private pos = 0;
    private absDepth = 0;

    constructor(tokens: Token[]) {
        this.tokens = tokens;
    }

    parse(): MathNode {
        if (!this.tokens.length) throw new MathParseError('Пустое выражение');
        const node = this.sum();
        if (this.pos < this.tokens.length) throw new MathParseError('Проверьте скобки и знаки');
        return node;
    }

    private peek(): Token | undefined { return this.tokens[this.pos]; }

    private isOp(v: string): boolean {
        const t = this.peek();
        return t?.k === 'op' && t.v === v;
    }

    private expect(v: string): void {
        if (!this.isOp(v)) throw new MathParseError(v === ')' ? 'Не хватает закрывающей скобки' : `Ожидается «${v}»`);
        this.pos++;
    }

    private sum(): MathNode {
        let node = this.product();
        while (this.isOp('+') || this.isOp('-')) {
            const op = (this.tokens[this.pos++] as { v: '+' | '-' }).v;
            node = { t: 'bin', op, a: node, b: this.product() };
        }
        return node;
    }

    /** Может ли со следующего токена начаться множитель без знака умножения */
    private startsFactor(): boolean {
        const t = this.peek();
        if (!t) return false;
        if (t.k !== 'op') return true;
        if (t.v === '(') return true;
        return t.v === '|' && this.absDepth === 0;
    }

    private product(): MathNode {
        let node = this.unary();
        for (;;) {
            if (this.isOp('*') || this.isOp('/')) {
                const op = (this.tokens[this.pos++] as { v: '*' | '/' }).v;
                node = { t: 'bin', op, a: node, b: this.unary() };
            } else if (this.startsFactor()) {
                node = { t: 'bin', op: '*', a: node, b: this.power(), implicit: true };
            } else {
                return node;
            }
        }
    }

    private unary(): MathNode {
        if (this.isOp('-')) { this.pos++; return { t: 'neg', a: this.unary() }; }
        if (this.isOp('+')) { this.pos++; return this.unary(); }
        return this.power();
    }

    private power(): MathNode {
        const base = this.postfix();
        if (this.isOp('^')) {
            this.pos++;
            return { t: 'bin', op: '^', a: base, b: this.unary() };
        }
        return base;
    }

    private postfix(): MathNode {
        let node = this.primary();
        while (this.isOp('!')) { this.pos++; node = { t: 'fact', a: node }; }
        return node;
    }

    /** Аргумент функции: в скобках или подряд идущие множители (sin 2x) */
    private argument(): MathNode {
        if (this.isOp('(')) {
            this.pos++;
            const inner = this.sum();
            this.expect(')');
            return inner;
        }
        let node = this.power();
        while (this.startsFactor() && this.peek()?.k !== 'fn') {
            node = { t: 'bin', op: '*', a: node, b: this.power(), implicit: true };
        }
        return node;
    }

    private primary(): MathNode {
        const t = this.peek();
        if (!t) throw new MathParseError('Выражение обрывается');
        this.pos++;
        switch (t.k) {
            case 'num': return { t: 'num', v: t.v };
            case 'var': return { t: 'var', n: t.n };
            case 'const': return { t: 'const', n: t.n };
            case 'fn': {
                let base: MathNode | undefined;
                let exponent: MathNode | undefined;
                if (t.f === 'log' && this.isOp('_')) {
                    this.pos++;
                    base = this.postfix();
                }
                if (t.f !== 'sqrt' && this.isOp('^')) {   // sin^2 x = (sin x)^2
                    this.pos++;
                    exponent = this.unary();
                }
                if (t.f === 'log' && !base) throw new MathParseError('У логарифма нужно основание: log_2(8)');
                const node: MathNode = { t: 'fn', f: t.f, a: this.argument(), base };
                return exponent ? { t: 'bin', op: '^', a: node, b: exponent } : node;
            }
            case 'op':
                if (t.v === '(') {
                    const inner = this.sum();
                    this.expect(')');
                    return inner;
                }
                if (t.v === '|') {
                    this.absDepth++;
                    const inner = this.sum();
                    this.absDepth--;
                    this.expect('|');
                    return { t: 'fn', f: 'abs', a: inner };
                }
                throw new MathParseError(t.v === ')' ? 'Лишняя закрывающая скобка' : `Неожиданный знак «${t.v}»`);
        }
    }
}

export const parseMath = (src: string): MathNode => new Parser(tokenize(src)).parse();

/** Разбор без исключений: null, если выражение записано с ошибкой */
export const tryParseMath = (src: string): MathNode | null => {
    try {
        return parseMath(src);
    } catch {
        return null;
    }
};

// ------------------------------ вычисление ------------------------------

const factorial = (n: number): number => {
    if (n < 0 || !Number.isInteger(n) || n > 170) return NaN;
    let r = 1;
    for (let i = 2; i <= n; i++) r *= i;
    return r;
};

const FN: Record<string, (x: number) => number> = {
    sin: Math.sin, cos: Math.cos, tg: Math.tan, ctg: (x) => 1 / Math.tan(x),
    arcsin: Math.asin, arccos: Math.acos, arctg: Math.atan, arcctg: (x) => Math.PI / 2 - Math.atan(x),
    sqrt: (x) => (x < 0 ? NaN : Math.sqrt(x)), abs: Math.abs,
    ln: (x) => (x > 0 ? Math.log(x) : NaN), lg: (x) => (x > 0 ? Math.log10(x) : NaN),
};

/** Действительное значение; NaN, если выражение не определено */
export const evaluateMath = (node: MathNode, vars: Record<string, number> = {}): number => {
    switch (node.t) {
        case 'num': return node.v;
        case 'var': return vars[node.n] ?? NaN;
        case 'const': return node.n === 'pi' ? Math.PI : Math.E;
        case 'neg': return -evaluateMath(node.a, vars);
        case 'fact': return factorial(evaluateMath(node.a, vars));
        case 'fn': {
            const x = evaluateMath(node.a, vars);
            if (node.f === 'log') {
                const b = evaluateMath(node.base as MathNode, vars);
                return b > 0 && b !== 1 && x > 0 ? Math.log(x) / Math.log(b) : NaN;
            }
            return FN[node.f](x);
        }
        case 'bin': {
            const a = evaluateMath(node.a, vars);
            const b = evaluateMath(node.b, vars);
            switch (node.op) {
                case '+': return a + b;
                case '-': return a - b;
                case '*': return a * b;
                case '/': return b === 0 ? NaN : a / b;
                case '^': {
                    if (a < 0 && !Number.isInteger(b)) {
                        // нечётный корень из отрицательного: (−8)^(1/3) = −2
                        const inv = 1 / b;
                        if (Number.isInteger(Math.round(inv)) && Math.abs(inv - Math.round(inv)) < 1e-9 && Math.round(inv) % 2 !== 0) {
                            return -Math.pow(-a, b);
                        }
                        return NaN;
                    }
                    return Math.pow(a, b);
                }
            }
            return NaN;
        }
    }
};

export const mathVariables = (node: MathNode, acc: Set<string> = new Set()): Set<string> => {
    switch (node.t) {
        case 'var': acc.add(node.n); break;
        case 'neg': case 'fact': mathVariables(node.a, acc); break;
        case 'fn': mathVariables(node.a, acc); if (node.base) mathVariables(node.base, acc); break;
        case 'bin': mathVariables(node.a, acc); mathVariables(node.b, acc); break;
        default: break;
    }
    return acc;
};

/** Размер выражения — число узлов; нужен, чтобы отличить упрощённый ответ от переписанного условия */
export const mathSize = (node: MathNode): number => {
    switch (node.t) {
        case 'neg': case 'fact': return 1 + mathSize(node.a);
        case 'fn': return 1 + mathSize(node.a) + (node.base ? mathSize(node.base) : 0);
        case 'bin': return 1 + mathSize(node.a) + mathSize(node.b);
        default: return 1;
    }
};

const isSum = (node: MathNode): boolean =>
    (node.t === 'bin' && (node.op === '+' || node.op === '-')) || (node.t === 'neg' && isSum(node.a));

/** Скобки раскрыты: нет произведения или степени, в которых множитель — сумма */
export const mathIsExpanded = (node: MathNode): boolean => {
    switch (node.t) {
        case 'neg': return !isSum(node.a) && mathIsExpanded(node.a);
        case 'fact': return mathIsExpanded(node.a);
        case 'fn': return mathIsExpanded(node.a);
        case 'bin':
            if ((node.op === '*' || node.op === '^') && (isSum(node.a) || (node.op === '*' && isSum(node.b)))) return false;
            return mathIsExpanded(node.a) && mathIsExpanded(node.b);
        default: return true;
    }
};

/** Разложено на множители: снаружи произведение или степень, а не сумма */
export const mathIsFactored = (node: MathNode): boolean => {
    const top = node.t === 'neg' ? node.a : node;
    return top.t === 'bin' && (top.op === '*' || top.op === '^' || top.op === '/') && !isSum(top);
};

// ------------------------------ равносильность ------------------------------

/** Детерминированный генератор, чтобы проверка не «мигала» от попытки к попытке */
const rng = (seed: number) => () => {
    seed = (seed * 1664525 + 1013904223) % 4294967296;
    return seed / 4294967296;
};

const close = (a: number, b: number): boolean => Math.abs(a - b) <= 1e-7 * Math.max(1, Math.abs(a), Math.abs(b));

/**
 * Совпадают ли выражения как функции: сравниваем значения в случайных точках,
 * где определены оба. Разница областей определения не учитывается:
 * ответ «3» на «упростите log_a(a³)» верный, хотя слева a > 0.
 */
export const mathEquivalent = (a: MathNode, b: MathNode): boolean => {
    const names = [...new Set([...mathVariables(a), ...mathVariables(b)])];
    if (!names.length) {
        const va = evaluateMath(a);
        const vb = evaluateMath(b);
        return Number.isFinite(va) && Number.isFinite(vb) && close(va, vb);
    }
    const rand = rng(12345);
    const samples = 40;
    let both = 0;
    for (let i = 0; i < samples; i++) {
        const vars: Record<string, number> = {};
        for (const n of names) {
            // половина точек положительные (логарифмы, корни), половина — любые
            const r = rand();
            vars[n] = i % 2 ? 0.2 + r * 4.8 : -5 + r * 10;
        }
        const va = evaluateMath(a, vars);
        const vb = evaluateMath(b, vars);
        if (Number.isFinite(va) && Number.isFinite(vb)) {
            if (!close(va, vb)) return false;
            both++;
        }
    }
    return both >= 6;
};

// ------------------------------ LaTeX ------------------------------

const FN_TEX: Record<string, string> = {
    sin: '\\sin', cos: '\\cos', tg: '\\operatorname{tg}', ctg: '\\operatorname{ctg}',
    arcsin: '\\arcsin', arccos: '\\arccos', arctg: '\\operatorname{arctg}', arcctg: '\\operatorname{arcctg}',
    ln: '\\ln', lg: '\\lg',
};

const PREC: Record<string, number> = { '+': 1, '-': 1, '*': 2, '/': 2, '^': 4 };

const prec = (node: MathNode): number => {
    if (node.t === 'bin') return PREC[node.op];
    if (node.t === 'neg') return 1.5;
    return 5;
};

const wrap = (tex: string): string => `\\left(${tex}\\right)`;

/** Выражение → LaTeX для KaTeX (предпросмотр ввода и показ ответа) */
export const mathToTex = (node: MathNode): string => {
    switch (node.t) {
        case 'num': return String(node.v).replace('.', '{,}');
        case 'var': return node.n;
        case 'const': return node.n === 'pi' ? '\\pi' : 'e';
        case 'neg': {
            const inner = mathToTex(node.a);
            return `-${prec(node.a) <= 1.5 ? wrap(inner) : inner}`;
        }
        case 'fact': return `${prec(node.a) < 5 ? wrap(mathToTex(node.a)) : mathToTex(node.a)}!`;
        case 'fn': {
            const arg = mathToTex(node.a);
            if (node.f === 'sqrt') return `\\sqrt{${arg}}`;
            if (node.f === 'abs') return `\\left|${arg}\\right|`;
            const head = node.f === 'log' ? `\\log_{${mathToTex(node.base as MathNode)}}` : FN_TEX[node.f];
            const simple = node.a.t === 'num' || node.a.t === 'var' || node.a.t === 'const';
            return simple ? `${head} ${arg}` : `${head}${wrap(arg)}`;
        }
        case 'bin': {
            const p = PREC[node.op];
            if (node.op === '/') return `\\frac{${mathToTex(node.a)}}{${mathToTex(node.b)}}`;
            if (node.op === '^') {
                const base = mathToTex(node.a);
                const baseTex = prec(node.a) < 5 || node.a.t === 'fn' ? wrap(base) : base;
                return `${baseTex}^{${mathToTex(node.b)}}`;
            }
            const left = prec(node.a) < p ? wrap(mathToTex(node.a)) : mathToTex(node.a);
            const rightPrec = prec(node.b);
            const right = rightPrec < p || (node.op === '-' && rightPrec === p) || node.b.t === 'neg'
                ? wrap(mathToTex(node.b))
                : mathToTex(node.b);
            if (node.op === '*') {
                // 2·3 и 2·(…) с числом справа пишем с точкой, остальное — подряд
                const dot = !node.implicit || /^[\d{]/.test(right);
                return dot ? `${left} \\cdot ${right}` : `${left}${right}`;
            }
            return `${left} ${node.op} ${right}`;
        }
    }
};
