"""Паспорта страниц и каталог компонентов: генерация, слияние с ручным текстом, сторожа.

Бизнес-смысл: у каждого экрана есть файл-описание, где верхняя часть («паспорт»:
URL, вьюха, шаблоны, доступ, компоненты, пути CJM) всегда точна, потому что
генерируется из кода, а ручной текст ниже не затирается. Каталог компонентов
показывает, чем пользоваться, а устаревшие варианты не могут расползаться дальше.
"""
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase

from blog.devdocs import bot, components, journeys, notifications, pages, specs
from blog.devdocs.markers import merge_generated

BASE = Path(settings.BASE_DIR)


class DetectComponentsTests(SimpleTestCase):
    def test_visible_bare_select_multiple_is_deprecated(self):
        found = components.detect('<select name="x" multiple><option>1</option></select>')
        self.assertIn("select-multiple", found)

    def test_select_multiple_as_chip_select_source_is_fine(self):
        html = ('<div data-chip-select="cols"></div><select multiple name="c" id="cols"></select>'
                '<select id="ev" name="e" multiple hidden></select>')
        found = components.detect(html)
        self.assertIn("chip-select", found)
        self.assertNotIn("select-multiple", found)

    def test_comments_are_ignored(self):
        html = "{% comment %}не сырым <select multiple>{% endcomment %}{# <select multiple> #}"
        self.assertNotIn("select-multiple", components.detect(html))

    def test_registry_marks_deprecated_with_replacement(self):
        dep = components.REGISTRY["select-multiple"]
        self.assertEqual(dep.status, "deprecated")
        self.assertEqual(dep.replaced_by, "chip-select")

    def test_template_closure_follows_includes(self):
        src = {"a.html": "{% include 'p/_b.html' %}", "p/_b.html": '{% include "p/_c.html" with x=1 %}',
               "p/_c.html": "<i data-datepicker>"}
        self.assertEqual(components.template_closure("a.html", src.get),
                         ["a.html", "p/_b.html", "p/_c.html"])


class MarkersTests(SimpleTestCase):
    def test_merge_replaces_only_generated_block(self):
        old = "# Т\n<!-- generated:start -->\nстарое\n<!-- generated:end -->\n\n## Зачем\nручной текст\n"
        new = merge_generated(old, "новое")
        self.assertIn("новое", new)
        self.assertNotIn("старое", new)
        self.assertIn("ручной текст", new)

    def test_merge_into_file_without_markers_prepends_block_after_title(self):
        new = merge_generated("# Т\n\nтекст\n", "паспорт")
        self.assertTrue(new.startswith("# Т\n"))
        self.assertLess(new.index("паспорт"), new.index("текст"))


class ScreensTests(SimpleTestCase):
    def test_login_is_a_screen_with_template_and_journey(self):
        info = {s["name"]: s for s in pages.screens()}
        self.assertIn("login", info)
        self.assertTrue(info["login"]["templates"])
        self.assertTrue(any(j[0] == "volunteer-web" for j in info["login"]["journeys"]))

    def test_partials_and_demo_are_not_screens(self):
        for s in pages.screens():
            self.assertFalse(s["templates"][0].startswith(("blog/partials/", "demo/")), s["name"])


class GeneratedDocsAreFreshTests(SimpleTestCase):
    """Сторож свежести: сгенерированные части доков совпадают с кодом.

    Упал — запусти `python manage.py docs sync` и закоммить изменения в documentation/.
    """

    def test_sync_has_nothing_to_change(self):
        stale = (pages.sync(dry_run=True) + components.sync(dry_run=True) + notifications.sync(dry_run=True) + bot.sync(dry_run=True)
                 + specs.sync(dry_run=True)
                 + journeys.build(BASE / "documentation" / "journeys", dry_run=True))
        self.assertEqual(stale, [], "устарели: " + ", ".join(stale))

    def test_every_page_doc_points_to_existing_url(self):
        names = {s["name"] for s in pages.screens()}
        orphans = [p.name for p in (BASE / "documentation" / "pages").glob("*.md")
                   if p.stem != "README" and pages.name_of(p) not in names]
        self.assertEqual(orphans, [], "страницы без маршрута — удали или переименуй")

    def test_deprecated_components_do_not_spread(self):
        """Храповик: использования устаревших компонентов только убывают."""
        usage = components.deprecated_usage()
        grown = {k: v for k, v in usage.items() if v > components.DEPRECATED_BASELINE.get(k, 0)}
        self.assertEqual(grown, {}, "новое использование устаревшего компонента — возьми канонический "
                                    "(documentation/components/README.md)")
        shrunk = {k: v for k, v in components.DEPRECATED_BASELINE.items() if usage.get(k, 0) < v}
        self.assertEqual(shrunk, {}, "использований стало меньше — уменьши DEPRECATED_BASELINE")
