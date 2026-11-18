"""Функции волонтёра: мероприятия, заявки, статистика, подписка, оценка (tg-bot.md §4)."""
from blog.services.formatting import fmt_num, fmt_day_short
from html import escape

from asgiref.sync import sync_to_async

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery

from tg_bot import services, keyboards as kb
from tg_bot.states import ApplicationCancel, PendingApplication, PoolRequest, ShiftSelection
from tg_bot.templates_loader import render
from tg_bot.ui import answer_with_expiring_keyboard
from data_base import data_controller as dc

router = Router(name='volunteer')


def get_event_title(event_id: int):
    event = dc.get_event_by_id(event_id)
    return event.title if event else None


async def _send_events(message: Message, from_user_id: int = None, state: FSMContext = None):
    """/events (REQ-BOT-006): по сообщению на мероприятие с открытым набором — дни со сменами
    и кнопки-переключатели по дням + «Подать заявку» (заявка в пул мероприятия). Функции без
    мероприятия верхнего уровня идут по-старому: функции строками и кнопками."""
    tg_id = from_user_id or message.from_user.id
    user, _ = await sync_to_async(services.get_or_create_user)(tg_id, message.from_user.username)
    events = await sync_to_async(services.pool_events)(user.id)
    singles = [g for g in await sync_to_async(services.open_event_groups)(user.id) if g.get('single')]
    if not events and not singles:
        await message.answer(render('volunteer/events_empty'))
        return
    if state is not None:
        await state.update_data(pool_sel={})
    await message.answer(render('volunteer/events_header_pool'))
    for item in events:
        await _send_pool_event(message, item)
    for group in singles:
        await answer_with_expiring_keyboard(message, event_group_text(group), kb.function_buttons(group['functions']))


def pool_event_text(item) -> str:
    days = '\n'.join(render('volunteer/pool_event_day', day=fmt_day_short(d)) for d in item['days'])
    applied = ''
    if item['my_days'] is not None:
        applied = render('volunteer/pool_event_applied',
                         days=', '.join(fmt_day_short(d) for d in item['my_days']))
    button = 'Сохранить дни' if item['my_days'] is not None else 'Подать заявку'
    return render('volunteer/pool_event', title=item['title'], days=days, applied=applied, button=button)


def _pool_selected(item, data) -> set:
    chosen = (data.get('pool_sel') or {}).get(str(item['group_id']))
    if chosen is None:
        chosen = [d.isoformat() for d in item['my_days'] or []]
    return set(chosen)


async def _send_pool_event(message: Message, item, selected=None):
    selected = set(selected) if selected is not None else {d.isoformat() for d in item['my_days'] or []}
    await answer_with_expiring_keyboard(
        message, pool_event_text(item),
        kb.pool_days_keyboard(item['group_id'], item['days'], selected, item['request_id']),
    )


async def _pool_item_for(callback: CallbackQuery, group_id: int):
    user, _ = await sync_to_async(services.get_or_create_user)(callback.from_user.id, callback.from_user.username)
    item = await sync_to_async(services.pool_event)(user.id, group_id)
    if item is None:
        await callback.answer(render('volunteer/pool_expired'), show_alert=True)
    return user, item


@router.callback_query(F.data.startswith('pl_d:'))
async def cb_pool_day(callback: CallbackQuery, state: FSMContext):
    _, group_id_s, iso = callback.data.split(':', 2)
    user, item = await _pool_item_for(callback, int(group_id_s))
    if item is None:
        return
    data = await state.get_data()
    selected = _pool_selected(item, data)
    selected ^= {iso}
    pool_sel = dict(data.get('pool_sel') or {})
    pool_sel[group_id_s] = sorted(selected)
    await state.update_data(pool_sel=pool_sel)
    await callback.answer()
    try:
        await callback.message.edit_reply_markup(
            reply_markup=kb.pool_days_keyboard(item['group_id'], item['days'], selected, item['request_id']))
    except Exception:
        pass


