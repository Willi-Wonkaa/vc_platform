"""Отметка через бота — синхронные обёртки над blog/services/bot_checkin + тексты.

Хендлеры (tg_bot/handlers/checkin.py) и цикл (tg_bot/checkin_sync.py) зовут их через
sync_to_async. Правила — в blog/services/bot_checkin.py, тут только данные → текст.
"""
from html import escape

from django.db import close_old_connections
from django.utils import timezone

from blog.services import bot_checkin as ci
from blog.services.formatting import fmt_time
from tg_bot.templates_loader import render

ACTIONS = {'arrival': 'пришёл(ла) на смену', 'meal': 'пообедал(а)', 'exit': 'уходит со смены'}
SHORT = {'arrival': 'Пришёл(ла)', 'meal': 'Обед', 'exit': 'Ухожу'}
ROLL_ICONS = {'attended': '✅', 'absent_unexcused': '❌', 'absent_excused': '🟡'}


def _error_text(error):
    if error == 'pending':
        return render('checkin/pending')
    if error == 'done':
        return render('checkin/done')
    if error == 'no_recipients':
        return render('checkin/no_recipients')
    return render('checkin/no_shift')


def _verdict_text(status, action):
    if status == 'approved':
        return render('checkin/approved', action=action)
    return render('checkin/rejected', action=action)


def card_text(card, status='pending', decided_by=''):
    text = render('checkin/card', name=escape(card['name']), action=ACTIONS[card['kind']],
                  tshirt=escape(card['tshirt'] or '—'), position=escape(card['position']), shift=card['shift'])
    if status == 'approved':
        text += render('checkin/card_approved', by=escape(decided_by or '—'))
    elif status == 'rejected':
        text += render('checkin/card_rejected', by=escape(decided_by or '—'))
    elif status == 'closed':
        text += render('checkin/card_closed')
    return text


