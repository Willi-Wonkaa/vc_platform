"""/start, регистрация, /help, общее меню (tg-bot.md §3)."""
from blog.services.formatting import fmt_num
from asgiref.sync import sync_to_async

from aiogram import Router, F
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import CommandStart, Command, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup

from tg_bot import services, keyboards as kb
from tg_bot.states import Registration, PendingApplication, TelegramLogin
from tg_bot.templates_loader import render
from tg_bot.commands import refresh_chat_commands, help_text_for
from tg_bot.ui import answer_with_expiring_keyboard
from blog.logging_utils import get_bot_logger

logger = get_bot_logger(__name__)
# Загрузка фото через прокси/воркер медленнее обычного запроса (сессия: 15–20 с) — REQ-BOT-003.
QR_UPLOAD_TIMEOUT = 90

router = Router(name='common')


@router.message(Command('get_qr'))
@router.message(F.text.lower().in_({'qr код', 'qr-код', 'qr code', '📱 qr код'}))
async def cmd_get_qr(message: Message):
    """Фото QR доступно сразу после первого появления telegram_id в БД."""
    from aiogram.types import BufferedInputFile
    qr = await sync_to_async(services.qr_photo_for_telegram)(message.from_user.id)
    if qr is None:
        await message.answer(render('common/qr_need_start'))
        return
    try:
        if qr['file_id']:  # REQ-BOT-003: уже загружено в Telegram — без повторной загрузки
            await message.answer_photo(qr['file_id'], caption=render('common/qr_caption'))
        else:
            sent = await message.answer_photo(BufferedInputFile(qr['png'], filename='qr.png'),
                                              caption=render('common/qr_caption'), request_timeout=QR_UPLOAD_TIMEOUT)
            if getattr(sent, 'photo', None):
                await sync_to_async(services.remember_qr_file_id)(qr['user_id'], sent.photo[-1].file_id)
    except TelegramAPIError:
        # Загрузка фото через прокси/воркер иногда не проходит — даём QR на сайте.
        logger.warning('QR-фото не отправлено user_tg=%s, отдаём ссылку на сайт', message.from_user.id, exc_info=True)
        from django.conf import settings
        from django.urls import reverse
        url = (settings.WEBAPP_URL or '').rstrip('/') + reverse('personal_qr')
        await message.answer(render('common/qr_send_failed', url=url))


async def _menu_for(user) -> tuple:
    is_tl = await sync_to_async(services.user_is_team_leader)(user)
    is_mgr = await sync_to_async(services.user_is_manager)(user)
    return is_tl, is_mgr


async def _send_web_login_link(message: Message, user):
    """Присылает пользователю одноразовую ссылку для входа в веб (deep-link
    `?start=weblogin`). Ссылка живёт 5 минут (раздел 2b)."""
    link = await sync_to_async(services.issue_web_login_link)(user.id)
    if not link or link.startswith('/'):
        # WEBAPP_URL не сконфигурирован — ссылку построить нельзя.
        await message.answer(render('common/weblogin_unavailable'))
        return
    markup = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text='🔐 Авторизоваться на сайте', url=link),
    ]])
    await message.answer(render('common/weblogin_link'), reply_markup=markup)


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext, command: CommandObject = None):
    await state.clear()
    user, created = await sync_to_async(services.get_or_create_user)(
        message.from_user.id, message.from_user.username,
        first_name=message.from_user.first_name, last_name=message.from_user.last_name,
    )

    # Deep-link входа на сайт: t.me/<bot>?start=weblogin — авто-регистрация (если
    # новый, останется гостем) + одноразовая ссылка входа в веб-сессию.
    args = (command.args or '').strip() if command is not None else ''
    if args == 'weblogin':
        await _send_web_login_link(message, user)
        return

    # С сайта: «Уже наш волонтёр? Подтверди аккаунт в ТГ» — сначала «Продолжить».
    if args == 'volunteer':
        await message.answer(render('common/site_volunteer_intro'), reply_markup=kb.site_volunteer_continue())
        return

    # Пришёл с сайта после регистрации, когда его Telegram уже был в базе: ставим
    # введённые там логин/пароль на профиль и присылаем вход (blog/services/web_credentials.py).
    if args.startswith('weblogin_'):
        account, error, login = await sync_to_async(services.apply_registration_credentials)(
            args[len('weblogin_'):], message.from_user.id, message.from_user.username,
        )
        if error == 'other_user':
            await message.answer(render('common/web_credentials_other_user'))
        elif error == 'login_taken':
            await message.answer(render('common/web_credentials_login_taken', login=login))
        elif error:
            await message.answer(render('common/web_credentials_invalid'))
        else:
            await message.answer(render('common/web_credentials_saved', login=login))
        await _send_web_login_link(message, account or user)
        return

    # Deep-link подтверждения Telegram из ЛК: t.me/<bot>?start=verify_<token>.
    # Показываем инициатору («<ФИО> сейчас пытается подтвердить телеграм») кнопки да/нет.
    if args.startswith('verify_'):
        token = args[len('verify_'):]
        name, err = await sync_to_async(services.verify_token_requester)(token)
        if err:
            await message.answer(render('common/verify_invalid'))
            return
        await message.answer(
            render('common/verify_prompt', name=name),
            reply_markup=kb.telegram_verify_prompt(token),
        )
        return

    await refresh_chat_commands(message.bot, message.chat.id, user)
    # Приветствие ниже содержит уведомление о согласии на обработку ПД.
    await sync_to_async(services.record_bot_pd_consent)(user)
    if not created and not await sync_to_async(services.is_guest)(user):
        is_tl, is_mgr = await _menu_for(user)
        role = await sync_to_async(services.user_role_label)(user)
        await message.answer(
            render('common/start_returning', name=user.first_name, role=role),
            reply_markup=kb.main_menu(is_tl, is_mgr),
        )
        return

    await message.answer(render('common/start_new'), reply_markup=kb.guest_menu())


