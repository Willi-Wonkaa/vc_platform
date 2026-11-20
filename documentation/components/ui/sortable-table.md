# Сортируемая таблица

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
| | |
|---|---|
| Статус | ✅ канонический |
| Когда брать | список/таблица с сортировкой и скрытием колонок |
| Поведение | `blog/static/blog/js/tables.js` |
| Признак в шаблоне | `data-sortable\b` |

**Где используется** (23):

- `blog/event_detail.html`
- `blog/event_group_dashboard.html`
- `blog/event_group_roster.html`
- `blog/event_list.html`
- `blog/partials/_experience_block.html`
- `blog/partials/_pool_table.html`
- `blog/partials/_report_dobro.html`
- `blog/partials/_report_tables.html`
- `blog/partials/_role_invitation_detail.html`
- `blog/partials/_settings_categories.html`
- `blog/partials/_settings_hard_ban.html`
- `blog/partials/_settings_locations.html`
- `blog/partials/_settings_organizations.html`
- `blog/partials/_settings_organizers.html`
- `blog/partials/_settings_perks.html`
- `blog/partials/_volunteer_wishes_table.html`
- `blog/pending_applications.html`
- `blog/position_list.html`
- `blog/profile_manage.html`
- `blog/profile_self.html`
- `blog/role_invitations.html`
- `blog/tech_notifications.html`
- `blog/user_list.html`
<!-- generated:end -->

## Что это и как выглядит

Таблица-список с сортировкой по клику на заголовок, скрытием/возвратом колонок и
адаптивной вёрсткой (`responsive-table`).

## Как подключить (разметка)

```django
<table class="responsive-table" data-sortable data-hideable-columns>
  <thead><tr>
    <th data-sort-key="name">ФИО</th>
    <th data-sort-key="hours" data-sort-default="desc">Часы</th>  {# asc | desc #}
  </tr></thead>
  <tbody>
    <tr><td>{{ u.full_name }}</td><td data-sort-value="{{ u.total_hours }}">{{ u.total_hours }}</td></tr>
  </tbody>
</table>
```

- `data-sort-key` на `th` — колонка сортируемая; `data-sort-default` — начальная сортировка.
- `data-sort-value` на `td` — значение для сортировки, если отображаемый текст не годится (даты, числа с единицами).
- Панель колонок и фильтров отчёта — `<div data-report-tools data-table="#id">`.

## Когда НЕ использовать

- Тысячи строк — добавь [infinite-scroll](infinite-scroll.md) и серверный поиск ([table-search](table-search.md)).

## Подводные камни

- Меняешь значение ячейки из JS — обнови и `data-sort-value` (как в `misc.js` для часов/явки).
