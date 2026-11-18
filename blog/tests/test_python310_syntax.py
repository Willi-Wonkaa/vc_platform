"""CI и прод могут работать на Python 3.10: код не должен использовать синтаксис 3.12
(обратный слэш или те же кавычки внутри выражения f-строки). Локально стоит 3.12 и такую
ошибку не видно — этот тест ловит её до CI (2026-11-18: упал CI из-за devdocs/journeys.py)."""
import ast
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase

ROOTS = ("blog", "tg_bot", "data_base", "ops_bot", "myproject")


def _fstring_exprs(src):
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.JoinedStr):
            for v in node.values:
                if isinstance(v, ast.FormattedValue):
                    yield node, v


class Python310FStringTests(SimpleTestCase):
    def test_no_backslash_inside_fstring_expressions(self):
        bad = []
        for root in ROOTS:
            for p in sorted((Path(settings.BASE_DIR) / root).rglob("*.py")):
                src = p.read_text(encoding="utf-8")
                for _, v in _fstring_exprs(src):
                    seg = ast.get_source_segment(src, v.value) or ""
                    if "\\" in seg:
                        bad.append(f"{p.relative_to(settings.BASE_DIR)}:{v.value.lineno}")
        self.assertEqual(bad, [], "обратный слэш в выражении f-строки ломает Python 3.10")