@router.callback_query(F.data.startswith('pl_go:'))
async def cb_pool_go(callback: CallbackQuery, state: FSMContext):
    group_id = int(callback.data.split(':', 1)[1])
    user, item = await _pool_item_for(callback, group_id)
    if item is None:
        return
    if await sync_to_async(services.is_guest)(user):
        await state.update_data(pending_pool_group_id=group_id)
        await callback.answer()
        await answer_with_expiring_keyboard(
            callback.message, render('volunteer/apply_need_auth'), kb.need_auth_actions(),
        )
        return
    selected = _pool_selected(item, await state.get_data())
    if not selected:
        await callback.answer(render('volunteer/pool_none_selected'), show_alert=True)
        return
    await state.update_data(pool_group_id=group_id, pool_days=sorted(selected))
    await state.set_state(PoolRequest.waiting_comment)
    await callback.answer()
    await answer_with_expiring_keyboard(callback.message, render('volunteer/pool_ask_comment'), kb.pool_skip_comment())


async def _finish_pool_request(message: Message, state: FSMContext, tg_user, comment: str):
    data = await state.get_data()
    group_id, days = data.get('pool_group_id'), data.get('pool_days') or []
    await state.set_state(None)
    await state.clear()
    user, _ = await sync_to_async(services.get_or_create_user)(tg_user.id, tg_user.username)
    current = await sync_to_async(services.pool_event)(user.id, group_id) if group_id else None
    existed = bool(current and current['request_id'])
    request, error = await sync_to_async(services.submit_pool_request)(user.id, group_id, days, comment)
    if error == 'need_registration':
        await message.answer(render('volunteer/apply_need_registration'))
        return
    if error in ('closed', 'blacklisted', 'not_found'):
        await message.answer(error_text(error))
        return
    if error:
        await message.answer(render('volunteer/pool_expired'))
        return
    from datetime import date
    days_text = ', '.join(fmt_day_short(date.fromisoformat(d)) for d in sorted(days))
    # Название — через sync-сервис: ленивое request.event_group в async-хендлере падает
    # SynchronousOnlyOperation, когда заявка уже была и прочитана из БД (повторная подача).
    title = await sync_to_async(services.pool_request_title)(user.id, request.pk)
    await message.answer(render('volunteer/pool_updated', title=title, days=days_text) if existed
                         else render('volunteer/pool_done', title=title, days=days_text))


@router.message(PoolRequest.waiting_comment, F.text)
async def pool_got_comment(message: Message, state: FSMContext):
    comment = (message.text or '').strip()
    if not comment:
        await message.answer(render('volunteer/pool_comment_empty'))
        return
    await _finish_pool_request(message, state, message.from_user, comment)