@router.message(Command('weblogin'))
@router.message(F.text == '🌐 Перейти на сайт')
@router.message(F.text == '🔐 Авторизоваться на сайте')  # та же функция в меню гостя
async def cmd_weblogin(message: Message, state: FSMContext):
    """Прислать одноразовую ссылку для входа на сайт (действует 5 минут). Работает
    сразу после /start — не важно, зарегистрирован пользователь в боте или нет:
    линковка идёт по telegram_id, а ФИО при необходимости дозаполняется на сайте."""
    await state.clear()
    user, _ = await sync_to_async(services.get_or_create_user)(
        message.from_user.id, message.from_user.username
    )
    await _send_web_login_link(message, user)


@router.message(Command('help'))
@router.message(F.text == kb.HELP_BUTTON)
async def cmd_help(message: Message):
    user, _ = await sync_to_async(services.get_or_create_user)(
        message.from_user.id, message.from_user.username
    )

    await refresh_chat_commands(message.bot, message.chat.id, user)
    await message.answer(await sync_to_async(help_text_for)(user))


async def start_registration(message_or_cb, state: FSMContext):
    await state.set_state(Registration.waiting_name)
    text = render('common/register_ask_name')
    if isinstance(message_or_cb, CallbackQuery):
        await message_or_cb.message.answer(text, reply_markup=kb.remove_keyboard())
        await message_or_cb.answer()
    else:
        await message_or_cb.answer(text, reply_markup=kb.remove_keyboard())


@router.message(Command('register'))
@router.message(F.text == '📝 Зарегистрироваться')
async def cmd_register(message: Message, state: FSMContext):
    await start_registration(message, state)


@router.callback_query(F.data == 'register')
async def cb_register(callback: CallbackQuery, state: FSMContext):
    await start_registration(callback, state)


@router.message(Command('login'))
@router.message(F.text == kb.LOGIN_BUTTON)
@router.callback_query(F.data == 'tg_login')
async def cmd_or_cb_tg_login(event, state: FSMContext):
    """«Вход через Telegram» — узнавание гостя по прошлым заявкам (bot-update.md §2.1.B,
    узел `login`). Сначала пробуем найти кандидата по текущему username; если username
    сменился (переименовался в Telegram) и совпадения нет — просим ФИО на этом же
    экране и ищем по нему тоже (та же логика матчинга, что и у заявок: username → ФИО)."""
    message = event.message if isinstance(event, CallbackQuery) else event
    tg_username = (event.from_user.username if isinstance(event, CallbackQuery) else message.from_user.username)
    tg_id = event.from_user.id if isinstance(event, CallbackQuery) else message.from_user.id

    user, _ = await sync_to_async(services.get_or_create_user)(tg_id, tg_username)
    if isinstance(event, CallbackQuery):
        await event.answer()

    candidate, name = await sync_to_async(services.recognize_by_telegram)(user.id, tg_username)
    if candidate:
        await _offer_recognized_candidate(message, state, candidate, name)
        return

    await state.set_state(TelegramLogin.waiting_name)
    await message.answer(render('common/login_ask_name'), reply_markup=kb.remove_keyboard())


