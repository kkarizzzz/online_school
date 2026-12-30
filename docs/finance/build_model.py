"""Собирает docs/finance/finmodel.xlsx — расчёт моделей оплаты с живыми формулами.

Запуск:  python docs/finance/build_model.py   (нужен пакет openpyxl)
Обычно запускать не нужно: допущения меняются прямо в xlsx, лист «Допущения».
Скрипт перезаписывает файл, поэтому ручные правки в xlsx при запуске пропадут.
"""
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("finmodel.xlsx")
SCEN = ["Осторожный", "Базовый", "Оптимистичный"]
FONT = "Arial"
BLUE, BLACK, GREEN = Font(name=FONT, size=10, color="0000FF"), Font(name=FONT, size=10), Font(name=FONT, size=10, color="008000")
BOLD, HEAD = Font(name=FONT, size=10, bold=True), Font(name=FONT, size=10, bold=True, color="FFFFFF")
TITLE = Font(name=FONT, size=14, bold=True)
YEL, DARK, SOFT = (PatternFill("solid", fgColor=c) for c in ("FFFF99", "1F2A44", "E8ECF5"))
RUB, PCT, NUM, X = '#,##0;(#,##0);"-"', '0.0%;(0.0%);"-"', '#,##0;(#,##0);"-"', '0.0"x"'
WRAP = Alignment(wrap_text=True, vertical="top")

wb = Workbook()
A = wb.active
A.title = "Допущения"

