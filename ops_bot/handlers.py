"""Хендлеры технического бота: тонкие — доступ и тексты в blog/services/ops_bot.py."""
from aiogram import F, Router
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.types import (BufferedInputFile, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup,
                           KeyboardButton, Message, ReplyKeyboardMarkup)
from asgiref.sync import sync_to_async
from django.db import close_old_connections

from blog.services import ops_bot as svc
from data_base import data_controller as dc

router = Router()
HEALTH = {}  # заполняет ops_bot.sender (сторож основного бота)

MENU = ReplyKeyboardMarkup(resize_keyboard=True, keyboard=[
    [KeyboardButton(text='📊 Нагрузка'), KeyboardButton(text='⚙️ Настройки')],
    [KeyboardButton(text='👤 Пользователь'), KeyboardButton(text='🩺 Состояние')],
])
HELP = ('<b>Технический бот платформы</b>\n'
        'Присылаю: деплой, регистрации, входы на сайт, ошибки и медленные ответы (сайт/бот > 3 с), '
        'поток действий пользователей — каждую тему можно выключить в «Настройках».\n\n'
        '/load — нагрузка за период\n/user &lt;@ник | телефон | telegram id | логин | ФИО&gt; — '
        'карточка и история (бот и платформа отдельно)\n/settings — что присылать\n/status — состояние')


def _db(fn):
    def run(*args, **kwargs):
        close_old_connections()
        return fn(*args, **kwargs)
    return sync_to_async(run)


async def _allowed(event):
    user = event.from_user
    full_name = ' '.join(filter(None, [user.first_name, user.last_name]))
    subscriber = await _db(svc.access)(user.id, user.username or '', full_name)
    if subscriber is None:
        target = event.message if isinstance(event, CallbackQuery) else event
        await target.answer('Нет доступа. Попросите администратора добавить ваш Telegram id: '
                            f'<code>{user.id}</code>')
        if isinstance(event, CallbackQuery):
            await event.answer()
    return subscriber


def _settings_kb(subscriber):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f'{"✅" if subscriber.wants(t) else "▫️"} {label}', callback_data=f'ops:t:{t}')]
        for t, label in svc.OPS_TOPICS])


def _load_kb():
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=label, callback_data=f'ops:load:{key}') for key, label in svc.PERIOD_LABELS.items()]])


def _user_kb(user_pk):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='🤖 История в боте', callback_data=f'ops:h:bot:{user_pk}:0'),
         InlineKeyboardButton(text='🌐 История на платформе', callback_data=f'ops:h:web:{user_pk}:0')],
        [InlineKeyboardButton(text='📄 Файл: бот', callback_data=f'ops:f:bot:{user_pk}'),
         InlineKeyboardButton(text='📄 Файл: платформа', callback_data=f'ops:f:web:{user_pk}')],
    ])


@router.message(CommandStart())
@router.message(Command('help'))
async def start(message: Message):
    if await _allowed(message):
        await message.answer(HELP, reply_markup=MENU)


@router.message(Command('settings'))
@router.message(F.text == '⚙️ Настройки')
async def settings_cmd(message: Message):
    subscriber = await _allowed(message)
    if subscriber:
        await message.answer(await _db(svc.settings_text)(subscriber), reply_markup=_settings_kb(subscriber))


@router.callback_query(F.data.startswith('ops:t:'))
async def toggle_topic(callback: CallbackQuery):
    subscriber = await _allowed(callback)
    if subscriber:
        subscriber = await _db(svc.toggle)(subscriber, callback.data.split(':', 2)[2])
        await callback.message.edit_text(await _db(svc.settings_text)(subscriber), reply_markup=_settings_kb(subscriber))
        await callback.answer('Сохранено')


@router.message(Command('load'))
@router.message(F.text == '📊 Нагрузка')
async def load_cmd(message: Message):
    if await _allowed(message):
        await message.answer(await _db(svc.load_text)('1h'), reply_markup=_load_kb())


@router.callback_query(F.data.startswith('ops:load:'))
async def load_period(callback: CallbackQuery):
    if await _allowed(callback):
        text = await _db(svc.load_text)(callback.data.split(':', 2)[2])
        if text != callback.message.html_text:
            await callback.message.edit_text(text, reply_markup=_load_kb())
        await callback.answer()


@router.message(Command('status'))
@router.message(F.text == '🩺 Состояние')
async def status_cmd(message: Message):
    if await _allowed(message):
        await message.answer(await _db(svc.status_text)(HEALTH))


@router.message(Command('user'))
async def user_cmd(message: Message, command: CommandObject):
    if not await _allowed(message):
        return
    await _send_users(message, command.args or '')


@router.message(F.text == '👤 Пользователь')
async def user_prompt(message: Message):
    if await _allowed(message):
        await message.answer('Пришлите @ник, телефон, telegram id, логин или ФИО — найду человека.')


async def _send_users(message, query):
    users = await _db(dc.find_users)(query)
    if not users:
        await message.answer('Никого не нашёл. Пример: <code>/user @ivan</code> или <code>/user Иван Петров</code>')
        return
    for user in users[:5]:
        await message.answer(await _db(svc.user_card)(user), reply_markup=_user_kb(user.pk))
    if len(users) > 5:
        await message.answer(f'Нашлось ещё {len(users) - 5} — уточните запрос.')


@router.callback_query(F.data.startswith('ops:h:'))
async def history(callback: CallbackQuery):
    if not await _allowed(callback):
        return
    _, _, source, user_pk, page = callback.data.split(':')
    user = await _db(dc.get_user)(int(user_pk))
    if user is None:
        await callback.answer('Пользователь удалён', show_alert=True)
        return
    text, more = await _db(svc.history_page)(user, source, int(page))
    buttons = []
    if int(page) > 0:
        buttons.append(InlineKeyboardButton(text='← свежее', callback_data=f'ops:h:{source}:{user_pk}:{int(page) - 1}'))
    if more:
        buttons.append(InlineKeyboardButton(text='старее →', callback_data=f'ops:h:{source}:{user_pk}:{int(page) + 1}'))
    markup = InlineKeyboardMarkup(inline_keyboard=[buttons]) if buttons else None
    if callback.message.text and callback.message.text.startswith('История'):
        await callback.message.edit_text(text, reply_markup=markup)
    else:
        await callback.message.answer(text, reply_markup=markup)
    await callback.answer()


@router.callback_query(F.data.startswith('ops:f:'))
async def history_file(callback: CallbackQuery):
    if not await _allowed(callback):
        return
    _, _, source, user_pk = callback.data.split(':')
    user = await _db(dc.get_user)(int(user_pk))
    if user is None:
        await callback.answer('Пользователь удалён', show_alert=True)
        return
    name, content = await _db(svc.history_file)(user, source)
    await callback.message.answer_document(BufferedInputFile(content, filename=name))
    await callback.answer()


@router.message(F.text)
async def free_text(message: Message):
    """Любой текст — поиск пользователя (удобно после «👤 Пользователь»)."""
    if await _allowed(message):
        await _send_users(message, message.text)
