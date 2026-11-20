"""«Спец. возможности» техадмина и вход под пользователем (REQ-ADM-001; documentation/specs/admin.md)."""
import json

from ._common import *  # noqa: F401,F403
from blog.services import impersonation


@tech_admin_required
def tech_special(request):
    return render(request, 'blog/tech_special.html', {})


@tech_admin_required
def tech_ports(request):
    """«Порты прода» (REQ-ADM-003): жив ли каждый порт, аптайм, лента по часам, смены состояния."""
    from blog.services import port_health
    return render(request, 'blog/tech_ports.html', {
        'target': port_health.target(), 'ports': port_health.summary(), 'stages': port_health.STAGES,
    })


@csrf_exempt
@require_POST
def tech_health_ingest(request):
    """REQ-ADM-006: приём красного оповещения хелсчека со стенда (общий секрет) → очередь техбота."""
    from blog.services import health_alerts
    if not health_alerts.ingest_allowed(request.headers.get('X-Health-Secret')):
        return HttpResponseForbidden('forbidden')
    try:
        data = json.loads(request.body or b'{}')
    except ValueError:
        return JsonResponse({'ok': False}, status=400)
    return JsonResponse({'ok': health_alerts.ingest(data if isinstance(data, dict) else {})})


@tech_admin_required
@require_POST
def tech_impersonate_start(request):
    try:
        impersonation.start(request, request.user, request.POST.get('user'))
    except ValidationError as exc:
        messages.error(request, exc.messages[0])
        return redirect('tech_special')
    return redirect('dashboard')


@login_required
@require_POST
def tech_impersonate_stop(request):
    """Не tech_admin_required: пока идёт вход под пользователем, request.user — он, а не техадмин."""
    admin = impersonation.stop(request)
    if admin is None:
        return redirect('login' if not request.user.is_authenticated else 'dashboard')
    messages.success(request, 'Вы вернулись в свой аккаунт.')
    return redirect('tech_special')


@tech_admin_required
def tech_notifications(request):
    """«Очередь оповещений» (REQ-ADM-004): очередь bot_outbox + прогноз планировщиков."""
    from blog.services import notification_queue as nq
    user_ids = nq.parse_user_ids(request.GET.getlist('user'))
    kind = request.GET.get('kind') or ''
    history = request.GET.get('history') == '1'
    data = nq.listing(user_ids=user_ids, kind=kind, include_history=history,
                      limit=nq.parse_limit(request.GET.get('limit')))
    more = request.GET.copy()
    more['limit'] = data['limit'] + nq.DEFAULT_LIMIT
    return render(request, 'blog/tech_notifications.html', {
        **data, 'kind': kind, 'history': history, 'kinds': nq.kind_choices(),
        'user_preselect': nq.picker_preselect(user_ids), 'more_query': more.urlencode(),
        'now_local': timezone.localtime(),
    })


@tech_admin_required
@require_POST
def tech_notifications_send(request):
    from blog.services import notification_queue as nq
    if nq.send_now(request.POST.get('key', ''), by=request.user):
        messages.success(request, 'Оповещение поставлено на отправку сейчас.')
    else:
        messages.error(request, 'Оповещение не найдено — возможно, оно уже отправлено.')
    return redirect('tech_notifications')


@tech_admin_required
@require_POST
def tech_notifications_cancel(request):
    from blog.services import notification_queue as nq
    if nq.cancel(request.POST.get('id'), by=request.user):
        messages.success(request, 'Оповещение отменено.')
    else:
        messages.error(request, 'Отменить можно только ожидающее оповещение.')
    return redirect('tech_notifications')


@tech_admin_required
@require_POST
def tech_notifications_add(request):
    from blog.services import notification_queue as nq
    try:
        when = nq.parse_when(request.POST.get('date'), request.POST.get('time'))
        result = nq.add_manual(request.POST.getlist('users'), request.POST.get('text'), when, by=request.user)
    except ValidationError as exc:
        messages.error(request, exc.messages[0])
        return redirect('tech_notifications')
    messages.success(request, f'В очередь добавлено: {result["queued"]}.')
    if result['skipped']:
        messages.warning(request, 'Нет Telegram, не отправлено: ' + ', '.join(result['skipped']))
    return redirect('tech_notifications')
