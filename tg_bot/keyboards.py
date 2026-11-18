"""Клавиатуры бота. Меню перестраивается по фактическим правам (tg-bot.md §2)."""
from blog.services.formatting import fmt_time
from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove,
    InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo,
)
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder

from django.conf import settings


def _add_webapp_button(builder: ReplyKeyboardBuilder):
    """Кнопка запуска Mini App (implementation-plan.md, Этап 4.4.5) — только если
    задан публичный HTTPS-адрес. Telegram принимает Web App URL ТОЛЬКО по https://
    (http/localhost вызывают TelegramBadRequest и роняют отправку меню), поэтому на
    локальной разработке (http://127.0.0.1) кнопку просто не показываем."""
    url = (settings.WEBAPP_URL or '').strip()
    if not url.startswith('https://'):
        return
    builder.button(text='🖥 Личный кабинет', web_app=WebAppInfo(url=url.rstrip('/') + '/webapp/'))


WISHES_BUTTON = '🙋 Желающие'


# ---------------------------------------------------------------------------
# Reply-клавиатуры (основное меню)
# ---------------------------------------------------------------------------

HELP_BUTTON = 'ℹ️ Помощь'
LOGIN_BUTTON = '🔑 Войти'
WEB_ACCESS_BUTTON = '🔑 Изменить пароль'
WEB_ACCESS_BUTTON_OLD = '🔐 Доступ к сайту'  # старые клавиатуры у людей ещё висят


def guest_menu() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.button(text='📅 Мероприятия')
    builder.button(text='📱 QR код')
    builder.button(text='📝 Зарегистрироваться')
    builder.button(text=LOGIN_BUTTON)
    # Подписку на новые мероприятия можно включать/выключать и гостю — уведомления
    # приходят всем активным подписчикам независимо от завершённости регистрации.
    builder.button(text='🔔 Подписка')
    builder.button(text='🔐 Авторизоваться на сайте')
    builder.button(text=HELP_BUTTON)
    _add_webapp_button(builder)
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)


def main_menu(is_team_leader: bool = False, is_manager: bool = False) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    # Первая строка — то, что нужно на смене: QR и отметка в боте (2026-11-15).
    builder.button(text='📱 QR код')
    builder.button(text=CHECKIN_BUTTON)
    builder.button(text='📅 Мероприятия')
    builder.button(text='📝 Мои заявки')
    builder.button(text='📊 Статистика')
    builder.button(text='🔔 Подписка')
    builder.button(text='🌐 Перейти на сайт')
    builder.button(text=WEB_ACCESS_BUTTON)
    if is_team_leader:
        builder.button(text=ROLL_CALL_BUTTON)
        builder.button(text='👥 Мои мероприятия (ТЛ)')
    if is_manager:
        builder.button(text='⚙️ Управление')
        builder.button(text='📢 Опубликовать меро')
        builder.button(text='📨 Сделать рассылку')
    # Тумблер уведомлений о новых заявках — только у тех, кому они вообще приходят
    # (ТЛ своих меро и менеджеры). Волонтёру эта кнопка не показывается (§5.5).
    if is_team_leader or is_manager:
        builder.button(text='🔔 Заявки: уведомления')
        # Табличка желающих: ТЛ и менеджеры записывают тех, кто заранее попросился
        # на будущий забег (documentation/volunteer-wishes.md).
        builder.button(text=WISHES_BUTTON)
    builder.button(text=HELP_BUTTON)
    _add_webapp_button(builder)
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)


def phone_request_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.button(text='📱 Отправить номер', request_contact=True)
    builder.button(text='Пропустить')
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)


def remove_keyboard() -> ReplyKeyboardRemove:
    return ReplyKeyboardRemove()


# ---------------------------------------------------------------------------
# Inline-клавиатуры
# ---------------------------------------------------------------------------

def start_guest_inline() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text='📝 Зарегистрироваться', callback_data='register')
    builder.button(text='📅 Посмотреть мероприятия', callback_data='events')
    builder.adjust(1)
    return builder.as_markup()