# ключ, подпись, (осторожный, базовый, оптимистичный) либо одно число, формат, тип, источник
F, S = "факт", "допущение"
P = [
    ("#", "Цены"),
    ("price", "Подписка на математику, ₽ в месяц", 1490, RUB, "сайт", "backend/app/content/landing.json, тариф «Предмет»"),
    ("disc", "Скидка при оплате сезона до ЕГЭ", 0.25, PCT, "сайт", "landing.json, year_discount = 25 (1 120 ₽ в месяц)"),
    ("pro", "Пакет проверок, ₽ в месяц сверх подписки", 1490, RUB, S, "Чат «Идеи монетизации»: Pro 1 490 ₽ за 10 кредитов"),
    ("credits", "Проверок в пакете", 10, NUM, S, "Там же"),
    ("course", "Разовый курс, ₽", 3990, RUB, S, "Ориентир: курс 100балльного «Легион Ильича+» 8 890 ₽ целиком, 990 ₽ за блок (kurs-radar.pro, 29.12.2026)"),
    ("#", "Привлечение"),
    ("ads1", "Реклама в обычный месяц, февраль–июнь 2027, ₽", 120000, RUB, S, "Решение владельца; умножается на сезонность"),
    ("ads2", "Реклама в обычный месяц с августа 2027, ₽", 300000, RUB, S, "Решение владельца; умножается на сезонность"),
    ("cpl", "Цена регистрации из рекламы, ₽", (500, 350, 220), RUB, S, "Кейсы ЕГЭ-школ: 133 ₽ (vc.ru, 04.09.2025) и 402 ₽ (yagla.ru, осень 2025); оба на площадках, где реклама с 01.01.2027 запрещена"),
    ("org", "Бесплатные регистрации сверх рекламных", (0.15, 0.30, 0.50), PCT, S, "Нет данных, проверить на своих учениках"),
    ("#", "Конверсия и удержание"),
    ("convA", "Регистрация → первая оплата: подписка", (0.05, 0.08, 0.11), PCT, S, "Прогноз в кейсе vc.ru: 115 оплат из 2 291 регистрации = 5%"),
    ("convB", "Регистрация → оплата: только сезон", (0.03, 0.05, 0.07), PCT, S, "Ниже подписки: чек в 4–7 раз больше"),
    ("convD", "Регистрация → оплата: freemium", (0.02, 0.035, 0.05), PCT, S, "Ниже подписки: бесплатной части многим хватает"),
    ("convE", "Регистрация → покупка: разовый курс", (0.03, 0.05, 0.07), PCT, S, "Как у сезона"),
    ("cplD", "Freemium: цена регистрации к обычной", 0.7, PCT, S, "Бесплатное предложение дешевле рекламировать"),
    ("churn", "Отток подписчиков в месяц", (0.30, 0.20, 0.12), PCT, S, "Надёжного источника по ЕГЭ-школам РФ нет"),
    ("june", "Доля подписчиков, продлевающих в июне", 0.4, PCT, S, "Экзамен в первой половине июня"),
    ("rep", "Разовый курс: доля купивших второй", (0.15, 0.25, 0.35), PCT, S, "Покупка через месяц после первой"),
    ("att", "Доля активных с пакетом проверок", (0.08, 0.15, 0.22), PCT, S, "Нет данных"),
    ("mix", "План: доля новых, выбравших сезон", (0.25, 0.40, 0.50), PCT, S, "Остальные платят помесячно"),
    ("#", "Возвраты"),
    ("refM", "Возвраты: подписка и проверки, доля поступлений", (0.05, 0.03, 0.02), PCT, S, "Право отказа в любой момент: ст. 32 ЗоЗПП"),
    ("refS", "Возвраты: сезон, доля поступлений", (0.18, 0.10, 0.06), PCT, S, "То же; удержать можно только фактические расходы"),
    ("refE", "Возвраты: разовый курс", (0.12, 0.08, 0.05), PCT, S, "То же"),
    ("#", "Комиссии за приём денег"),
    ("feeC", "Комиссия по карте", 0.039, PCT, F, "Робокасса, «Стартовый», чек включён, robokassa.com/tariffs, 30.12.2026. У ЮKassa 2,8% + 1% за чек + НДС"),
    ("feeQ", "Комиссия по СБП через агрегатор", 0.027, PCT, F, "Там же. Предел ЦБ для образования 0,4% (cbr.ru, таблица 2023 г.) доступен при прямом договоре с банком"),
    ("sbp", "Доля оплат через СБП", 0.5, PCT, S, "Нет данных"),
    ("feeI", "Комиссия за оплату частями (Сплит)", 0.079, PCT, F, "Робокасса, «Стартовый», 30.12.2026"),
    ("inst", "Доля сезонных оплат частями", 0.3, PCT, S, "Нет данных"),
    ("#", "Налоги (ИП на УСН «доходы», сверить с бухгалтером)"),
    ("usn", "Ставка УСН", 0.06, PCT, F, "НК РФ, базовая ставка; в регионе может быть ниже"),
    ("ipfix", "Фиксированные взносы ИП за 2027 год, ₽", 61154, RUB, F, "klerk.ru, 23.11.2026; 2026 год: 57 390 ₽"),
    ("ip1", "Дополнительный взнос с дохода свыше 300 тыс. ₽", 0.01, PCT, F, "НК РФ, ст. 430"),
    ("vatlim", "Доход за год без НДС на УСН, ₽", 20000000, RUB, F, "Закон 228-ФЗ от 04.07.2026: 20 млн ₽ на 2027–2029 (klerk.ru)"),
    ("vat", "Ставка НДС после порога", 0.05, PCT, F, "НК РФ; 5% без вычетов до 288,25 млн ₽ в 2027 (rezhimo.ru, 18.11.2026)"),
    ("#", "Расходы"),
    ("chk", "Проверка одного решения, ₽", (120, 100, 80), RUB, S, "5 минут при 1 000 ₽ в час плюс организация"),
    ("use", "Доля использованных проверок", 0.6, PCT, S, "Чат «Идеи монетизации»: 40–60%"),
    ("srv", "Хостинг и поддержка на активного ученика, ₽ в месяц", 40, RUB, S, "Нет данных"),
    ("srvF", "Freemium: расходы на одну регистрацию, ₽", 30, RUB, S, "Видео и поддержка бесплатных"),
    ("fix1", "Постоянные расходы до августа 2027, ₽ в месяц", 35000, RUB, S, "Серверы, сервисы, бухгалтер. Без зарплаты владельца"),
    ("fix2", "Постоянные расходы с сентября 2027, ₽ в месяц", 95000, RUB, S, "Плюс поддержка на полставки. Без зарплаты владельца"),
    ("own", "Зарплата владельца, ₽ в месяц", 0, RUB, S, "Ноль, чтобы видеть деньги проекта. Впишите свою"),
    ("start", "Разовые расходы на запуск (январь 2027), ₽", 120000, RUB, S, "Подключение оплаты, оферта, юрист"),
    ("lic", "Образовательная лицензия под проверяющих, ₽", 100000, RUB, S, "Нужна ИП, если привлекает педагогов: ст. 91 закона 273-ФЗ. Цена оформления — допущение"),
]
A["A1"] = "Модели оплаты «Из нуля в сотку»: допущения"
A["A1"].font = TITLE
A["A2"] = ("Меняйте жёлтые ячейки с синими числами. Если число одинаково для трёх сценариев, правьте столбец «Базовый»: "
           "соседние подтянутся. Пример: цену подписки 1 990 ₽ впишите в D6. Остальные листы пересчитаются сами.")
A["A2"].font, A["A2"].alignment = BLACK, WRAP
A.merge_cells("A2:F2")
A.row_dimensions[2].height = 42
for i, h in enumerate(["Показатель", *SCEN, "Тип", "Источник или обоснование"], 1):
    c = A.cell(4, i, h); c.font, c.fill, c.alignment = HEAD, DARK, WRAP
ROW, r = {}, 5
for p in P:
    if p[0] == "#":
        for i in range(1, 7): A.cell(r, i).fill = SOFT
        A.cell(r, 1, p[1]).font = BOLD
    else:
        k, name, v, fmt, typ, src = p
        ROW[k] = r
        A.cell(r, 1, name).font = BLACK
        vals = v if isinstance(v, tuple) else (f"=D{r}", v, f"=D{r}")
        for i, x in enumerate(vals):
            c = A.cell(r, 2 + i + (0), x)
        # столбцы B, C, D = осторожный, базовый, оптимистичный → базовый в C
        if not isinstance(v, tuple):
            A.cell(r, 2).value, A.cell(r, 3).value, A.cell(r, 4).value = f"=C{r}", v, f"=C{r}"
        for i in (2, 3, 4):
            c = A.cell(r, i); c.number_format = fmt
            inp = not str(c.value).startswith("=")
            c.font = BLUE if inp else BLACK
            if inp: c.fill = YEL
        A.cell(r, 5, typ).font = BLACK
        A.cell(r, 6, src).font = BLACK
        for i in (1, 6): A.cell(r, i).alignment = WRAP
    r += 1
