"""Ссылки общей навигации из контекста Django и существующих маршрутов."""

from urllib.parse import quote

from django.templatetags.static import static
from django.urls import reverse


def navigation(context) -> dict:
    """Повторяет видимость ссылок base.html для гостя и авторизованных ролей."""
    request = context['request']
    if not request.user.is_authenticated:
        return {'loginUrl': reverse('login') + '?next=' + quote(request.get_full_path())}

    route = request.resolver_match.url_name if request.resolver_match else ''
    user = request.user
    avatar = context.get('minecraft_avatar_asset')
    minecraft = getattr(context.get('active_appearance'), 'key', '') == 'minecraft'

    def link(name, label, icon, fallback, *, track=False, active=None):
        return {
            'url': reverse(name), 'label': label, 'icon': icon, 'fallback': fallback,
            'active': route == name if active is None else active,
            'track': f'nav:{name}' if track else '',
        }

    home = link('dashboard', 'Главная', 'home', '🏠', track=True)
    events = link('event_list', 'Мероприятия', 'calendar', '📅', track=True)
    profile = {
        'url': reverse('profile_detail', args=[user.pk]), 'label': 'Профиль и статистика',
        'icon': 'user', 'fallback': '👤', 'active': route == 'profile_detail',
    }
    sidebar = [{'title': 'Основное', 'links': [home, events]}]
    more = [{'title': '', 'links': [profile]}]
    management, mobile_management = [], []
    fourth_tab = {**profile, 'label': 'Профиль', 'tab': 'profile'}
    if context.get('is_manager'):
        applications = link('pending_applications', 'Заявки', 'clock', '🕓', track=True)
        management.append({**applications, 'active': route in ('pending_applications', 'import_preview', 'import_commit')})
        fourth_tab = {**applications, 'tab': 'applications'}
        users = link('user_list', 'Пользователи', 'users', '👥', track=True)
        reports = link('report_period', 'Отчёты', 'chart', '📊', track=True)
        dobro = {
            **link('report_period', 'Добро.ру', 'heart', '❤️', active=False),
            'url': reports['url'] + '?view=dobro', 'track': 'nav:dobro_page',
        }
        management.extend([users, reports, dobro])
        mobile_management.extend([users, reports, dobro])
    if context.get('can_scan_qr'):
        scanner = link('qr_scanner', 'Сканер QR', 'qr', '▦')
        management.append(scanner)
        mobile_management.append({**scanner, 'active': False})
    if management:
        sidebar.append({'title': 'Управление', 'links': management})
        more.append({'title': 'Управление', 'links': mobile_management})
    if context.get('is_tech_admin'):
        analytics = link('analytics_dashboard', 'Аналитика', 'chart', '📈', track=True)
        special = link('tech_special', 'Спец. возможности', '', '🛠', track=True)
        sidebar.append({'title': 'Техническая диагностика', 'links': [analytics, special]})
        more.append({'title': 'Диагностика', 'links': [analytics]})

    return {
        'minecraft': minecraft, 'homeUrl': home['url'], 'sidebar': sidebar, 'more': more,
        'account': {
            'url': profile['url'], 'name': str(user.full_name),
            'role': str(context.get('role_label') or ''), 'avatar': static(avatar) if avatar else '',
        },
        'tabs': [
            {**home, 'tab': 'dashboard'}, {**events, 'tab': 'events', 'label': 'Меропр.'},
            {'url': events['url'], 'tab': 'apply', 'label': 'Подать заявку'}, fourth_tab,
        ],
    }