def telegram_verify_prompt(token: str) -> InlineKeyboardMarkup:
    """Кнопки «Да/Нет» при подтверждении владения Telegram из ЛК (deep-link
    `?start=verify_<token>`). «Да» — верифицируем и привязываем id, «Нет» — гасим токен
    и разлогиниваем инициатора на сайте (blog.services.telegram_verify)."""
    builder = InlineKeyboardBuilder()
    builder.button(text='✅ Да, это я', callback_data=f'tgverify_yes:{token}')
    builder.button(text='❌ Нет, это не я', callback_data=f'tgverify_no:{token}')
    builder.adjust(1)
    return builder.as_markup()


def back_to_site_button() -> InlineKeyboardMarkup:
    """Кнопка «Обратно на сайт» после успешного подтверждения Telegram."""
    url = (settings.WEBAPP_URL or '').strip()
    if not url.startswith('https://'):
        return None
    builder = InlineKeyboardBuilder()
    builder.button(text='🌐 Обратно на сайт', url=url.rstrip('/') + '/')
    return builder.as_markup()


def apply_button(event_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text='✅ Подать заявку', callback_data=f'apply:{event_id}')
    return builder.as_markup()


def applied_button() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text='✅ Заявка подана', callback_data='noop')
    return builder.as_markup()


def existing_application_actions(application_id: int, can_cancel: bool) -> InlineKeyboardMarkup:
    """Кнопки при повторной подаче заявки на меро, где уже есть активная (tg-bot.md §4.3.2,
    db.md правило 7d): посмотреть/изменить всегда доступны, отмена — только если до меро
    осталось больше `const.late_cancel_hours` (иначе кнопки нет вовсе, чтобы не провоцировать
    на действие, которое всё равно будет отклонено)."""
    builder = InlineKeyboardBuilder()
    builder.button(text='✏️ Изменить заявку', callback_data=f'app_edit:{application_id}')
    if can_cancel:
        builder.button(text='❌ Отменить заявку', callback_data=f'app_cancel:{application_id}')
    builder.adjust(1)
    return builder.as_markup()


def need_auth_actions() -> InlineKeyboardMarkup:
    """Гость жмёт «Откликнуться» — предлагаем войти по прошлым заявкам или
    зарегистрироваться (bot-update.md §2.1.B/C, узел `need_auth`)."""
    builder = InlineKeyboardBuilder()
    builder.button(text='🔑 Войти через Telegram', callback_data='tg_login')
    builder.button(text='📝 Зарегистрироваться', callback_data='register')
    builder.adjust(1)
    return builder.as_markup()


def recognize_confirm_actions() -> InlineKeyboardMarkup:
    """«Кажется, мы тебя знаем» — подтвердить/отклонить найденный аккаунт
    (bot-update.md §2.1.B, узел `login`)."""
    builder = InlineKeyboardBuilder()
    builder.button(text='✅ Да, это я', callback_data='tglogin_yes')
    builder.button(text='Нет, это не я', callback_data='tglogin_no')
    builder.adjust(1)
    return builder.as_markup()


def shift_selection_keyboard(event_id: int, shifts, selected_ids: set, editing: bool = False) -> InlineKeyboardMarkup:
    """Экран выбора смен при подаче (bot-update.md §2.1.E) или редактировании (§2.2.F)
    заявки: «Выбрать все смены» (только при подаче), по кнопке на каждую смену
    (отмеченные — с ✅), внизу «Подать заявку»/«Сохранить»."""
    builder = InlineKeyboardBuilder()
    if not editing:
        builder.button(text='✅ Выбрать все смены', callback_data=f'shift_all:{event_id}')
    for shift in shifts:
        # Время — по Москве (fmt_time): из БД оно в UTC, раньше «смена в 4 утра».
        label = f"{shift.day.strftime('%d.%m')} · {fmt_time(shift.start_time)}–{fmt_time(shift.end_time)}"
        if shift.id in selected_ids:
            label = f'✅ {label}'
        builder.button(text=label, callback_data=f'shift_pick:{event_id}:{shift.id}')
    if editing:
        builder.button(text='Сохранить', callback_data=f'shift_edit_apply:{event_id}')
    else:
        builder.button(text='Подать заявку' if not selected_ids else 'Подать заявку ✅', callback_data=f'shift_apply:{event_id}')
    builder.adjust(1)
    return builder.as_markup()


def confirm_pending_application(event_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text='✅ Да, подать заявку', callback_data=f'apply:{event_id}')
    builder.button(text='Не сейчас', callback_data='dismiss')
    builder.adjust(1)
    return builder.as_markup()