A["A2"].value = A["A2"].value.replace("в D6", f"в C{ROW['price']}")
r += 1
A.cell(r, 1, "Сезонность спроса (1 = обычный месяц), допущение").font = BOLD
SEAS = r + 1
for m, v in enumerate([1.0, 1.1, 1.1, 1.0, 0.6, 0.1, 0.0, 0.5, 1.2, 1.1, 0.9, 0.7]):
    A.cell(SEAS + m, 1, ["январь", "февраль", "март", "апрель", "май", "июнь", "июль", "август", "сентябрь", "октябрь", "ноябрь", "декабрь"][m]).font = BLACK
    c = A.cell(SEAS + m, 3, v); c.font, c.fill, c.number_format = BLUE, YEL, "0.0"
for col, w in zip("ABCDEF", (52, 13, 13, 15, 12, 80)): A.column_dimensions[col].width = w
A.freeze_panes = "B5"

MONTHS = [(2027, m) for m in range(1, 13)] + [(2028, m) for m in range(1, 7)]
C0, N = 3, len(MONTHS)
CF, CL, CT = L(C0), L(C0 + N - 1), L(C0 + N)
D27 = L(C0 + 11)
MODELS = [
    ("A", "1. Подписка по месяцам"), ("B", "2. Сезон до ЕГЭ"), ("C", "3. Подписка + проверки"),
    ("D", "4. Freemium"), ("E", "5. Разовый курс"), ("P", "План: подписка или сезон, проверки с сентября"),
]
REF = {}  # (модель, строка) → номер строки, одинаков на всех листах


