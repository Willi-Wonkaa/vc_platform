"""Личный QR для бота: только существующий telegram_id, анкета не обязательна."""
from django.db import close_old_connections
from data_base import data_controller as dc
from blog.services.qr_attendance import personal_qr_png


def qr_png_for_telegram(telegram_id):
    """Вернуть фото постоянного QR либо None, если /start ещё не был выполнен."""
    close_old_connections()
    user = dc.get_user_by_telegram_id(telegram_id)
    return personal_qr_png(user) if user else None


def qr_photo_for_telegram(telegram_id):
    """Что отправить как QR (REQ-BOT-003): {'user_id', 'file_id', 'png'} или None до /start.

    Есть file_id для текущего оформления — PNG не строим, Telegram отдаст уже загруженное фото.
    """
    from blog.services.qr_attendance import QR_IMAGE_VERSION as STYLE_VERSION
    close_old_connections()
    user = dc.get_user_by_telegram_id(telegram_id)
    if not user:
        return None
    row = dc.user_qr(user)
    if row.tg_file_id and row.tg_file_style == STYLE_VERSION:
        return {'user_id': user.id, 'file_id': row.tg_file_id, 'png': None}
    return {'user_id': user.id, 'file_id': '', 'png': personal_qr_png(user)}


def remember_qr_file_id(user_id, file_id):
    from blog.services.qr_attendance import QR_IMAGE_VERSION as STYLE_VERSION
    close_old_connections()
    user = dc.get_user_by_id(user_id)
    if user and file_id:
        dc.save_qr_tg_file(user, file_id, STYLE_VERSION)
