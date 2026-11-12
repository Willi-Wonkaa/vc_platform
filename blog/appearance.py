"""Стабильные идентификаторы оформлений; реестр не зависит от БД и HTTP-запроса."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Appearance:
    key: str
    title: str
    description: str
    stylesheet: str = ''
    decoration: str = ''


APPEARANCES = (
    Appearance('nexus', 'Nexus', 'Чистые линии, лёгкие карточки и фиолетовые акценты.'),
    Appearance('minecraft', 'Minecraft', 'Тёплое дерево, живой камень и свой маленький мир.',
               'blog/css/appearances/minecraft.css', 'blog/partials/_minecraft_world.html'),
)
# Оформление «из коробки»: новые аккаунты, гости (вход/регистрация) и запасной вариант
# для неизвестного ключа. Пользователь может переключиться в настройках.
DEFAULT_APPEARANCE = 'minecraft'
APPEARANCE_CHOICES = tuple((item.key, item.title) for item in APPEARANCES)
COLOR_THEME_CHOICES = (('system', 'Как на устройстве'), ('light', 'Светлая'), ('dark', 'Тёмная'))


def get_appearance(key):
    """Неизвестный/удалённый вариант безопасно возвращает оформление по умолчанию."""
    default = next(item for item in APPEARANCES if item.key == DEFAULT_APPEARANCE)
    return next((item for item in APPEARANCES if item.key == key), default)