def calc_sheet(sc, col):
    ws = wb.create_sheet(sc)
    a = lambda k: f"'Допущения'!${col}${ROW[k]}"
    ws["A1"] = f"Помесячный расчёт: {sc.lower()} сценарий"; ws["A1"].font = TITLE
    ws["A2"] = "Все ячейки — формулы. Деньги в ₽."; ws["A2"].font = BLACK
    row = [4]

    def line(name, f, fmt=RUB, total=True, bold=False, note=""):
        n = row[0]; row[0] += 1
        ws.cell(n, 1, name).font = BOLD if bold else BLACK
        ws.cell(n, 2, note).font = BLACK
        for t in range(N):
            c = ws.cell(n, C0 + t, f(t, L(C0 + t), L(C0 + t - 1))); c.number_format = fmt
            c.font = BOLD if bold else (GREEN if "Допущения" in str(c.value) else BLACK)
        if total:
            c = ws.cell(n, C0 + N, f"=SUM({CF}{n}:{CL}{n})"); c.number_format, c.font = fmt, BOLD
        return n

    yr = line("Год", lambda t, c, p: MONTHS[t][0], "0", False)
    mo = line("Месяц", lambda t, c, p: MONTHS[t][1], "0", False)
    for n in (yr, mo):
        for i in range(1, C0 + N + 1): ws.cell(n, i).fill, ws.cell(n, i).font = DARK, HEAD
    ws.cell(yr, C0 + N, "Итого")
    si = line("Сезонность (в январе 2027 продаж нет)", lambda t, c, p: 0 if t == 0 else f"='Допущения'!$C${SEAS + MONTHS[t][1] - 1}", "0.0", False)
    ads = line("Реклама", lambda t, c, p: f"={a('ads1') if t < 7 else a('ads2')}*{c}{si}")
    reg = line("Регистрации", lambda t, c, p: f"={c}{ads}/{a('cpl')}*(1+{a('org')})", NUM)
    left = line("Оплачиваемых месяцев до ЕГЭ при покупке сезона", lambda t, c, p: 10 if MONTHS[t][1] in (7, 8, 9) else (7 - MONTHS[t][1] if MONTHS[t][1] <= 6 else 19 - MONTHS[t][1]), "0", False)
    keep = line("Множитель продления (июнь, июль — конец сезона)", lambda t, c, p: f"={a('june')}" if MONTHS[t][1] == 6 else (0 if MONTHS[t][1] == 7 else 1), "0.0", False)
    sp = f"ROUND({a('price')}*(1-{a('disc')}),-1)"
    fee = f"({a('sbp')}*{a('feeQ')}+(1-{a('sbp')})*{a('feeC')})"
    feeS = f"({a('inst')}*{a('feeI')}+(1-{a('inst')})*{fee})"
    for k, name in MODELS:
        row[0] += 1
        n = row[0]; row[0] += 1
        for i in range(1, C0 + N + 1): ws.cell(n, i).fill = SOFT
        ws.cell(n, 1, name).font = BOLD
        conv = {"A": "convA", "B": "convB", "C": "convA", "D": "convD", "E": "convE", "P": "convA"}[k]
        mult = f"/{a('cplD')}" if k == "D" else ""
        share = {"B": "1", "P": a("mix")}.get(k, "0")
        R = {}
        R["regs"] = line("Регистрации", lambda t, c, p: f"={c}{reg}{mult}", NUM)
        R["new"] = line("Новые платящие", lambda t, c, p: f"={c}{R['regs']}*{a(conv)}", NUM)
        if k == "E":
            R["actM"] = line("Активные ученики (3 месяца после покупки)", lambda t, c, p: "=" + "+".join(f"{L(C0 + t - j)}{R['new']}" for j in range(3) if t - j >= 0), NUM, False)
            R["actS"] = line("Активные с сезоном", lambda t, c, p: 0, NUM, False)
            R["recM"] = line("Поступления: курсы", lambda t, c, p: f"=({c}{R['new']}" + (f"+{p}{R['new']}*{a('rep')}" if t else "") + f")*{a('course')}")
        else:
            R["actM"] = line("Активные подписчики", lambda t, c, p: f"={c}{R['new']}*(1-{share})" + (f"+{p}{row[0] - 1}*(1-{a('churn')})*{c}{keep}" if t else ""), NUM, False)
            R["actS"] = line("Активные с сезоном", lambda t, c, p: f"={c}{R['new']}*{share}" + (f"+{p}{row[0] - 1}*IF({c}{mo}=7,0,1)" if t else ""), NUM, False)
            R["recM"] = line("Поступления: подписка", lambda t, c, p: f"={c}{R['actM']}*{a('price')}")
        R["recS"] = line("Поступления: сезон", lambda t, c, p: f"={c}{R['new']}*{share}*{sp}*{c}{left}")
        on = lambda t: k == "C" or (k == "P" and t >= 8)
        R["recP"] = line("Поступления: пакеты проверок", lambda t, c, p: f"=({c}{R['actM']}+{c}{R['actS']})*{a('att')}*{a('pro')}" if on(t) and MONTHS[t][1] != 7 else 0)
        R["rec"] = line("Поступления всего", lambda t, c, p: f"={c}{R['recM']}+{c}{R['recS']}+{c}{R['recP']}", bold=True)
        rf = a("refE") if k == "E" else a("refM")
        R["ref"] = line("Возвраты", lambda t, c, p: f"=-({c}{R['recM']}*{rf}+{c}{R['recS']}*{a('refS')}+{c}{R['recP']}*{a('refM')})")
        R["fee"] = line("Комиссии за приём денег", lambda t, c, p: f"=-(({c}{R['recM']}+{c}{R['recP']})*{fee}+{c}{R['recS']}*{feeS})")
        net = lambda c: f"({c}{R['rec']}+{c}{R['ref']})"
        R["tax"] = line("УСН (взносы ИП засчитываются в налог)", lambda t, c, p: f"=-{net(c)}*{a('usn')}")
        def vat(t, c, p):
            y0 = CF if t < 12 else L(C0 + 12)
            cum = f"SUM({y0}{R['rec']}:{p}{R['rec']})+SUM({y0}{R['ref']}:{p}{R['ref']})" if t not in (0, 12) else "0"
            prev = f"SUM({CF}{R['rec']}:{D27}{R['rec']})+SUM({CF}{R['ref']}:{D27}{R['ref']})" if t >= 12 else "0"
            return f"=-IF(OR({cum}>{a('vatlim')},{prev}>{a('vatlim')}),{net(c)}*{a('vat')}/(1+{a('vat')}),0)"
        R["vat"] = line("НДС после порога", vat)
        R["chk"] = line("Проверка решений", lambda t, c, p: f"=-IF({c}{R['recP']}>0,{c}{R['recP']}/{a('pro')}*{a('credits')}*{a('use')}*{a('chk')},0)")
        R["srv"] = line("Хостинг и поддержка", lambda t, c, p: f"=-({c}{R['actM']}+{c}{R['actS']})*{a('srv')}" + (f"-{c}{R['regs']}*{a('srvF')}" if k == "D" else ""))
        R["ctr"] = line("Вклад до рекламы", lambda t, c, p: f"={c}{R['rec']}+SUM({c}{R['ref']}:{c}{R['srv']})", bold=True)
        R["ads"] = line("Реклама", lambda t, c, p: f"=-{c}{ads}")
        lic = {"C": 0, "P": 7}.get(k)
        R["fix"] = line("Постоянные и разовые расходы", lambda t, c, p: f"=-({a('fix1') if t < 8 else a('fix2')}+{a('own')}" + (f"+{a('start')}" if t == 0 else "") + (f"+{a('lic')}" if t == lic else "") + ")")
        def top(t, c, p):
            if t not in (11, 17): return 0
            y0, part = (CF, "") if t == 11 else (L(C0 + 12), "/2")
            y = f"(SUM({y0}{R['rec']}:{c}{R['rec']})+SUM({y0}{R['ref']}:{c}{R['ref']}))"
            return f"=-MAX(0,{a('ipfix')}{part}+{a('ip1')}*MAX(0,{y}-300000)-{a('usn')}*{y})"
        R["top"] = line("Доплата взносов ИП сверх налога", top)
        R["cf"] = line("Денежный поток", lambda t, c, p: f"={c}{R['ctr']}+{c}{R['ads']}+{c}{R['fix']}+{c}{R['top']}", bold=True)
        R["cum"] = line("Накоплено", lambda t, c, p: f"={c}{R['cf']}" + (f"+{p}{row[0] - 1}" if t else ""), total=False, bold=True)
        for kk, n in R.items(): REF[k, kk] = n
    REF["ads"], REF["yr"], REF["mo"] = ads, yr, mo
    ws.column_dimensions["A"].width, ws.column_dimensions["B"].width = 50, 2
    for t in range(N + 1): ws.column_dimensions[L(C0 + t)].width = 12
    ws.freeze_panes = f"{CF}6"