def view_events_button() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text='📅 Посмотреть мероприятия', callback_data='events')
    return builder.as_markup()


def myapp_actions(application_id: int) -> InlineKeyboardMarkup:
    """Кнопки под заявкой в «Мои заявки» (bot-update.md §2.2.E) — «OK» просто
    убирает клавиатуру (без действия над заявкой)."""
    builder = InlineKeyboardBuilder()
    builder.button(text='✏️ Редактировать', callback_data=f'myapp_edit:{application_id}')
    builder.button(text='OK', callback_data='myapp_ok')
    builder.adjust(1)
    return builder.as_markup()


def application_decision(application_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text='✅ Одобрить', callback_data=f'app_approve:{application_id}')
    builder.button(text='💤 В резерв', callback_data=f'app_reject:{application_id}')
    builder.button(text='👤 Профиль', callback_data=f'app_profile:{application_id}')
    builder.adjust(2, 1)
    return builder.as_markup()


def application_shift_decision(application_id: int, shifts) -> InlineKeyboardMarkup:
    """Заявка на несколько смен (bot-update.md §2.3.C) — решение по каждой смене отдельно:
    `[✅ Одобрить на <day>]` на каждую смену, общая `[✅ Одобрить на все смены]` (через
    существующий app_approve — одобряет заявку целиком, проставляя ApplicationShiftDecision
    сразу на все смены), + общий `[💤 В резерв]` (резервируем сразу все смены одним нажатием —
    дерево не требует резерва по отдельным сменам)."""
    builder = InlineKeyboardBuilder()
    for shift in shifts:
        day = shift.day.strftime('%d.%m')
        builder.button(text=f'✅ Одобрить на {day}', callback_data=f'app_shift_approve:{application_id}:{shift.id}')
    builder.button(text='✅ Одобрить на все смены', callback_data=f'app_approve:{application_id}')
    builder.button(text='💤 В резерв', callback_data=f'app_reject:{application_id}')
    builder.button(text='👤 Профиль', callback_data=f'app_profile:{application_id}')
    builder.adjust(1)
    return builder.as_markup()


def event_actions(event_id: int) -> InlineKeyboardMarkup:
    """Кнопки под мероприятием в списке `/myevents` (tg-bot.md §5.2, TL4):
    открыть все заявки на рассмотрении или одобрить их одним действием."""
    builder = InlineKeyboardBuilder()
    builder.button(text='📋 Все заявки', callback_data=f'event_apps:{event_id}')
    builder.button(text='✅ Одобрить все заявки', callback_data=f'event_apps_approve_all:{event_id}')
    builder.button(text='📝 Явка', callback_data=f'event_attendance:{event_id}')
    builder.adjust(1)
    return builder.as_markup()


def publish_button(event_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text='Опубликовать', callback_data=f'event_publish:{event_id}')
    return builder.as_markup()


def broadcast_button(event_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text='Разослать', callback_data=f'event_broadcast:{event_id}')
    return builder.as_markup()


def published_offer_broadcast(event_id: int) -> InlineKeyboardMarkup:
    """После публикации меро — предложить сразу сделать рассылку (узел `published`)."""
    builder = InlineKeyboardBuilder()
    builder.button(text='📨 Да, разослать', callback_data=f'event_broadcast:{event_id}')
    builder.button(text='Нет', callback_data='dismiss')
    builder.adjust(1)
    return builder.as_markup()


def profile_comment_button(target_user_id: int) -> InlineKeyboardMarkup:
    """Кнопка оставить внутренний комментарий волонтёру (tg-bot.md §5.4)."""
    builder = InlineKeyboardBuilder()
    builder.button(text='📝 Комментарий волонтёру', callback_data=f'comment:{target_user_id}')
    return builder.as_markup()


def attendance_all_or_some(event_id: int) -> InlineKeyboardMarkup:
    """После завершения меро — явка «все/не все» (bot-update.md §2.3.D). «Были все» —
    авто-attended всем; «Были не все» — ссылка на страницу меро с автологином."""
    builder = InlineKeyboardBuilder()
    builder.button(text='✅ Были все', callback_data=f'attend_all:{event_id}')
    builder.button(text='Были не все', callback_data=f'attend_some:{event_id}')
    builder.adjust(1)
    return builder.as_markup()


