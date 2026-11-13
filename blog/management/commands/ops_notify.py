"""Событие для технического бота из скриптов: `manage.py ops_notify deploy ok <коммит> [сообщение]`."""
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Записать событие для технического бота (деплой из server_update.sh).'

    def add_arguments(self, parser):
        parser.add_argument('kind', choices=['deploy'])
        parser.add_argument('status', choices=['ok', 'fail'])
        parser.add_argument('commit')
        parser.add_argument('message', nargs='?', default='')

    def handle(self, *args, **options):
        from blog.services import ops_events
        ops_events.deploy(options['status'], options['commit'], options['message'])
