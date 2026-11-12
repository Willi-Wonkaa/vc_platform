"""Окончательно удалить мероприятия, пролежавшие в архиве дольше суток.

Обычно это делает фоновый цикл бота (раз в минуту) и открытие «Архива мероприятий»;
команда — для ручного запуска или cron, если бот не работает."""
from django.core.management.base import BaseCommand

from blog.services.event_archive import purge_expired


class Command(BaseCommand):
    help = 'Удаляет мероприятия, пролежавшие в архиве дольше суток.'

    def handle(self, *args, **options):
        self.stdout.write(f'Удалено мероприятий: {purge_expired()}')