for sc, col in zip(SCEN, "BCD"): calc_sheet(sc, col)

# ── Сводка ──────────────────────────────────────────────────────────────
W = wb.create_sheet("Сводка", 0)
W["A1"] = "Сводка: 18 месяцев, январь 2027 – июнь 2028"; W["A1"].font = TITLE
W["A2"] = "Все числа считаются из листов сценариев. Зарплата владельца по умолчанию 0. LTV — вклад с одного платящего после возвратов, комиссий, налога, проверки и поддержки, до рекламы."
W["A2"].font, W["A2"].alignment = BLACK, WRAP; W.merge_cells("A2:L2"); W.row_dimensions[2].height = 30
HD = ["Модель", "Поступления, ₽", "Платящих", "LTV, ₽", "CAC (вся реклама / все платящие), ₽", "LTV / CAC", "CAC только из рекламы, ₽",
      "Накоплено к 06.2028, ₽", "Самый глубокий минус, ₽", "Окупается навсегда с", "Нужно платящих за 18 мес., чтобы выйти в ноль", "Рентабельность поступлений"]
SUMROW = {}
r = 4
for sc, col in zip(SCEN, "BCD"):
    W.cell(r, 1, f"{sc} сценарий").font = BOLD; r += 1
    for i, h in enumerate(HD, 1):
        c = W.cell(r, i, h); c.font, c.fill, c.alignment = HEAD, DARK, WRAP
    W.row_dimensions[r].height = 58; r += 1
    for k, name in MODELS:
        q = lambda kk, c=CT: f"'{sc}'!{c}{REF[k, kk]}"
        a = lambda kk: f"'Допущения'!{col}{ROW[kk]}"
        cum = f"'{sc}'!{CF}{REF[k, 'cum']}:{CL}{REF[k, 'cum']}"
        conv = {"A": "convA", "B": "convB", "C": "convA", "D": "convD", "E": "convE", "P": "convA"}[k]
        idx = f"SUMPRODUCT(MAX(({cum}<0)*(COLUMN({cum})-{C0 - 1})))"
        vals = [name, f"={q('rec')}", f"={q('new')}", f"={q('ctr')}/{q('new')}", f"=-{q('ads')}/{q('new')}", f"=D{r}/E{r}",
                f"={a('cpl')}/{a(conv)}" + (f"*{a('cplD')}" if k == "D" else ""), f"={q('cum', CL)}", f"=MIN({cum})",
                f'=IF({idx}={N},"не окупается",TEXT(INDEX(\'{sc}\'!{CF}{REF["mo"]}:{CL}{REF["mo"]},{idx}+1),"00")&"."&INDEX(\'{sc}\'!{CF}{REF["yr"]}:{CL}{REF["yr"]},{idx}+1))',
                f'=IF(D{r}>E{r},-({q("fix")}+{q("top")})/(D{r}-E{r}),"не выходит")', f"=H{r}/B{r}"]
        for i, (v, f) in enumerate(zip(vals, [None, RUB, NUM, RUB, RUB, X, RUB, RUB, RUB, None, NUM, PCT]), 1):
            c = W.cell(r, i, v); c.font = BOLD if k == "P" else BLACK
            if f: c.number_format = f
            if k == "P": c.fill = SOFT
        SUMROW[sc, k] = r; r += 1
    r += 1
W.column_dimensions["A"].width = 48
for i in range(2, 13): W.column_dimensions[L(i)].width = 17
W.freeze_panes = "B4"

# ── Один платёж ─────────────────────────────────────────────────────────
Z = wb.create_sheet("Один платёж", 1)
Z["A1"] = "Куда уходит один платёж (базовый сценарий)"; Z["A1"].font = TITLE
b = lambda k: f"'Допущения'!$C${ROW[k]}"
fee = f"({b('sbp')}*{b('feeQ')}+(1-{b('sbp')})*{b('feeC')})"
feeS = f"({b('inst')}*{b('feeI')}+(1-{b('inst')})*{fee})"
qa = lambda k, kk, c=CT: f"'Базовый'!{c}{REF[k, kk]}"
pays = f"({qa('A', 'recM')}/{b('price')}/{qa('A', 'new')})"
for i, h in enumerate(["", "Месяц подписки", "Сезон, покупка в феврале", "Сезон, покупка в сентябре", "Пакет проверок"], 1):
    c = Z.cell(3, i, h); c.font, c.fill, c.alignment = HEAD, DARK, WRAP
