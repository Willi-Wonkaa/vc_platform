"""Диспетчер уведомлений в Telegram-бота (Этап 8, architecture.md разд. 4).

Веб-приложение не ходит в Telegram API напрямую: события кладутся в очередь
`bot_outbox`, а процесс бота (`python manage.py run_bot`) отправляет их
с ретраями. Так падение Telegram API не влияет на веб-запросы.
"""
from django.db.models import Exists, OuterRef

from data_base import data_controller as dc
from blog.models import User  # только для аннотаций типов
# Тексты сообщений бота — tg_bot/templates_text/notify/*.txt (общий загрузчик с ботом).
from tg_bot.templates_loader import render


def _has_telegram_chat(user: User) -> bool:
    """У пользователя есть реальный Telegram-чат (а не служебный `web:*` id)."""
    return bool(user.telegram_id) and user.telegram_id.lstrip('-').isdigit()


def enqueue(chat_id: str, text: str, apply_event=None, **opts):
    """`opts` — kind / send_after / rating_event / created_by (см. dc.create_outbox, REQ-ADM-004)."""
    return dc.create_outbox(chat_id, text, apply_event=apply_event, **opts)


def notify_user(user: User, text: str, apply_event=None, **opts):
    """Уведомление конкретному пользователю, если он приходил в бота. Если передан
    `apply_event`, к сообщению прикрепляется кнопка «Подать заявку» на это меро.
    `opts` — тип/срок для очереди оповещений (см. `enqueue`). → запись очереди или None."""
    if user and _has_telegram_chat(user):
        return enqueue(user.telegram_id, text, apply_event=apply_event, **opts)
    return None


def notify_event_staff(event, text: str):
    """Новая заявка → тим-лидерам ИМЕННО ЭТОГО мероприятия и всем активным менеджерам,
    у кого не выключен тумблер `notify_applications` (db.md, правило 7c).

    Активность роли проверяется через `Exists` (наличие строки в managers/team_leaders с
    `revoked_at IS NULL`), а НЕ через `manager_roles__revoked_at__isnull=True`: последнее в
    LEFT JOIN истинно и для пользователей БЕЗ роли вовсе (у них revoked_at = NULL из-за
    отсутствия связанной записи) — из-за этого раньше уведомление уходило всем подряд.
    """
    recipients = {}

    # Тим-лидеры именно этого меро (event_staff.staff_role='team_lead' на данном event).
    staff_users = dc.users_qs().filter(
        staff_assignments__event=event, staff_assignments__staff_role='team_lead',
        notify_applications=True,
    ).distinct()
    for user in staff_users:
        recipients[user.id] = user

    # Активные менеджеры: есть строка managers с revoked_at IS NULL.
    manager_users = dc.users_qs().filter(notify_applications=True).filter(
        Exists(dc.managers_qs().filter(user=OuterRef('pk'), revoked_at__isnull=True))
    )
    for user in manager_users:
        recipients[user.id] = user

    for user in recipients.values():
        notify_user(user, text)


def notify_application_changed(application, change_text: str):
    """Заявка изменена повторным Excel-импортом (содержание отличается от того, что
    уже было) → тим-лидерам меро и активным менеджерам, аналогично новой заявке."""
    text = render('notify/application_changed', title=application.event.title, change=change_text)
    notify_event_staff(application.event, text)


def notify_application_submitted(application, unknown_age: bool = False):
    """Новая заявка → тим-лидерам/менеджерам. Если заявка автоматически ушла в резерв
    из-за несоответствия требованиям меро (application.auto_reject_reason) — причина
    указывается прямо в уведомлении. `unknown_age` — отдельная пометка (не блокирует
    заявку сама по себе): у меро есть требование «18+», а дата рождения неизвестна."""
    text = render(
        'notify/new_application', title=application.event.title,
        name=f'{application.first_name} {application.last_name or ""}'.strip(),
        username=(render('common/username_suffix', username=application.telegram_username.lstrip('@'))
                  if application.telegram_username else ''),
    )
    if not application.telegram_username:  # REQ-APP-002: без ника — показываем другой контакт
        contact = application.phone or (application.user.email if application.user_id else '')
        if contact:
            text += chr(10) + render('notify/new_application_contact', contact=contact)
    if application.user_id:  # опыт человека — сразу в уведомлении (REQ-TL-001)
        from blog.services.volunteer_card import summary_line, volunteer_summary
        text += '\n' + summary_line(volunteer_summary(application.user))
    if application.auto_reject_reason:
        text += '\n\n' + render('notify/new_application_auto_reserve', reason=application.auto_reject_reason)
    if unknown_age:
        text += '\n\n' + render('notify/new_application_unknown_age')
    notify_event_staff(application.event, text)


