# Нативный <select multiple>

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| Статус | ⛔ устаревший → [chip-select](chip-select.md) |
| Когда брать | — не использовать в новом коде |
| Поведение | `браузер` |
| Признак в шаблоне | `<select\b[^>]*\bmultiple\b` |

**Где используется** (0):

- нигде
<!-- generated:end -->

## Почему устаревший

Голый видимый `<select multiple>` неудобен (Ctrl+клик, нет поиска) и выглядит иначе, чем
остальная платформа. Новое использование валит `blog.tests.test_devdocs_pages`.

Скрытый `<select multiple>` как **источник данных для chip-select** — это нормально, так
chip-select и устроен; детектор такие случаи не считает.

## Чем заменить

[chip-select](chip-select.md) (или [user-picker](user-picker.md) для людей).
