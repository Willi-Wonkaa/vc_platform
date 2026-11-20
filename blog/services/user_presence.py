"""Был ли человек на сайте и начинал ли диалог с ботом (REQ-UI-002).

Иконки у ФИО в профиле — видят только менеджеры и техадмин (`can_see_presence`).
Источники (данные — `dc.user_presence_facts`):

- сайт: `User.last_login` (любой вход — пароль, Telegram Login Widget, Mini App, ссылка
  из бота; вход техадмина «под пользователем» его не трогает — `impersonation.start`) или
  журнал `InteractionLog(source='web')` без пометки `impersonated_by`;
- бот: пинги `BotSessionPing` и журнал `InteractionLog(source='bot')` (по пользователю или
  по цифровому telegram_id), либо `telegram_verified` — подтверждение Telegram идёт через
  бота. Сам цифровой telegram_id не доказательство: его даёт и Login Widget на сайте.
"""
from data_base import data_controller as dc
from blog.services.formatting import fmt_date, fmt_dt
from blog.services.roles import has_manager_access


def can_see_presence(viewer, target) -> bool:
    """Иконки — менеджеру/техадмину на чужом профиле."""
    return has_manager_access(viewer) and viewer.pk != target.pk


def _earliest(*values):
    values = [v for v in values if v]
    return min(values) if values else None


def _latest(*values):
    values = [v for v in values if v]
    return max(values) if values else None


def user_presence(user) -> dict:
    """{'site': {active, first, last, title}, 'bot': {...}} для иконок профиля."""
    facts = dc.user_presence_facts(user)
    web, bot_log, bot_ping = facts['web'], facts['bot_log'], facts['bot_ping']

    site_first = web['first']
    site_last = _latest(user.last_login, web['last'])
    site_active = bool(site_last)
    site_title = (f'На сайте: был(а), последний раз {fmt_dt(site_last)}' if site_active
                  else 'На сайт ни разу не заходил(а)')

    bot_first = _earliest(bot_log['first'], bot_ping['first'])
    bot_last = _latest(bot_log['last'], bot_ping['last'])
    bot_active = bool(bot_first) or bool(user.telegram_verified)
    if bot_first:
        bot_title = f'Бот: диалог начат {fmt_date(bot_first)}, последний раз {fmt_dt(bot_last)}'
    elif bot_active:
        bot_title = 'Бот: диалог был (Telegram подтверждён через бота)'
    else:
        bot_title = 'С ботом диалога не было'

    return {
        'site': {'active': site_active, 'first': site_first, 'last': site_last, 'title': site_title},
        'bot': {'active': bot_active, 'first': bot_first, 'last': bot_last, 'title': bot_title},
    }
