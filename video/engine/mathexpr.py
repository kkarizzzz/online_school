"""Разбор и вычисление выражений — та же грамматика, что у ответов на сайте
(frontend/src/shared/lib/mathExpr.ts). Нужен scripts.py check, чтобы проверять ответы
задач с вводом: что они читаются и что ответ «упростите …» равносилен исходному выражению.
"""
import math
import re

FUNCS = [
    ("arcsin", "arcsin"), ("arccos", "arccos"), ("arctg", "arctg"), ("arctan", "arctg"), ("arcctg", "arcctg"),
    ("sqrt", "sqrt"), ("abs", "abs"), ("sin", "sin"), ("cos", "cos"), ("tg", "tg"), ("tan", "tg"),
    ("ctg", "ctg"), ("cot", "ctg"), ("log", "log"), ("ln", "ln"), ("lg", "lg"),
]


class MathError(ValueError):
    pass


def _normalize(s):
    for a, b in (("−", "-"), ("–", "-"), ("—", "-"), ("·", "*"), ("×", "*"), ("÷", "/"), (":", "/"),
                 ("²", "^2"), ("³", "^3"), ("π", "pi")):
        s = s.replace(a, b)
    return s.lower()


def tokenize(src):
    s = _normalize(src)
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c.isspace():
            i += 1
            continue
        m = re.match(r"\d+(?:[.,]\d+)?", s[i:])
        if m:
            out.append(("num", float(m[0].replace(",", "."))))
            i += len(m[0])
            continue
        if c == "√":
            out.append(("fn", "sqrt"))
            i += 1
            continue
        if "a" <= c <= "z":
            rest = s[i:]
            if rest.startswith("pi"):
                out.append(("const", "pi"))
                i += 2
                continue
            fn = next((f for f in FUNCS if rest.startswith(f[0])), None)
            if fn:
                out.append(("fn", fn[1]))
                i += len(fn[0])
                continue
            out.append(("const", "e") if c == "e" else ("var", c))
            i += 1
            continue
        if c in "+-*/^()|_!":
            out.append(("op", c))
            i += 1
            continue
        raise MathError(f"непонятный символ «{c}»")
    return out


class _Parser:
    def __init__(self, tokens):
        self.t, self.pos, self.abs = tokens, 0, 0

    def peek(self):
        return self.t[self.pos] if self.pos < len(self.t) else None

    def is_op(self, v):
        p = self.peek()
        return p is not None and p[0] == "op" and p[1] == v

    def expect(self, v):
        if not self.is_op(v):
            raise MathError(f"ожидается «{v}»")
        self.pos += 1

    def parse(self):
        if not self.t:
            raise MathError("пустое выражение")
        node = self.sum()
        if self.pos < len(self.t):
            raise MathError("лишние символы")
        return node

    def sum(self):
        node = self.product()
        while self.is_op("+") or self.is_op("-"):
            op = self.t[self.pos][1]
            self.pos += 1
            node = ("bin", op, node, self.product())
        return node

    def starts_factor(self):
        p = self.peek()
        if p is None:
            return False
        if p[0] != "op":
            return True
        return p[1] == "(" or (p[1] == "|" and self.abs == 0)

    def product(self):
        node = self.unary()
        while True:
            if self.is_op("*") or self.is_op("/"):
                op = self.t[self.pos][1]
                self.pos += 1
                node = ("bin", op, node, self.unary())
            elif self.starts_factor():
                node = ("bin", "*", node, self.power())
            else:
                return node

    def unary(self):
        if self.is_op("-"):
            self.pos += 1
            return ("neg", self.unary())
        if self.is_op("+"):
            self.pos += 1
            return self.unary()
        return self.power()

    def power(self):
        base = self.postfix()
        if self.is_op("^"):
            self.pos += 1
            return ("bin", "^", base, self.unary())
        return base

    def postfix(self):
        node = self.primary()
        while self.is_op("!"):
            self.pos += 1
            node = ("fact", node)
        return node

    def argument(self):
        if self.is_op("("):
            self.pos += 1
            inner = self.sum()
            self.expect(")")
            return inner
        node = self.power()
        while self.starts_factor() and self.peek()[0] != "fn":
            node = ("bin", "*", node, self.power())
        return node

    def primary(self):
        p = self.peek()
        if p is None:
            raise MathError("выражение обрывается")
        self.pos += 1
        kind, v = p
        if kind in ("num", "var", "const"):
            return (kind, v)
        if kind == "fn":
            base = exponent = None
            if v == "log" and self.is_op("_"):
                self.pos += 1
                base = self.postfix()
            if v != "sqrt" and self.is_op("^"):
                self.pos += 1
                exponent = self.unary()
            if v == "log" and base is None:
                raise MathError("у логарифма нужно основание: log_2(8)")
            node = ("fn", v, self.argument(), base)
            return ("bin", "^", node, exponent) if exponent is not None else node
        if v == "(":
            inner = self.sum()
            self.expect(")")
            return inner
        if v == "|":
            self.abs += 1
            inner = self.sum()
            self.abs -= 1
            self.expect("|")
            return ("fn", "abs", inner, None)
        raise MathError(f"неожиданный знак «{v}»")


