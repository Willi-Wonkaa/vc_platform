"""Разметка переключателей настроек, отчётов и технических инструментов."""

from django.middleware.csrf import get_token
from django.templatetags.static import static
from django.urls import reverse

from blog.templatetags.react_formatting import date
from blog.templatetags.custom_tags import chip_color


def personal_settings(context) -> dict:
    """Прямой вход ведёт в тот же диалог, что и ссылка шаблона."""
    return {'appearanceUrl': reverse('settings') + '?tab=appearance'}


def management_settings(context) -> dict:
    """Панели и режимы задаёт хаб Django, технические ссылки видит техадмин."""
    links = [
        ('role_invitation_list', 'Ссылки приглашения'),
        ('legacy_migration', 'Миграция старой базы'),
        ('event_archive', 'Архив мероприятий'),
    ]
    if context.get('is_tech_admin'):
        links.extend([('account_merge_admin', 'Объединить аккаунты'), ('account_archive', 'Удалённые аккаунты')])
    return {
        **personal_settings(context), 'guide': static('blog/companion/goose_0.jpg'),
        'links': [{'url': reverse(name), 'label': label} for name, label in links],
        'tabs': [{key: tab[key] for key in ('key', 'url', 'icon', 'title', 'desc')}
                 for tab in context['tabs'] if tab['key'] != 'pgas_template'],
        'active': context['active_tab'],
    }


def report_views(context) -> dict:
    """Переключатели верхнего уровня. Охват и панели загружаются прежним способом."""
    return {
        'views': [{key: view[key] for key in ('key', 'icon', 'title', 'desc')} for view in context['views']],
        'active': context['active_view'],
    }


def report_scope(context) -> dict:
    """Выбранный период и список мероприятий из серверного охвата отчёта."""
    start, end = context['date_from'], context['date_to']
    return {
        'period': context['period'], 'status': context['event_status'],
        'start': date(start, 'Y-m-d'), 'end': date(end, 'Y-m-d'),
        'label': date(start, 'd.m.Y') + ' — ' + date(end, 'd.m.Y'),
        'chips': [{
            'id': row['id'], 'title': row['title'], 'date': row['date'], 'excluded': row['excluded'],
            'tone': chip_color(row['id']), 'url': reverse('event_detail', args=[row['id']]),
        } for row in context['event_chips']],
    }


def tech_tools(context) -> dict:
    """Показывает инструменты с уже защищённой страницы технического администратора."""
    links = (
        ('account_merge_admin', '🔗', 'Объединить аккаунты', 'Слить дубли одного человека'),
        ('account_archive', '🗑', 'Удалённые аккаунты', 'Архив на 30 дней, восстановление'),
        ('tech_ports', '📡', 'Порты прода', 'Жив ли сайт на каждом порту, аптайм'),
        ('tech_notifications', '📬', 'Очередь оповещений', 'Кому, когда и что придёт от бота'),
        ('analytics_dashboard', '📈', 'Аналитика', 'Нагрузка и логи системы'),
        ('analytics_journeys', '🧭', 'Граф путей', 'Откуда куда ходят по сайту и боту'),
    )
    return {
        'backUrl': reverse('analytics_dashboard'), 'loginUrl': reverse('tech_impersonate_start'),
        'csrfToken': get_token(context['request']),
        'links': [{'url': reverse(name), 'icon': icon, 'title': title, 'desc': desc} for name, icon, title, desc in links],
    }
