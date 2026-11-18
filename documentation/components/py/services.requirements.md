# `services.requirements`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `blog/services/requirements.py`

> Проверка соответствия волонтёра требованиям мероприятия при подаче заявки.

| Публичное имя | Строка | Описание |
|---|---|---|
| `age_of(birthday, today)` | 23 | Полных лет на сегодня (по Москве); None — дата не указана или в будущем. |
| `check_application_requirements(event, user)` | 32 | Возвращает {'auto_reject': bool, 'reasons': [str, ...], 'unknown_age': bool}. |
<!-- generated:end -->

## Когда использовать

## Заметки
