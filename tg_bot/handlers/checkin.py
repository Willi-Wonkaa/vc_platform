"""Отметка на смене через бота (documentation/checkin.md): «Отметиться» у волонтёра,
подтверждение тим-лидером/штабом, перекличка тим-лидера. Логика — services.checkin."""
from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message
from asgiref.sync import sync_to_async

from tg_bot import checkin_sync
from tg_bot import keyboards as kb
from tg_bot.services import checkin as svc
from tg_bot.templates_loader import render

router = Router(name='checkin')
ROLL_STATUS = {'a': 'attended', 'u': 'absent_unexcused', 'e': 'absent_excused'}


@router.message(Command('checkin'))
@router.message(F.text == kb.CHECKIN_BUTTON)
async def cmd_checkin(message: Message, bot: Bot):
    result = await sync_to_async(svc.volunteer_checkin)(message.from_user.id)
    await message.answer(result['text'])
    if result.get('deliveries'):
        await checkin_sync.deliver_request(bot, result)


@router.callback_query(F.data.startswith('ci:ok:') | F.data.startswith('ci:no:'))
async def cb_decide(callback: CallbackQuery, bot: Bot):
    _, verdict, request_id = callback.data.split(':')
    outcome = await sync_to_async(svc.decide)(callback.from_user.id, int(request_id), verdict == 'ok')
    if outcome == 'forbidden':
        await callback.answer(render('checkin/forbidden'), show_alert=True)
        return
    if outcome.startswith('error:'):
        await callback.answer(outcome[6:], show_alert=True)
        return
    await callback.answer('Готово')
    await checkin_sync.sync_all(bot)


@router.callback_query(F.data.in_({'ci:mute', 'ci:unmute'}))
async def cb_mute(callback: CallbackQuery):
    muted = callback.data == 'ci:mute'
    text = await sync_to_async(svc.set_muted)(callback.from_user.id, muted)
    await callback.answer()
    await callback.message.answer(text, reply_markup=kb.checkin_unmute() if muted else None)


@router.message(Command('rollcall'))
@router.message(F.text == kb.ROLL_CALL_BUTTON)
async def cmd_roll_call(message: Message, bot: Bot):
    shifts = await sync_to_async(svc.roll_call_shifts)(message.from_user.id)
    if not shifts:
        await message.answer(render('checkin/roll_no_shifts'))
        return
    if len(shifts) == 1:
        await _start(bot, message.from_user.id, shifts[0]['id'], message.chat.id)
        return
    await message.answer(render('checkin/roll_pick'), reply_markup=kb.roll_call_shifts(shifts))


@router.callback_query(F.data.startswith('rc:s:'))
async def cb_roll_shift(callback: CallbackQuery, bot: Bot):
    await callback.answer()
    await _start(bot, callback.from_user.id, int(callback.data.split(':')[2]), callback.message.chat.id)


async def _start(bot, telegram_id, shift_id, chat_id):
    roll_call_id = await sync_to_async(svc.start_roll_call)(telegram_id, shift_id, chat_id)
    if not roll_call_id:
        await bot.send_message(chat_id, render('checkin/forbidden'))
        return
    await checkin_sync.send_roll_call(bot, roll_call_id)


@router.callback_query(F.data.startswith('rc:m:'))
async def cb_roll_mark(callback: CallbackQuery, bot: Bot):
    _, _, entry_id, code = callback.data.split(':')
    outcome = await sync_to_async(svc.roll_call_mark)(callback.from_user.id, int(entry_id), ROLL_STATUS[code])
    if outcome == 'forbidden':
        await callback.answer(render('checkin/forbidden'), show_alert=True)
        return
    if isinstance(outcome, str):
        await callback.answer(outcome[6:], show_alert=True)
        return
    await callback.answer()
    await checkin_sync.sync_roll_call(bot, outcome)


@router.callback_query(F.data.startswith('rc:star:'))
async def cb_roll_star(callback: CallbackQuery):
    result = await sync_to_async(svc.roll_call_star)(callback.from_user.id, int(callback.data.split(':')[2]))
    if result == 'forbidden':
        await callback.answer(render('checkin/forbidden'), show_alert=True)
        return
    await callback.answer('⭐ Крутышка!' if result['starred'] else 'Звезда снята')
    markup = kb.roll_call_star(int(callback.data.split(':')[2]), result['starred']) if result['status'] == 'attended' else None
    await callback.message.edit_text(result['text'], reply_markup=markup)
