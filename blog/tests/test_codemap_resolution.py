"""Граф вызовов codemap: связь «кто вызывает» разрешается через импорты, а не по голому имени.

Бизнес-смысл: агент перед правкой смотрит `codemap --impact`. Ложное «подтверждённое»
ребро заставляет его проверять и править лишнее, пропущенное — ломает то, что не проверил.
"""
from django.test import SimpleTestCase

from blog.management.commands.codemap import _Index

FILES = {
    "pkg/a.py": "def save(x):\n    return x\n",
    "pkg/b.py": "def save(x):\n    return x\n",
    "pkg/facade/__init__.py": "from .impl import compute  # noqa\n",
    "pkg/facade/impl.py": "def compute():\n    return 1\n",
    # вызывает save из a через алиас модуля
    "app/one.py": "from pkg import a as store\n\ndef f():\n    store.save(1)\n",
    # вызывает чужой метод .save() у объекта — к pkg.a/pkg.b не относится
    "app/two.py": "def g(obj):\n    obj.save()\n",
    # импорт имени напрямую из b
    "app/three.py": "from pkg.b import save\n\ndef h():\n    save(2)\n",
    # через фасад пакета
    "app/four.py": "from pkg import facade as fc\n\ndef k():\n    fc.compute()\n",
    # импорты, пришедшие через `from ._common import *` (так устроены blog/views и tg_bot/services)
    "app/views/_common.py": "from pkg import a as store\nfrom pkg.b import save\n",
    "app/views/five.py": "from ._common import *  # noqa\n\ndef m():\n    store.save(1)\n\ndef n():\n    save(2)\n",
}


class ResolutionTests(SimpleTestCase):
    def setUp(self):
        self.idx = _Index(sources=FILES)

    def _sure(self, name, def_rel):
        return {(rel, qual) for rel, qual, _, sure in self.idx.callers(name, def_rel=def_rel) if sure}

    def test_module_alias_call_resolves_to_that_module_only(self):
        self.assertEqual(self._sure("save", "pkg/a.py"), {("app/one.py", "f"), ("app/views/five.py", "m")})

    def test_direct_name_import_resolves_to_its_module(self):
        self.assertEqual(self._sure("save", "pkg/b.py"), {("app/three.py", "h"), ("app/views/five.py", "n")})

    def test_method_on_unknown_object_is_not_confirmed(self):
        both = self._sure("save", "pkg/a.py") | self._sure("save", "pkg/b.py")
        self.assertNotIn(("app/two.py", "g"), both)

    def test_call_through_package_facade_is_confirmed(self):
        self.assertEqual(self._sure("compute", "pkg/facade/impl.py"), {("app/four.py", "k")})

    def test_aliases_from_star_import_are_followed(self):
        self.assertIn(("app/views/five.py", "m"), self._sure("save", "pkg/a.py"))
        self.assertIn(("app/views/five.py", "n"), self._sure("save", "pkg/b.py"))
