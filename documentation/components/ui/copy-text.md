# Копирование в буфер

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| Статус | ✅ канонический |
| Когда брать | скопировать ссылку/текст по кнопке |
| Поведение | `blog/static/blog/js/misc.js` |
| Признак в шаблоне | `data-copy-text\b` |

**Где используется** (2):

- `blog/partials/_experience_block.html`
- `blog/partials/_role_invitation_created.html`
<!-- generated:end -->

## Что это и как выглядит

Кнопка «Скопировать» (ссылка, текст опыта): кладёт текст в буфер и коротко подсвечивает
кнопку («Скопировано», `flashCopied`). `data-share-url` работает так же — копирует ссылку.

## Как подключить (разметка)

`<button type="button" data-copy-text="{{ text }}">Скопировать</button>` или
`<button type="button" data-share-url="{{ url }}">Скопировать ссылку</button>`.

## Подводные камни

- Текст для копирования собирай на сервере и клади в атрибут; не склеивай его в JS.
