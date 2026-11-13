"""Сигналы, держащие динамические достижения в соответствии со справочниками.

Правило: «в таблице есть объект → есть и достижение под него; объект удалили →
достижение удалили». Реализуем через post_save/post_delete на EventCategory,
Organization, Event. Логика выдачи/подсчёта — в blog/services/achievements.py; здесь
только тонкая привязка к сигналам (подключается в BlogConfig.ready).

Забег (мероприятие, EventGroup): определение race_<id> заводится при создании,
выдаёт его движок достижений — хватает одной смены с явкой (2026-11-11).
"""
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from blog.models import EventCategory, EventGroup, Organization
from blog.services import achievements as ach


@receiver(post_save, sender=EventCategory)
def _category_saved(sender, instance, **kwargs):
    ach.ensure_category_achievement(instance)


@receiver(post_delete, sender=EventCategory)
def _category_deleted(sender, instance, **kwargs):
    ach.remove_dynamic_achievement(f'category_{instance.id}')


@receiver(post_save, sender=Organization)
def _organization_saved(sender, instance, **kwargs):
    ach.ensure_organization_achievement(instance)


@receiver(post_delete, sender=Organization)
def _organization_deleted(sender, instance, **kwargs):
    ach.remove_dynamic_achievement(f'organization_{instance.id}')


@receiver(post_save, sender=EventGroup)
def _race_saved(sender, instance, created, **kwargs):
    # Определение под забег — при создании (и новый title при переименовании).
    ach.ensure_race_achievement(instance)


@receiver(post_delete, sender=EventGroup)
def _race_deleted(sender, instance, **kwargs):
    ach.remove_dynamic_achievement(f'race_{instance.id}')


# Технический бот: каждый вход на сайт (пароль, Telegram, Mini App) → событие «вход».
from django.contrib.auth.signals import user_logged_in  # noqa: E402


@receiver(user_logged_in)
def _ops_login(sender, request, user, **kwargs):
    from blog.services import ops_events
    session = getattr(request, 'session', None) if request is not None else None
    backend = ((session.get('_auth_user_backend') if session is not None else '') or getattr(user, 'backend', '') or '').rsplit('.', 1)[-1]
    method = {'WebLoginBackend': 'логин/пароль', 'TelegramWebAppBackend': 'Telegram'}.get(backend, backend)
    if request is not None and getattr(request, 'session', None) is not None and request.session.get('is_webapp_session'):
        method = 'Mini App'
    ops_events.login(user, request, method)
