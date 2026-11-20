"""Точка сборки бота: диспетчер, роутеры (tg-bot.md §9)."""
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from django.conf import settings

from tg_bot.handlers import common, volunteer, web_access, team_leader, manager, wishes, checkin
from tg_bot.errors import on_error
from tg_bot.middlewares import ActivityMiddleware, HardBanMiddleware
from blog.logging_utils import get_bot_logger

logger = get_bot_logger(__name__)


def create_bot(token=None) -> Bot:
    """Бот с обходом блокировки Telegram. token — для технического бота (ops_bot)."""
    token = token or settings.TG_BOT_TOKEN
    if not token:
        raise RuntimeError('TG_BOT_TOKEN не задан в .env')
    # Хостер блокирует api.telegram.org, поэтому на проде бот ходит в обход:
    #   TG_API_URL — прокси на Cloudflare Worker (deploy/linux/telegram-worker.js), основной путь;
    #   TG_PROXY   — локальный Xray (socks5://127.0.0.1:10808), запасной.
    # Пусто оба — напрямую. На обходных путях соединение иногда молча «залипает»:
    #   timeout — aiogram ждёт ответа long-poll не дольше timeout + polling_timeout,
    #             значит зависание лечится за секунды, а не за минуту с лишним;
    #   force_close — каждый запрос по свежему соединению: долгоживущее соединение
    #             промежуточный узел рвёт молча (цена — TLS-рукопожатие, ~0,1–0,3 с).
    session = None
    if settings.TG_API_URL:
        from aiogram.client.telegram import TelegramAPIServer
        session = AiohttpSession(
            api=TelegramAPIServer.from_base(settings.TG_API_URL.rstrip('/')), timeout=15,
        )
    elif settings.TG_PROXY:
        session = AiohttpSession(proxy=settings.TG_PROXY, timeout=20)
    if session is not None:
        session._connector_init['force_close'] = True
    return Bot(
        token=token,
        session=session,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )


def create_dispatcher() -> Dispatcher:
    dp = Dispatcher(storage=MemoryStorage())
    # Стоп-лист (REQ-ROLE-005): первым, на любой апдейт — до аналитики и хендлеров.
    dp.update.outer_middleware(HardBanMiddleware())
    # Аналитика: перехватывает все сообщения/callback до хендлеров (heartbeat + клики).
    dp.message.outer_middleware(ActivityMiddleware())
    dp.callback_query.outer_middleware(ActivityMiddleware())
    # Упавший хендлер → отбивка пользователю вместо молчания (tg_bot/errors.py).
    dp.errors.register(on_error)
    # Более специфичные роутеры (ТЛ/менеджер) — раньше общих, чтобы их callback_data
    # не перехватывались хендлерами волонтёра.
    # Табличка желающих — первой: её FSM-состояние ждёт свободный текст, а кнопка меню
    # или команда посреди сценария должны выйти из него, а не попасть в другой роутер.
    dp.include_router(checkin.router)
    dp.include_router(wishes.router)
    dp.include_router(team_leader.router)
    dp.include_router(manager.router)
    dp.include_router(web_access.router)
    dp.include_router(volunteer.router)
    dp.include_router(common.router)
    return dp
