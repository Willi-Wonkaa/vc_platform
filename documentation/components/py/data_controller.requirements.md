# `data_controller.requirements`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/requirements.py`

> Доступ к данным: требования мероприятий, их привязка к меро и исключения по юзерам.

| Публичное имя | Строка | Описание |
|---|---|---|
| `create_requirement(title, description)` | 13 |  |
| `add_requirement_to_event(event, requirement)` | 17 |  |
| `create_user_exception(user, requirement, reason)` | 21 |  |
| `get_requirements(title_filter)` | 25 |  |
| `get_event_requirements_map(event_id)` | 32 |  |
| `user_has_requirement_exception(user, requirement)` | 39 | Отмечен ли пользователь как несоответствующий требованию (валидация формы). |
| `get_user_exceptions(user_id)` | 44 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