def attendance_web_link_button(url: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text='🌐 Открыть страницу мероприятия', url=url)
    return builder.as_markup()


def rating_keyboard(event_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for i in range(1, 11):
        builder.button(text=str(i), callback_data=f'rate:{event_id}:{i}')
    builder.adjust(5)
    return builder.as_markup()


def feedback_comment_prompt(feedback_id: int) -> InlineKeyboardMarkup:
    """После оценки: id оценки в кнопке — комментарий попадёт именно к ней."""
    builder = InlineKeyboardBuilder()
    builder.button(text='💬 Добавить комментарий', callback_data=f'feedback_comment:{feedback_id}')
    builder.button(text='Готово', callback_data=f'feedback_done:{feedback_id}')
    builder.adjust(1)
    return builder.as_markup()


def wish_saved_actions(batch_id: str = None, web_url: str = None) -> InlineKeyboardMarkup:
    """После записи желающих: отменить запись (вдруг разобралось не так; нет, если всё
    оказалось дублями) и открыть табличку на сайте (если есть HTTPS-адрес)."""
    builder = InlineKeyboardBuilder()
    if batch_id:
        builder.button(text='↩️ Отменить запись', callback_data=f'wish_undo:{batch_id}')
    if web_url:
        builder.button(text='🌐 Открыть табличку', url=web_url)
    builder.adjust(1)
    return builder.as_markup()


# Тексты кнопок нижнего меню: посреди короткого сценария (табличка желающих) нажатие
# кнопки меню — выход из сценария, а не ответ на вопрос бота.
MENU_BUTTONS = {
    '📅 Мероприятия', '📱 QR код', '📝 Зарегистрироваться', '🔔 Подписка', '🔐 Авторизоваться на сайте',
    '📝 Мои заявки', '📊 Статистика', '🌐 Перейти на сайт', '👥 Мои мероприятия (ТЛ)', '⚙️ Управление',
    '📢 Опубликовать меро', '📨 Сделать рассылку', '🔔 Заявки: уведомления', WISHES_BUTTON, '🖥 Личный кабинет',
}


def is_menu_text(text: str) -> bool:
    """Текст — кнопка нижнего меню (в т.ч. устаревшая): в сценарии ввода это выход, не ответ."""
    return text in MENU_BUTTONS or text in {
        HELP_BUTTON, LOGIN_BUTTON, WEB_ACCESS_BUTTON, WEB_ACCESS_BUTTON_OLD, CHECKIN_BUTTON, ROLL_CALL_BUTTON,
    }


def webaccess_cancel(change_login_button: bool = False) -> InlineKeyboardMarkup:
    """Под запросами «Изменить пароль»: отмена на каждом шаге (+ «Сменить и логин»)."""
    builder = InlineKeyboardBuilder()
    if change_login_button:
        builder.button(text='✏️ Сменить и логин', callback_data='webaccess_login')
    builder.button(text='✖️ Отмена', callback_data='webaccess_cancel')
    builder.adjust(1)
    return builder.as_markup()


def cancel_shift_choice(application_id: int, choices) -> InlineKeyboardMarkup:
    """Отказ от одной смены заявки или от всей заявки (2026-11-13)."""
    builder = InlineKeyboardBuilder()
    for shift_id, label in choices:
        builder.button(text=f'Отказаться: {label}', callback_data=f'cancel_shift:{application_id}:{shift_id}')
    builder.button(text='❌ Отменить всю заявку', callback_data=f'cancel_shift:{application_id}:all')
    builder.adjust(1)
    return builder.as_markup()


def myapps_edit_button() -> InlineKeyboardMarkup:
    """Под общим сообщением /myapps — одна кнопка (2026-11-13)."""
    builder = InlineKeyboardBuilder()
    builder.button(text='✏️ Редактировать смены', callback_data='myapps_edit')
    return builder.as_markup()


def my_shift_choice(choices) -> InlineKeyboardMarkup:
    """«Выбери, что редактировать»: по кнопке на каждую смену активных заявок."""
    builder = InlineKeyboardBuilder()
    for c in choices:
        builder.button(text=f"{c['label']} ({c['status']})"[:64],
                       callback_data=f"myshift:{c['application_id']}:{c['shift_id']}")
    builder.adjust(1)
    return builder.as_markup()


def my_shift_actions(application_id: int, shift_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text='❌ Отказаться от смены', callback_data=f'myshift_cancel:{application_id}:{shift_id}')
    builder.button(text='⬅️ Назад', callback_data='myapps_edit')
    builder.adjust(1)
    return builder.as_markup()


def my_shift_cancel_confirm(application_id: int, shift_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text='Да, отказаться', callback_data=f'myshift_confirm:{application_id}:{shift_id}')
    builder.button(text='Нет, остаюсь', callback_data='myapps_edit')
    builder.adjust(2)
    return builder.as_markup()


def function_buttons(functions) -> InlineKeyboardMarkup:
    """/events: по кнопке на каждую функцию мероприятия → карточка функции."""
    builder = InlineKeyboardBuilder()
    for fn in functions:
        builder.button(text=fn['title'][:64], callback_data=f"fn:{fn['id']}")
    builder.adjust(1)
    return builder.as_markup()


def pool_days_keyboard(group_id: int, days, selected_isos, request_id: int = None) -> InlineKeyboardMarkup:
    """/events (REQ-BOT-006): переключатели по дням (отмеченные — ✅), «Подать заявку» /
    «Сохранить дни» и, если заявка в пул уже есть, «Отменить заявку»."""
    from blog.services.formatting import fmt_day_short
    builder = InlineKeyboardBuilder()
    for day in days:
        label = fmt_day_short(day)
        if day.isoformat() in selected_isos:
            label = f'✅ {label}'
        builder.button(text=label, callback_data=f'pl_d:{group_id}:{day.isoformat()}')
    builder.adjust(2)
    submit = InlineKeyboardBuilder()
    submit.button(text='💾 Сохранить дни' if request_id else '✅ Подать заявку', callback_data=f'pl_go:{group_id}')
    if request_id:
        submit.button(text='❌ Отменить заявку', callback_data=f'pl_cancel:{request_id}')
    submit.adjust(1)
    builder.attach(submit)
    return builder.as_markup()


def pool_skip_comment() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text='Пропустить', callback_data='pl_skip')
    return builder.as_markup()