seas = f"ROUND({b('price')}*(1-{b('disc')}),-1)"
T = [
    ("Ученик платит", [f"={b('price')}", f"={seas}*5", f"={seas}*10", f"={b('pro')}"]),
    ("Возвраты", [f"=B4*{b('refM')}", f"=C4*{b('refS')}", f"=D4*{b('refS')}", f"=E4*{b('refM')}"]),
    ("Комиссия", [f"=B4*{fee}", f"=C4*{feeS}", f"=D4*{feeS}", f"=E4*{fee}"]),
    ("Налог УСН 6%", [f"=({c}4-{c}5)*{b('usn')}" for c in "BCDE"]),
    ("Проверка решений", [0, 0, 0, f"={b('credits')}*{b('use')}*{b('chk')}"]),
    ("Хостинг и поддержка", [f"={b('srv')}", f"={b('srv')}*5", f"={b('srv')}*10", 0]),
    ("Реклама", [f"=-{qa('A', 'ads')}/{qa('A', 'new')}/{pays}", f"=-{qa('P', 'ads')}/{qa('P', 'new')}", f"=-{qa('P', 'ads')}/{qa('P', 'new')}", 0]),
    ("Остаётся на постоянные расходы и прибыль", [f"={c}4-SUM({c}5:{c}10)" for c in "BCDE"]),
]
for i, (n, vs) in enumerate(T):
    Z.cell(4 + i, 1, n).font = BOLD if i in (0, 7) else BLACK
    for j, v in enumerate(vs):
        c = Z.cell(4 + i, 2 + j, v); c.number_format, c.font = RUB, BOLD if i in (0, 7) else BLACK
Z["A13"] = "Среднее число оплат одного подписчика"; Z["B13"] = f"={pays}"; Z["B13"].number_format = "0.0"
Z["A14"] = "Реклама на месяц подписки = CAC / среднее число оплат. Для сезона CAC взят из плана (подписка или сезон на выбор)."
for c in ("A13", "B13", "A14"): Z[c].font = BLACK
Z.column_dimensions["A"].width = 64
for c in "BCDE": Z.column_dimensions[c].width = 19

# Когорты: подписка против сезона для пришедших в феврале и в сентябре
for i, h in enumerate(["Вклад одного платящего до рекламы, ₽", "Подписка", "Сезон", "Сезон / подписка", "Оплат у подписчика"], 1):
    c = Z.cell(17, i, h); c.font, c.fill, c.alignment = HEAD, DARK, WRAP
per = f"({b('price')}*((1-{b('refM')})*(1-{b('usn')})-{fee})-{b('srv')})"
for i, (n, full, col) in enumerate([("Пришёл в феврале", 4, "C"), ("Пришёл в сентябре", 9, "D")]):
    q = f"(1-{b('churn')})"
    r = 18 + i
    Z.cell(r, 1, n)
    Z.cell(r, 5, f"=(1-{q}^{full})/{b('churn')}+{q}^{full}*{b('june')}")
    Z.cell(r, 2, f"=E{r}*{per}")
    Z.cell(r, 3, f"={col}4-SUM({col}5:{col}9)")
    Z.cell(r, 4, f"=C{r}/B{r}-1")
    for j, f in enumerate([None, RUB, RUB, PCT, "0.0"], 1):
        Z.cell(r, j).font = BLACK
        if f: Z.cell(r, j).number_format = f

# Второй предмет
Z["A22"] = "Когда окупится второй предмет (в основной расчёт не входит)"; Z["A22"].font = BOLD
for i, (n, v, f, inp) in enumerate([
    ("Бюджет на контент предмета, ₽ (допущение)", 300000, RUB, True),
    ("Тариф «Пара», ₽ в месяц (landing.json)", 2490, RUB, True),
    ("Прибавка к одной оплате после возвратов, комиссии и налога, ₽", f"=(B24-{b('price')})*((1-{b('refM')})*(1-{b('usn')})-{fee})", RUB, False),
    ("Прибавка за сезон с пришедшего в сентябре, ₽", "=B25*E19", RUB, False),
    ("Нужно учеников с двумя предметами, чтобы вернуть бюджет", "=ROUNDUP(B23/B26,0)", NUM, False),
]):
    Z.cell(23 + i, 1, n).font = BLACK
    c = Z.cell(23 + i, 2, v); c.number_format, c.font = f, BLUE if inp else BLACK
    if inp: c.fill = YEL

# ── Чувствительность ────────────────────────────────────────────────────
Q = wb.create_sheet("Чувствительность", 2)
Q["A1"] = "План, базовый сценарий: накоплено к 06.2028 при другой цене и конверсии, ₽"; Q["A1"].font = TITLE
Q["A2"] = "Каждая ячейка меняет только цену и конверсию. Реклама и отток те же. НДС здесь не учтён: в сетке поступления ниже порога. Меняйте синие числа."
Q["A2"].font = BLACK
sc = "Базовый"
y27 = lambda kk: f"SUM('{sc}'!${CF}${REF['P', kk]}:${D27}${REF['P', kk]})"
y28 = lambda kk: f"SUM('{sc}'!${L(C0 + 12)}${REF['P', kk]}:${CL}${REF['P', kk]})"
prices, convs = [990, 1290, 1490, 1790, 1990], [0.04, 0.06, 0.08, 0.10, 0.12]