def _approved_decisions(application, shift=None) -> list:
    qs = dc.application_shift_decisions_qs().filter(
        application=application, status='approved').select_related('shift__event')
    if shift is not None:
        qs = qs.filter(shift=shift)
    return list(qs)


def _pending_links(application, decisions):
    """Ссылки, которых у волонтёра ещё нет: чаты смен (services/shift_chats.py) и
    Добро.ру. Заявка без смен (старый импорт) — общий чат меро с отметкой на заявке.
    Возвращает (строки, пары «решение → чат», уходит ли общий чат, уходит ли Добро.ру)."""
    from blog.services import shift_chats
    event = application.event
    pairs, event_chat = [], False
    if decisions:
        pairs = shift_chats.pending_chats(decisions)
        lines = shift_chats.chat_lines(pairs)
    else:
        event_chat = bool(event.chat_link) and application.chat_link_sent_at is None
        lines = [render('notify/link_chat', url=event.chat_link)] if event_chat else []
    dobro = bool(event.dobro_ru_link) and application.dobro_link_sent_at is None
    if dobro:
        lines.append(render('notify/link_dobro', url=event.dobro_ru_link))
    return lines, pairs, event_chat, dobro


def _stamp_links_sent(application, pairs, event_chat: bool, dobro: bool):
    """Отметки об отправке ссылок, чтобы не слать их повторно."""
    from django.utils import timezone
    from blog.services import shift_chats

    shift_chats.stamp(pairs)
    fields = []
    now = timezone.now()
    if (pairs or event_chat) and application.chat_link_sent_at is None:
        application.chat_link_sent_at = now
        fields.append('chat_link_sent_at')
    if dobro and application.dobro_link_sent_at is None:
        application.dobro_link_sent_at = now
        fields.append('dobro_link_sent_at')
    if fields:
        application.save(update_fields=fields)


def _notify_approved(application, text, decisions):
    lines, pairs, event_chat, dobro = _pending_links(application, decisions)
    if lines:
        text += '\n\n' + '\n'.join(lines)
    notify_user(application.user, text)
    _stamp_links_sent(application, pairs, event_chat, dobro)


def notify_application_status(application):
    """Смена статуса заявки → волонтёру. При одобрении в отбивку добавляются чат каждой
    одобренной смены (своя ссылка смены или общий чат меро) и Добро.ру — то, что уже
    задано и ещё не уходило; недостающее досылается позже (send_pending_approval_links,
    shift_chats.send_pending_shift_chats)."""
    if not application.user:
        return
    if application.status == 'approved':
        _notify_approved(application, render('notify/approved', title=application.event.title),
                         _approved_decisions(application))
    # Резерв автоматически не сообщаем (звучало как отказ): только по кнопке тим-лидера
    # «Сообщить резерву» — notify_reserve.


def notify_shift_decision_status(application, shift, new_status):
    """Смена статуса заявки НА КОНКРЕТНУЮ СМЕНУ → волонтёру (несколько смен одной
    заявки решаются независимо, см. ApplicationShiftDecision). В отбивке — чат этой смены."""
    if not application.user:
        return
    day_label = shift.day.strftime('%d.%m.%Y')
    if new_status == 'approved':
        text = render('notify/approved_shift', title=application.event.title, day=day_label)
        _notify_approved(application, text, _approved_decisions(application, shift))
    # Резерв автоматически не сообщаем — см. notify_reserve.


def notify_feedback_request(user: User, event):
    """Просьба оценить мероприятие после участия (tg-bot.md §4.6)."""
    notify_user(user, render('notify/feedback_request', title=event.title))


def notify_became_team_leader(user: User):
    """Пользователя назначили тим-лидером (bot-update.md §2.3.A, узел `became_tl`) —
    проактивная отбивка о новых функциях бота, волонтёрский функционал сохраняется."""
    notify_user(user, render('notify/became_team_leader'))


def notify_assigned_to_event(user: User, event):
    """Пользователя назначили тим-лидером НА КОНКРЕТНОЕ мероприятие (bot-update.md
    §2.3.A, узел `assigned_event`)."""
    first_shift = event.shifts.order_by('day').first()
    date = ('\n' + render('notify/assigned_event_date', date=first_shift.day.strftime('%d.%m.%Y'))
            if first_shift else '')
    notify_user(user, render('notify/assigned_event', title=event.title, date=date))


