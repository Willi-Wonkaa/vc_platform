# `data_controller.orgs`

<!-- generated:start — не редактировать, обновляет `manage.py docs sync` -->
Файл: `data_base/data_controller/orgs.py`

> Доступ к данным: организации, организаторы, их связи, взаимодействия и локации.

| Публичное имя | Строка | Описание |
|---|---|---|
| `create_organization(name, description)` | 10 |  |
| `create_organizer(first_name, last_name, user, phone, email, telegram_username, vk_username, comments)` | 14 |  |
| `link_organizer_to_organization(organizer, organization)` | 36 |  |
| `organizers_for_organization(organization)` | 40 | Организаторы, связанные с организацией (для initial чипов формы организации). |
| `organizations_for_organizer(organizer)` | 45 |  |
| `sync_organization_organizers(organization, selected)` | 49 | Приводит связи организации к выбранному набору организаторов (форма организации). |
| `sync_organizer_organizations(organizer, selected)` | 58 | Приводит связи организатора к выбранному набору организаций (форма организатора). |
| `create_organizer_interaction(organizer, author, contact_type, note)` | 67 |  |
| `create_location(name)` | 78 |  |
| `get_organizations(name_filter)` | 82 |  |
| `get_organization_by_id(organization_id)` | 89 |  |
| `get_organizers(name_filter)` | 93 |  |
| `get_organizer_links(organizer_id, organization_id)` | 100 |  |
| `get_organizer_interactions(organizer_id)` | 109 |  |
| `get_locations(name_filter)` | 116 |  |
<!-- generated:end -->

## Когда использовать

## Заметки
