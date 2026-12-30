"""Все шаблоны по номерам ЕГЭ"""
import importlib

from app.bankgen.core import Template

# n01–n19 — номера ЕГЭ; rv и model — № 6 и № 17 из проекта КИМ 2027, в утверждённую версию не вошли (скрыты)
MODULES = [f'app.bankgen.n{n:02d}' for n in range(1, 20)] + ['app.bankgen.manual', 'app.bankgen.rv', 'app.bankgen.model']

TEMPLATES: dict[int, list[Template]] = {}
_EXTRA: list[tuple[Template, int]] = []

for name in MODULES:
    try:
        module = importlib.import_module(name)
    except ModuleNotFoundError as e:
        if e.name != name:
            raise
        continue
    for t in getattr(module, 'TEMPLATES', []):
        TEMPLATES.setdefault(t.number, []).append(t)
    _EXTRA.extend(getattr(module, 'EXTRA', []))


def extra_templates() -> list[tuple[Template, int]]:
    """(шаблон, сколько аналогов) — прототипы без задания-оригинала в открытом банке ФИПИ"""
    return _EXTRA