@router.callback_query(F.data == 'site_volunteer_go')
async def cb_site_volunteer_go(callback: CallbackQuery, state: FSMContext):
    """«Продолжить» после перехода с сайта: знакомый аккаунт — сразу ссылка входа;
    гость — узнавание по прошлым заявкам (/login), после «Да, это я» — тоже ссылка."""
    user, _ = await sync_to_async(services.get_or_create_user)(callback.from_user.id, callback.from_user.username)
    if not await sync_to_async(services.is_guest)(user):
        await callback.answer()
        await _send_web_login_link(callback.message, user)
        return
    await state.update_data(site_login=True)
    await cmd_or_cb_tg_login(callback, state)


async def _offer_recognized_candidate(message: Message, state: FSMContext, candidate, name: str):
    await state.update_data(tglogin_candidate_id=candidate.id)
    await state.set_state(TelegramLogin.waiting_confirm)
    await message.answer(
        render('common/login_candidate', name=name),
        reply_markup=kb.recognize_confirm_actions(),
    )


@router.message(TelegramLogin.waiting_name)
async def tglogin_got_name(message: Message, state: FSMContext):
    parts = (message.text or '').strip().split()
    if not parts:
        await message.answer(render('common/login_name_empty'))
        return
    last_name = parts[0] if len(parts) >= 2 else None
    first_name = parts[1] if len(parts) >= 2 else parts[0]

    user, _ = await sync_to_async(services.get_or_create_user)(
        message.from_user.id, message.from_user.username
    )
    candidate, name = await sync_to_async(services.recognize_by_telegram)(
        user.id, message.from_user.username, first_name, last_name,
    )
    await state.set_state(None)
    if not candidate:
        await message.answer(render('common/login_not_found'))
        await start_registration(message, state)
        return
    await _offer_recognized_candidate(message, state, candidate, name)


