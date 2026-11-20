"""Вьюхи домена «стоп-лист» (REQ-ROLE-005). Часть пакета blog.views (см. README.md).

Панель хаба настроек «Стоп-лист» (менеджер/техадмин): список, добавление ников,
удаление. Плюс нейтральная страница отказа, общая для всех путей входа и middleware.
Логика — `blog/services/hard_ban.py`.
"""
from ._common import *  # noqa: F401,F403
from blog.services import hard_ban as hard_ban_service


def _tab_redirect():
    return redirect(reverse('settings') + '?tab=hard_ban')


def hard_ban_denied(request, status=403):
    """Нейтральная страница: стандартная отбивка, без подробностей. Сессию гасим."""
    if getattr(request, 'user', None) is not None and request.user.is_authenticated:
        auth_logout(request)
    return render(request, 'blog/hard_banned.html', {'text': hard_ban_service.reply_text()}, status=status)


@manager_required
def hard_ban_list(request):
    # Панель хаба настроек (как perk_list): AJAX → partial, прямой заход → на вкладку хаба.
    if is_ajax(request) or request.GET.get('partial') == '1':
        return render(request, 'blog/partials/_settings_hard_ban.html', {'bans': hard_ban_service.entries()})
    return _tab_redirect()


@manager_required
@require_POST
def hard_ban_add(request):
    result = hard_ban_service.add_usernames(request.POST.get('usernames', ''), request.POST.get('note', ''),
                                            added_by=request.user)
    if result['added']:
        messages.success(request, 'В стоп-лист добавлены: ' + ', '.join('@' + n for n in result['added']) + '.')
    if result['existing']:
        messages.info(request, 'Уже в стоп-листе: ' + ', '.join('@' + n for n in result['existing']) + '.')
    if result['invalid']:
        messages.error(request, 'Не похоже на ник Telegram: ' + ', '.join(result['invalid']) + '.')
    if not any(result.values()):
        messages.error(request, 'Введите хотя бы один ник Telegram.')
    return _tab_redirect()


@manager_required
@require_POST
def hard_ban_delete(request, ban_id):
    ban = hard_ban_service.remove(ban_id, by=request.user)
    if ban is not None:
        messages.success(request, f'@{ban.telegram_username} убран из стоп-листа.')
    return _tab_redirect()