def notify_manager_processed(application, manager: User):
    """Заявку обработал именно менеджер (bot-update.md §2.4.A) → тим-лидерам этого меро
    (не самому менеджеру — он и так знает, что сделал)."""
    name = f'{manager.first_name} {manager.last_name or ""}'.strip() if manager else 'Менеджер'
    if application.status == 'approved':
        text = render('notify/manager_processed_approved', title=application.event.title, name=name)
    else:
        text = render('notify/manager_processed_reserve', title=application.event.title, name=name)
    staff_users = dc.users_qs().filter(
        staff_assignments__event=application.event, staff_assignments__staff_role='team_lead',
        notify_applications=True,
    ).distinct()
    for user in staff_users:
        notify_user(user, text)


def notify_all_attended_to_managers(event, team_lead: User):
    """«Были все» от тим-лидера (bot-update.md §2.3.D) → активным менеджерам: можно
    забирать табличку часов по этому мероприятию."""
    name = f'{team_lead.first_name} {team_lead.last_name or ""}'.strip() if team_lead else 'Тим-лидер'
    text = render('notify/all_attended', title=event.title, name=name)
    manager_users = dc.users_qs().filter(notify_applications=True).filter(
        Exists(dc.managers_qs().filter(user=OuterRef('pk'), revoked_at__isnull=True))
    )
    for user in manager_users:
        notify_user(user, text)


def broadcast_new_event(event):
    """Оповещение о мероприятии → подписанным активным волонтёрам, КРОМЕ тех, кто уже
    подал заявку на это меро (им напоминание не нужно). Рассылку можно делать повторно
    (напр. добор): те, кто заявился между рассылками, автоматически исключаются.

    Возвращает число адресатов, кому реально ушло уведомление."""
    first_shift = event.shifts.order_by('day').first()
    description = (event.description or '')[:300]
    text = render(
        'notify/broadcast', title=event.title,
        date=('\n' + render('notify/broadcast_date', date=first_shift.day.strftime('%d.%m.%Y'))
              if first_shift else ''),
        place='\n' + render('common/place', place=event.location.name) if event.location else '',
        description=f'\n\n{description}' if description else '',
    )
    # Волонтёры, уже подавшие заявку на это меро (в любом статусе) — из рассылки исключаем.
    applied_user_ids = set(
        event.applications.filter(user__isnull=False).values_list('user_id', flat=True)
    )
    subscribers = dc.users_qs().filter(status='active', notify_new_events=True).exclude(
        id__in=applied_user_ids
    )
    sent = 0
    for user in subscribers:
        # apply_event → к сообщению прикрепится inline-кнопка «Подать заявку» на это меро.
        notify_user(user, text, apply_event=event)
        sent += 1
    return sent


def send_pending_approval_links(event):
    """Досылает одобренным волонтёрам ссылки, которых у них ещё нет (общий чат меро —
    тем, у чьей смены нет своего чата; Добро.ру) — вызывается при сохранении меро
    (event_edit). Каждая ссылка уходит один раз. Возвращает число уведомлений.
    Чаты отдельных смен досылает shift_chats.set_shift_chat_link."""
    if not event.chat_link and not event.dobro_ru_link:
        return 0

    approved = event.applications.filter(status='approved', user__isnull=False)
    sent = 0
    for application in approved:
        lines, pairs, event_chat, dobro = _pending_links(application, _approved_decisions(application))
        if not lines:
            continue
        text = render('notify/links_added', title=event.title) + '\n\n' + '\n'.join(lines)
        notify_user(application.user, text)
        _stamp_links_sent(application, pairs, event_chat, dobro)
        sent += 1
    return sent


def notify_reserve(operator, shift) -> int:
    """«Сообщить резерву» (тим-лидер функции или менеджер): мягкое сообщение каждому из
    листа ожидания смены, кому ещё не писали. Возвращает число отправленных."""
    from django.core.exceptions import PermissionDenied
    from django.utils import timezone
    from blog.services.roles import can_process_applications
    if not can_process_applications(operator, shift.event_id):
        raise PermissionDenied('Сообщать резерву может тим-лидер этой функции или менеджер.')
    sent = 0
    for decision in dc.unnotified_reserve_decisions(shift):
        user = decision.application.user
        if user and _has_telegram_chat(user):
            enqueue(user.telegram_id, render(
                'notify/reserve', title=shift.event.title, day=shift.day.strftime('%d.%m')))
            sent += 1
        dc.mark_reserve_notified(decision, timezone.now(), operator)
    return sent