def cell_formula(pc, cc):
    km, k = f"{pc}/{b('price')}", f"({cc}/{b('convA')})"
    ks = f"ROUND({pc}*(1-{b('disc')}),-1)/{seas}"
    def net(y): return f"({k}*({km}*{y('recM')}*(1-{b('refM')})+{ks}*{y('recS')}*(1-{b('refS')})+{y('recP')}*(1-{b('refM')})))"
    fees = f"{k}*(({km}*({y27('recM')}+{y28('recM')})+{y27('recP')}+{y28('recP')})*{fee}+{ks}*({y27('recS')}+{y28('recS')})*{feeS})"
    top = lambda y, part: f"MAX(0,{b('ipfix')}{part}+{b('ip1')}*MAX(0,{net(y)}-300000)-{b('usn')}*{net(y)})"
    costs = "+".join(f"'{sc}'!${CT}${REF['P', kk]}" for kk in ("ads", "fix"))
    return (f"=({net(y27)}+{net(y28)})*(1-{b('usn')})-{fees}+{k}*('{sc}'!${CT}${REF['P', 'chk']}+'{sc}'!${CT}${REF['P', 'srv']})"
            f"+{costs}-{top(y27, '')}-{top(y28, '/2')}")


Q["A4"] = "Конверсия \\ Цена, ₽ в месяц"
for i in range(1, 7): Q.cell(4, i).fill = SOFT; Q.cell(4, i).font = BOLD
for j, p in enumerate(prices): c = Q.cell(4, 2 + j, p); c.font, c.number_format = BLUE, RUB
for i, v in enumerate(convs):
    c = Q.cell(5 + i, 1, v); c.font, c.number_format = BLUE, PCT
    for j in range(5):
        c = Q.cell(5 + i, 2 + j, cell_formula(f"{L(2 + j)}$4", f"$A{5 + i}")); c.font, c.number_format = BLACK, RUB
Q.conditional_formatting.add("B5:F9", CellIsRule(operator="lessThan", formula=["0"], fill=PatternFill("solid", bgColor="F8D7C9")))
Q.conditional_formatting.add("B5:F9", CellIsRule(operator="greaterThanOrEqual", formula=["0"], fill=PatternFill("solid", bgColor="CFE3F5")))
Q["A11"] = "Проверка: ячейка с текущей ценой и конверсией минус лист «Базовый» (должно быть 0)"
Q["B11"] = cell_formula(b("price"), b("convA")) + f"-'{sc}'!{CL}{REF['P', 'cum']}"
Q["A12"] = "Конверсия, при которой план выходит в ноль к 06.2028, по каждой цене (между точками сетки — по прямой)"
for j in range(5):
    c = L(2 + j)
    # точка нуля между первой и последней строками сетки
    Q[f"{c}12"] = f"=$A$5-{c}5*($A$9-$A$5)/({c}9-{c}5)"
    Q[f"{c}12"].number_format, Q[f"{c}12"].font = PCT, BLACK
for c in ("A11", "B11", "A12"): Q[c].font, Q[c].alignment = BLACK, WRAP
Q["B11"].number_format = "0.00"
Q.column_dimensions["A"].width = 46
for i in range(2, 7): Q.column_dimensions[L(i)].width = 15

# ── Влияние допущений (снимок, не формулы) ──────────────────────────────
V = wb.create_sheet("Влияние допущений", 3)
V["A1"] = "План: накоплено к 06.2028, если изменить одно допущение, ₽"; V["A1"].font = TITLE
V["A2"] = "Снимок на 30.12.2026, не пересчитывается. Как получен: в столбец «Базовый» по одному подставлены осторожное и оптимистичное значения."
V["A2"].font = BLACK
SNAP_BASE, SNAP = 41442, [
    ('Цена регистрации', 500, 350, 220, -1383390, 2847931),
    ('Конверсия в первую оплату', 0.05, 0.08, 0.11, -1739598, 1822483),
    ('Бесплатные регистрации', 0.15, 0.3, 0.5, -506570, 772126),
    ('Отток в месяц', 0.3, 0.2, 0.12, -453677, 589209),
    ('Доля с пакетом проверок', 0.08, 0.15, 0.22, -144998, 227883),
    ('Доля выбравших сезон', 0.25, 0.4, 0.5, -147534, 167427),
    ('Возвраты по сезону', 0.18, 0.1, 0.06, -153404, 138866),
]
for i, h in enumerate(["Допущение", "Осторожное", "Базовое", "Оптимистичное", "Итог при осторожном", "Итог при оптимистичном"], 1):
    c = V.cell(4, i, h); c.font, c.fill, c.alignment = HEAD, DARK, WRAP
for i, rw in enumerate(SNAP):
    for j, v in enumerate(rw, 1):
        c = V.cell(5 + i, j, v); c.font = BLACK
        c.number_format = RUB if j > 4 or (isinstance(v, (int, float)) and v > 1) else PCT
V.cell(6 + len(SNAP), 1, "База").font = BOLD
V.cell(6 + len(SNAP), 5, SNAP_BASE).number_format = RUB
V.column_dimensions["A"].width = 32
for c in "BCDEF": V.column_dimensions[c].width = 18

