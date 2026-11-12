"""Согласие на обработку персональных данных: документ и фиксация согласия
(таблица user_consents, связь по id пользователя)."""
from data_base import data_controller as dc

PD_POLICY_URL = 'https://disk.360.yandex.ru/i/JjXluF8uSMht0w'


def record_pd_consent(user, source: str):
    """Фиксирует согласие (идемпотентно). source: web_register | bot_start."""
    return dc.create_user_consent(user, source, PD_POLICY_URL)
