"""Тексты бота живут в tg_bot/templates_text/<раздел>/<сообщение>.txt (решение
2026-11-13): кастомные эмодзи Telegram пишутся в шаблоне шорткодом `:pin:` и
разворачиваются загрузчиком в `<tg-emoji>`; выключатель TG_CUSTOM_EMOJI оставляет
обычные эмодзи (если Telegram не даст боту кастомные — сообщения не сломаются).

Страховка переноса: каждый вызов `render()` в коде ссылается на существующий файл и
передаёт ровно те плейсхолдеры, что есть в шаблоне, — иначе KeyError прилетел бы
только у живого пользователя."""
import ast
import re
import string
from pathlib import Path

from django.test import SimpleTestCase, override_settings

from tg_bot import emoji
from tg_bot.templates_loader import TEMPLATES_DIR, render, template_fields

ROOT = Path(__file__).resolve().parents[2]
SHORTCODE = re.compile(r':([a-z][a-z0-9_]*):')


def templates():
    return sorted(TEMPLATES_DIR.rglob('*.txt'))


def render_calls():
    """(файл, строка, шаблон, {kwargs} | None если есть **ctx) по всему коду бота и сайта."""
    sources = [*(ROOT / 'tg_bot').rglob('*.py'), *(ROOT / 'blog').rglob('*.py')]
    for path in sources:
        if 'tests' in path.parts or '__pycache__' in path.parts:
            continue
        tree = ast.parse(path.read_text(encoding='utf-8'))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            name = node.func.id if isinstance(node.func, ast.Name) else getattr(node.func, 'attr', '')
            if name != 'render' or not node.args or not isinstance(node.args[0], ast.Constant):
                continue
            if not isinstance(node.args[0].value, str):
                continue
            kwargs = {k.arg for k in node.keywords}
            yield path.relative_to(ROOT), node.lineno, node.args[0].value, (None if None in kwargs else kwargs)


class CustomEmojiTests(SimpleTestCase):
    @override_settings(TG_CUSTOM_EMOJI=True)
    def test_shortcode_becomes_telegram_custom_emoji(self):
        emoji_id, fallback = emoji.EMOJI['pin']
        text = emoji.expand('Где? :pin: Лужники')
        self.assertEqual(text, f'Где? <tg-emoji emoji-id="{emoji_id}">{fallback}</tg-emoji> Лужники')

    @override_settings(TG_CUSTOM_EMOJI=False)
    def test_switch_off_leaves_plain_emoji(self):
        self.assertEqual(emoji.expand(':pin: Лужники'), f"{emoji.EMOJI['pin'][1]} Лужники")

    def test_times_links_and_unknown_words_are_untouched(self):
        source = 'Смена 07:15–17:00, https://dobro.ru/event/1 и :нечто: :unknown_code:'
        self.assertEqual(emoji.expand(source), source)

    def test_every_pool_entry_has_numeric_id_and_fallback(self):
        for name, (emoji_id, fallback) in emoji.EMOJI.items():
            self.assertRegex(emoji_id, r'^\d{15,20}$', name)
            self.assertTrue(fallback.strip(), name)

    @override_settings(TG_CUSTOM_EMOJI=True)
    def test_render_expands_shortcodes_but_not_values(self):
        """Шорткод в шаблоне — эмодзи; такой же текст в подставленном значении (название
        меро от пользователя) остаётся как есть."""
        text = render('common/place', place='Зона :pin:')
        self.assertIn('<tg-emoji', text)
        self.assertTrue(text.endswith('Зона :pin:'))


class TemplateFilesTests(SimpleTestCase):
    def test_templates_are_grouped_by_section(self):
        loose = [p.name for p in TEMPLATES_DIR.glob('*.txt')]
        self.assertEqual(loose, [], 'шаблоны лежат в подпапках разделов')

    def test_every_shortcode_in_templates_is_in_the_pool(self):
        unknown = []
        for path in templates():
            for code in SHORTCODE.findall(path.read_text(encoding='utf-8')):
                if code not in emoji.EMOJI:
                    unknown.append(f'{path.relative_to(TEMPLATES_DIR)}: :{code}:')
        self.assertEqual(unknown, [])

    def test_every_render_call_matches_its_template(self):
        problems = []
        calls = list(render_calls())
        self.assertGreater(len(calls), 100)
        for path, line, template, kwargs in calls:
            file = TEMPLATES_DIR / f'{template}.txt'
            if not file.exists():
                problems.append(f'{path}:{line}: нет шаблона {template}')
                continue
            if kwargs is None:
                continue
            fields = template_fields(template)
            if fields != kwargs:
                problems.append(f'{path}:{line}: {template} ждёт {sorted(fields)}, передано {sorted(kwargs)}')
        self.assertEqual(problems, [])

    def test_every_template_is_used(self):
        used = {template for _, _, template, _ in render_calls()}
        unused = [str(p.relative_to(TEMPLATES_DIR).with_suffix('')).replace('\\', '/') for p in templates()]
        self.assertEqual([t for t in unused if t not in used], [])

    def test_templates_have_no_format_errors(self):
        for path in templates():
            list(string.Formatter().parse(path.read_text(encoding='utf-8')))
