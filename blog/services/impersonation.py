"""Вход техадмина под пользователем (REQ-ADM-001, REQ-ADM-002).

Сессия становится сессией выбранного человека, в ней хранится `impersonator_id` (id техадмина).
Логи сессии помечает ImpersonationMiddleware (`actor()` → `[via admin=<id>]`)."""
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.core.exceptions import PermissionDenied, ValidationError

from data_base import data_controller as dc
from blog.logging_utils import actor, get_web_logger
from blog.services import ops_events
from blog.services.roles import is_tech_admin

logger = get_web_logger(__name__)

SESSION_KEY = 'impersonator_id'
BACKEND = 'blog.auth_backends.TelegramWebAppBackend'


def start(request, operator, target_id):
    """Войти под пользователем `target_id`. Бросает PermissionDenied / ValidationError."""
    if not is_tech_admin(operator) or request.session.get(SESSION_KEY):
        raise PermissionDenied('Доступно только техническим администраторам.')
    target = dc.get_user_by_id(target_id or 0)
    if target is None:
        raise ValidationError('Выберите пользователя.')
    if target.pk == operator.pk:
        raise ValidationError('Это ваш собственный аккаунт.')
    if is_tech_admin(target):
        raise ValidationError('Нельзя войти под другим техническим администратором.')
    if target.status == 'blacklisted':
        raise ValidationError('Пользователь заблокирован — вход под ним недоступен.')
    admin_label = actor(operator)
    last_login = target.last_login
    auth_login(request, target, backend=BACKEND)  # смена пользователя сбрасывает сессию
    # Вход техадмина — не визит человека: last_login не трогаем (REQ-UI-002, иконка «сайт»).
    dc.update_user_fields(target, last_login=last_login)
    request.session[SESSION_KEY] = operator.pk
    logger.info('Вход под пользователем: %s зашёл как %s (через спец. возможности)', admin_label, actor(target))
    ops_events.impersonation('start', operator, target, request)
    return target


def stop(request):
    """Вернуться в свой аккаунт. Возвращает техадмина или None (флага не было / он больше не техадмин)."""
    admin_id = request.session.get(SESSION_KEY)
    if not admin_id:
        return None
    target = request.user
    admin = dc.get_user_by_id(admin_id)
    if admin is None or not is_tech_admin(admin) or admin.status == 'blacklisted':
        logger.warning('Возврат в свой аккаунт невозможен: admin=%s больше не техадмин, сессия закрыта', admin_id)
        auth_logout(request)
        return None
    auth_login(request, admin, backend=BACKEND)
    request.session.pop(SESSION_KEY, None)
    logger.info('Возврат в свой аккаунт: %s вышел из-под %s', actor(admin), actor(target))
    ops_events.impersonation('stop', admin, target, request)
    return admin