def volunteer_checkin(telegram_id):
    """Запрос «Отметиться». {'text'} — ответ волонтёру; при успехе ещё 'request_id' и
    'deliveries' — [(chat_id, text, mute_button)] для подтверждающих."""
    close_old_connections()
    from data_base import data_controller as dc
    user = dc.get_user_by_telegram_id(str(telegram_id))
    if not user:
        return {'text': render('checkin/no_shift')}
    result = ci.request_checkin(user)
    error = result.get('error')
    if error == 'too_early':
        from blog.services.position_pool import position_full_title
        opens = timezone.localtime(result['opens_at'])
        minutes = int((result['shift'].start_time - result['opens_at']).total_seconds() // 60)
        return {'text': render('checkin/too_early', opens=f'{opens:%d.%m} {fmt_time(result["opens_at"])}',
                               minutes=minutes, position=escape(position_full_title(result['shift'].event)))}
    if error:
        return {'text': _error_text(error)}
    request, card = result['request'], result['card']
    hq_ids = {u.pk for u in ci._hq_users(request.shift)}
    text = card_text(card)
    return {
        'text': render('checkin/sent', action=SHORT[request.kind]),
        'request_id': request.pk,
        'deliveries': [(u.telegram_id, text, u.pk in hq_ids) for u in result['recipients']],
    }


def save_delivery(request_id, chat_id, message_id):
    close_old_connections()
    from data_base import data_controller as dc
    request = dc.checkin_requests_qs().get(pk=request_id)
    dc.add_checkin_request_message(request, chat_id, message_id)


def decide(telegram_id, request_id, approve):
    """'ok' | 'forbidden' | 'error:<текст>'."""
    close_old_connections()
    from django.core.exceptions import PermissionDenied, ValidationError
    from data_base import data_controller as dc
    operator = dc.get_user_by_telegram_id(str(telegram_id))
    if not operator:
        return 'forbidden'
    try:
        ci.decide(request_id, operator, approve)
    except PermissionDenied:
        return 'forbidden'
    except ValidationError as e:
        return 'error:' + e.messages[0]
    return 'ok'


def set_muted(telegram_id, muted):
    close_old_connections()
    from data_base import data_controller as dc
    user = dc.get_user_by_telegram_id(str(telegram_id))
    if user:
        ci.set_muted(user, muted)
    return render('checkin/muted') if muted else render('checkin/unmuted')


def request_sync_plan():
    """Закрыть выполненные иначе запросы и вернуть правки сообщений:
    [{'request_id', 'edits': [(chat_id, message_id, text)], 'notify': (chat_id, text)|None}]."""
    close_old_connections()
    ci.close_satisfied_requests()
    out = []
    for item in ci.checkin_sync_plan():
        request = item['request']
        text = card_text(item['card'], request.status, item['decided_by'])
        notify = None
        if request.status in ('approved', 'rejected') and request.user.telegram_id:
            notify = (request.user.telegram_id, _verdict_text(request.status, SHORT[request.kind]))
        out.append({'request_id': request.pk, 'edits': [(c, m, text) for c, m in item['messages']], 'notify': notify})
    return out


def mark_request_synced(request_id):
    close_old_connections()
    from data_base import data_controller as dc
    dc.mark_checkin_messages_synced(dc.checkin_requests_qs().get(pk=request_id))


# --- Перекличка -------------------------------------------------------------

def roll_call_shifts(telegram_id):
    close_old_connections()
    from data_base import data_controller as dc
    from blog.services.position_pool import position_full_title
    user = dc.get_user_by_telegram_id(str(telegram_id))
    if not user:
        return []
    return [{'id': s.id, 'label': f'{fmt_time(s.start_time)}–{fmt_time(s.end_time)} · {position_full_title(s.event)}'}
            for s in ci.roll_call_shifts(user)]


def start_roll_call(telegram_id, shift_id, chat_id):
    """id новой переклички или None (нет права)."""
    close_old_connections()
    from django.core.exceptions import PermissionDenied
    from data_base import data_controller as dc
    user = dc.get_user_by_telegram_id(str(telegram_id))
    try:
        return ci.start_roll_call(user, shift_id, chat_id).pk if user else None
    except PermissionDenied:
        return None


def _header(view):
    from blog.services.position_pool import position_full_title
    shift = view['shift']
    return render('checkin/roll_header', position=escape(position_full_title(shift.event)),
                  shift=f'{shift.day:%d.%m} {fmt_time(shift.start_time)}–{fmt_time(shift.end_time)}', **view['stats'])


def roll_line(name, status, starred=False):
    line = f'{ROLL_ICONS[status]} {escape(name)}' if status in ROLL_ICONS else escape(name)
    return line + ' ⭐' if starred else line


def roll_call_snapshot(roll_call_id):
    """Всё для первичной отправки: шапка, неотмеченные (с кнопками), разделитель, отмеченные."""
    close_old_connections()
    from data_base import data_controller as dc
    rc = dc.roll_calls_qs().select_related('shift__event__event_group').get(pk=roll_call_id)
    view = ci.roll_call_view(rc)
    starred = ci.starred_user_ids(rc)
    return {
        'chat_id': rc.chat_id,
        'header': _header(view),
        'separator': render('checkin/roll_separator', **view['stats']),
        'pending': [(i['entry'].pk, roll_line(i['name'], 'pending')) for i in view['pending']],
        'marked': [(i['entry'].pk, roll_line(i['name'], i['status'], i['entry'].user_id in starred), i['status'],
                    i['entry'].user_id in starred) for i in view['marked']],
    }


def roll_call_plan(roll_call_id):
    """Изменения с прошлой синхронизации: строки к перемещению + свежие шапка/разделитель."""
    close_old_connections()
    from data_base import data_controller as dc
    rc = dc.roll_calls_qs().select_related('shift__event__event_group').get(pk=roll_call_id)
    changes = ci.roll_call_changes(rc)
    if not changes:
        return None
    view = ci.roll_call_view(rc)
    starred = ci.starred_user_ids(rc)
    return {
        'chat_id': rc.chat_id,
        'header_id': rc.header_message_id,
        'separator_id': rc.separator_message_id,
        'header': _header(view),
        'separator': render('checkin/roll_separator', **view['stats']),
        'changes': [{'entry_id': c['entry'].pk, 'message_id': c['entry'].message_id, 'status': c['status'],
                     'starred': c['entry'].user_id in starred,
                     'text': roll_line(c['name'], c['status'], c['entry'].user_id in starred)} for c in changes],
    }


def save_roll_messages(roll_call_id, header_id=None, separator_id=None, entries=()):
    """entries — [(entry_id, message_id, shown_status)]."""
    close_old_connections()
    from data_base import data_controller as dc
    rc = dc.roll_calls_qs().get(pk=roll_call_id)
    fields = {}
    if header_id:
        fields['header_message_id'] = header_id
    if separator_id:
        fields['separator_message_id'] = separator_id
    if fields:
        dc.save_roll_call(rc, **fields)
    for entry_id, message_id, status in entries:
        dc.save_roll_call_entry(dc.roll_call_entries_qs().get(pk=entry_id), message_id=message_id, shown_status=status)


def roll_call_mark(telegram_id, entry_id, status):
    """id переклички для синхронизации или 'forbidden' / 'error:<текст>'."""
    close_old_connections()
    from django.core.exceptions import PermissionDenied, ValidationError
    from data_base import data_controller as dc
    user = dc.get_user_by_telegram_id(str(telegram_id))
    if not user:
        return 'forbidden'
    try:
        entry = ci.roll_call_mark(user, entry_id, status)
    except PermissionDenied:
        return 'forbidden'
    except ValidationError as e:
        return 'error:' + e.messages[0]
    return entry.roll_call_id


def active_roll_call_ids():
    close_old_connections()
    return [rc.pk for rc in ci.active_roll_calls()]


def roll_call_star(telegram_id, entry_id):
    """{'text', 'starred', 'status'} для правки строки или 'forbidden'."""
    close_old_connections()
    from django.core.exceptions import PermissionDenied
    from data_base import data_controller as dc
    user = dc.get_user_by_telegram_id(str(telegram_id))
    if not user:
        return 'forbidden'
    try:
        starred, name, status = ci.roll_call_star(user, entry_id)
    except PermissionDenied:
        return 'forbidden'
    return {'text': roll_line(name, status, starred), 'starred': starred, 'status': status}