@router.callback_query(TelegramLogin.waiting_confirm, F.data == 'tglogin_yes')
async def cb_tglogin_yes(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    candidate_id = data.get('tglogin_candidate_id')
    await state.set_state(None)
    await state.clear()
    await callback.answer()

    guest, _ = await sync_to_async(services.get_or_create_user)(
        callback.from_user.id, callback.from_user.username
    )
    account, error = await sync_to_async(services.confirm_recognized_account)(
        guest.id, candidate_id, callback.from_user.id, callback.from_user.username,
    )
    if error == 'collision':
        await callback.message.edit_text(render('common/login_collision'))
        return
    if not account:
        await callback.message.edit_text(render('common/login_account_missing'))
        return

    is_tl, is_mgr = await _menu_for(account)
    await refresh_chat_commands(callback.bot, callback.message.chat.id, account)
    role = await sync_to_async(services.user_role_label)(account)
    await callback.message.edit_text(render('common/login_done', name=account.first_name, role=role))
    await callback.message.answer(render('common/login_whats_next'), reply_markup=kb.main_menu(is_tl, is_mgr))
    if data.get('site_login'):
        await _send_web_login_link(callback.message, account)

    pending = await state.get_data()
    pending_event_id = pending.get('pending_event_id')
    await state.clear()
    if pending_event_id:
        from tg_bot.handlers.volunteer import get_event_title, _show_shift_selection
        title = await sync_to_async(get_event_title)(pending_event_id)
        if title:
            await answer_with_expiring_keyboard(
                callback.message, render('common/pending_application', title=title),
                kb.confirm_pending_application(pending_event_id),
            )
    await _offer_pending_pool(callback.message, pending)


@router.callback_query(TelegramLogin.waiting_confirm, F.data == 'tglogin_no')
async def cb_tglogin_no(callback: CallbackQuery, state: FSMContext):
    await state.set_state(None)
    await callback.answer()
    await callback.message.edit_text(render('common/login_new_account'))
    await start_registration(callback.message, state)


@router.message(Registration.waiting_name)
async def registration_got_name(message: Message, state: FSMContext):
    # Формат ФИО: «Фамилия Имя [Отчество]». Имя — обязательно; фамилия и отчество —
    # опциональны (можно потом дополнить в личном кабинете на сайте).
    parts = (message.text or '').strip().split()
    if not parts:
        await message.answer(render('common/register_name_empty'))
        return
    last_name = parts[0] if len(parts) >= 2 else None
    first_name = parts[1] if len(parts) >= 2 else parts[0]
    middle_name = parts[2] if len(parts) >= 3 else None
    await state.update_data(first_name=first_name, last_name=last_name, middle_name=middle_name)
    await state.set_state(Registration.waiting_phone)
    await message.answer(
        render('common/register_ask_phone', first_name=first_name),
        reply_markup=kb.phone_request_keyboard(),
    )


async def _finish_registration(message: Message, state: FSMContext, phone: str = None):
    data = await state.get_data()
    user, _ = await sync_to_async(services.get_or_create_user)(
        message.from_user.id, message.from_user.username
    )
    await sync_to_async(services.complete_registration)(
        user.id, data.get('first_name'), data.get('last_name'), phone,
        middle_name=data.get('middle_name'),
    )
    await state.set_state(None)

    is_tl, is_mgr = await _menu_for(user)
    await refresh_chat_commands(message.bot, message.chat.id, user)
    role = await sync_to_async(services.user_role_label)(user)
    await message.answer(
        render('common/register_done', role=role),
        reply_markup=kb.main_menu(is_tl, is_mgr),
    )

    pending = await state.get_data()
    pending_event_id = pending.get('pending_event_id')
    await state.clear()
    if pending_event_id:
        from tg_bot.handlers.volunteer import get_event_title
        title = await sync_to_async(get_event_title)(pending_event_id)
        if title:
            await answer_with_expiring_keyboard(
                message, render('common/pending_application', title=title),
                kb.confirm_pending_application(pending_event_id),
            )
    await _offer_pending_pool(message, pending)


@router.message(Registration.waiting_phone, F.contact)
async def registration_got_contact(message: Message, state: FSMContext):
    from django.core.exceptions import ValidationError
    from blog.services.phones import normalize_ru_phone
    phone = message.contact.phone_number
    try:
        phone = normalize_ru_phone(phone)
    except ValidationError:
        pass  # номер из Telegram подтверждён самим Telegram — сохраняем как есть
    await _finish_registration(message, state, phone=phone)


@router.message(Registration.waiting_phone, F.text == 'Пропустить')
async def registration_skip_phone(message: Message, state: FSMContext):
    await _finish_registration(message, state, phone=None)


@router.message(Registration.waiting_phone)
async def registration_got_phone_text(message: Message, state: FSMContext):
    from django.core.exceptions import ValidationError
    from blog.services.phones import normalize_ru_phone
    try:
        phone = normalize_ru_phone(message.text)
    except ValidationError:
        await message.answer(render('common/register_phone_invalid'), reply_markup=kb.phone_request_keyboard())
        return
    await _finish_registration(message, state, phone=phone)


@router.message(Command('appnotify'))
@router.message(F.text == '🔔 Заявки: уведомления')
async def cmd_appnotify(message: Message):
    """Тумблер уведомлений о новых заявках (`notify_applications`) — только для ТЛ/менеджера.
    Волонтёру команда недоступна: ему заявки не приходят в принципе (tg-bot.md §5.5, §7)."""
    user, _ = await sync_to_async(services.get_or_create_user)(
        message.from_user.id, message.from_user.username
    )
    is_tl, is_mgr = await _menu_for(user)
    if not (is_tl or is_mgr):
        await message.answer(render('common/no_access'))
        return
    enabled = await sync_to_async(services.toggle_application_notifications)(user.id)
    await message.answer(render('team_leader/appnotify_on') if enabled else render('team_leader/appnotify_off'))


@router.callback_query(F.data == 'dismiss')
async def cb_dismiss(callback: CallbackQuery, state: FSMContext):
    await state.update_data(pending_event_id=None)
    await callback.answer(render('common/toast_later'))


@router.callback_query(F.data.startswith('tgverify_yes:'))
async def cb_tgverify_yes(callback: CallbackQuery):
    """«Да, это я» — верифицируем Telegram и (если был web:*) привязываем реальный id.
    bot-update.md §2.1.A.0: пользователь при этом автоматически логинится в боте под
    подтверждённым аккаунтом — если он был там ещё гостем, считаем регистрацию/вход
    завершёнными и сразу показываем основное меню его роли."""
    token = callback.data.split(':', 1)[1]
    user, err = await sync_to_async(services.confirm_telegram_verification)(
        token, callback.from_user.id, callback.from_user.username,
    )
    if err == 'invalid':
        await callback.message.edit_text(render('common/verify_invalid'))
        await callback.answer()
        return

    text = render('common/verify_done')
    if err == 'merged':
        hours = fmt_num(user.total_hours or 0)
        text = render('common/verify_merged', events=user.total_event_count, hours=hours)
    if err == 'conflict':
        text += '\n\n' + render('common/verify_conflict')
    markup = kb.back_to_site_button()
    await callback.message.edit_text(text, reply_markup=markup)
    await callback.answer(render('common/toast_verified'))

    if err != 'conflict' and await sync_to_async(services.is_guest)(user):
        await sync_to_async(services.complete_registration)(user.id, user.first_name or 'Волонтёр')
        is_tl, is_mgr = await _menu_for(user)
        await callback.message.answer(
            render('common/verify_logged_in'),
            reply_markup=kb.main_menu(is_tl, is_mgr),
        )


@router.callback_query(F.data.startswith('tgverify_no:'))
async def cb_tgverify_no(callback: CallbackQuery):
    """«Нет, это не я» — гасим токен и разлогиниваем инициатора на сайте."""
    token = callback.data.split(':', 1)[1]
    _, err = await sync_to_async(services.reject_telegram_verification)(token)
    if err == 'invalid':
        await callback.message.edit_text(render('common/verify_link_used'))
        await callback.answer()
        return
    await callback.message.edit_text(render('common/verify_rejected'))
    await callback.answer(render('common/toast_rejected'))


# ---------------------------------------------------------------------------
# Fallback: любое сообщение/callback, не пойманное ни одним хендлером выше (во всех
# роутерах — common подключается последним, см. tg_bot/bot.py). Без этого бот на любой
# "не команде" просто молчал — теперь показывает меню/подсказку вместо тишины.
# ---------------------------------------------------------------------------

async def _offer_pending_pool(message, pending: dict):
    """Гость нажал «Подать заявку» на мероприятии (пул) до входа/регистрации - после входа
    предлагаем открыть это мероприятие (REQ-BOT-006)."""
    group_id = pending.get('pending_pool_group_id')
    if group_id:
        await answer_with_expiring_keyboard(message, render('volunteer/pool_pending'), kb.pool_open_button(group_id))


@router.message()
async def fallback_message(message: Message, state: FSMContext):
    # Если пользователь сейчас в разгаре FSM-диалога (регистрация и т.п.), но прислал
    # что-то, что не подошло ни под один хендлер состояния — не грузим меню поверх
    # диалога, а мягко просим повторить ожидаемый ответ.
    current_state = await state.get_state()
    if current_state:
        await message.answer(render('common/not_understood'))
        return

    user, _ = await sync_to_async(services.get_or_create_user)(
        message.from_user.id, message.from_user.username
    )
    # Бот ждёт комментарий к оценке мероприятия («Добавить комментарий») — ожидание в БД,
    # поэтому работает и утром, и после перезапуска бота. Команды и кнопки меню сюда не
    # доходят (их ловят свои хендлеры раньше).
    if await sync_to_async(services.save_pending_feedback_comment)(user.id, message.text or ''):
        await message.answer(render('volunteer/feedback_thanks'))
        return
    if await sync_to_async(services.is_guest)(user):
        await message.answer(render('common/unknown_command'), reply_markup=kb.guest_menu())
        return
    is_tl, is_mgr = await _menu_for(user)
    await message.answer(render('common/unknown_command'), reply_markup=kb.main_menu(is_tl, is_mgr))


@router.callback_query()
async def fallback_callback(callback: CallbackQuery):
    # Нажатие на кнопку из "остывшего" (снятого по времени) или уже обработанного
    # сообщения — вместо тишины честно объясняем, что кнопка больше не действует.
    await callback.answer(render('common/toast_button_expired'), show_alert=True)
