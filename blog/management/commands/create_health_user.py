"""REQ-ADM-006: создать/обновить служебного тестового волонтёра для глубокого хелсчека (на проде)."""
from django.core.management.base import BaseCommand, CommandError

from data_base import data_controller as dc


class Command(BaseCommand):
    help = ('Служебный волонтёр для мониторинга (вход → ЛК → мероприятия со стенда). '
            'Не попадает в списки, статистику, рассылки, поток действий и аналитику.')

    def add_arguments(self, parser):
        parser.add_argument('--login', required=True)
        parser.add_argument('--password', required=True)
        parser.add_argument('--first-name', default='Мониторинг')
        parser.add_argument('--last-name', default='Тест')

    def handle(self, *args, **options):
        if len(options['password']) < 12:
            raise CommandError('Пароль — не короче 12 символов.')
        existing = dc.get_user_by_login(options['login'])
        if existing is not None and not existing.is_service:
            raise CommandError(f'Логин {options["login"]} занят обычным пользователем (id {existing.pk}).')
        user = dc.upsert_service_user(options['login'], options['password'],
                                      options['first_name'], options['last_name'])
        self.stdout.write(f'Служебный пользователь: id {user.pk}, логин {user.login}, '
                          f'имя «{user.first_name} {user.last_name}». В .env стенда: '
                          f'HEALTH_USER_LOGIN={user.login}, HEALTH_USER_NAME={user.first_name}')