@router.callback_query(PoolRequest.waiting_comment, F.data == 'pl_skip')
async def cb_pool_skip(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await callback.message.edit_reply_markup(reply_markup=None)
    await _finish_pool_request(callback.message, state, callback.from_user, '')


@router.callback_query(F.data.startswith('pl_cancel:'))
async def cb_pool_cancel(callback: CallbackQuery, state: FSMContext):
    request_id = int(callback.data.split(':', 1)[1])
    user, _ = await sync_to_async(services.get_or_create_user)(callback.from_user.id, callback.from_user.username)
    title = await sync_to_async(services.pool_request_title)(user.id, request_id)
    done = await sync_to_async(services.cancel_pool_request)(user.id, request_id)
    await callback.answer()
    if not done:
        await callback.message.answer(render('volunteer/pool_cancel_failed'))
        return
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(render('volunteer/pool_cancelled', title=title or ''))


@router.callback_query(F.data.startswith('pl_open:'))
async def cb_pool_open(callback: CallbackQuery):
    user, item = await _pool_item_for(callback, int(callback.data.split(':', 1)[1]))
    if item is None:
        return
    await callback.answer()
    await _send_pool_event(callback.message, item)


def event_group_text(group) -> str:
    lines = []
    for fn in group['functions']:
        days = ', '.join(d.strftime('%d.%m') for d in fn['days'])
        applied = render('volunteer/events_applied') if fn.get('applied') else ''
        if days:
            lines.append(render('volunteer/events_function', title=fn['title'], days=days, applied=applied))
        else:
            lines.append(render('volunteer/events_function_no_days', title=fn['title'], applied=applied))
    return render('volunteer/events_group', title=group['title'], functions='\n'.join(lines))


def function_card_text(card) -> str:
    title = f"{card['group']} · {card['title']}" if card['group'] and card['group'] != card['title'] else card['title']
    shifts = '\n'.join(
        render('volunteer/function_card_shift', label=s['label']) if s['open']
        else render('volunteer/function_card_shift_closed', label=s['label'])
        for s in card['shifts']
    )
    return render(
        'volunteer/function_card', title=title,
        location='\n' + render('common/place', place=card['location']) if card['location'] else '',
        description=f"\n\n{card['description']}" if card['description'] else '',
        shifts=shifts,
        applied=('\n\n' + render('volunteer/function_card_applied', status=card['my_application_status'])
                 if card['my_application_id'] else ''),
    )


@router.callback_query(F.data.startswith('fn:'))
async def cb_function_card(callback: CallbackQuery):
    event_id = int(callback.data.split(':', 1)[1])
    user, _ = await sync_to_async(services.get_or_create_user)(callback.from_user.id, callback.from_user.username)
    card = await sync_to_async(services.function_card)(user.id, event_id)
    await callback.answer()
    if card is None:
        await callback.message.answer(error_text('not_found'))
        return
    if card['my_application_id']:
        can_cancel, _, _ = await sync_to_async(services.application_cancel_eligibility)(user.id, card['my_application_id'])
        markup = kb.existing_application_actions(card['my_application_id'], can_cancel)
    else:
        markup = kb.apply_button(event_id)
    await answer_with_expiring_keyboard(callback.message, function_card_text(card), markup)


@router.message(Command('events'))
@router.message(F.text.in_({'📝 Подать заявку', '📅 Мероприятия'}))
async def cmd_events(message: Message, state: FSMContext):
    await _send_events(message, state=state)


@router.callback_query(F.data == 'events')
async def cb_events(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await _send_events(callback.message, state=state)


def error_text(code: str) -> str:
    """Текст отказа при подаче заявки по коду ошибки сервиса."""
    if code == 'closed':
        return render('volunteer/apply_closed')
    if code == 'blacklisted':
        return render('volunteer/apply_blacklisted')
    if code == 'not_found':
        return render('volunteer/event_unavailable')
    return render('volunteer/apply_failed')


@router.callback_query(F.data.startswith('apply:'))
async def cb_apply(callback: CallbackQuery, state: FSMContext):
    """«Откликнуться на «…»» — гостя отправляет на регистрацию (запомнив меро),
    авторизованного волонтёра — сразу на экран выбора смен (bot-update.md §2.1.E)."""
    event_id = int(callback.data.split(':', 1)[1])
    user, _ = await sync_to_async(services.get_or_create_user)(
        callback.from_user.id, callback.from_user.username
    )

    if await sync_to_async(services.is_guest)(user):
        await state.update_data(pending_event_id=event_id)
        await callback.answer()
        await answer_with_expiring_keyboard(
            callback.message, render('volunteer/apply_need_auth'), kb.need_auth_actions(),
        )
        return

    await _show_shift_selection(callback.message, state, event_id)
    await callback.answer()


async def _show_shift_selection(message: Message, state: FSMContext, event_id: int,
                                 selected_ids: set = None, editing: bool = False):
    shifts = await sync_to_async(services.event_open_shifts)(event_id)
    if not shifts:
        await message.answer(error_text('closed'))
        return
    selected_ids = selected_ids or set()
    data = await state.get_data()
    await state.update_data(
        shift_event_id=event_id, shift_selected_ids=list(selected_ids),
        edit_application_id=data.get('edit_application_id') if editing else None,
        shift_editing=editing,
    )
    await state.set_state(ShiftSelection.choosing)
    title = await sync_to_async(get_event_title)(event_id)
    header = render('volunteer/shift_edit', title=title) if editing else render('volunteer/shift_select', title=title)
    if not editing and message.chat:
        user = await sync_to_async(services.get_user_by_telegram)(message.chat.id)
        warning = await sync_to_async(services.overlap_warning)(user.id, event_id) if user else ''
        if warning:
            header = f'{header}\n\n{warning}'
    await answer_with_expiring_keyboard(
        message, header,
        kb.shift_selection_keyboard(event_id, shifts, selected_ids, editing=editing),
    )


@router.callback_query(ShiftSelection.choosing, F.data.startswith('shift_pick:'))
async def cb_shift_pick(callback: CallbackQuery, state: FSMContext):
    _, event_id_s, shift_id_s = callback.data.split(':')
    event_id, shift_id = int(event_id_s), int(shift_id_s)
    data = await state.get_data()
    selected_ids = set(data.get('shift_selected_ids') or [])
    editing = bool(data.get('shift_editing'))
    if shift_id in selected_ids:
        selected_ids.discard(shift_id)
    else:
        selected_ids.add(shift_id)
    await callback.answer()
    try:
        await callback.message.delete()
    except Exception:
        pass
    await _show_shift_selection(callback.message, state, event_id, selected_ids, editing=editing)


@router.callback_query(ShiftSelection.choosing, F.data.startswith('shift_all:'))
async def cb_shift_all(callback: CallbackQuery, state: FSMContext):
    event_id = int(callback.data.split(':', 1)[1])
    await callback.answer()
    await _finalize_application(callback, state, event_id, shift_ids=None)


@router.callback_query(ShiftSelection.choosing, F.data.startswith('shift_apply:'))
async def cb_shift_apply(callback: CallbackQuery, state: FSMContext):
    event_id = int(callback.data.split(':', 1)[1])
    data = await state.get_data()
    selected_ids = data.get('shift_selected_ids') or []
    await callback.answer()
    if not selected_ids:
        try:
            await callback.message.delete()
        except Exception:
            pass
        await _show_shift_selection(callback.message, state, event_id, set())
        await callback.message.answer(render('volunteer/shift_none_selected'))
        return
    await _finalize_application(callback, state, event_id, shift_ids=selected_ids)


async def _finalize_application(callback: CallbackQuery, state: FSMContext, event_id: int, shift_ids):
    await state.set_state(None)
    await state.clear()

    user, _ = await sync_to_async(services.get_or_create_user)(
        callback.from_user.id, callback.from_user.username
    )
    message = callback.message
    application, error = await sync_to_async(services.apply_to_event)(user.id, event_id, shift_ids)

    if error == 'need_registration':
        await message.answer(render('volunteer/apply_need_registration'))
        return
    if error == 'already_applied':
        can_cancel, _, _ = await sync_to_async(services.application_cancel_eligibility)(
            user.id, application.id
        )
        text = render('volunteer/apply_already', title=application.event.title,
                      status=application.get_status_display())
        await answer_with_expiring_keyboard(
            message, text, kb.existing_application_actions(application.id, can_cancel)
        )
        return
    if error:
        await message.answer(error_text(error))
        return

    await message.answer(render('volunteer/apply_done', title=application.event.title))


@router.callback_query(F.data == 'myapp_ok')
async def cb_myapp_ok(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_reply_markup(reply_markup=None)


@router.callback_query(F.data.startswith('myapp_edit:'))
@router.callback_query(F.data.startswith('app_edit:'))
async def cb_application_edit_start(callback: CallbackQuery, state: FSMContext):
    """Редактирование заявки (bot-update.md §2.2.F) — экран выбора смен с уже
    отмеченными текущими сменами заявки; снял все смены → предложение отменить."""
    application_id = int(callback.data.split(':', 1)[1])
    user, _ = await sync_to_async(services.get_or_create_user)(
        callback.from_user.id, callback.from_user.username
    )
    application = await sync_to_async(services.get_own_application)(user.id, application_id)
    await callback.answer()
    if not application:
        await callback.message.answer(render('common/application_not_found'))
        return

    can_cancel, _, late_cancel_hours = await sync_to_async(services.application_cancel_eligibility)(
        user.id, application_id
    )
    if not can_cancel:
        await callback.message.answer(render('volunteer/edit_too_late', hours=fmt_num(late_cancel_hours)))
        return

    current_shift_ids = await sync_to_async(
        lambda: set(application.selected_shifts.values_list('id', flat=True))
    )()
    await state.update_data(edit_application_id=application_id)
    await _show_shift_selection(
        callback.message, state, application.event_id, current_shift_ids, editing=True,
    )


@router.callback_query(ShiftSelection.choosing, F.data.startswith('shift_edit_apply:'))
async def cb_shift_edit_apply(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    application_id = data.get('edit_application_id')
    selected_ids = data.get('shift_selected_ids') or []
    await state.set_state(None)
    await state.clear()
    await callback.answer()

    if not selected_ids:
        # Снял все смены — по дереву это равносильно отмене заявки: просим причину.
        await callback.message.answer(render('volunteer/edit_all_removed'))
        await state.update_data(cancel_application_id=application_id)
        await state.set_state(ApplicationCancel.waiting_reason)
        return

    user, _ = await sync_to_async(services.get_or_create_user)(
        callback.from_user.id, callback.from_user.username
    )
    new_application, error = await sync_to_async(services.edit_own_application)(
        user.id, application_id, selected_ids
    )
    if error:
        await callback.message.answer(render('volunteer/edit_failed'))
        return
    await callback.message.answer(render('volunteer/edit_done', title=new_application.event.title))


@router.callback_query(F.data.startswith('app_cancel:'))
async def cb_application_cancel_start(callback: CallbackQuery, state: FSMContext):
    """Отмена заявки — сначала проверяем срок (`late_cancel_hours`), затем спрашиваем
    обязательную причину (tg-bot.md §4.3.3)."""
    application_id = int(callback.data.split(':', 1)[1])
    user, _ = await sync_to_async(services.get_or_create_user)(
        callback.from_user.id, callback.from_user.username
    )
    can_cancel, reason_code, late_cancel_hours = await sync_to_async(
        services.application_cancel_eligibility
    )(user.id, application_id)
    await callback.answer()

    if not can_cancel:
        if reason_code == 'too_late':
            await callback.message.answer(render('volunteer/cancel_too_late', hours=fmt_num(late_cancel_hours)))
        elif reason_code == 'not_found':
            await callback.message.answer(render('common/application_not_found'))
        else:
            await callback.message.answer(render('volunteer/app_inactive'))
        return

    await state.update_data(cancel_application_id=application_id, cancel_shift_ids=None)
    choices = await sync_to_async(services.own_application_shift_choices)(user.id, application_id)
    if len(choices) > 1:
        # Несколько смен — можно отказаться от одной, остальные останутся (2026-11-13).
        await answer_with_expiring_keyboard(
            callback.message, render('volunteer/cancel_pick_shift'),
            kb.cancel_shift_choice(application_id, choices),
        )
        return
    await state.set_state(ApplicationCancel.waiting_reason)
    await callback.message.answer(render('volunteer/cancel_ask_reason'))


@router.callback_query(F.data.startswith('cancel_shift:'))
async def cb_cancel_shift_choice(callback: CallbackQuery, state: FSMContext):
    _, application_id, shift = callback.data.split(':')
    await state.update_data(cancel_application_id=int(application_id),
                            cancel_shift_ids=None if shift == 'all' else [int(shift)])
    await state.set_state(ApplicationCancel.waiting_reason)
    await callback.answer()
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(render('volunteer/cancel_ask_reason'))


@router.message(ApplicationCancel.waiting_reason)
async def application_cancel_got_reason(message: Message, state: FSMContext):
    reason = (message.text or '').strip()
    if not reason:
        await message.answer(render('volunteer/cancel_reason_empty'))
        return

    data = await state.get_data()
    application_id = data.get('cancel_application_id')
    await state.set_state(None)
    await state.clear()

    user, _ = await sync_to_async(services.get_or_create_user)(
        message.from_user.id, message.from_user.username
    )
    shift_ids = data.get('cancel_shift_ids')
    application, error = await sync_to_async(services.cancel_own_application)(
        user.id, application_id, reason, shift_ids=shift_ids
    )
    if error == 'too_late':
        await message.answer(render('volunteer/cancel_late_after'))
        return
    if error:
        await message.answer(render('volunteer/cancel_failed'))
        return
    if shift_ids and application.status != 'cancelled':
        await message.answer(render('volunteer/cancel_shift_done', title=application.event.title))
    else:
        await message.answer(render('volunteer/cancel_done', title=application.event.title))


@router.message(Command('myapps'))
@router.message(F.text == '📝 Мои заявки')
async def cmd_myapps(message: Message):
    """Мои заявки одним сообщением (bot-update.md §2.2.E): по каждой смене — дата, время
    и статус цветным маркером, ссылка на пост. Кнопки «Редактировать»/«OK» — «OK»
    просто убирает кнопки."""
    user, _ = await sync_to_async(services.get_or_create_user)(
        message.from_user.id, message.from_user.username
    )
    apps = await sync_to_async(services.my_active_applications)(user.id)
    if not apps:
        await answer_with_expiring_keyboard(
            message, render('volunteer/myapps_empty'), kb.view_events_button(),
        )
        return

    await answer_with_expiring_keyboard(message, myapps_text(apps), kb.myapps_edit_button())


def _myapps_shift_line(shift) -> str:
    """Строка смены: цвет маркера — статус (жёлтый — ждёт, зелёный — принята, синий — резерв)."""
    code = shift.get('status_code', 'new')
    if code == 'approved' and shift.get('chat_link'):
        return render('volunteer/myapps_shift_approved_chat', label=shift['label'], status=shift['status'],
                      url=escape(shift['chat_link'], quote=True))
    if code == 'approved':
        return render('volunteer/myapps_shift_approved', label=shift['label'], status=shift['status'])
    if code == 'rejected':
        return render('volunteer/myapps_shift_rejected', label=shift['label'], status=shift['status'])
    return render('volunteer/myapps_shift_new', label=shift['label'], status=shift['status'])


def _myapps_info_text(info) -> str:
    """REQ-BOT-007: цитата под принятой заявкой — чат, Добро.ру, время, место; пусто — «Будет позже»."""
    later = render('volunteer/myapps_info_later')

    def link(url, label):
        return f'<a href="{escape(url, quote=True)}">{label}</a>'

    chat = ', '.join(link(url, 'чат') for url in info['chats']) or later
    dobro = link(info['dobro'], 'ссылка') if info['dobro'] else later
    place = ', '.join(
        f"{escape(p['name'])} ({link(p['map'], 'карта')})" if p['map'] else escape(p['name'])
        for p in info['places']) or later
    return render('volunteer/myapps_info', chat=chat, dobro=dobro,
                  time='; '.join(info['times']) or later, place=place)


def myapps_text(apps) -> str:
    """/myapps одним сообщением: заявка → смены с датой, временем и статусом."""
    blocks = []
    for a in apps:
        lines = [_myapps_shift_line(s) for s in a['shifts']]
        if a.get('post_link'):
            lines.append(render('volunteer/myapps_post', url=escape(a['post_link'], quote=True)))
        if a.get('info'):
            lines.append(_myapps_info_text(a['info']))
        blocks.append(render('volunteer/myapps_application', title=a['event_title'], shifts='\n'.join(lines)))
    return render('volunteer/myapps', applications='\n\n'.join(blocks))


@router.callback_query(F.data == 'myapps_edit')
async def cb_myapps_edit(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    user, _ = await sync_to_async(services.get_or_create_user)(callback.from_user.id, callback.from_user.username)
    choices = await sync_to_async(services.my_shift_choices)(user.id)
    await callback.answer()
    if not choices:
        await callback.message.answer(render('volunteer/myapps_none'))
        return
    await answer_with_expiring_keyboard(callback.message, render('volunteer/myapps_pick_shift'),
                                        kb.my_shift_choice(choices))


@router.callback_query(F.data.startswith('myshift:'))
async def cb_myshift(callback: CallbackQuery):
    _, application_id, shift_id = callback.data.split(':')
    user, _ = await sync_to_async(services.get_or_create_user)(callback.from_user.id, callback.from_user.username)
    choices = await sync_to_async(services.my_shift_choices)(user.id)
    choice = next((c for c in choices if c['application_id'] == int(application_id) and c['shift_id'] == int(shift_id)), None)
    await callback.answer()
    if choice is None:
        await callback.message.answer(render('volunteer/myshift_gone'))
        return
    await answer_with_expiring_keyboard(
        callback.message, render('volunteer/myshift_actions', label=choice['label'], status=choice['status']),
        kb.my_shift_actions(int(application_id), int(shift_id)))


@router.callback_query(F.data.startswith('myshift_cancel:'))
async def cb_myshift_cancel(callback: CallbackQuery):
    _, application_id, shift_id = callback.data.split(':')
    await callback.answer()
    await answer_with_expiring_keyboard(
        callback.message, render('volunteer/myshift_cancel_confirm'),
        kb.my_shift_cancel_confirm(int(application_id), int(shift_id)))


@router.callback_query(F.data.startswith('myshift_confirm:'))
async def cb_myshift_confirm(callback: CallbackQuery, state: FSMContext):
    _, application_id, shift_id = callback.data.split(':')
    user, _ = await sync_to_async(services.get_or_create_user)(callback.from_user.id, callback.from_user.username)
    can_cancel, reason_code, late_cancel_hours = await sync_to_async(
        services.application_cancel_eligibility)(user.id, int(application_id))
    await callback.answer()
    if not can_cancel:
        if reason_code == 'too_late':
            await callback.message.answer(render('volunteer/cancel_too_late', hours=fmt_num(late_cancel_hours)))
        else:
            await callback.message.answer(render('volunteer/app_inactive'))
        return
    await state.update_data(cancel_application_id=int(application_id), cancel_shift_ids=[int(shift_id)],
                            cancel_from_myapps=True)
    await state.set_state(ApplicationCancel.waiting_reason)
    await callback.message.answer(render('volunteer/myshift_ask_reason'))


@router.message(Command('stats'))
@router.message(F.text == '📊 Статистика')
async def cmd_stats(message: Message):
    user, _ = await sync_to_async(services.get_or_create_user)(
        message.from_user.id, message.from_user.username
    )
    stats = await sync_to_async(services.user_stats)(user.id)
    await message.answer(stats_text(stats))


def stats_text(stats) -> str:
    """Текст /stats (решение 2026-11-13): без прогноза часов, с активными заявками,
    достижениями и датой регистрации."""
    since = ''
    if stats.get('registered_at'):
        since = '\n' + render('volunteer/stats_since', date=f"{stats['registered_at']:%d.%m.%Y}")
    blacklisted = '\n\n' + render('volunteer/stats_blacklisted') if stats['blacklisted'] else ''
    return render(
        'volunteer/stats', role=stats['role'],
        season_hours=fmt_num(stats['season_hours']), season_events=stats['season_events'], season_shifts=stats['season_shifts'],
        total_hours=fmt_num(stats['total_hours']), total_events=stats['total_events'], total_shifts=stats['total_shifts'],
        achievements=stats['achievements'], active=stats['active_applications'],
        since=since, blacklisted=blacklisted,
    )


@router.message(Command('subscribe'))
@router.message(F.text.in_({'🔔 Уведомления', '🔔 Подписка'}))
async def cmd_subscribe(message: Message):
    user, _ = await sync_to_async(services.get_or_create_user)(
        message.from_user.id, message.from_user.username
    )
    enabled = await sync_to_async(services.toggle_subscription)(user.id)
    await message.answer(render('volunteer/subscribe_on') if enabled else render('volunteer/subscribe_off'))


@router.callback_query(F.data.startswith('rate:'))
async def cb_rate(callback: CallbackQuery):
    """Оценка 1–10. Кнопки запроса и «Добавить комментарий» не снимаются по таймеру —
    человек может ответить и на следующий день (2026-11-13)."""
    _, event_id_s, rating_s = callback.data.split(':')
    event_id, rating = int(event_id_s), int(rating_s)
    user, _ = await sync_to_async(services.get_or_create_user)(
        callback.from_user.id, callback.from_user.username
    )
    feedback, error = await sync_to_async(services.submit_feedback)(user.id, event_id, rating)
    await callback.answer()
    if error == 'already_rated':
        await callback.message.answer(render('volunteer/feedback_already'))
        return
    if error:
        await callback.message.answer(render('volunteer/feedback_failed'))
        return

    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(render('volunteer/feedback_ask_comment'),
                                  reply_markup=kb.feedback_comment_prompt(feedback.id))


def _feedback_id(data: str):
    """`feedback_comment:<id>`; у старых кнопок (до 2026-11-13) id нет — последняя оценка."""
    _, _, value = data.partition(':')
    return int(value) if value.isdigit() else None


@router.callback_query(F.data.startswith('feedback_comment'))
async def cb_feedback_comment(callback: CallbackQuery):
    """Ждём комментарий к ЭТОЙ оценке; ожидание — в БД, ответ ловит fallback_message
    (common.py), даже если бот перезапустился или человек ответил утром."""
    user, _ = await sync_to_async(services.get_or_create_user)(callback.from_user.id, callback.from_user.username)
    ok = await sync_to_async(services.request_feedback_comment)(user.id, _feedback_id(callback.data))
    await callback.answer()
    if not ok:
        await callback.message.answer(render('volunteer/feedback_failed'))
        return
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(render('volunteer/feedback_comment_prompt'))


@router.callback_query(F.data.startswith('feedback_done'))
async def cb_feedback_done(callback: CallbackQuery):
    user, _ = await sync_to_async(services.get_or_create_user)(callback.from_user.id, callback.from_user.username)
    await sync_to_async(services.cancel_feedback_comment)(user.id, _feedback_id(callback.data))
    await callback.answer()
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(render('volunteer/feedback_thanks'))
