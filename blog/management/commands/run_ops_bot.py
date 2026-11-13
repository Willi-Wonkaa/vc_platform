"""Технический бот (ops_bot): `manage.py run_ops_bot`. На проде — юнит vc-ops-bot."""
import asyncio

from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Запустить технический Telegram-бот (деплой, ошибки, входы, поток действий, нагрузка).'

    def handle(self, *args, **options):
        from ops_bot.bot import run
        asyncio.run(run())
