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



# --- Вход из Telegram: один username — один человек (решение 2026-11-13) ---------------
def _has_real_telegram(user) -> bool:
    return str(user.telegram_id or '').lstrip('-').isdigit()


@transaction.atomic
def resolve_telegram_login(telegram_id, telegram_username):
    """Пришёл из Telegram (бот / вход через Telegram на сайте) — Telegram подтверждает
    владение username. Все аккаунты с этим username без своего реального Telegram (импорт
    старых баз, веб-регистрация) и гостевой аккаунт этого telegram_id сводятся в один —
    тот, где больше истории; он получает реальный telegram_id. Аккаунт с ДРУГИМ реальным
    Telegram не трогаем: username мог перейти к другому человеку."""
    telegram_id = str(telegram_id)
    username = dc.clean_telegram_username(telegram_username)
    if not username:
        return None
    current = dc.get_user_by_telegram_id(telegram_id)
    others = [u for u in dc.users_by_telegram_username(username, exclude_user_id=current.pk if current else None)
              if not _has_real_telegram(u)]
    if not others:
        return current
    pool = others + ([current] if current else [])
    target = max(pool, key=lambda u: (dc.user_history_size(u), -u.pk))
    for source in pool:
        if source.pk == target.pk:
            continue
        values = {}
        if source.login and not target.login:
            values.update(login=source.login, password=source.password, web_credentials_set_at=source.web_credentials_set_at)
        if source.telegram_id == telegram_id:
            values['telegram_id'] = telegram_id
        target = dc.merge_user_into(source, target, values)
    if target.telegram_id != telegram_id or not target.telegram_verified:
        dc.update_user_fields(target, telegram_id=telegram_id, telegram_verified=True)
    from blog.services.stats import recalc_user_aggregates
    recalc_user_aggregates(target)
    logger.info('Вход из Telegram: аккаунты с username=%s сведены в user=%s (было %s)', username, target.pk, len(pool))
    return target


def get_or_create_telegram_user(telegram_id, telegram_username=None, first_name=None, last_name=None):
    """Единая точка входа из Telegram: сначала свести аккаунты по username, затем
    обычное «первое касание» (создать гостя, если никого нет)."""
    resolve_telegram_login(telegram_id, telegram_username)
    return dc.get_or_create_user_by_telegram_id(telegram_id, telegram_username, first_name=first_name, last_name=last_name)
