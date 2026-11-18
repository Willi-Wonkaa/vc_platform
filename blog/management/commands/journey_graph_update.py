"""Пересчёт графа пользовательских путей по новым логам (REQ-STAT-002): `manage.py journey_graph_update`."""
from django.core.management.base import BaseCommand

from blog.services import journey_graph


class Command(BaseCommand):
    help = 'Обрабатывает новые InteractionLog и обновляет переходы графа путей.'

    def handle(self, *args, **options):
        n = journey_graph.update_new_logs()
        self.stdout.write(self.style.SUCCESS(f'Обработано событий: {n}'))
