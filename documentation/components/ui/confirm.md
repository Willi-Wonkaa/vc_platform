# Подтверждение действия

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| Статус | ✅ канонический |
| Когда брать | спросить «точно?» перед опасным действием |
| Поведение | `blog/static/blog/js/misc.js` |
| Признак в шаблоне | `data-confirm\b` |

**Где используется** (15):

- `blog/account_archive.html`
- `blog/event_close.html`
- `blog/event_detail.html`
- `blog/event_group_close.html`
- `blog/legacy_migration_group.html`
- `blog/partials/_event_group_hq.html`
- `blog/partials/_role_section.html`
- `blog/partials/_settings_categories.html`
- `blog/partials/_settings_hard_ban.html`
- `blog/partials/_settings_letters.html`
- `blog/partials/_settings_perks.html`
- `blog/partials/_settings_requirements.html`
- `blog/partials/_volunteer_wishes_table.html`
- `blog/position_list.html`
- `blog/profile_manage.html`
<!-- generated:end -->

## Что это и как выглядит

Подтверждение опасного действия перед отправкой формы: окно с вопросом и кнопками
«Да» / «Отмена» в стиле платформы (не браузерный `confirm()`).

## Как подключить (разметка)

```django
<form method="post" action="{% url 'event_delete' event.pk %}"
      data-confirm="Удалить мероприятие «{{ event.title }}»?">{% csrf_token %} …</form>
```

- `data-confirm-verb` — глагол для массовых действий («применить действие к» N записям).

## Когда НЕ использовать

- Обратимые действия — не спрашивай лишний раз, лучше дай отменить.

## Подводные камни

- Атрибут вешается на `<form>`, а не на кнопку.