def parse(src):
    return _Parser(tokenize(src)).parse()


def variables(node, acc=None):
    acc = set() if acc is None else acc
    if node[0] == "var":
        acc.add(node[1])
    elif node[0] in ("neg", "fact"):
        variables(node[1], acc)
    elif node[0] == "fn":
        variables(node[2], acc)
        if node[3] is not None:
            variables(node[3], acc)
    elif node[0] == "bin":
        variables(node[2], acc)
        variables(node[3], acc)
    return acc


_FN = {
    "sin": math.sin, "cos": math.cos, "tg": math.tan, "ctg": lambda x: 1 / math.tan(x),
    "arcsin": math.asin, "arccos": math.acos, "arctg": math.atan, "arcctg": lambda x: math.pi / 2 - math.atan(x),
    "sqrt": math.sqrt, "abs": abs, "ln": math.log, "lg": math.log10,
}


def evaluate(node, env=None):
    """Значение или nan, если выражение не определено"""
    env = env or {}
    try:
        return _ev(node, env)
    except (ValueError, ZeroDivisionError, OverflowError):
        return math.nan


def _ev(n, env):
    k = n[0]
    if k == "num":
        return n[1]
    if k == "var":
        return env[n[1]]
    if k == "const":
        return math.pi if n[1] == "pi" else math.e
    if k == "neg":
        return -_ev(n[1], env)
    if k == "fact":
        x = _ev(n[1], env)
        if x < 0 or x != int(x):
            raise ValueError
        return float(math.factorial(int(x)))
    if k == "fn":
        x = _ev(n[2], env)
        if n[1] == "log":
            b = _ev(n[3], env)
            if b <= 0 or b == 1 or x <= 0:
                raise ValueError
            return math.log(x) / math.log(b)
        return _FN[n[1]](x)
    op, a, b = n[1], _ev(n[2], env), _ev(n[3], env)
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if op == "/":
        return a / b
    if a < 0 and b != int(b):
        inv = 1 / b
        if abs(inv - round(inv)) < 1e-9 and round(inv) % 2:
            return -((-a) ** b)
        raise ValueError
    r = a ** b
    if isinstance(r, complex):
        raise ValueError
    return r


def equivalent(a, b):
    """Равны ли выражения во всех точках, где определены оба (как на сайте)"""
    names = sorted(variables(a) | variables(b))
    seed = 12345

    def rnd():
        nonlocal seed
        seed = (seed * 1664525 + 1013904223) % 4294967296
        return seed / 4294967296

    def close(x, y):
        return abs(x - y) <= 1e-7 * max(1, abs(x), abs(y))

    if not names:
        x, y = evaluate(a), evaluate(b)
        return math.isfinite(x) and math.isfinite(y) and close(x, y)
    both = 0
    for i in range(40):
        env = {}
        for name in names:
            r = rnd()
            env[name] = 0.2 + r * 4.8 if i % 2 else -5 + r * 10
        x, y = evaluate(a, env), evaluate(b, env)
        if math.isfinite(x) and math.isfinite(y):
            if not close(x, y):
                return False
            both += 1
    return both >= 6


def _is_sum(n):
    return (n[0] == "bin" and n[1] in "+-") or (n[0] == "neg" and _is_sum(n[1]))


def is_expanded(n):
    """Скобки раскрыты: нет произведения или степени, где множитель — сумма (как mathIsExpanded)"""
    if n[0] == "neg":
        return not _is_sum(n[1]) and is_expanded(n[1])
    if n[0] in ("fact",):
        return is_expanded(n[1])
    if n[0] == "fn":
        return is_expanded(n[2])
    if n[0] == "bin":
        if n[1] in "*^" and (_is_sum(n[2]) or (n[1] == "*" and _is_sum(n[3]))):
            return False
        return is_expanded(n[2]) and is_expanded(n[3])
    return True


def is_factored(n):
    """Снаружи произведение, степень или дробь, а не сумма (как mathIsFactored)"""
    top = n[1] if n[0] == "neg" else n
    return top[0] == "bin" and top[1] in "*^/" and not _is_sum(top)


def size(n):
    """Число узлов — как mathSize на сайте"""
    if n[0] in ("neg", "fact"):
        return 1 + size(n[1])
    if n[0] == "fn":
        return 1 + size(n[2]) + (size(n[3]) if n[3] is not None else 0)
    if n[0] == "bin":
        return 1 + size(n[2]) + size(n[3])
    return 1


SIMPLER_SLACK = 1  # как в MathAnswer.ts


def accepted(student, answers, form=None):
    """Засчитает ли сайт ответ student (узел) при эталонах answers (узлы) и форме form"""
    matches = [a for a in answers if equivalent(student, a)]
    if not matches:
        return False
    if form == "expanded" and not is_expanded(student):
        return False
    if form == "factored" and not is_factored(student):
        return False
    return size(student) <= max(size(a) for a in matches) + SIMPLER_SLACK
