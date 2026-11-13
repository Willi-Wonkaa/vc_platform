"""Сборка технического бота: тот же обход блокировки Telegram (TG_API_URL / TG_PROXY),
что у основного, но свой токен OPS_BOT_TOKEN и свой диспетчер без аналитики."""
import asyncio

from aiogram import Dispatcher
from aiogram.types import BotCommand
from django.conf import settings

from ops_bot import handlers, sender
from tg_bot.bot import create_bot

COMMANDS = [BotCommand(command='load', description='Нагрузка за период'),
            BotCommand(command='server', description='CPU, память, диск'),
            BotCommand(command='users', description='Пользователи и их история'),
            BotCommand(command='backup', description='Скачать базу'),
            BotCommand(command='access', description='Вайт-лист (/allow @ник, /deny @ник)'),
            BotCommand(command='user', description='Найти пользователя'),
            BotCommand(command='settings', description='Что присылать'),
            BotCommand(command='status', description='Состояние системы'),
            BotCommand(command='help', description='Помощь')]


async def run():
    if not settings.OPS_BOT_TOKEN:
        raise RuntimeError('OPS_BOT_TOKEN не задан в .env')
    bot = create_bot(settings.OPS_BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(handlers.router)
    try:
        await bot.set_my_commands(COMMANDS)
    except Exception:
        pass
    tasks = [asyncio.create_task(sender.events_loop(bot)), asyncio.create_task(sender.activity_loop(bot)),
             asyncio.create_task(sender.watchdog_loop(handlers.HEALTH)),
             asyncio.create_task(sender.daily_backup_loop(bot))]
    try:
        await dp.start_polling(bot, handle_signals=False)
    finally:
        for task in tasks:
            task.cancel()
