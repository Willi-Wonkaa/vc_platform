"""Хендлеры технического бота: тонкие — доступ и тексты в blog/services/ops_bot.py."""
from aiogram import F, Router
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.types import (BufferedInputFile, CallbackQuery, FSInputFile, InlineKeyboardButton, InlineKeyboardMarkup,
                           KeyboardButton, Message, ReplyKeyboardMarkup)
from asgiref.sync import sync_to_async
from django.db import close_old_connections

from blog.services import ops_bot as svc
from data_base import data_controller as dc

router = Router()
HEALTH = {}  # заполняет ops_bot.sender (сторож основного бота)

MENU = ReplyKeyboardMarkup(resize_keyboard=True, keyboard=[
    [KeyboardButton(text='📊 Нагрузка'), KeyboardButton(text='🖥 Сервер'), KeyboardButton(text='👥 Пользователи')],
    [KeyboardButton(text='💾 Бэкап'), KeyboardButton(text='🔐 Доступ'), KeyboardButton(text='⚙️ Настройки')],
])
HELP = ('<b>Технический бот платформы</b>\n'
        'Присылаю: деплой, регистрации, входы на сайт, ошибки и медленные ответы (сайт/бот > 3 с), '
        'поток действий пользователей, новые IP на сайте, бэкап базы в конце дня — каждую тему можно '
        'выключить в «Настройках».\n\n'
        '📊 /load — нагрузка за период · 🖥 /server — CPU, память, диск\n'
        '👥 /users — люди (имя в Telegram · @ник) → история в боте и на платформе\n'
        '/user &lt;@ник | телефон | id | логин | ФИО&gt; — найти человека\n'
        '💾 /backup — скачать базу · 🔐 /access, /allow @ник, /deny @ник — вайт-лист\n'
        '/settings — что присылать · /status — состояние основного бота')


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
        await target.answer('⛔️ У вас нет доступа к этому боту.')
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


@router.message(Command('server'))
@router.message(F.text == '🖥 Сервер')
async def server_cmd(message: Message):
    if await _allowed(message):
        await message.answer(await _db(svc.system_text)())


def _users_kb(items, page, more):
    rows = [[InlineKeyboardButton(text=f'{label} · {last}', callback_data=f'ops:u:{pk}')] for pk, label, last in items]
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(text='← назад', callback_data=f'ops:ul:{page - 1}'))
    if more:
        nav.append(InlineKeyboardButton(text='дальше →', callback_data=f'ops:ul:{page + 1}'))
    return InlineKeyboardMarkup(inline_keyboard=rows + ([nav] if nav else []))


@router.message(Command('users'))
@router.message(F.text == '👥 Пользователи')
async def users_cmd(message: Message):
    if await _allowed(message):
        head, items, more = await _db(svc.users_page)(0)
        await message.answer(head + '\nВыберите человека или пришлите @ник / ФИО для поиска.',
                             reply_markup=_users_kb(items, 0, more))


@router.callback_query(F.data.startswith('ops:ul:'))
async def users_page(callback: CallbackQuery):
    if await _allowed(callback):
        page = int(callback.data.split(':')[2])
        head, items, more = await _db(svc.users_page)(page)
        await callback.message.edit_text(head, reply_markup=_users_kb(items, page, more))
        await callback.answer()


@router.callback_query(F.data.startswith('ops:u:'))
async def user_pick(callback: CallbackQuery):
    if await _allowed(callback):
        user = await _db(dc.get_user)(int(callback.data.split(':')[2]))
        if user is None:
            await callback.answer('Пользователь удалён', show_alert=True)
            return
        await callback.message.answer(await _db(svc.user_card)(user), reply_markup=_user_kb(user.pk))
        await callback.answer()


@router.message(Command('backup'))
@router.message(F.text == '💾 Бэкап')
async def backup_cmd(message: Message):
    if not await _allowed(message):
        return
    from blog.services import backup
    wait = await message.answer('Делаю бэкап…')
    try:
        path = await _db(backup.make_backup)('manual')
    except Exception as error:
        await wait.edit_text(f'❌ Бэкап не удался: {svc.h(error)}')
        return
    await message.answer_document(FSInputFile(path), caption=backup.describe(path))
    await wait.delete()


@router.message(Command('access'))
@router.message(F.text == '🔐 Доступ')
async def access_cmd(message: Message):
    if await _allowed(message):
        await message.answer(await _db(svc.access_text)())


@router.message(Command('allow'))
async def allow_cmd(message: Message, command: CommandObject):
    if await _allowed(message):
        by = f'@{message.from_user.username}' if message.from_user.username else str(message.from_user.id)
        await message.answer(await _db(svc.allow)(command.args or '', by))


@router.message(Command('deny'))
async def deny_cmd(message: Message, command: CommandObject):
    if await _allowed(message):
        await message.answer(await _db(svc.deny)(command.args or '', message.from_user.username or ''))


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
