"""Изменение логина и пароля для Web Platform (tg-bot.md §3.2–3.3, REQ-BOT-004).

Сценарий отменяется на каждом шаге: инлайн-кнопка «Отмена», текст «Отмена» или /cancel.
Нажатие кнопки меню / другой команды посреди ввода — тоже выход, а не логин или пароль.
"""
from asgiref.sync import sync_to_async

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from tg_bot import services, keyboards as kb
from tg_bot.states import WebCredentials
from tg_bot.templates_loader import render

router = Router(name='web_access')

CANCEL_WORDS = {'отмена', 'отменить', 'cancel'}


async def _current_user(message_or_cb):
    user, _ = await sync_to_async(services.get_or_create_user)(
        message_or_cb.from_user.id, message_or_cb.from_user.username
    )
    return user


async def _cancel(message: Message, state: FSMContext, user):
    """Сбросить сценарий и вернуть главное меню."""
    await state.clear()
    is_tl = await sync_to_async(services.user_is_team_leader)(user)
    is_mgr = await sync_to_async(services.user_is_manager)(user)
    await message.answer(render('common/webaccess_cancelled'), reply_markup=kb.main_menu(is_tl, is_mgr))


def _is_exit(text: str) -> bool:
    """Отмена словом/командой или выход нажатием меню/команды."""
    low = text.lower()
    return low in CANCEL_WORDS or low.startswith('/') or kb.is_menu_text(text)


@router.message(Command('webaccess'))
@router.message(F.text.in_({kb.WEB_ACCESS_BUTTON, kb.WEB_ACCESS_BUTTON_OLD}))
async def cmd_webaccess(message: Message, state: FSMContext):
    user = await _current_user(message)
    login = await sync_to_async(services.current_web_login)(user.id)
    if login:
        # Логин уже есть — спрашиваем только новый пароль; логин меняется отдельной кнопкой.
        await state.clear()
        await state.set_state(WebCredentials.waiting_password)
        await state.update_data(login=login)
        await message.answer(
            render('common/webaccess_prompt_existing', login=login, min=services.MIN_PASSWORD_LENGTH),
            reply_markup=kb.webaccess_cancel(change_login_button=True),
        )
        return
    await state.clear()
    await state.set_state(WebCredentials.waiting_login)
    await message.answer(render('common/webaccess_prompt'), reply_markup=kb.webaccess_cancel())


@router.callback_query(F.data == 'webaccess_cancel')
async def cb_webaccess_cancel(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    if callback.message is None:
        await state.clear()
        return
    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    await _cancel(callback.message, state, await _current_user(callback))


@router.callback_query(F.data == 'webaccess_login')
async def cb_webaccess_change_login(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.set_state(WebCredentials.waiting_login)
    await callback.message.answer(render('common/webaccess_ask_new_login'), reply_markup=kb.webaccess_cancel())


@router.message(WebCredentials.waiting_login)
async def webaccess_got_login(message: Message, state: FSMContext):
    user = await _current_user(message)
    login = (message.text or '').strip()
    if _is_exit(login):
        await _cancel(message, state, user)
        return
    error = await sync_to_async(services.validate_login)(login, user.id)
    if error:
        await message.answer(error, reply_markup=kb.webaccess_cancel())
        return
    await state.update_data(login=login)
    await state.set_state(WebCredentials.waiting_password)
    await message.answer(
        render('common/webaccess_ask_password', min=services.MIN_PASSWORD_LENGTH),
        reply_markup=kb.webaccess_cancel(),
    )


@router.message(WebCredentials.waiting_password)
async def webaccess_got_password(message: Message, state: FSMContext):
    user = await _current_user(message)
    password = (message.text or '').strip()
    if _is_exit(password):
        await _cancel(message, state, user)
        return
    data = await state.get_data()
    login = data.get('login')
    error = await sync_to_async(services.validate_password)(password, login)
    if error:
        try:
            await message.delete()
        except Exception:
            pass
        await message.answer(error, reply_markup=kb.webaccess_cancel())
        return

    await sync_to_async(services.set_web_credentials)(user.id, login, password)
    await state.clear()

    try:
        await message.delete()
    except Exception:
        pass

    is_tl = await sync_to_async(services.user_is_team_leader)(user)
    is_mgr = await sync_to_async(services.user_is_manager)(user)
    await message.answer(render('common/webaccess_done'), reply_markup=kb.main_menu(is_tl, is_mgr))