# ── Источники ───────────────────────────────────────────────────────────
U = wb.create_sheet("Источники")
SRC = [
    ("Цены конкурентов на ЕГЭ-2027", "Цены проверены 29.12.2026", "https://shkoloved.ru/sravnenie/"),
    ("Умскул, профильная математика; курсы 100балльного", "29.12.2026", "https://kurs-radar.pro/ege-profil-matematika-umskul.html"),
    ("Прорешай: 390 ₽ в месяц, тренажёр", "поиск 30.12.2026", "https://proreshay.ru/"),
    ("Регистрации на ЕГЭ-2026: профильная математика более 371 тыс.", "02.2026", "https://obrnadzor.gov.ru/news/estestvenno-nauchnye-predmety-i-profilnaya-matematika-prodolzhayut-nabirat-populyarnost-u-sdayushhih-ege/"),
    ("План основного дня ЕГЭ-2026: профиль около 341 тыс.", "08.06.2026", "https://ria.ru/20260608/ege-2097586040.html"),
    ("Топ-100 EdTech: 119 млрд ₽ за 9 месяцев 2026, +12,1%", "III кв. 2026", "https://www.sostav.ru/publication/vyruchka-krupnejshikh-edtech-kompanij-vyrosla-na-11-6-v-tretem-kvartale-88265.html"),
    ("Средняя зарплата, январь–август 2026", "08.2026", "https://roschart.ru/zarplata"),
    ("Расходы семей на репетиторов: 5–6 тыс. ₽ в неделю (SuperJob через РБК)", "22.04.2026", "https://ngs.ru/text/education/2026/04/22/76379365/"),
    ("Ключевая ставка 14%, инфляция 7,8%", "18.12.2026", "https://frankmedia.ru/322182"),
    ("НДС на УСН, взносы ИП на 2027 год", "23.11.2026", "https://www.klerk.ru/blogs/mva/715570/"),
    ("Лимиты УСН, НДС, НПД и патента на 2027 год", "18.11.2026", "https://rezhimo.ru/zhurnal/nalogi-ip-2027-chto-izmenitsya"),
    ("Тарифы Робокассы", "30.12.2026", "https://robokassa.com/tariffs/"),
    ("Тарифы ЮKassa", "30.12.2026", "https://yookassa.ru/fees/"),
    ("СБП: предел 0,4% для образования", "20.03.2023", "https://cbr.ru/PSystem/payment_system/2023-03-17/"),
    ("СБП: привязка счёта и подписки", "03.12.2026", "https://cbr.ru/PSystem/sfp/"),
    ("Автосписания, закон 376-ФЗ с 01.03.2026", "03.2026", "https://habr.com/ru/articles/1005766/"),
    ("Рассрочка, закон 283-ФЗ с 01.04.2026", "27.03.2026", "https://robokassa.com/blog/news/regulirovanie-bnpl-i-rassrochki-v-rossii/"),
    ("Рассрочка от самой школы", "30.07.2026", "https://bnlegal.ru/stati/reklama-rassrochki-na-kursy-283-fz/"),
    ("Запрет рекламы в Telegram и YouTube с 01.01.2027", "24.12.2026", "https://habr.com/ru/articles/1123912/"),
    ("Маркировка и сбор 3%", "09.09.2026", "https://optimism.ru/blog/belaya-reklama-i-tri-rezhima/"),
    ("Лицензия для ИП с педагогами (ст. 91 закона 273-ФЗ)", "2026", "https://advokat495.ru/news/litsenzirovanie-obrazovatelnoy-deyatelnosti-kogda-ne-nuzhna-litsenziya/"),
    ("Кейс: 402 ₽ за заявку, посевы для ЕГЭ-школы", "осень 2025", "https://yagla.ru/blog/targetirovannaja-reklama/12-mln--na-telegram-posevy-kak-ya-privel-3-tysyachi-lidov-dlya-onlayn-shkoly-egeoge-i-okupil-vlojeniya-v-3-raza--2511u117921/"),
    ("Кейс: 133 ₽ за регистрацию, прогноз 115 оплат", "04.09.2025", "https://vc.ru/marketing/2196801-kak-my-privlekli-2291-uchenika-v-onlajn-shkolu-podgotovki-k-ege"),
]
for i, h in enumerate(["Что", "Дата данных", "Ссылка"], 1): c = U.cell(1, i, h); c.font, c.fill = HEAD, DARK
for i, s in enumerate(SRC, 2):
    for j, v in enumerate(s, 1): U.cell(i, j, v).font = BLACK
    U.cell(i, 3).hyperlink = s[2]
for c, w in zip("ABC", (70, 26, 110)): U.column_dimensions[c].width = w

wb.move_sheet("Допущения", offset=-(wb.index(A)))
for ws in wb: ws.sheet_view.showGridLines = False
wb.active = 0
wb.save(OUT)
if __name__ == "__main__":
    import json
    refs = {f"{k[0]}.{k[1]}" if isinstance(k, tuple) else k: v for k, v in REF.items()}
    if len(sys.argv) > 2:
        json.dump({"ref": refs, "sum": {f"{s}.{m}": n for (s, m), n in SUMROW.items()}, "row": ROW}, open(sys.argv[2], "w", encoding="utf8"), ensure_ascii=False)
    print("Готово:", OUT)
