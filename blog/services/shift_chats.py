"""Чат на каждую смену (2026-11-13).

Ссылку на чат смены ставит менеджер или тим-лидер функции (can_process_applications).
Волонтёр получает чат СВОЕЙ смены: при одобрении (notifications.py) и досылкой, когда
ссылку добавили или поменяли позже. Нет своего чата у смены — общий чат мероприятия.

Что и кому уже ушло, помнит решение по смене: chat_link_sent_at + chat_link_sent
(сам адрес) — так повторов нет, а сменённый чат досылается.
"""
from django.core.exceptions import PermissionDenied
from django.utils import timezone

from data_base import data_controller as dc
from tg_bot.templates_loader import render


def chat_for(shift) -> str:
    """Чат, который получит волонтёр смены: свой чат смены или общий чат меро."""
    return shift.chat_link or shift.event.chat_link or ''


def pending_chats(decisions) -> list:
    """[(решение, адрес)] — чаты, которые этим людям ещё не уходили (или поменялись)."""
    pairs = []
    for decision in decisions:
        url = chat_for(decision.shift)
        if url and decision.chat_link_sent != url:
            pairs.append((decision, url))
    return pairs


def chat_lines(pairs) -> list:
    """Строки сообщения: один общий адрес — одна строка; разные — по строке на смену."""
    if not pairs:
        return []
    urls = {url for _, url in pairs}
    if len(urls) == 1:
        decision, url = pairs[0]
        own = any(d.shift.chat_link for d, _ in pairs)
        return [render('notify/link_shift_chat', url=url) if own else render('notify/link_chat', url=url)]
    return [render('notify/link_shift_chat_day', day=d.shift.day.strftime('%d.%m'), url=url)
            for d, url in sorted(pairs, key=lambda p: p[0].shift.start_time)]


def stamp(pairs):
    now = timezone.now()
    for decision, url in pairs:
        dc.update_shift_decision_fields(decision, chat_link_sent_at=now, chat_link_sent=url)


def set_shift_chat_link(operator, shift, url) -> int:
    """Сохранить чат смены и дослать его уже одобренным. Возвращает число отправленных."""
    from blog.services.roles import can_process_applications
    if not can_process_applications(operator, shift.event_id):
        raise PermissionDenied('Чат смены задаёт менеджер или тим-лидер этой функции.')
    dc.set_shift_chat_link(shift, (url or '').strip(), operator)
    if not shift.chat_link:
        return 0
    return send_pending_shift_chats(shift)


def send_pending_shift_chats(shift) -> int:
    from blog.services.notifications import notify_user
    sent = 0
    for decision, url in pending_chats(dc.approved_shift_decisions(shift)):
        notify_user(decision.application.user, render(
            'notify/shift_chat_added', title=shift.event.title,
            day=shift.day.strftime('%d.%m'), url=url,
        ))
        stamp([(decision, url)])
        sent += 1
    return sent
