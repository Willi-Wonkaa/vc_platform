"""Функции менеджера: все заявки, контакты организаторов активных меро, публикация
и рассылка мероприятий (tg-bot.md §6, bot-update.md §2.4)."""
from asgiref.sync import sync_to_async

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery

from tg_bot import services, keyboards as kb
from tg_bot.handlers.team_leader import contact_lines
from tg_bot.templates_loader import render
from tg_bot.ui import answer_with_expiring_keyboard

router = Router(name='manager')


def all_apps_line(application) -> str:
    """Строка списка заявок: цвет маркера — статус (как в /myapps у волонтёра)."""
    title, name = application.event.title, f'{application.first_name} {application.last_name or ""}'.strip()
    if application.status == 'new':
        return render('manager/all_apps_line_new', title=title, name=name)
    if application.status == 'approved':
        return render('manager/all_apps_line_approved', title=title, name=name)
    if application.status == 'rejected':
        return render('manager/all_apps_line_rejected', title=title, name=name)
    return render('manager/all_apps_line_other', title=title, name=name,
                  status=application.get_status_display())


@router.message(Command('allapplications'))
@router.message(F.text == '⚙️ Управление')
async def cmd_allapplications(message: Message):
    user, _ = await sync_to_async(services.get_or_create_user)(
        message.from_user.id, message.from_user.username
    )
    apps, error = await sync_to_async(services.all_applications)(user.id)
    if error == 'forbidden':
        await message.answer(render('common/no_access'))
        return

    if not apps:
        await message.answer(render('manager/all_apps_empty'))
        return

    await message.answer(render('manager/all_apps', count=len(apps),
                                lines='\n'.join(all_apps_line(a) for a in apps)))

    await _send_active_events_with_organizers(message, user.id)


def event_contacts_text(event) -> str:
    """Карточка идущего мероприятия для менеджера: организация и контакты организатора."""
    lines = [render('common/event_title', title=event.title)]
    if event.organization:
        rating = event.organization.internal_rating
        lines.append(render('manager/event_org_rated', name=event.organization.name, rating=rating)
                     if rating else render('manager/event_org', name=event.organization.name))
    if event.organizer:
        org = event.organizer
        lines.append(render('manager/event_organizer', name=f'{org.first_name} {org.last_name}'.strip()))
        lines += contact_lines(phone=org.phone, email=org.email, username=org.telegram_username)
    return '\n'.join(lines)


async def _send_active_events_with_organizers(message: Message, user_id: int):
    events, error = await sync_to_async(services.active_events_with_organizers)(user_id)
    if error or not events:
        return

    for e in events:
        # Менеджер обрабатывает заявки/явку на любом меро (tg-bot.md §6, M2) — те же
        # кнопки, что у тим-лидера на своих меро (event_apps/event_apps_approve_all/event_attendance
        # проверяют права через can_process_applications, который пропускает менеджера везде).
        await answer_with_expiring_keyboard(message, event_contacts_text(e), kb.event_actions(e.id))


@router.message(Command('publish'))
@router.message(F.text == '📢 Опубликовать меро')
async def cmd_publish_menu(message: Message):
    """Список сформированных, но не опубликованных мероприятий (bot-update.md §2.4.C)."""
    user, _ = await sync_to_async(services.get_or_create_user)(
        message.from_user.id, message.from_user.username
    )
    events, error = await sync_to_async(services.unpublished_events)(user.id)
    if error == 'forbidden':
        await message.answer(render('common/no_access'))
        return
    if not events:
        await message.answer(render('manager/publish_empty'))
        return

    await message.answer(render('manager/publish_header'))
    for e in events:
        await answer_with_expiring_keyboard(message, render('common/event_title', title=e.title),
                                            kb.publish_button(e.id))


@router.callback_query(F.data.startswith('event_publish:'))
async def cb_event_publish(callback: CallbackQuery):
    event_id = int(callback.data.split(':', 1)[1])
    user, _ = await sync_to_async(services.get_or_create_user)(
        callback.from_user.id, callback.from_user.username
    )
    event, error = await sync_to_async(services.publish_event_from_bot)(user.id, event_id)
    await callback.answer()
    if error == 'forbidden':
        await callback.message.answer(render('common/no_access'))
        return
    if error == 'already_published':
        await callback.message.edit_text(render('manager/already_published'))
        return
    if error == 'finished':
        await callback.message.edit_text(render('manager/publish_finished'))
        return
    if error:
        await callback.message.answer(render('common/event_not_found'))
        return

    await answer_with_expiring_keyboard(
        callback.message,
        render('manager/published', title=event.title),
        kb.published_offer_broadcast(event.id),
    )


@router.message(Command('broadcast'))
@router.message(F.text == '📨 Сделать рассылку')
async def cmd_broadcast_menu(message: Message):
    """Активные (опубликованные) мероприятия — кандидаты для рассылки (bot-update.md §2.4.D)."""
    user, _ = await sync_to_async(services.get_or_create_user)(
        message.from_user.id, message.from_user.username
    )
    events, error = await sync_to_async(services.broadcastable_events)(user.id)
    if error == 'forbidden':
        await message.answer(render('common/no_access'))
        return
    if not events:
        await message.answer(render('manager/broadcast_empty'))
        return

    await message.answer(render('manager/broadcast_header'))
    for e in events:
        text = (render('manager/broadcast_item_sent', title=e.title, date=e.broadcast_sent_at.strftime('%d.%m'))
                if e.broadcast_sent_at else render('manager/broadcast_item_never', title=e.title))
        await answer_with_expiring_keyboard(message, text, kb.broadcast_button(e.id))


@router.callback_query(F.data.startswith('event_broadcast:'))
async def cb_event_broadcast(callback: CallbackQuery):
    event_id = int(callback.data.split(':', 1)[1])
    user, _ = await sync_to_async(services.get_or_create_user)(
        callback.from_user.id, callback.from_user.username
    )
    sent, was_sent_before, error = await sync_to_async(services.broadcast_event_from_bot)(user.id, event_id)
    await callback.answer()
    if error == 'forbidden':
        await callback.message.answer(render('common/no_access'))
        return
    if error == 'not_published':
        await callback.message.answer(render('manager/broadcast_not_published'))
        return
    if error == 'finished':
        await callback.message.answer(render('manager/broadcast_finished'))
        return
    if error:
        await callback.message.answer(render('common/event_not_found'))
        return

    if was_sent_before:
        await callback.message.edit_text(render('manager/broadcast_repeat_done', sent=sent))
    else:
        await callback.message.edit_text(render('manager/broadcast_done', sent=sent))
