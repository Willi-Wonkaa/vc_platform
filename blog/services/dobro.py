"""Добро.ру: отметка «часы выставлены» и рассылка об этом (REQ-NTF-001).

Единая точка для обоих мест, где менеджер ставит галочку (карточка позиции и таблица
Добро.ру в отчётах). Когда часы отмечены выставленными, каждому, кто был на смене позиции,
один раз уходит сообщение в бот: ссылка на его профиль Добро.ру, просьба заполнить профиль
или ничего (если отмечено «нет аккаунта на Добро.ру»).
"""
from data_base import data_controller as dc

# Шаблон ссылки на профиль волонтёра на Добро.ру; переопределяется Const `dobro_profile_url`.
DEFAULT_PROFILE_URL = 'https://dobro.ru/volunteers/{id}/resume'


def profile_url(dobro_id):
    template = dc.get_const('dobro_profile_url', DEFAULT_PROFILE_URL)
    return str(template).replace('{id}', str(dobro_id).strip())


def set_hours_logged(event, operator, logged):
    """Поставить/снять «часы на Добро.ру выставлены»; при постановке — разослать сообщения."""
    dc.save_dobro_hours_logged(event, logged, operator)
    if logged:
        return notify_hours_logged(event)
    return 0


def notify_hours_logged(event):
    """Сообщить всем, кто был на сменах позиции (один раз на человека и позицию). → сколько отправлено."""
    from django.conf import settings
    from django.urls import reverse
    from tg_bot.templates_loader import render
    from blog.services.notifications import notify_user
    users = {p.user for p in dc.participations_qs().filter(event_day__event=event, status='attended')
             .select_related('user')}
    sent = 0
    for user in sorted(users, key=lambda u: u.pk):
        if user.dobro_ru_absent:
            continue
        if not dc.create_dobro_hours_notice(user, event):
            continue
        if user.dobro_ru_id:
            text = render('notify/dobro_hours_logged', title=event.title, url=profile_url(user.dobro_ru_id))
        else:
            edit = (settings.WEBAPP_URL or '').rstrip('/') + reverse('profile_edit')
            text = render('notify/dobro_hours_fill_profile', title=event.title, url=edit)
        notify_user(user, text)
        sent += 1
    return sent
