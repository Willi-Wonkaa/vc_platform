"""Объединение веб-регистрации со старым профилем при подтверждении Telegram.

Человек регистрируется на сайте (служебный telegram_id `web_register:*`), а у нас уже
есть его профиль из бота/импорта с историей. Подтвердив в боте «Да, это я», он
доказывает владение Telegram — и новый аккаунт вливается в старый:

- цель — аккаунт с этим реальным telegram_id, иначе единственный аккаунт с тем же
  Telegram-username (главный признак по решению 2026-11-12); несколько совпадений —
  не объединяем, разбирается менеджер;
- источник — только свежая веб-регистрация (служебный id): два «настоящих» аккаунта
  автоматически не сливаются;
- история (заявки, участия, часы, роли) остаётся у цели; от источника переходят его
  связи (согласия, сессии и т. п.), логин/пароль сайта и данные, которые человек
  только что ввёл при регистрации (они свежее).
"""
from django.db import transaction

from data_base import data_controller as dc
from blog.logging_utils import get_web_logger

logger = get_web_logger(__name__)

SYNTHETIC_PREFIXES = ('web_register:', 'web:')
# Поля анкеты регистрации: введённое человеком сейчас свежее старых данных.
FRESH_FIELDS = ('first_name', 'last_name', 'middle_name', 'phone', 'birthday', 'telegram_username', 'email')


def is_web_registration(user) -> bool:
    return (user.telegram_id or '').startswith(SYNTHETIC_PREFIXES)


def find_merge_target(source, telegram_id, telegram_username=None):
    """Старый профиль того же человека или None."""
    if not is_web_registration(source):
        return None
    by_id = dc.get_user_by_telegram_id_excluding(str(telegram_id), exclude_user_id=source.pk)
    if by_id is not None:
        return by_id
    candidates = dc.users_by_telegram_username(telegram_username or source.telegram_username, exclude_user_id=source.pk)
    candidates = [u for u in candidates if not is_web_registration(u)]
    return candidates[0] if len(candidates) == 1 else None


@transaction.atomic
def merge_accounts(source, target, telegram_id, telegram_username=None):
    values = {key: getattr(source, key) for key in FRESH_FIELDS if getattr(source, key) not in (None, '')}
    if source.login:
        values.update(login=source.login, password=source.password,
                      web_credentials_set_at=source.web_credentials_set_at)
    if (target.telegram_id or '') != str(telegram_id) and not dc.get_user_by_telegram_id_excluding(str(telegram_id), exclude_user_id=target.pk):
        values['telegram_id'] = str(telegram_id)
    if telegram_username:
        values['telegram_username'] = telegram_username.lstrip('@')  # фактический из Telegram
    values['telegram_verified'] = True
    target = dc.merge_user_into(source, target, values)
    from blog.services.stats import recalc_user_aggregates
    recalc_user_aggregates(target)
    logger.info('Аккаунты объединены по подтверждению Telegram: web user=%s → user=%s', source.pk, target.pk)
    return target
