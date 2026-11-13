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


# --- Ручное объединение аккаунтов тех. админом (2026-11-13) ----------------------------
def _rights_rank(user) -> int:
    from blog.services.roles import has_manager_access, is_team_leader
    return 2 if has_manager_access(user) else 1 if is_team_leader(user) else 0


def _freshness(user):
    """Насколько свежи данные аккаунта: последний вход, иначе создание. Отдельных
    отметок «когда заполнено поле» в модели нет — берём активность аккаунта."""
    return max(d for d in (user.last_login, user.created_at) if d is not None)


def _profile_fields():
    from blog.services.profile_completion import PROFILE_SECTIONS
    return [name for _, _, names in PROFILE_SECTIONS for name in names]


def _empty(value) -> bool:
    return value is None or (isinstance(value, (str, list)) and not value)


def merge_preview(first, second) -> dict:
    """Кто останется и какое значение каждого поля анкеты будет после объединения."""
    a, b = dc.get_user_by_id(first.pk), dc.get_user_by_id(second.pk)  # свежие данные из БД
    target, source = (a, b) if (_rights_rank(a), dc.user_history_size(a), -a.pk) >= (_rights_rank(b), dc.user_history_size(b), -b.pk) else (b, a)
    fresher = target if _freshness(target) >= _freshness(source) else source
    rows, values = [], {}
    for name in _profile_fields():
        mine, theirs = getattr(target, name, None), getattr(source, name, None)
        if _empty(theirs) or mine == theirs:
            result = mine
        elif _empty(mine):
            result = theirs
        else:
            result = getattr(fresher, name)
        if result != mine:
            values[name] = result
        if not (_empty(mine) and _empty(theirs)):
            # same — одинаковые или одно пустое: реальной разницы нет (скрываются галочкой).
            rows.append({'field': name, 'target': mine, 'source': theirs, 'result': result,
                         'same': _empty(mine) or _empty(theirs) or mine == theirs})
    if source.login and (not target.login or fresher is source):
        values.update(login=source.login, password=source.password, web_credentials_set_at=source.web_credentials_set_at)
    if _has_real_telegram(source) and not _has_real_telegram(target):
        values['telegram_id'] = source.telegram_id
    if source.telegram_verified:
        values['telegram_verified'] = True
    return {'target': target, 'source': source, 'fresher': fresher, 'fields': rows, 'values': values,
            'history': {'target': dc.user_history_size(target), 'source': dc.user_history_size(source)}}


@transaction.atomic
def admin_merge_accounts(operator, first, second):
    """Объединить два аккаунта одного человека — только тех. админ. Возвращает оставшийся."""
    from django.core.exceptions import PermissionDenied, ValidationError
    from blog.services.roles import is_tech_admin
    if not is_tech_admin(operator):
        raise PermissionDenied('Объединять аккаунты может только технический администратор.')
    if first.pk == second.pk:
        raise ValidationError('Выберите два разных аккаунта.')
    preview = merge_preview(first, second)
    target, source = preview['target'], preview['source']
    target = dc.merge_user_into(source, target, dict(preview['values']), operator)
    from blog.services.stats import recalc_user_aggregates
    recalc_user_aggregates(target)
    logger.info('Тех. админ объединил аккаунты: user=%s → user=%s by=%s', source.pk, target.pk, operator.pk)
    return target
