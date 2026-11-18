"""Спецификации (SDD): требования с ID в documentation/specs, тесты ссылаются на них.

Бизнес-смысл: новая функциональность идёт по цепочке «требование → тест → код».
Требование нельзя объявить реализованным без теста, а тест не может ссылаться на
требование, которого нет (опечатка или удалённое требование — сразу видно).
"""
from django.test import SimpleTestCase

from blog.devdocs import specs

SPEC = """# Заявки

## REQ-APP-001: Подача только с заполненным профилем
Статус: реализовано

Когда у волонтёра не заполнены ФИО, Telegram или телефон, система не принимает заявку
и предлагает заполнить профиль.

## REQ-APP-002: Черновое требование
Статус: черновик

Текст.
"""


class ParseTests(SimpleTestCase):
    def test_requirements_parsed_with_status(self):
        reqs = specs.parse(SPEC, "documentation/specs/applications.md")
        self.assertEqual([r["id"] for r in reqs], ["REQ-APP-001", "REQ-APP-002"])
        self.assertEqual(reqs[0]["status"], "реализовано")
        self.assertEqual(reqs[0]["title"], "Подача только с заполненным профилем")

    def test_problems_detect_unknown_reference_untested_and_duplicates(self):
        reqs = specs.parse(SPEC, "a.md") + specs.parse("## REQ-APP-001: Дубль\nСтатус: черновик\n", "b.md")
        refs = {"REQ-APP-999": ["blog/tests/test_x.py"]}
        problems = specs.problems(reqs, refs)
        text = "\n".join(problems)
        self.assertIn("REQ-APP-999", text)            # ссылка на несуществующее
        self.assertIn("REQ-APP-001", text)            # реализовано без теста + дубль
        self.assertNotIn("REQ-APP-002", text)         # черновик без теста — норма


class RealSpecsTests(SimpleTestCase):
    """Сторож на живых спеках и тестах проекта."""

    def test_specs_and_test_references_are_consistent(self):
        self.assertEqual(specs.problems(specs.all_requirements(), specs.test_references()), [])
