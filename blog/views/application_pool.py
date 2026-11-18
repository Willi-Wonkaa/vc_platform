"""Пул заявок на мероприятие: подача (модалка), отмена, таблица пула, «Забрать»/«Вернуть».

Вьюхи тонкие: правила и ACL — в blog/services/application_pool.py (REQ-APP-003/004)."""
import datetime

from ._common import *  # noqa: F401,F403
from blog.forms import PoolRequestForm
from blog.services import application_pool as pool
from blog.services.formatting import fmt_day_short

TAKE_ERRORS = {
    'already_taken': 'Эти дни уже забраны.',
    'no_shifts': 'У выбранной позиции нет смен в эти дни.',
    'bad_position': 'Выберите позицию этого мероприятия, на которую у вас есть права.',
}


def _group_or_404(group_id):
    return get_object_or_404(dc.event_groups_qs(), pk=group_id)


def _pool_url(group_id, query=''):
    return reverse('event_group_pool', args=[group_id]) + (f'?{query}' if query else '')


def _back_url(request, group_id):
    """Куда вернуться после «Забрать»/«Вернуть»: `next` со страницы мероприятия или «Заявки»
    (только относительный путь этого сайта), иначе — страница пула (REQ-APP-005)."""
    from django.utils.http import url_has_allowed_host_and_scheme
    next_url = request.POST.get('next', '')
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()},
                                                     require_https=request.is_secure()):
        return next_url
    return _pool_url(group_id, request.POST.get('return_query', ''))


@login_required
def pool_request_create(request, group_id):
    """Модалка «Подать заявку на мероприятие»: дни (chip-select) + комментарий; повторно — правка."""
    group = _group_or_404(group_id)
    back = reverse('event_group_detail', args=[group.pk])
    if request.method == 'GET' and not is_ajax(request):
        return redirect(back)
    if not roles_service.can_apply(request.user):  # REQ-APP-002: имя + хотя бы один способ связи
        missing = ', '.join(roles_service.application_missing_fields(request.user))
        profile_url = reverse('profile_edit') + f'?next={quote(request.get_full_path())}'
        if is_ajax(request):
            return JsonResponse({'profile_incomplete': True, 'profile_url': profile_url,
                                 'message': f'Заполните {missing} в личном кабинете, чтобы подать заявку.'})
        messages.warning(request, f'Заполните {missing} в личном кабинете, чтобы подать заявку.')
        return redirect(profile_url)
    existing = pool.my_request(request.user, group)
    days = pool.open_days(group)
    initial = {'days': [d.isoformat() for d in pool.request_day_list(existing)],
               'comment': existing.comment} if existing else None
    form = PoolRequestForm(request.POST or None, initial=initial, day_choices=days)
    if request.method == 'POST' and form.is_valid():
        chosen = {datetime.date.fromisoformat(d) for d in form.cleaned_data['days']}
        _, error = pool.submit_request(request.user, group, chosen, form.cleaned_data['comment'], source='web')
        if error is None:
            messages.success(request, 'Заявка на мероприятие отправлена: тимлид выберет для вас позицию.')
            return modal_form_response(request, None, None, success_redirect=back)
        form.add_error(None, {'blacklisted': 'Подача заявок недоступна.', 'closed': 'Набор закрыт.',
                              'bad_days': 'Выбранные дни недоступны.'}.get(error, 'Не удалось подать заявку.'))
    return modal_form_response(
        request, 'blog/application_form.html',
        {'form': form, 'group': group, 'pool_request': existing, 'title': 'Подать заявку на мероприятие'},
        partial_template='blog/partials/_pool_request_form.html',
    )


@login_required
@require_POST
def pool_request_cancel(request, group_id):
    group = _group_or_404(group_id)
    if pool.cancel_request(request.user, pool.my_request(request.user, group)):
        messages.success(request, 'Заявка на мероприятие отменена.')
    return redirect('event_group_detail', group_id=group.pk)


@login_required
def event_group_pool(request, group_id):
    """Таблица пула (`?pool_view=request|day`, фильтры: дни, скрыть забранных, поиск)."""
    group = _group_or_404(group_id)
    if not pool.can_view_pool(request.user, group.pk):
        raise PermissionDenied('Пул заявок доступен менеджерам и тимлидам этого мероприятия.')
    day_filter = []
    for raw in request.GET.getlist('days'):
        try:
            day_filter.append(datetime.date.fromisoformat(raw))
        except ValueError:
            continue
    # REQ-APP-004: по умолчанию строка на каждый день (удобно забирать); человек одной строкой —
    # только при выборе нескольких дней (диапазона).
    view = pool.view_for_days(day_filter)
    hide_taken = request.GET.get('hide_taken') == '1'
    query = request.GET.get('q', '').strip()
    rows = pool.pool_rows(group, view, day_filter, hide_taken, query, request.user)
    all_days = sorted({d['day'] for r in pool.pool_rows(group, 'request', viewer=request.user) for d in r['days']})
    return render(request, 'blog/event_group_pool.html', {
        'event_group': group, 'rows': rows, 'pool_view': view, 'hide_taken': hide_taken, 'query': query,
        'day_choices': [(d.isoformat(), fmt_day_short(d)) for d in all_days],
        'selected_days': [d.isoformat() for d in day_filter],
        'positions': pool.viewer_positions(request.user, group),
        'is_manager': roles_service.has_manager_access(request.user),
        'viewer': request.user,
    })


@login_required
@require_POST
def pool_take(request, group_id):
    """«Забрать»: `day` (id дня, вид «по дням») или `request` (id заявки, вид «по заявке»)."""
    group = _group_or_404(group_id)
    if not pool.can_view_pool(request.user, group.pk):
        raise PermissionDenied('Пул заявок доступен менеджерам и тимлидам этого мероприятия.')
    back = _back_url(request, group.pk)
    positions = pool.viewer_positions(request.user, group)
    event = next((e for e in positions if str(e.pk) == request.POST.get('position')), None)
    if event is None and len(positions) == 1:
        event = positions[0]
    if request.POST.get('day', '').isdigit():
        days = [d for d in [dc.get_pool_day(int(request.POST['day']))] if d]
    else:
        raw = request.POST.get('request', '')
        req = dc.pool_requests_qs().filter(pk=int(raw) if raw.isdigit() else 0, event_group=group).first()
        days = list(req.days.all()) if req else []
    taken, error = pool.take_days(request.user, group, event, days)
    if error == 'forbidden':
        raise PermissionDenied('Нельзя забирать в этой позиции.')
    if error:
        messages.error(request, TAKE_ERRORS.get(error, 'Не удалось забрать.'))
    else:
        messages.success(request, f'Забрано дней: {len(taken)}. Волонтёр получит уведомление об одобрении.')
    return redirect(back)


@login_required
@require_POST
def pool_return(request, group_id, day_id):
    group = _group_or_404(group_id)
    pool_day = dc.get_pool_day(day_id)
    if pool_day is None or pool_day.request.event_group_id != group.pk:
        raise Http404('День не найден.')
    error = pool.return_to_pool(request.user, pool_day)
    if error == 'forbidden':
        raise PermissionDenied('Вернуть в пул может забравший тимлид или менеджер.')
    if error is None:
        messages.success(request, 'День возвращён в пул.')
    return redirect(_back_url(request, group.pk))