def pool_open_button(group_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text='📅 Открыть мероприятие', callback_data=f'pl_open:{group_id}')
    return builder.as_markup()


# ---------------------------------------------------------------------------
# Отметка через бота (documentation/checkin.md)
# ---------------------------------------------------------------------------
CHECKIN_BUTTON = '✋ Отметиться на смене'
ROLL_CALL_BUTTON = '📋 Провести чек-ин'


def checkin_decision(request_id: int, can_mute: bool = False) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text='✅ Подтвердить', callback_data=f'ci:ok:{request_id}')
    builder.button(text='❌ Отклонить', callback_data=f'ci:no:{request_id}')
    if can_mute:
        builder.button(text='🔕 Не присылать мне запросы', callback_data='ci:mute')
    builder.adjust(2, 1)
    return builder.as_markup()


def checkin_unmute() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text='🔔 Снова присылать запросы', callback_data='ci:unmute')
    return builder.as_markup()


def roll_call_shifts(shifts) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for s in shifts:
        builder.button(text=s['label'][:60], callback_data=f'rc:s:{s["id"]}')
    builder.adjust(1)
    return builder.as_markup()


def roll_call_entry(entry_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text='✅ Пришёл', callback_data=f'rc:m:{entry_id}:a')
    builder.button(text='❌ Не пришёл', callback_data=f'rc:m:{entry_id}:u')
    builder.button(text='🟡 Ув. прич.', callback_data=f'rc:m:{entry_id}:e')
    builder.adjust(3)
    return builder.as_markup()


def roll_call_star(entry_id: int, starred: bool = False) -> InlineKeyboardMarkup:
    """У отмеченных «пришёл» — «крутышка» за смену (звезда + запись в комментариях)."""
    builder = InlineKeyboardBuilder()
    builder.button(text='Убрать ⭐' if starred else '⭐ Крутышка', callback_data=f'rc:star:{entry_id}')
    return builder.as_markup()


def site_volunteer_continue() -> InlineKeyboardMarkup:
    """Пришёл с сайта по «Уже наш волонтёр?» (?start=volunteer) — кнопка «Продолжить»."""
    builder = InlineKeyboardBuilder()
    builder.button(text='▶️ Продолжить', callback_data='site_volunteer_go')
    return builder.as_markup()
